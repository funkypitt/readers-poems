#!/usr/bin/env python3
"""
Canonical Lusophone (Portugal, Brazil, Angola, São Tomé e Príncipe) pool builder for Reader's Poems v1.1.
Enforces:
- Uniform legal cutoffs: first printed publication `year <= 1930` AND `authorDeath <= 1945`
- Explicit `posthumousPre1931: True` whenever `year > authorDeath`
- No translations, no excerpts, no >84-line poems, no obscene/scatological items, no opaque 13th-c. cantigas
- Philological repairs for every defect in docs/audit-2026-12-22/review_pt.md
- Modernised orthography according to each poet's national norm (PT-PT for Portugal/Africa, PT-BR for Brazil)
- Automatic sonnet form detection: every 14-line 4+4+3+3 (or 4+4+6) poem is formatted 4+4+3+3 and tagged `soneto`;
  no non-14-line poem is ever tagged `soneto`.
"""

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
PT_DIR = TOOLS_DIR / "corpus" / "pt"
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(PT_DIR))

import validate_corpus as vc
import pt_ws
import extractors as ex
from modernize_pt import POET_NORM, clean_typography, format_sonnet_4433, modernize_poem_text, regroup_uniform_stanzas
from curated_texts_pt import CURATED_TEXTS, apply_philological_repairs

EPIGRAPH_ATTR_PAT = re.compile(
    r"^(?:V\.\s*HUGO\.?|VICTOR HUGO\.?|SHELLEY\.?|OSSIAN\.?|CHATEAUBRIAND\.?|Shakesp\.?|Filinto\.?|Camoens\.?|"
    r"Tibulo\.?|METASTASIO\.?|TURQUETY\.?|S\.\s*BEUVE\.?|\(Laurindo\.?\)|\(Dante\.?\)|\(F\.[^\)]*\)|"
    r"\(Palavra do Senhor a Jeremias\)\.?|\(Velha Comedia Italiana\)\.?|DANTE,?\s*Purgat[óo]rio\.?|"
    r"FR\.\s*LU[IÍ]S DE SOUSA\.?)$",
    flags=re.IGNORECASE,
)


def strip_paratext(title: str, text: str) -> str:
    txt = text.replace("\r\n", "\n").replace("\r", "\n")
    txt = re.sub(r"^\s*\+[^+\n]+\+\s*\n+", "", txt)
    lines = [ln.rstrip() for ln in txt.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)

    # 1. Strip leading epigraphs up through attribution line
    for idx in range(min(9, len(lines))):
        if EPIGRAPH_ATTR_PAT.match(lines[idx].strip()):
            cut = idx + 1
            for idx2 in range(cut, min(cut + 6, len(lines))):
                if EPIGRAPH_ATTR_PAT.match(lines[idx2].strip()):
                    cut = idx2 + 1
            lines = lines[cut:]
            while lines and not lines[0].strip():
                lines.pop(0)
            break

    # 2. Strip repeated uppercase title header
    if len(lines) >= 3 and lines[0].strip().isupper() and len(lines[0].strip()) >= 4:
        if lines[0].strip() not in ("EU", "O FANTASMA", "I", "II", "III"):
            first_alpha = re.sub(r"[^a-záéíóúâêôãõç]", "", lines[0].lower())
            title_alpha = re.sub(r"[^a-záéíóúâêôãõç]", "", title.lower())
            if first_alpha and (first_alpha[:6] == title_alpha[:6] or first_alpha in title_alpha):
                lines.pop(0)
                while lines and not lines[0].strip():
                    lines.pop(0)

    # 3. Strip standalone genre rubrics or dedications
    while len(lines) >= 3:
        s0 = lines[0].strip()
        if re.match(r"^\((?:CANÇONETA|CANTIGA|SONETO|ODE|BALADA|BALLADA)\)\.?$", s0, flags=re.IGNORECASE):
            lines.pop(0)
        elif re.match(
            r"^(?:AO GREMIO LITTERARIO|A Maria [A-Z][^\n]{3,35}|A Anthero[^\n]{3,30}|A J\.\s*Cesar[^\n]{3,30}|"
            r"A['’]s moças da Serra|À minha querida irmã[^\n]*|A um jovem poeta[^\n]*|"
            r"Lembrança do collegio|Achado nos seus papeis|Mote\.?|Glosa\.?|Voltas?\.?)$",
            s0,
            flags=re.IGNORECASE,
        ):
            lines.pop(0)
        elif re.match(r"^I\.?$", s0) and not lines[1].strip():
            has_ii = any(re.match(r"^II\.?$", x.strip()) for x in lines[2:])
            if not has_ii:
                lines.pop(0)
            else:
                break
        else:
            break
        while lines and not lines[0].strip():
            lines.pop(0)

    # 4. Strip trailing asterisks, place/date footers
    while lines and not lines[-1].strip():
        lines.pop()
    for _ in range(3):
        if not lines:
            break
        last = lines[-1].strip()
        if last in ("*", "«", "»") or re.match(r"^\*?[IVXLCDM]+\*?$", last):
            lines.pop()
        elif re.match(r"^(?:Coimbra|Evora|Évora|Silves|Lisboa|Porto|Luanda|Messines)\.$", last):
            lines.pop()
        elif re.match(
            r"^(?:Paris|Lisboa|Porto|Coimbra|Natal|Rio|Luanda|Julho|Agosto|Março|Maio|Junho|Novembro|Outubro|Dezembro)[^\n]{0,35}\b1[89]\d{2}[^\n]{0,20}$",
            last,
            flags=re.IGNORECASE,
        ):
            lines.pop()
        elif re.match(
            r"^(?:Janeiro|Fevereiro|Março|Abril|Maio|Junho|Julho|Agosto|Setembro|Outubro|Novembro|Dezembro)\s*[-–—]+\s*\d{2,4}\.?$",
            last,
            flags=re.IGNORECASE,
        ):
            lines.pop()
        elif re.search(r"Virgil\.\s*Eclog|modulabor\s+aven", last, flags=re.IGNORECASE):
            lines.pop()
            if lines and "modulabor" in lines[-1]:
                lines.pop()
        else:
            break
        while lines and not lines[-1].strip():
            lines.pop()

    return "\n".join(lines).strip()


# Format of each entry:
# (source_spec, clean_title, author, birth, death, year, collection, era, style, extra_dict)
# source_spec:
#   ("curated", key)
#   ("ws", page_title) or ("ws", page_title, section)
#   ("ws_html", page_title)
#   ("pg", ebook_id, start_anchor, end_anchor)
CANDIDATES = [
    # =========================================================================
    # ERA 0: trovadorismo (5 iconic, limpid medieval cantigas — exact PD text)
    # =========================================================================
    # v1.1.2: the four cantigas below were taken from Wikisource pages that name no edition. They now carry the exact
    # text of a printed edition: A. F. G. Bell, The Oxford Book of Portuguese Verse (Oxford, 1925), n.os 71, 20, 50, and
    # Caetano Lopes de Moura, Cancioneiro d'el-rei D. Diniz (Paris, Aillaud, 1847), pp. 64-65. Every OCR repair was read
    # on the page image kept in witnesses/ (bell1925_p*.jpg, moura1847_p*.jpg). No spelling is modernised.
    # (Lang's critical text, Halle 1894, n.º XLIII, was collated too — witnesses/lang1894_p*.jpg — but his apparatus
    # sits between the stanzas at the page break and the shared collator reads it as a dropped stanza.)
    (("ocr", "https://archive.org/download/oxfordbookofport0000aubr/oxfordbookofport0000aubr_djvu.txt", "pesa-mi pois mentio a seu grado, \nAi madre, moiro d’ amor! \n\n\nCossante \n", "\n72, Cossante", {
        "stanza": 3, "join_elisions": True,
        "drop": [r"64", r"KING DINIS"],
        "repairs": [
            ("\nI flores, ai flores do verde pino,", "\nAi flores, ai flores do verde pino,"),  # drop cap «AI»
            ("que é viv’ e sano, \nAi Deus, e u é? \n\nE eu ben vos digo que é san’", "que é viv’ e sano. \nAi Deus, e u é? \n\nE eu ben vos digo que é san’"),  # p. 65: full stop
            ("e sera vosc’ ant’ o prazo saido.", "e será vosc’ ant’ o prazo saido."),
            ("e sera vosc’ ant’ o prazo passado, \nAi Deus, ce u é?", "e será vosc’ ant’ o prazo passado. \nAi Deus, e u é?"),
        ],
    }), "Ai flores, ai flores do verde pino", "Dom Dinis", 1261, 1325, None, "", "trovadorismo", "cancao_redondilha", {"sourceYear": 1925, "medievalEdition": True}),
    (("ocr", "https://archive.org/download/cancioneirodelre00dini/cancioneirodelre00dini_djvu.txt", "\n^    64    '^ \n", "\nMesura  '  seria", {
        "stanza": 7, "join_elisions": True,
        "drop": [r"\^ 65 -\^"],
        "repairs": [
            ("agora  ura  cantar", "agora  um  cantar"), ("muyfy  loar", "muyt' y  loar"), ("do  mundo  vai", "do  mundo  val"),
            ("hu  deve  \\  er  deu  Ihi", "hu  deve;  er  deu  lhi"), ("non  Ihi  fez", "non  lhi  fez"), ("que  Ih' outra", "que  lh' outra"),
            ("seu  ben ,  ai.", "seu  ben ,  al."),
        ],
    }), "Quer’eu en maneyra de proençal", "Dom Dinis", 1261, 1325, None, "", "trovadorismo", "cancao_redondilha", {"sourceYear": 1847, "medievalEdition": True}),
    (("ocr", "https://archive.org/download/oxfordbookofport0000aubr/oxfordbookofport0000aubr_djvu.txt", "MARTIN CODAX \n\n\nBarcarola \n", "\n13 \n\n\nfl. 1250", {
        "stanza": 3,
        "repairs": [
            ("NDAS do mar de Vigo,", "Ondas do mar de Vigo,"),  # drop cap «ONDAS»
            ("se vistes meu amigo? \nAi Deus, se verr4 cedo !", "se vistes meu amigo? \nAi Deus, se verrá cedo !"),
            ("se vistes meu amado? \nAi Deus, se verra cedo !", "se vistes meu amado? \nAi Deus, se verrá cedo !"),
            ("© por que sospiro, \nAi Deus, se verra cedo !", "o por que sospiro, \nAi Deus, se verrá cedo !"),
            ("por quen ei gran cuidado, \nAi Deus, se verra cedo", "por quen ei gran cuidado, \nAi Deus, se verrá cedo"),  # p. 13: no final mark printed
        ],
    }), "Ondas do mar de Vigo", "Martim Codax", 1230, 1297, None, "", "trovadorismo", "cancao_redondilha", {"sourceYear": 1925, "medievalEdition": True}),
    (("curated", "torneol_levad_amigo"), "Alvorada («Levad’, amigo! que dormides as manhanas frias!»)", "Nuno Fernandes Torneol", 1225, 1285, None, "", "trovadorismo", "cancao_redondilha", {"sourceYear": 1910, "medievalEdition": True}),
    (("ocr", "https://archive.org/download/oxfordbookofport0000aubr/oxfordbookofport0000aubr_djvu.txt", "\n50. Bailada \n", "\n\n\n51. Cantiga de amor", {
        "stanza": 6, "join_elisions": True,
        "drop": [r"32", r"AIRAS NUNEZ"],
        "repairs": [
            ("AILEMOS nos ja", "Bailemos nos ja"),                       # drop cap
            ("frolidas \nverra bailar, \n", "frolidas \nverrá bailar. \n"),   # p. 32
            ("lougana como nos loucanas", "louçana como nos louçanas"),
            ("avelanas \n\nverra bailar.", "avelanas \n\nverrá bailar."),
            ("bailamos \n\nverra bailar.", "bailamos \n\nverrá bailar."),
        ],
    }), "Bailada («Bailemos nos ja todas, todas, ai amigas»)", "Airas Nunes", 1230, 1293, None, "", "trovadorismo", "cancao_redondilha", {"sourceYear": 1925, "medievalEdition": True}),

    # =========================================================================
    # ERA 1: renascimento_maneirismo (Target ~48 poems)
    # =========================================================================
    # João Roiz de Castelo Branco (1450–1515)
    (("ws", "Cantiga Sua Partindo-se"), "Cantiga sua partindo-se («Senhora, partem tão tristes»)", "João Roiz de Castelo Branco", 1450, 1515, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {}),

    # Gil Vicente (1465–1536)
    (("curated", "gv_barca_senhor"), "A Barca do Senhor («Remando vão remadores»)", "Gil Vicente", 1465, 1536, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "gv_abel_pastor"), "Vilancete de Abel Pastor («Adorai, montanhas»)", "Gil Vicente", 1465, 1536, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "gv_um_amigo"), "Cantiga («Um amigo que eu havia»)", "Gil Vicente", 1465, 1536, None, "Auto da Serra da Estrela", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1920}),

    # Bernardim Ribeiro (1482–1552)
    (("curated", "br_pela_ribeira"), "Cantar Romance («Pela ribeira de um rio»)", "Bernardim Ribeiro", 1482, 1552, None, "", "renascimento_maneirismo", "romance_narrativo", {"sourceYear": 1910}),
    (("ws", "Hontem pos-se a sol"), "Sextina («Ontem pôs-se o sol»)", "Bernardim Ribeiro", 1482, 1552, 1554, "Menina e Moça", "renascimento_maneirismo", "elegia", {}),
    (("ws", "Cantiga sua a senhora Maria Coresma"), "Cantiga («Uns esperam a quaresma»)", "Bernardim Ribeiro", 1482, 1552, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {"allowedMonths": [2, 3, 4]}),

    # Cristóvão Falcão (1512–1557) & D. Francisco de Portugal (1485–1549)
    (("curated", "cf_olhos_quis"), "Cantiga («Não sei para que vos quero»)", "Cristóvão Falcão", 1512, 1557, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "cf_como_dormirao"), "Noites de Insónia («Como dormirão meus olhos?»)", "Cristóvão Falcão", 1512, 1557, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "dfp_se_alguem_deseja"), "Cantiga («Se alguém deseja prazer»)", "D. Francisco de Portugal", 1485, 1549, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),

    # Francisco de Sá de Miranda (1481–1558)
    (("curated", "sm_o_sol_e_grande"), "O sol é grande, caem co’a calma as aves", "Francisco de Sá de Miranda", 1481, 1558, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),
    (("ws", "Comiguo me desavym"), "Cantiga («Comigo me desavim»)", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {}),
    (("ws", "Quando eu, senhora, em vós os olhos ponho"), "Quando eu, Senhora, em vós os olhos ponho", "Francisco de Sá de Miranda", 1481, 1558, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1885}),
    (("ws", "Aquela fé tão clara e verdadeira"), "Aquela fé tão limpa e verdadeira", "Francisco de Sá de Miranda", 1481, 1558, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1885}),
    (("curated", "sm_entre_temor"), "Entre temor e desejo", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {}),
    (("ws", "Que rremedio tomarey"), "Que remédio tomarei", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {}),
    (("ws", "Ledo em minha tristura"), "Ledo em minha tristura", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {}),
    (("ws", "Cerra a serpente os ouvidos"), "Cerra a serpente os ouvidos", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "renascimento_maneirismo", "cancao_redondilha", {}),
    (("curated", "sm_saudade_minha"), "Voltas («Saudade minha, quando vos veria?»)", "Francisco de Sá de Miranda", 1481, 1558, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "sm_dialogo_mocas"), "Diálogo de Duas Moças («Naquela serra quero ir a morar»)", "Francisco de Sá de Miranda", 1481, 1558, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),

    # D. Manuel de Portugal (1516–1606)
    (("curated", "dmp_perfeicao"), "A perfeição, a graça, o suave jeito", "D. Manuel de Portugal", 1516, 1606, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),

    # António Ferreira (1528–1569)
    (("curated", "af_aos_bons_engenhos"), "Aos Bons Engenhos («A vós só canto, espritos bem-nascidos»)", "António Ferreira", 1528, 1569, None, "", "renascimento_maneirismo", "ode_hino", {"sourceYear": 1910}),
    (("curated", "af_aquelle_claro_sol"), "Aquele claro sol que me mostrava", "António Ferreira", 1528, 1569, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),
    (("curated", "af_cabelos_ouro"), "Ó cabelos d’Amor rico tesouro", "António Ferreira", 1528, 1569, 1598, "Poemas Lusitanos", "renascimento_maneirismo", "soneto", {"sourceYear": 1771}),

    # Pedro de Andrade Caminha (1520–1589)
    (("curated", "pac_nao_podem_dormir"), "Vilancete («Não podem dormir meus olhos»)", "Pedro de Andrade Caminha", 1520, 1589, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "pac_endechas"), "Endechas («Vai-se a vida e foge»)", "Pedro de Andrade Caminha", 1520, 1589, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),

    # Francisco de Sá de Meneses (1515–1584) & Diogo Bernardes (1530–1605)
    (("ws", "Ja não posso ser contente (Francisco de Sá de Meneses)"), "Já não posso ser contente", "Francisco de Sá de Meneses", 1515, 1584, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("curated", "fsm_rio_leca"), "Ó Rio de Leça", "Francisco de Sá de Meneses", 1515, 1584, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910, "allowLongSummit": True}),
    (("curated", "db_horas_breves"), "Horas breves de meu contentamento", "Diogo Bernardes", 1530, 1605, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),
    (("curated", "db_ja_do_mondego"), "Já do Mondego as águas aparecem", "Diogo Bernardes", 1530, 1605, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),

    # Luís de Camões (1524–1580) — 15 iconic masterpieces (3 fixed-date pins!)
    (("pg", "31509", "as ágoas.\n\n\nLVII.\n\n", "\n\n\nLVIII.\n"), "Mudam-se os tempos, mudam-se as vontades", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"fixedDate": [1, 1], "sourceYear": 1843}),
    (("ws", "Amor he hum fogo que arde sem se ver"), "Amor é um fogo que arde sem se ver", "Luís de Camões", 1524, 1580, 1598, "Rimas", "renascimento_maneirismo", "soneto", {"fixedDate": [2, 14], "sourceYear": 1843}),
    (("ws", "Obras completas de Luis de Camões/Alma minha gentil, que te partiste"), "Alma minha gentil, que te partiste", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"fixedDate": [6, 10], "sourceYear": 1843}),
    (("ws", "Sete annos de pastor Jacob servia"), "Sete anos de pastor Jacob servia", "Luís de Camões", 1524, 1580, 1598, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Tanto de meu estado me acho incerto"), "Tanto de meu estado me acho incerto", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Transforma-se o amador na cousa amada"), "Transforma-se o amador na cousa amada", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Aquella triste e leda madrugada"), "Aquela triste e leda madrugada", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Busque Amor novas artes, novo engenho"), "Busque Amor novas artes, novo engenho", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Erros meus, ma Fortuna, Amor ardente"), "Erros meus, má Fortuna, Amor ardente", "Luís de Camões", 1524, 1580, 1616, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Em quanto quiz fortuna que tivesse"), "Enquanto quis Fortuna que tivesse", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Doces e claras águas do Mondego"), "Doces e claras águas do Mondego", "Luís de Camões", 1524, 1580, 1595, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("curated", "cam_um_mover_dolhos"), "Um mover d’olhos, brando e piedoso", "Luís de Camões", 1524, 1580, None, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),
    (("ws", "Menina dos olhos verdes (Luís Vaz de Camões)"), "Vilancete («Menina dos olhos verdes»)", "Luís de Camões", 1524, 1580, 1595, "Rimas — Redondilhas", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1843}),
    (("pg", "37192", "ENDECHAS A BARBARA ESCRAVA.\n", "      *      *      *"), "Endechas a Bárbara Escrava («Aquela cativa»)", "Luís de Camões", 1524, 1580, 1595, "Rimas — Redondilhas", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1843}),
    (("pg", "37192", "Descalça vai pela neve:\n", "      *      *      *"), "Descalça vai pela neve", "Luís de Camões", 1524, 1580, 1595, "Rimas — Redondilhas", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1843}),
    (("curated", "cam_esta_o_lascivo"), "Está o lascivo e doce passarinho", "Luís de Camões", 1524, 1580, None, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),
    (("ws", "A formosura desta fresca serra"), "A formosura desta fresca serra", "Luís de Camões", 1524, 1580, 1598, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),
    (("ws", "Que levas, cruel Morte? Hum claro dia"), "Que levas, cruel Morte? Um claro dia", "Luís de Camões", 1524, 1580, 1598, "Rimas", "renascimento_maneirismo", "soneto", {"sourceYear": 1843}),

    # Francisco Rodrigues Lobo (1580–1621)
    (("curated", "frl_formoso_tejo"), "Formoso Tejo meu, quão diferente", "Francisco Rodrigues Lobo", 1580, 1621, None, "", "renascimento_maneirismo", "soneto", {"sourceYear": 1910}),
    (("curated", "frl_descalca_fonte"), "Vilancete («Descalça vai para a fonte»)", "Francisco Rodrigues Lobo", 1580, 1621, None, "", "renascimento_maneirismo", "cancao_redondilha", {"sourceYear": 1910}),

    # =========================================================================
    # ERA 2: barroco_arcadismo (Target ~48 poems)
    # =========================================================================
    # D. Francisco Manuel de Melo (1608–1666) & Fernão Correia de Lacerda (1628–1685)
    (("curated", "fmm_apologo_morte"), "Apólogo da Morte («Vi eu um dia a Morte andar folgando»)", "D. Francisco Manuel de Melo", 1608, 1666, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "fmm_prisao"), "A vida que fazia em sua prisão («Casinha desprezível, mal forrada»)", "D. Francisco Manuel de Melo", 1608, 1666, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "fcl_que_devo"), "Que devo ao monte e ao campo que floresce", "Fernão Correia de Lacerda", 1628, 1685, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),

    # Soror Violante do Céu (1601–1693)
    (("curated", "svc_aqui_jaz"), "Aqui jaz o exemplar da formosura", "Soror Violante do Céu", 1601, 1693, 1733, "Parnaso Lusitano de Divinos e Humanos Versos", "barroco_arcadismo", "soneto", {}),
    (("curated", "svc_o_tu_que_com_enganos"), "Ó tu, que com enganos divertida", "Soror Violante do Céu", 1601, 1693, 1733, "Parnaso Lusitano de Divinos e Humanos Versos", "barroco_arcadismo", "soneto", {}),

    # Gregório de Matos (1636–1696) — PG #71724 (1882 Obras Poéticas) + Wikisource manuscript sonnets (sourceYear: 1930 where first print unattested on page)
    (("pg", "71724", "suppunha desgarrada; e não foi assim, porque não só o achou disposto\na morrer como verdadeiro christão, mas em signal de que lhe servira o\nentendimento no maior conflicto, viu em uma folha de papel escripto com\ncaracteres tremulos o grande soneto que offerecemos:", "\n\nAssistiu-lhe o piedoso bispo"), "A Jesus Cristo Nosso Senhor («Pequei, Senhor»)", "Gregório de Matos", 1636, 1696, 1882, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("pg", "71724", "AOS VICIOS\n\nTERCETOS\n", "\n\n\n\nBENZE-SE"), "Aos Vícios («Eu sou aquele que os passados anos»)", "Gregório de Matos", 1636, 1696, 1882, "Obras Poéticas", "barroco_arcadismo", "elegia", {}),
    (("ws", "Buscando a Cristo"), "Buscando a Cristo («A vós correndo vou, braços sagrados»)", "Gregório de Matos", 1636, 1696, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1930, "posthumousPre1931": True}),
    (("ws", "Nasce o Sol"), "Desenganos da Vida Humana («Nasce o Sol, e não dura mais que um dia»)", "Gregório de Matos", 1636, 1696, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1930, "posthumousPre1931": True}),
    (("ws", "Discreta e formosíssima Maria"), "Discreta e formosíssima Maria", "Gregório de Matos", 1636, 1696, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1930, "posthumousPre1931": True}),
    (("ws", "Carregado de Mim"), "Carregado de mim ando no mundo", "Gregório de Matos", 1636, 1696, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1930, "posthumousPre1931": True}),
    (("ws", "À Margem de uma Fonte"), "À Margem de uma Fonte", "Gregório de Matos", 1636, 1696, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1930, "posthumousPre1931": True}),
    (("ws", "Neste mundo é mais rico"), "Neste mundo é mais rico o que mais rapa", "Gregório de Matos", 1636, 1696, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1930, "posthumousPre1931": True}),
    (("ws", "Senhora Dona Bahia"), "Senhora Dona Bahia", "Gregório de Matos", 1636, 1696, 1882, "Obras Poéticas", "barroco_arcadismo", "cancao_redondilha", {}),

    # Manuel Botelho de Oliveira (1636–1711) — trimmed to 2
    (("ws", "Ao sono"), "Ao Sono", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "elegia", {}),
    (("ws", "Desdém, e fermosura"), "Desdém e Formosura", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "elegia", {}),

    # Pedro António Correia Garção (1724–1772)
    (("curated", "cg_cantata_dido"), "Cantata de Dido («Já no roxo oriente branqueando»)", "Pedro António Correia Garção", 1724, 1772, None, "", "barroco_arcadismo", "ode_hino", {"sourceYear": 1910}),

    # Cláudio Manuel da Costa (1729–1789) — trimmed to 5
    (("ws", "Onde estou? Este sítio desconheço"), "Onde estou? Este sítio desconheço", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("ws", "Destes penhascos fez a natureza"), "Destes penhascos fez a natureza", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("ws", "Leia a posteridade, ó pátrio Rio"), "Leia a posteridade, ó pátrio Rio", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("ws", "Nise? Nise? onde estás? Aonde espera"), "Nise? Nise? onde estás? Aonde espera", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("ws", "Este é o rio, a montanha é esta"), "Este é o rio, a montanha é esta", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),

    # Alvarenga Peixoto (1744–1793) — verified 1865 posthumous first print!
    (("ws", "Obras poeticas de Ignacio José de Alvarenga Peixoto (1865)/A Alléa"), "A Aleia", "Alvarenga Peixoto", 1744, 1793, 1865, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),

    # Tomás António Gonzaga (1744–1810) — fixed III/III («Tu não verás, Marília, cem cativos»)!
    (("ws", "Marília de Dirceu/I/I"), "Lira I («Eu, Marília, não sou algum vaqueiro»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/I/II"), "Lira II («Pintam, Marília, os poetas»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "cancao_redondilha", {}),
    (("ws", "Marília de Dirceu/III/III"), "Lira III, Parte III («Tu não verás, Marília, cem cativos»)", "Tomás António Gonzaga", 1744, 1810, 1812, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/I/VII"), "Lira VII («Vou retratar a Marília»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "cancao_redondilha", {}),
    (("ws", "Marília de Dirceu/I/XIV"), "Lira XIV («Minha bela Marília, tudo passa»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/I/XIX"), "Lira XIX («Enquanto pasta alegre o manso gado»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/II/I"), "Lira I, Parte II («Já não cinjo de louro a minha testa»)", "Tomás António Gonzaga", 1744, 1810, 1799, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/II/XV"), "Lira XV, Parte II", "Tomás António Gonzaga", 1744, 1810, 1799, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/II/XXVI"), "Lira XXVI, Parte II", "Tomás António Gonzaga", 1744, 1810, 1799, "Marília de Dirceu", "barroco_arcadismo", "elegia", {}),
    (("ws", "Marília de Dirceu/I/XXIII"), "Lira XXIII", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "cancao_redondilha", {}),

    # Nicolau Tolentino (1740–1811)
    (("curated", "nt_toucados_altos"), "Sátira aos Toucados Altos («Chaves na mão, melena desgrenhada»)", "Nicolau Tolentino", 1740, 1811, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "nt_cavalo_margem"), "Deitando um Cavalo à Margem («Vai, mísero cavalo lazarento»)", "Nicolau Tolentino", 1740, 1811, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "nt_olhos_meus"), "Cantigas das Caldas («Olhos meus, cansados olhos»)", "Nicolau Tolentino", 1740, 1811, 1801, "Obras Poéticas", "barroco_arcadismo", "cancao_redondilha", {}),

    # Marquesa de Alorna (1750–1839)
    (("curated", "alorna_fresca_relva"), "Deitei-me sobre a fresca relva um dia", "Marquesa de Alorna", 1750, 1839, 1844, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("curated", "alorna_que_me_falta"), "Que me falta? A vida me sobeja", "Marquesa de Alorna", 1750, 1839, 1844, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("curated", "alorna_fresca_manha"), "Como se Passa o Dia («Vai a fresca manhã alvorecendo»)", "Marquesa de Alorna", 1750, 1839, 1844, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("curated", "alorna_fantasia"), "À Fantasia («Da minha alma ditosa faculdade»)", "Marquesa de Alorna", 1750, 1839, 1844, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),
    (("curated", "alorna_saudade"), "Saudade («Altas serras, que a vista frouxa alcança»)", "Marquesa de Alorna", 1750, 1839, 1844, "Obras Poéticas", "barroco_arcadismo", "soneto", {}),

    # Manuel Maria Barbosa du Bocage (1765–1805) — clean canonical Rimas masterpieces!
    (("curated", "bocage_meu_ser_evaporei"), "Meu ser evaporei na lida insana", "Manuel Maria Barbosa du Bocage", 1765, 1805, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "bocage_camoes"), "A Camões («Camões, grande Camões, quão semelhante»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "bocage_importuna_razao"), "Importuna Razão, não me persigas", "Manuel Maria Barbosa du Bocage", 1765, 1805, None, "Poesias", "barroco_arcadismo", "soneto", {"sourceYear": 1853}),
    (("curated", "bocage_constancia_sabio"), "A Constância do Sábio («Em sórdida masmorra aferrolhado»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("curated", "bocage_retrato_proprio"), "Retrato Próprio («Magro, de olhos azuis, carão moreno»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, None, "", "barroco_arcadismo", "soneto", {"sourceYear": 1910}),
    (("ws", "Incultas produções da mocidade"), "Incultas produções da mocidade", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1791, "Rimas", "barroco_arcadismo", "soneto", {}),
    (("ws", "À morte de Leandro e Hero"), "À Morte de Leandro e Hero", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "soneto", {}),
    (("ws", "Chorosos versos meus desentoados"), "Chorosos versos meus desentoados", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "soneto", {}),
    (("ws", "Convite a Marília"), "Convite a Marília", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "soneto", {"allowedMonths": [3, 4, 9, 10]}),
    (("pg", "23109", "+SONETO VIII.+", "+SONETO IX.+"), "Adeus ao Tejo («Não mais, ó Tejo meu, formoso e brando»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1805, "Improvisos de Bocage", "barroco_arcadismo", "soneto", {}),  # cached title page: «Lisboa: Impressão Regia, 1805»
    (("ws", "A Ulina"), "A Ulina", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "cancao_redondilha", {}),

    # =========================================================================
    # ERA 3: romantismo (Target ~74 poems)
    # =========================================================================
    # Almeida Garrett (1799–1854)
    (("ws", "Este inferno de amar"), "Este Inferno de Amar", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "elegia", {}),
    (("ws", "Cascais"), "Cascais", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha", {}),
    (("ws", "Não te amo"), "Não Te Amo", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "elegia", {}),
    (("ws", "Os cinco sentidos"), "Os Cinco Sentidos", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "elegia", {}),
    (("ws", "Barca Bela"), "Barca Bela («Pescador da barca bela»)", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha", {}),
    (("ws", "Quando eu sonhava"), "Quando Eu Sonhava", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha", {}),
    (("ws", "Gozo e dor"), "Gozo e Dor", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha", {}),
    (("ws", "Rosa sem espinhos"), "Rosa sem Espinhos", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha", {}),
    (("ws", "Saudades (Almeida Garrett)"), "Saudades", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha", {}),
    (("curated", "garrett_nao_es_tu"), "Não És Tu («Era assim; tinha esse olhar»)", "Almeida Garrett", 1799, 1854, None, "", "romantismo", "cancao_redondilha", {"sourceYear": 1910}),

    # Alexandre Herculano (1810–1877) — 3 short/medium poems
    (("pg", "25925", "\nA ROSA.\n", "\nO MENDIGO.\n"), "A Rosa", "Alexandre Herculano", 1810, 1877, 1850, "Poesias", "romantismo", "elegia", {}),
    (("pg", "25925", "\nA FELICIDADE.\n", "\nOS INFANTES EM CEUTA.\n"), "A Felicidade", "Alexandre Herculano", 1810, 1877, 1850, "Poesias", "romantismo", "elegia", {}),
    # Whole poem (140 lines) from the cached Poesias, 2.ª ed. 1860 (PG #25925); v1.1.1 printed 52 lines of it.
    (("pg", "25925", "\nA TEMPESTADE.\n", "\nO SOLDADO.\n"), "A Tempestade", "Alexandre Herculano", 1810, 1877, None, "Poesias", "romantismo", "ode_hino", {"sourceYear": 1860, "allowLongSummit": True}),

    # João de Lemos (1819–1890)
    (("pg", "70764", "A LUA DE LONDRES\n", "Londres 30 de março"), "A Lua de Londres", "João de Lemos", 1819, 1890, 1848, "O Trovador", "romantismo", "cancao_redondilha", {"allowLongSummit": True}),

    # Maria Firmina dos Reis (1822–1917) — Afro-Brazilian woman Romantic poet (2 strong lyrics)
    (("ws", "Confissão (Maria Firmina dos Reis)"), "Confissão", "Maria Firmina dos Reis", 1822, 1917, 1871, "Cantos à Beira-Mar", "romantismo", "elegia", {}),
    (("ws", "Uma Tarde no Cumã"), "Uma Tarde no Cumã", "Maria Firmina dos Reis", 1822, 1917, 1871, "Cantos à Beira-Mar", "romantismo", "elegia", {}),

    # Gonçalves Dias (1823–1864) — 10 complete poems (Desejo, Inocência, Seus Olhos from clean cached PG #74854!)
    (("ws", "Canção do Exílio (Gonçalves Dias)"), "Canção do Exílio («Minha terra tem palmeiras»)", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "cancao_redondilha", {}),
    (("ws", "O Canto do Guerreiro"), "O Canto do Guerreiro", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "ode_hino", {"allowLongSummit": True}),
    (("ws", "O Canto do Índio"), "O Canto do Índio", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "romance_narrativo", {}),
    (("ws", "Leito de Folhas Verdes"), "Leito de Folhas Verdes", "Gonçalves Dias", 1823, 1864, 1851, "Últimos Cantos", "romantismo", "elegia", {}),
    (("ws", "Ainda uma vez - Adeus"), "Ainda uma Vez — Adeus!", "Gonçalves Dias", 1823, 1864, 1857, "Novos Cantos", "romantismo", "elegia", {}),
    (("ws", "A Noite (Gonçalves Dias)"), "A Noite", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "ode_hino", {}),
    (("pg", "74854", "METASTASIO.\n", "       *       *       *       *"), "Desejo", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "elegia", {"sourceYear": 1860}),
    (("pg", "74854", "S. BEUVE.\n", "       *       *       *       *"), "Inocência", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "cancao_redondilha", {"sourceYear": 1860}),
    (("pg", "74854", "TURQUETY.\n", "       *       *       *       *"), "Seus Olhos", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "cancao_redondilha", {"sourceYear": 1860}),
    (("ws", "Recordação (Gonçalves Dias)"), "Recordação", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "elegia", {}),

    # Bernardo Guimarães (1825–1884)
    (("pg", "70764", "Lisboa, 1872.\n\n\nCANTIGA\n", "BERNARDO GUIMARÃES, _Novas Poesias_"), "Cantiga («Aqui neste arvoredo»)", "Bernardo Guimarães", 1825, 1884, 1876, "Novas Poesias", "romantismo", "cancao_redondilha", {}),

    # Soares de Passos (1826–1860)
    (("pg", "39992", "O NOIVADO DO SEPULCHRO\n\nBALLADA\n", "\n\n\n\nDESEJO"), "O Noivado do Sepulcro", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "romance_narrativo", {}),
    (("pg", "39992", "\n\n\n\nCANÇÃO\n", "\n\n\n\nÁ PATRIA"), "Canção", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "cancao_redondilha", {}),
    (("pg", "39992", "\n\n\n\nANHELOS\n", "\n\n\n\nO FILHO MORTO"), "Anelos", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "elegia", {}),
    (("pg", "39992", "\n\n\n\nSAUDADE\n", "\n\n\n\nAMOR E ETERNIDADE"), "Saudade", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "elegia", {}),

    # Raimundo de Bulhão Pato (1828–1912), José Simões Dias (1844–1899), Joaquim Serra (1838–1888)
    (("pg", "70764", "SE CÓRAS NÃO CONTO\n", "R. DE BULHÃO PATO."), "Se Coras Não Conto", "Raimundo de Bulhão Pato", 1828, 1912, None, "", "romantismo", "cancao_redondilha", {"sourceYear": 1877}),
    (("pg", "70764", "SIC TRANSIT...\n", "J. SIMÕES DIAS."), "Sic Transit…", "José Simões Dias", 1844, 1899, None, "", "romantismo", "elegia", {"sourceYear": 1877}),
    (("pg", "70764", "A MINHA MADONA\n", "JOAQUIM SERRA,"), "A Minha Madona", "Joaquim Serra", 1838, 1888, 1873, "Quadros", "romantismo", "elegia", {}),

    # José da Silva Maia Ferreira (Angola, 1827–1881) — Espontaneidades da Minha Alma (Luanda, 1849) — 6 poems!
    (("ws_html", "Benguelinha!"), "Benguelinha!", "José da Silva Maia Ferreira", 1827, 1881, 1849, "Espontaneidades da Minha Alma", "romantismo", "cancao_redondilha", {}),
    (("ws_html", "Amo o silencio da noite"), "Amo o Silêncio da Noite", "José da Silva Maia Ferreira", 1827, 1881, 1849, "Espontaneidades da Minha Alma", "romantismo", "cancao_redondilha", {}),
    (("ws_html", "Uma noite de Natal"), "Uma Noite de Natal", "José da Silva Maia Ferreira", 1827, 1881, 1849, "Espontaneidades da Minha Alma", "romantismo", "ode_hino", {"fixedDate": [12, 24]}),
    (("ws_html", "Tenho fé!"), "Tenho Fé!", "José da Silva Maia Ferreira", 1827, 1881, 1849, "Espontaneidades da Minha Alma", "romantismo", "cancao_redondilha", {}),
    (("ws_html", "Os teus olhos! (Maia Ferreira)"), "Os Teus Olhos!", "José da Silva Maia Ferreira", 1827, 1881, 1849, "Espontaneidades da Minha Alma", "romantismo", "cancao_redondilha", {}),
    (("ws_html", "Sinto!"), "Sinto!", "José da Silva Maia Ferreira", 1827, 1881, 1849, "Espontaneidades da Minha Alma", "romantismo", "cancao_redondilha", {}),

    # Luís Gama (1830–1882)
    (("ws", "A Cativa"), "A Cativa", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "cancao_redondilha", {}),
    (("ws", "Lá Vai Verso"), "Lá Vai Verso!", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "ode_hino", {}),
    (("ws", "Coleirinho"), "O Coleirinho", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "cancao_redondilha", {}),

    # Álvares de Azevedo (1831–1852) — Lira dos Vinte Anos (1853) & Obras (1862), posthumousPre1931
    (("ws", "Lembrança de morrer"), "Lembrança de Morrer", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "elegia", {}),
    (("ws", "Se eu morresse amanhã"), "Se Eu Morresse Amanhã!", "Álvares de Azevedo", 1831, 1852, 1862, "Obras de Manuel Antônio Álvares de Azevedo", "romantismo", "elegia", {}),
    (("ws", "Pálida, a luz da lâmpada sombria"), "Soneto («Pálida, à luz da lâmpada sombria»)", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "soneto", {}),
    (("ws", "Já da morte o palor me cobre o rosto"), "Soneto («Já da morte o palor me cobre o rosto»)", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "soneto", {}),
    (("ws", "Anima mea (Álvares de Azevedo)"), "Anima Mea", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "elegia", {}),
    (("ws", "Meu anjo"), "Meu Anjo", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "elegia", {}),
    (("ws", "Namoro a cavalo"), "Namoro a Cavalo", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "romance_narrativo", {}),
    (("ws", "Cantiga (Álvares de Azevedo)"), "Cantiga", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "cancao_redondilha", {}),
    (("ws", "Meu sonho (Álvares de Azevedo)"), "Meu Sonho («Cavaleiro das armas escuras»)", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "romance_narrativo", {}),

    # Junqueira Freire (1832–1855) — trimmed to 1 short lyric
    (("ws", "Inspirações do Claustro/Pedido"), "Pedido", "Junqueira Freire", 1832, 1855, 1855, "Inspirações do Claustro", "romantismo", "elegia", {}),

    # Casimiro de Abreu (1839–1860) — <= 84 lines, fixed Canção do Exílio title!
    (("ws", "Meus oito anos"), "Meus Oito Anos", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "cancao_redondilha", {}),
    (("pg", "70764", "AMOR E MEDO\n", "CASEMIRO DE ABREU"), "Amor e Medo", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "elegia", {"sourceYear": 1877}),
    (("ws", "Juriti"), "A Juriti", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "elegia", {}),
    (("ws", "Na rede"), "Na Rede", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "elegia", {}),
    (("ws", "Se eu tenho de morrer na flor dos anos"), "Canção do Exílio («Se eu tenho de morrer na flor dos anos»)", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "elegia", {}),
    (("ws", "Primaveras"), "Primaveras", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "elegia", {}),

    # Tobias Barreto (1839–1889)
    (("curated", "tobias_pressentimento"), "Pressentimento", "Tobias Barreto", 1839, 1889, 1881, "Dias e Noites", "romantismo", "elegia", {}),
    (("curated", "tobias_leocadia"), "Leocádia", "Tobias Barreto", 1839, 1889, None, "Dias e Noites", "romantismo", "ode_hino", {"sourceYear": 1903}),
    (("curated", "tobias_beija_flor"), "O Beija-Flor", "Tobias Barreto", 1839, 1889, 1881, "Dias e Noites", "romantismo", "romance_narrativo", {}),

    # Fagundes Varela (1841–1875) — 5 lyrics <= 84 lines
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/O sabiá"), "O Sabiá", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "cancao_redondilha", {"sourceYear": 1920}),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/Tristeza"), "Tristeza", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "elegia", {"sourceYear": 1920}),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/Não te esqueças de mim!"), "Não Te Esqueças de Mim!", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "elegia", {"sourceYear": 1920}),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/O vagalume"), "O Vagalume", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "cancao_redondilha", {"sourceYear": 1920}),
    (("curated", "varela_canto_sabias"), "O Canto dos Sabiás", "Fagundes Varela", 1841, 1875, None, "Obras Completas", "romantismo", "cancao_redondilha", {"sourceYear": 1903}),

    # Maria Amália Vaz de Carvalho (1847–1921) — Romantic debut (1867)
    (("curated", "mavc_dedicatoria"), "Dedicatória («Ouve-me, Pai, da minha lira tímida»)", "Maria Amália Vaz de Carvalho", 1847, 1921, 1867, "Uma Primavera de Mulher", "romantismo", "elegia", {}),

    # Castro Alves (1847–1871)
    (("ws", "Espumas Flutuantes (1913)/O «Adeus» de Thereza"), "O «Adeus» de Teresa", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "romance_narrativo", {}),
    (("ws", "Adormecida (Castro Alves)"), "Adormecida", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "elegia", {}),
    (("ws", "Boa-noite"), "Boa-Noite", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "elegia", {}),
    (("ws", "Espumas Flutuantes (1913)/O Gondoleiro do Amor"), "O Gondoleiro do Amor", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "cancao_redondilha", {}),
    (("ws", "Espumas Flutuantes (1913)/Mocidade e morte"), "Mocidade e Morte", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "elegia", {}),
    (("ws", "Espumas Flutuantes (1913)/O laço de fita"), "O Laço de Fita", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "cancao_redondilha", {}),
    (("ws", "São duas flores unidas"), "As Duas Flores", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "cancao_redondilha", {}),
    (("ws", "A canção do africano"), "A Canção do Africano", "Castro Alves", 1847, 1871, 1883, "Os Escravos", "romantismo", "cancao_redondilha", {}),
    (("ws", "A cruz da estrada"), "A Cruz da Estrada", "Castro Alves", 1847, 1871, 1883, "Os Escravos", "romantismo", "romance_narrativo", {}),
    (("ws", "Vozes d'África"), "Vozes d’África", "Castro Alves", 1847, 1871, 1884, "Os Escravos", "romantismo", "ode_hino", {"allowLongSummit": True}),

    # Narcisa Amália (1852–1924)
    # «Desalento» (Nebulosas, p. 38–39), whole, cut mechanically from the cached OCR. Until v1.1.1 this text was
    # printed without its first quatrain under the title of another poem of the book («No Ermo»).
    (("ocr", "https://archive.org/download/Nebulosas/Nebulosas_djvu.txt", "MARTINEZ DE LA ROZA. \n", "\nee E \n", {
        "stanza": 4,
        "drop": [r"NEBULOSAS"],
        "repairs": [
            ("phantasıa, 6 lindas", "phantasia, ó lindas"),   # dotless i; «ó» read as 6
            ("no regaco,", "no regaço,"),                     # cedilla lost by the OCR (also below)
            ("debrucados,", "debruçados,"),
            ("paixáo", "paixão"),                             # tilde read as acute
            ("Porque deixas, 6 Deos,", "Por que deixas, ó Deos,"),  # «ó» read as 6; BR interrogative «por que»
            ("fria ? 1... ", "fria?!... "),                   # «!» read as 1
            ("descancarei", "descançarei"),
            ("Enlaca-se", "Enlaça-se"),
        ],
    }), "Desalento", "Narcisa Amália", 1852, 1924, 1872, "Nebulosas", "romantismo", "elegia", {}),
    (("curated", "narcisa_fragmentos"), "Fragmentos («Minh’alma é como a rola gemedora»)", "Narcisa Amália", 1852, 1924, None, "", "romantismo", "elegia", {"sourceYear": 1877}),
    (("curated", "narcisa_resignacao"), "Resignação", "Narcisa Amália", 1852, 1924, 1872, "Nebulosas", "romantismo", "elegia", {}),

    # =========================================================================
    # ERA 4: realismo_parnasianismo (Target ~74 poems)
    # =========================================================================
    # João de Deus (1830–1896) — original lyrics from cached PG #70764 & PG #27599 (no La Fontaine adaptation!)
    (("pg", "70764", "ADORAÇÃO\n", "JOÃO DE DEUS, _Folhas"), "Adoração", "João de Deus", 1830, 1896, 1876, "Folhas Soltas", "realismo_parnasianismo", "elegia", {}),
    (("pg", "27599", "    Beijo na face\n", "\n      *      *      *"), "Beijo na Face", "João de Deus", 1830, 1896, 1876, "Flores do Campo", "realismo_parnasianismo", "cancao_redondilha", {}),
    (("pg", "27599", "\n\n\nAMOR\n\n", "\n\n\nA DONZELLA E O MUSGO"), "Amor", "João de Deus", 1830, 1896, 1876, "Flores do Campo", "realismo_parnasianismo", "elegia", {}),
    (("pg", "27599", "\n\n\nROSAS\n\n", "\n\n\nROSA E ROSAS"), "Rosas", "João de Deus", 1830, 1896, 1876, "Flores do Campo", "realismo_parnasianismo", "cancao_redondilha", {}),
    (("pg", "27599", "\n\n\nPRESENTIMENTO\n\n", "\n\n\nMARINA"), "Pressentimento", "João de Deus", 1830, 1896, 1876, "Flores do Campo", "realismo_parnasianismo", "elegia", {}),
    (("pg", "70764", "SYMPATHIA\n", "JOÃO DE DEUS, _Folhas"), "Simpatia", "João de Deus", 1830, 1896, 1876, "Folhas Soltas", "realismo_parnasianismo", "cancao_redondilha", {}),
    (("pg", "27599", "\n\n\nA LUA\n\n", "\n\n\nJOVEN CAPTIVA"), "A Lua", "João de Deus", 1830, 1896, 1876, "Flores do Campo", "realismo_parnasianismo", "cancao_redondilha", {}),
    (("pg", "27599", "\n\n\nBOAS NOITES\n\n", "\n\n\nGASPAR"), "Boas Noites", "João de Deus", 1830, 1896, 1876, "Flores do Campo", "realismo_parnasianismo", "cancao_redondilha", {}),

    # Machado de Assis (1839–1908) — Falenas (1870) tagged romantismo, Ocidentais/Relíquias tagged realismo_parnasianismo
    (("pg", "67935", "A Carolina\n", "\n\n\n\nPae contra Mãe"), "A Carolina", "Machado de Assis", 1839, 1908, 1906, "Relíquias de Casa Velha", "realismo_parnasianismo", "soneto", {}),
    (("ws", "A Mosca Azul"), "A Mosca Azul", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Circulo vicioso"), "Círculo Vicioso", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Soneto de Natal"), "Soneto de Natal", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto", {"fixedDate": [12, 25]}),
    (("ws", "No Alto"), "No Alto", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Mundo Interior"), "Mundo Interior", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Spinoza"), "Spinoza", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Suave Mari Magno"), "Suave Mari Magno", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Uma Criatura"), "Uma Criatura", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "elegia", {}),
    (("ws", "Quando ela fala"), "Quando Ela Fala", "Machado de Assis", 1839, 1908, 1870, "Falenas", "romantismo", "elegia", {}),

    # Antero de Quental (1842–1891) — uniform 1886 Os Sonetos Completos!
    (("ws", "Na mão de Deus"), "Na Mão de Deus", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {"fixedDate": [11, 2]}),
    (("ws", "Sonetos (Antero de Quental, 1880)/Mors - Amor"), "Mors-Amor", "Antero de Quental", 1842, 1891, 1880, "Sonetos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Tormanto do Ideal"), "Tormento do Ideal", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "O Palácio da Ventura"), "O Palácio da Ventura", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Noturno (Antero de Quental)"), "Noturno", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Hino à Razão"), "Hino à Razão", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Ignoto Deo (Antero de Quental)"), "Ignoto Deo", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Sonetos (Antero de Quental, 1880)/Transcendentalismo"), "Transcendentalismo", "Antero de Quental", 1842, 1891, 1880, "Sonetos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Sonho oriental"), "Sonho Oriental", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),
    (("ws", "A um poeta (Antero de Quental)"), "A um Poeta («Surge et ambula!»)", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto", {}),

    # Gonçalves Crespo (1846–1883)
    (("pg", "44211", "OLHOS DE JUDIA\n", "H. HEINE"), "Olhos de Judia", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "soneto", {}),
    (("pg", "44211", "O VELHINHO\n", "ANIMAL BRAVIO"), "O Velhinho", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "soneto", {}),
    (("pg", "44211", "AD AGROS\n", "A NUVEM"), "Ad Agros", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "ode_hino", {}),
    (("curated", "crespo_mater_dolorosa"), "Mater Dolorosa", "Gonçalves Crespo", 1846, 1883, None, "", "realismo_parnasianismo", "soneto", {"sourceYear": 1910}),
    (("curated", "crespo_alguem"), "Alguém", "Gonçalves Crespo", 1846, 1883, None, "", "realismo_parnasianismo", "elegia", {"sourceYear": 1910}),
    (("pg", "70764", "A SÉSTA\n", "A. C. GONÇALVES CRESPO,"), "A Sesta", "Gonçalves Crespo", 1846, 1883, 1871, "Miniaturas", "realismo_parnasianismo", "romance_narrativo", {}),

    # Gomes Leal (1848–1921)
    (("pg", "20940", "*A BELLA FLOR AZUL*\n", "*HORA DO MEIO DIA*"), "A Bela Flor Azul", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "soneto", {}),
    (("pg", "20940", "*SONETO D'UM POETA MORTO*\n", "*A UMA JUDIA*"), "Soneto dum Poeta Morto", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "soneto", {}),
    (("pg", "20940", "*Á POMBA QUE VOOU*\n", "*TRISTISSIMA*"), "À Pomba que Voou", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "elegia", {}),
    (("pg", "20940", "*PALACIOS ANTIGOS*\n", "*CAIN*"), "Palácios Antigos", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "elegia", {}),

    # Guerra Junqueiro (1850–1923)
    (("ws", "A moleirinha"), "A Moleirinha", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "romance_narrativo", {}),
    (("pg", "17534", "*EIRAS AO LUAR*\n\n\nEIRAS AO LUAR\n", "\n\n\n\nIV\n"), "Eiras ao Luar", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "cancao_redondilha", {}),
    (("pg", "17534", "*CANÇÃO PERDIDA*\n\n\nCANÇÃO PERDIDA\n", "\n\n\n\nVI\n"), "Canção Perdida", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "elegia", {}),
    (("pg", "17534", "*EPILOGO*\n\n\nREGRESSO AO LAR\n", "\n\n\n\n*NOTA*"), "Regresso ao Lar", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "elegia", {}),

    # Cesário Verde (1855–1886) — Esplêndida & Cadências Tristes printed in 1874 (lifetime!), others in 1887 O Livro de Cesário Verde
    (("ws", "De tarde"), "De Tarde", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Contrariedades"), "Contrariedades", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "A Débil"), "A Débil", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Deslumbramentos (Cesário Verde)"), "Deslumbramentos", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "elegia", {}),
    (("ws", "Esplêndida"), "Esplêndida", "Cesário Verde", 1855, 1886, 1874, "", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Manhãs brumosas"), "Manhãs Brumosas", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Cadências tristes"), "Cadências Tristes", "Cesário Verde", 1855, 1886, 1874, "", "realismo_parnasianismo", "elegia", {}),

    # Alberto de Oliveira (1857–1937)
    (("ws", "Vaso chinês"), "Vaso Chinês", "Alberto de Oliveira", 1857, 1937, 1885, "Sonetos e Poemas", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Vaso grego"), "Vaso Grego", "Alberto de Oliveira", 1857, 1937, 1885, "Sonetos e Poemas", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Aspiração (Alberto de Oliveira)"), "Aspiração", "Alberto de Oliveira", 1857, 1937, 1895, "Versos e Rimas", "realismo_parnasianismo", "ode_hino", {}),
    (("ws", "A janela e o sol"), "A Janela e o Sol", "Alberto de Oliveira", 1857, 1937, 1895, "Versos e Rimas", "realismo_parnasianismo", "soneto", {}),

    # Raimundo Correia (1859–1911)
    (("ws", "As Pombas..."), "As Pombas", "Raimundo Correia", 1859, 1911, 1883, "Sinfonias", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Mal Secreto"), "Mal Secreto", "Raimundo Correia", 1859, 1911, 1883, "Sinfonias", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Plenilúnio (Raimundo Correia)"), "Plenilúnio", "Raimundo Correia", 1859, 1911, 1891, "Aleluias", "realismo_parnasianismo", "elegia", {}),
    (("ws", "Banzo (Raimundo Correia)"), "Banzo", "Raimundo Correia", 1859, 1911, 1891, "Aleluias", "realismo_parnasianismo", "soneto", {}),
    (("ws", "A Cavalgada"), "A Cavalgada", "Raimundo Correia", 1859, 1911, 1883, "Sinfonias", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Saudade (Raimundo Correia)"), "Saudade", "Raimundo Correia", 1859, 1911, 1891, "Aleluias", "realismo_parnasianismo", "elegia", {}),

    # António Feijó (1859–1917) — Sol de Inverno (1922, posthumousPre1931)
    (("ws", "Cysne branco"), "Cisne Branco", "António Feijó", 1859, 1917, 1922, "Sol de Inverno", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Cabellos brancos"), "Cabelos Brancos", "António Feijó", 1859, 1917, 1922, "Sol de Inverno", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Hymno á Belleza"), "Hino à Beleza", "António Feijó", 1859, 1917, 1922, "Sol de Inverno", "realismo_parnasianismo", "ode_hino", {"allowedMonths": [5]}),

    # Olavo Bilac (1865–1918)
    (("ws", "Profissão de Fé"), "Profissão de Fé", "Olavo Bilac", 1865, 1918, 1888, "Poesias", "realismo_parnasianismo", "ode_hino", {"allowLongSummit": True}),
    (("ws", "Via Láctea", "XIII"), "Via Láctea, XIII («Ora (direis) ouvir estrelas!»)", "Olavo Bilac", 1865, 1918, 1888, "Via Láctea", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Via Láctea", "I"), "Via Láctea, I («Talvez sonhasse, quando a vi»)", "Olavo Bilac", 1865, 1918, 1888, "Via Láctea", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Nel Mezzo Del Camin..."), "Nel Mezzo del Camin…", "Olavo Bilac", 1865, 1918, 1888, "Sarças de Fogo", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Língua Portuguesa"), "Língua Portuguesa", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Música Brasileira"), "Música Brasileira", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Tarde (1919)A um poeta"), "A um Poeta («Longe do estéril turbilhão da rua»)", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Pátria (Olavo Bilac)"), "Pátria", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Dualismo"), "Dualismo", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto", {}),
    (("ws", "As Estrelas (Olavo Bilac)"), "As Estrelas", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto", {}),

    # Vicente de Carvalho (1866–1924)
    (("ws", "Rosa, rosa de amor (1902)/Olhos verdes"), "Olhos Verdes", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "elegia", {}),
    (("ws", "Rosa, rosa de amor (1902)/Cahir das folhas"), "A Flor e a Fonte", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "romance_narrativo", {}),
    (("ws", "Rosa, rosa de amor (1902)/Serenata"), "Serenata", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "cancao_redondilha", {}),

    # Luís Guimarães Júnior (1845–1898) & Adelino Fontoura (1859–1884) — standalone sonnets from cached Moraes 1903
    (("curated", "lgj_beijo_morta"), "O Beijo da Morta", "Luís Guimarães Júnior", 1845, 1898, 1880, "Sonetos e Rimas", "realismo_parnasianismo", "soneto", {"allowedMonths": [12, 1, 2, 6, 7, 8], "sourceYear": 1903}),
    (("curated", "lgj_voz_arvores"), "A Voz das Árvores", "Luís Guimarães Júnior", 1845, 1898, 1880, "Sonetos e Rimas", "realismo_parnasianismo", "soneto", {"sourceYear": 1903}),
    (("curated", "afontoura_rastro_amor"), "Rastro de Amor", "Adelino Fontoura", 1859, 1884, None, "", "realismo_parnasianismo", "soneto", {"sourceYear": 1903}),

    # Francisca Júlia (1871–1920)
    (("ws", "Marmores (1895)/Musa impassivel"), "Musa Impassível", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Marmores (1895)/Os argonautas"), "Os Argonautas", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "soneto", {}),
    (("ws", "Marmores (1895)/Inverno"), "Inverno", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "soneto", {"allowedMonths": [12, 1, 2, 6, 7, 8]}),
    (("ws", "Marmores (1895)/A Noite"), "A Noite", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "soneto", {}),

    # =========================================================================
    # ERA 5: simbolismo_decadentismo (Target ~64 poems)
    # =========================================================================
    # Cruz e Sousa (1861–1898)
    (("ws", "Antífona (Cruz e Sousa)"), "Antífona", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_decadentismo", "ode_hino", {}),
    (("ws", "Acrobata da Dor"), "Acrobata da Dor", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Violões Que Choram..."), "Violões que Choram", "Cruz e Sousa", 1861, 1898, 1900, "Faróis", "simbolismo_decadentismo", "elegia", {"allowLongSummit": True}),
    (("ws", "Cárcere das almas"), "Cárcere das Almas", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Sorriso interior"), "Sorriso Interior", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Vida obscura"), "Vida Obscura", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Triunfo supremo"), "Triunfo Supremo", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Assim seja!"), "Assim Seja!", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Supremo Verbo"), "Supremo Verbo", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Cristais"), "Cristais", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Lésbia (Cruz e Sousa)"), "Lésbia", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Cavador do Infinito"), "Cavador do Infinito", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_decadentismo", "soneto", {}),

    # António Nobre (1867–1900)
    (("pg", "17193", "MEMORIA Á MINHA MÃE AO MEU PAE\n", "\n\n\n\n*Antonio*"), "Memória («Aquele que partiu no brigue Boa Nova»)", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "17193", "*Menino e Moço*\n", "\n\n\n\n*Os Cavalleiros*"), "Menino e Moço", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "17193", "7\n\nÓ Virgens!\n", "\n\n8\n"), "Ó Virgens! («Ó virgens que passais, ao sol-poente»)", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "17193", "8\n\nÁ Luz de Lua!\n", "\n\n9\n"), "À Luz da Lua!", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "17193", "11\n\nPoveiro\n", "\n\n12\n"), "Poveiro", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "17193", "21\n\nPaz!\n", "\n\n22\n"), "Paz! («E a Vida foi, e é assim, e não melhora»)", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "soneto", {}),
    (("curated", "nobre_ao_cair_das_folhas"), "Ao Cair das Folhas («Pudessem suas mãos cobrir meu rosto»)", "António Nobre", 1867, 1900, None, "", "simbolismo_decadentismo", "soneto", {"sourceYear": 1910}),
    (("pg", "17193", "*Ballada do Caixão*\n", "\n\n\n\n*Á Toa*"), "Balada do Caixão", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "elegia", {"allowedMonths": [2, 3]}),
    (("pg", "17193", "*Enterro de Ophelia*\n", "\n\n\n\n*Ballada do Caixão*"), "Enterro de Ofélia", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "romance_narrativo", {}),
    (("pg", "17193", "*Os Figos Pretos*\n", "\n\n\n\n*Febre Vermelha*"), "Os Figos Pretos", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_decadentismo", "romance_narrativo", {}),

    # Camilo Pessanha (1867–1926)
    (("ws", "Incripção"), "Inscrição («Eu vi a luz em um país perdido»)", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "elegia", {}),
    (("ws", "Imagens que passaes pela retina"), "Imagens que passais pela retina", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Floriram por engano as rosas bravas"), "Floriram por engano as rosas bravas", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Quem polluiu, quem rasgou os meus lençoes de linho"), "Quem poluiu, quem rasgou os meus lençóis de linho", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Chorae arcadas"), "Violoncelo («Chorai, arcadas»)", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "elegia", {}),
    (("ws", "Foi um dia de inuteis agonias"), "Foi um dia de inúteis agonias", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Ao longe os barcos de flores"), "Ao longe os barcos de flores", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "elegia", {}),
    (("ws", "Passou o outono já, já torna o frio"), "Paisagens de Inverno, II («Passou o outono já»)", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Phonographo"), "Fonógrafo", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "elegia", {}),
    (("ws", "Estatua"), "Estátua", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_decadentismo", "soneto", {}),

    # Eugénio de Castro (1869–1944) — † Aug 17, 1944 (eligible!)
    (("curated", "eugenio_maos"), "Mãos («Mãos de veludo, mãos de mártir e de santa»)", "Eugénio de Castro", 1869, 1944, 1894, "Silva", "simbolismo_decadentismo", "elegia", {}),
    (("curated", "eugenio_vilancete"), "Vilancete («Embora, Senhora, andeis»)", "Eugénio de Castro", 1869, 1944, 1894, "Silva", "simbolismo_decadentismo", "cancao_redondilha", {}),
    (("curated", "eugenio_enxuga"), "Enxuga os olhos, coroa-me de beijos!", "Eugénio de Castro", 1869, 1944, 1894, "Silva", "simbolismo_decadentismo", "elegia", {}),
    (("curated", "eugenio_pelas_landes"), "Pelas Landes, à Noite", "Eugénio de Castro", 1869, 1944, 1891, "Horas", "simbolismo_decadentismo", "cancao_redondilha", {}),
    (("curated", "eugenio_cisterna_fiel"), "A Cisterna Fiel", "Eugénio de Castro", 1869, 1944, 1891, "Horas", "simbolismo_decadentismo", "elegia", {}),
    (("curated", "eugenio_balada"), "Balada («Um hospício de velhas alienadas»)", "Eugénio de Castro", 1869, 1944, 1891, "Horas", "simbolismo_decadentismo", "romance_narrativo", {}),
    (("curated", "eugenio_baile_mascaras"), "Baile de Máscaras", "Eugénio de Castro", 1869, 1944, 1894, "Silva", "simbolismo_decadentismo", "verso_moderno", {}),
    (("curated", "eugenio_semper_eadem"), "Semper Eadem", "Eugénio de Castro", 1869, 1944, 1894, "Silva", "simbolismo_decadentismo", "elegia", {}),

    # Alphonsus de Guimaraens (1870–1921)
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Ysmalia"), "Ismália", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "cancao_redondilha", {}),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Hão de chorar por ella os cinnamomos"), "Hão de chorar por ela os cinamomos", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/A Cathedral"), "A Catedral", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Cysnes brancos"), "Cisnes Brancos", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "elegia", {}),
    (("ws_html", "Pastoral aos crentes do amor e da morte (1923)/O cinnamomo floresce"), "O Cinamomo Floresce", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "cancao_redondilha", {}),
    (("ws_html", "Pastoral aos crentes do amor e da morte (1923)/Olhos"), "Olhos", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "elegia", {}),
    (("ws_html", "Pastoral aos crentes do amor e da morte (1923)/Rosas que já vos fostes, desfolhadas"), "Rosas que já vos fostes, desfolhadas", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Mãos de finada, aquelas mãos de neve"), "Mãos de finada, aquelas mãos de neve", "Alphonsus de Guimaraens", 1870, 1921, 1899, "Dona Mística", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Sempre vivi com a morte dentro da alma"), "Sempre vivi com a morte dentro da alma", "Alphonsus de Guimaraens", 1870, 1921, 1899, "Kiriale", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Pulchra ut Luna"), "Pulchra ut Luna", "Alphonsus de Guimaraens", 1870, 1921, 1899, "Dona Mística", "simbolismo_decadentismo", "soneto", {}),

    # Auta de Souza (1876–1901) — Horto (1910 scan / 1900 1st ed.)
    (("ws", "Horto (1910)/Natal"), "Natal", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_decadentismo", "soneto", {"fixedDate": [12, 23], "sourceYear": 1910}),
    (("ws", "Horto (1910)/Ao cahir da noite"), "Ao Cair da Noite", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_decadentismo", "cancao_redondilha", {"sourceYear": 1910}),
    (("ws", "Horto (1910)/A’ alma de minha mãe"), "À Alma de Minha Mãe", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_decadentismo", "soneto", {"sourceYear": 1910}),

    # Augusto dos Anjos (1884–1914)
    (("ws", "Eu (Augusto dos Anjos, 1912)/Psychologia de um Vencido"), "Psicologia de um Vencido", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Versos intimos"), "Versos Íntimos", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/O Morcêgo"), "O Morcego", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Monologo de uma Sombra"), "Monólogo de uma Sombra", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "elegia", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Budhismo Moderno"), "Budismo Moderno", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/A Ideia"), "A Ideia", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/O Deus-Verme"), "O Deus-Verme", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Eterna Magua"), "Eterna Mágoa", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Vandalismo"), "Vandalismo", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Solitario"), "Solitário", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Debaixo do Tamarindo"), "Debaixo do Tamarindo", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_decadentismo", "soneto", {}),

    # Eduardo Guimaraens (1892–1928) & Ronald de Carvalho (1893–1935)
    (("pg", "23621", "_SOBRE O CYSNE DE STÉPHANE MALLARMÉ_\n", "\n\n\n\n_FOLHAS MORTAS_"), "Sobre o Cisne de Stéphane Mallarmé", "Eduardo Guimaraens", 1892, 1928, 1915, "Orpheu N.º 2", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "23621", "_FOLHAS MORTAS_\n", "\n\n\n\n_SOB OS TEUS OLHOS"), "Folhas Mortas", "Eduardo Guimaraens", 1892, 1928, 1915, "Orpheu N.º 2", "simbolismo_decadentismo", "elegia", {}),
    (("pg", "23621", "_SOB OS TEUS OLHOS SEM LAGRIMAS_\n", "\n\nEDUARDO GUIMARAENS."), "Sob os Teus Olhos sem Lágrimas", "Eduardo Guimaraens", 1892, 1928, 1915, "Orpheu N.º 2", "simbolismo_decadentismo", "elegia", {}),
    (("pg", "23620", "*LAMPADA NOCTURNA*\n", "\n\n*TORRE IGNOTA*"), "Lâmpada Noturna", "Ronald de Carvalho", 1893, 1935, 1915, "Orpheu N.º 1", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "23620", "*TORRE IGNOTA*\n", "\n\n*O ELOGIO DOS REPUXOS*"), "Torre Ignota", "Ronald de Carvalho", 1893, 1935, 1915, "Orpheu N.º 1", "simbolismo_decadentismo", "soneto", {}),
    (("pg", "23620", "*O ELOGIO DOS REPUXOS*\n", "\n\n\n\n*REFLEXOS*"), "O Elogio dos Repuxos", "Ronald de Carvalho", 1893, 1935, 1915, "Orpheu N.º 1", "simbolismo_decadentismo", "elegia", {}),

    # =========================================================================
    # ERA 6: modernismo (Target ~44 poems)
    # =========================================================================
    # Ângelo de Lima (1872–1921) — complete 33-line Nínive from Orpheu N.º 2 (1915)
    (("curated", "angelo_ninive"), "Nínive", "Ângelo de Lima", 1872, 1921, 1915, "Orpheu N.º 2", "modernismo", "verso_moderno", {}),

    # Fernando Pessoa (1888–1935) — 6 complete standalone verified pre-1931 magazine prints ONLY!
    (("ws", "Ó sino da minha aldeia"), "Ó sino da minha aldeia", "Fernando Pessoa", 1888, 1935, 1914, "A Renascença", "modernismo", "cancao_redondilha", {}),
    (("ws_html", "O Infante"), "O Infante", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea", "modernismo", "ode_hino", {}),
    (("ws", "Abdicação"), "Abdicação", "Fernando Pessoa", 1888, 1935, 1920, "Ressurreição", "modernismo", "soneto", {}),
    (("ws", "Mar Português"), "Mar Português", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea", "modernismo", "ode_hino", {}),
    (("ws", "Ela canta, pobre ceifeira"), "Ela canta, pobre ceifeira", "Fernando Pessoa", 1888, 1935, 1924, "Athena", "modernismo", "cancao_redondilha", {}),
    (("ws", "O menino da sua mãe"), "O Menino da Sua Mãe", "Fernando Pessoa", 1888, 1935, 1926, "Contemporânea", "modernismo", "elegia", {}),

    # Alberto Caeiro (1888–1935) — 5 verified Athena n.º 4 & n.º 5 (Jan–Feb 1925) poems ONLY!
    (("ws", "Eu nunca guardei rebanhos"), "O Guardador de Rebanhos, I («Eu nunca guardei rebanhos»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "verso_moderno", {}),
    (("ws", "Há metafísica bastante em não pensar em nada"), "O Guardador de Rebanhos, V («Há metafísica bastante em não pensar em nada»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "verso_moderno", {}),
    (("ws", "Sou um guardador de rebanhos"), "O Guardador de Rebanhos, IX («Sou um guardador de rebanhos»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "verso_moderno", {"fixedDate": [12, 31]}),
    (("ws", "Olá, guardador de rebanhos"), "O Guardador de Rebanhos, X («Olá, guardador de rebanhos»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "verso_moderno", {}),
    (("ws", "A espantosa realidade das cousas"), "A espantosa realidade das cousas", "Alberto Caeiro", 1888, 1935, 1925, "Poemas Inconjuntos (Athena)", "modernismo", "verso_moderno", {}),

    # Ricardo Reis (1888–1935) — 3 verified Athena n.º 1 (Oct 1924) odes ONLY!
    (("ws", "Seguro assento na coluna firme"), "Seguro assento na coluna firme", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino", {}),
    (("ws", "As rosas amo dos jardins de Adónis"), "As rosas amo dos jardins de Adónis", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino", {}),
    (("ws", "Coroai-me de rosas"), "Coroai-me de rosas", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino", {}),

    # Álvaro de Campos (1888–1935) — 4 verified Contemporânea (1922–1926) & Presença (1930) poems ONLY!
    (("ws", "Soneto Já Antigo"), "Soneto Já Antigo («Olha, Daisy»)", "Álvaro de Campos", 1888, 1935, 1922, "Contemporânea", "modernismo", "soneto", {}),
    (("ws", "Lisbon Revisited (1923)"), "Lisbon Revisited (1923)", "Álvaro de Campos", 1888, 1935, 1923, "Contemporânea", "modernismo", "verso_moderno", {}),
    (("ws", "Lisbon Revisited (1926)"), "Lisbon Revisited (1926)", "Álvaro de Campos", 1888, 1935, 1926, "Contemporânea", "modernismo", "verso_moderno", {}),
    (("ws", "Aniversário"), "Aniversário", "Álvaro de Campos", 1888, 1935, 1930, "Presença", "modernismo", "verso_moderno", {"fixedDate": [10, 15]}),

    # Mário de Sá-Carneiro (1890–1916) — <= 84 lines (dropped 120-line Dispersão)
    (("ws", "Partida"), "Partida", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "ode_hino", {}),
    (("pg", "21799", "VIII--Quasi\n\n\n\n\nQUASI\n", "\n\n\n\nIX--Como eu"), "Quase", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia", {}),
    (("ws", "Estátua Falsa"), "Estátua Falsa", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia", {}),
    (("ws", "Alcool"), "Álcool", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia", {}),
    (("pg", "21799", "XII--A Queda", "_Paris 1913"), "A Queda", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "verso_moderno", {}),
    (("pg", "23620", "*TACITURNO*\n", "\n\n\n*SALOMÉ*"), "Taciturno", "Mário de Sá-Carneiro", 1890, 1916, 1915, "Orpheu N.º 1", "modernismo", "elegia", {"allowedMonths": [10]}),
    (("pg", "23620", "*SALOMÉ*\n", "\n\n\n*CERTA VOZ"), "Salomé", "Mário de Sá-Carneiro", 1890, 1916, 1915, "Orpheu N.º 1", "modernismo", "elegia", {}),
    (("pg", "23620", "*NOSSA SENHORA DE PARIS*\n", "\n\n\n*16*"), "Nossa Senhora de Paris", "Mário de Sá-Carneiro", 1890, 1916, 1915, "Orpheu N.º 1", "modernismo", "verso_moderno", {}),
    (("pg", "21799", "X--Alem-tedio\n\n\n\n\nALEM-TEDIO\n", "_Paris 1913--maio 15._"), "Além-Tédio", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia", {}),

    # Florbela Espanca (1894–1930) — 9 poems from Livro de Mágoas (1919) & Livro de «Sóror Saudade» (1923) ONLY!
    (("ws", "Eu (Livro das Mágoas)"), "Eu («Eu sou a que no mundo anda perdida»)", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto", {}),
    (("ws", "Vaidade"), "Vaidade («Sonho que sou a Poetisa eleita»)", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto", {}),
    (("ws", "Lágrimas Ocultas"), "Lágrimas Ocultas", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto", {}),
    (("ws", "A Maior Tortura"), "A Maior Tortura", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto", {}),
    (("ws", "Amiga"), "Amiga", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto", {}),
    (("ws", "Castelã da Tristeza"), "Castelã da Tristeza", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto", {}),
    (("ws", '"Sóror Saudade"'), "Sóror Saudade", "Florbela Espanca", 1894, 1930, 1923, "Livro de «Sóror Saudade»", "modernismo", "soneto", {}),
    (("ws", "Fanatismo"), "Fanatismo («Minh’alma, de sonhar-te, anda perdida»)", "Florbela Espanca", 1894, 1930, 1923, "Livro de «Sóror Saudade»", "modernismo", "soneto", {}),
    (("ws", "Fumo"), "Fumo", "Florbela Espanca", 1894, 1930, 1923, "Livro de «Sóror Saudade»", "modernismo", "soneto", {}),

    # Mário de Andrade (1893–1945) — cached ProofreadPage scans of Pauliceia Desvairada (1922) + A Revista (1925)
    (("ws_html", "Paulicea Desvairada/Inspiração"), "Inspiração", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws_html", "Paulicea Desvairada/O Trovador"), "O Trovador", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws_html", "Paulicea Desvairada/Os Cortejos"), "Os Cortejos", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws_html", "Paulicea Desvairada/Rua de São Bento"), "Rua de São Bento", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws_html", "Paulicea Desvairada/A Escalada"), "A Escalada", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws_html", "Paulicea Desvairada/Paisagem n. 3"), "Paisagem n.º 3", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws_html", "Paulicea Desvairada/Tristura"), "Tristura", "Mário de Andrade", 1893, 1945, 1922, "Pauliceia Desvairada", "modernismo", "verso_moderno", {}),
    (("ws", "A Revista/Ano 1/Número 3/Sambinha"), "Sambinha", "Mário de Andrade", 1893, 1945, 1925, "A Revista", "modernismo", "verso_moderno", {"allowedMonths": [4]}),
]


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFD", s).lower()
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\W_]+", "", s)


def main():
    print(f"Total curated candidates in manifest: {len(CANDIDATES)}")
    # The wikitext cache is keyed by the batch URL (45 titles per call). These four pages are no longer used
    # (the cantigas now come from printed editions) but stay in the request list, at their old place, so that every
    # batch URL is unchanged and the build still runs from the cache alone, without network.
    legacy_batch_pages = [
        "Ai flores, ai flores do verde pino", "Quer'eu em maneira de proençal",
        "Ondas do mar de Vigo", "Bailemos nós ja todas tres, ai amigas",
    ]
    ws_pages = legacy_batch_pages + [c[0][1] for c in CANDIDATES if c[0][0] == "ws"]
    print(f"Batch-fetching wikitext for {len(set(ws_pages))} unique pt.wikisource pages...")
    wt_map = pt_ws.batch_wikitext(ws_pages)
    print(f"Got wikitext for {len(wt_map)} pages.")

    valid = []
    rejected = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()

    for spec, title, author, birth, death, year, collection, era, style, extra in CANDIDATES:
        assert author in POET_NORM, f"Missing POET_NORM for '{author}'"
        assert death <= 1945, f"Author '{author}' death {death} > 1945"
        if year is None:
            assert isinstance(extra.get("sourceYear"), int) and extra["sourceYear"] <= 1930, (
                f"Poem '{title}' has year=None without sourceYear <= 1930"
            )
        else:
            assert year <= 1930, f"Poem '{title}' year {year} > 1930"

        kind = spec[0]
        raw_text = None
        src_url = ""
        if kind == "curated":
            key = spec[1]
            raw_text, src_url = CURATED_TEXTS[key]
        elif kind == "ws":
            page = spec[1]
            sec = spec[2] if len(spec) > 2 else None
            wt = wt_map.get(page)
            last_tok = author.split()[-1]
            exp_tok = f"{last_tok}|Pessoa" if author in ("Alberto Caeiro", "Ricardo Reis", "Álvaro de Campos") else last_tok
            if page not in wt_map:
                rejected.append((author, title, f"missing ws page '{page}'"))
                continue
            raw_text = ex.extract_from_wikitext_or_html(page, wt, title=title, section=sec, expected_author_substr=exp_tok)
            src_url = f"https://pt.wikisource.org/wiki/{page.replace(' ', '_')}"
        elif kind == "ws_html":
            page = spec[1]
            raw_text = pt_ws.parse_poem_html(page, title)
            src_url = f"https://pt.wikisource.org/wiki/{page.replace(' ', '_')}"
        elif kind == "ocr":
            # Mechanical slice of a cached Archive.org OCR text with declared OCR repairs (see extractors.py)
            _, ocr_url, s_anc, e_anc, ocr_opts = spec
            raw_text = ex.extract_cached_ocr_slice(
                ocr_url, s_anc, e_anc, ocr_opts.get("repairs"), ocr_opts.get("drop"),
                ocr_opts.get("more"), ocr_opts.get("line_subs"), bool(ocr_opts.get("join_elisions")),
            )
            if raw_text and ocr_opts.get("stanza"):
                raw_text = regroup_uniform_stanzas(raw_text, ocr_opts["stanza"])
            src_url = ocr_url
        elif kind == "pg":
            _, gid, s_anc, e_anc = spec
            raw_text = ex.extract_gutenberg_slice(gid, s_anc, e_anc, title=title)
            src_url = f"https://www.gutenberg.org/ebooks/{gid}"

        if not raw_text:
            rejected.append((author, title, "empty/failed extraction"))
            continue

        if kind == "curated":
            # Hand-collated CURATED_TEXTS are already in verified orthography — protect from stemmer/homograph rules!
            text = clean_typography(raw_text)
        elif era == "trovadorismo":
            # Medieval Galician-Portuguese cantigas: preserve exact cached PD edition text with ZERO LLM modernization!
            text = clean_typography(strip_paratext(title, raw_text))
        else:
            # 1. Strip paratext (epigraphs, dedications, rubrics, footers)
            text = strip_paratext(title, raw_text)
            # 2. Apply exact philological repairs from review_pt.md & review2_pt.md
            text = apply_philological_repairs(author, title, text)
            # 3. Modernise orthography according to poet's national norm (PT-PT or PT-BR)
            text = modernize_poem_text(text, author)

        non_empty = [ln for ln in text.split("\n") if ln.strip()]
        max_lines = 140 if extra.get("allowLongSummit") else 84
        if not (6 <= len(non_empty) <= max_lines):
            rejected.append((author, title, f"line count {len(non_empty)} outside [6, {max_lines}]"))
            continue

        # 4. Truthful sonnet enforcement:
        #    - Every 14-line poem whose stanzas are 14, 8+6, 4+4+6, or 4+4+3+3 (or tagged soneto)
        #      is formatted 4+4+3+3 and tagged `soneto`.
        #    - No non-14-line poem is ever tagged `soneto`.
        stanzas = [st for st in text.split("\n\n") if st.strip()]
        stanza_sizes = [len([l for l in st.split("\n") if l.strip()]) for st in stanzas]
        if len(non_empty) == 14 and (style == "soneto" or stanza_sizes in ([4, 4, 3, 3], [4, 4, 6], [8, 6], [14])):
            style = "soneto"
            text = format_sonnet_4433(text)
        elif style == "soneto" and len(non_empty) != 14:
            style = "elegia"

        # 5. Pre-validate against validate_corpus BAD_PATTERNS and BAD_CHARS
        bad_ch = [ch for ch in vc.BAD_CHARS if ch in text or ch in title]
        if bad_ch:
            rejected.append((author, title, f"BAD_CHARS {bad_ch}"))
            continue
        bad_hit = None
        for pat in vc.BAD_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE) or re.search(pat, title, flags=re.IGNORECASE):
                bad_hit = pat
                break
        if bad_hit:
            rejected.append((author, title, f"BAD_PATTERN '{bad_hit}'"))
            continue

        ta_k = (norm_key(author), norm_key(title))
        t_k = norm_key(text)
        o_k = t_k[:55]
        if ta_k in seen_ta or t_k in seen_text or (len(o_k) >= 30 and o_k in seen_open):
            rejected.append((author, title, "duplicate poem"))
            continue
        seen_ta.add(ta_k)
        seen_text.add(t_k)
        seen_open.add(o_k)

        entry = {
            "title": title,
            "author": author,
            "authorBirth": birth,
            "authorDeath": death,
            "year": year,
            "collection": collection,
            "era": era,
            "style": style,
            "text": text,
            "source": src_url,
        }
        if isinstance(year, int) and year > death:
            entry["posthumousPre1931"] = True
        if extra.get("sourceYear") is not None:
            entry["sourceYear"] = extra["sourceYear"]
        if extra.get("medievalEdition"):
            entry["medievalEdition"] = True
        if extra.get("allowLongSummit"):
            entry["allowLongSummit"] = True
        if extra.get("fixedDate"):
            entry["fixedDate"] = extra["fixedDate"]
        if extra.get("allowedMonths"):
            entry["allowedMonths"] = extra["allowedMonths"]

        valid.append(entry)

    out_file = PT_DIR / "pool_pt.json"
    out_file.write_text(json.dumps(valid, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nVALID POEMS: {len(valid)} | REJECTED: {len(rejected)}")
    for a, t, reason in rejected:
        print(f"  [REJECT] {a} — {t}: {reason}")
    print("\nBy era:", dict(Counter(p["era"] for p in valid)))
    print("By style:", dict(Counter(p["style"] for p in valid)))
    print("Distinct poets:", len(Counter(p["author"] for p in valid)))
    print("Top poets:", Counter(p["author"] for p in valid).most_common(15))


if __name__ == "__main__":
    main()
