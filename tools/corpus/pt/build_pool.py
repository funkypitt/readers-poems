#!/usr/bin/env python3
"""
Hand-curated canonical Lusophone (Portuguese & Brazilian) candidate harvester.
Every entry is an anthology-consensus poem fetched verbatim from pt.wikisource.org
or cached Project Gutenberg Portuguese plain-text volumes (www.gutenberg.org).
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


def clean_vicente_play_song(raw: str) -> str:
    """Clean editorial line numbers (670, 675), pilcrows (¶), and brackets from Aubrey Bell's 1920 Gil Vicente text."""
    lines = []
    for ln in raw.split("\n"):
        ln = ln.replace("¶", "").replace("[", "").replace("]", "")
        ln = re.sub(r"^\s*\d{2,4}\s+", "", ln)
        s = ln.strip()
        lines.append(s)
    res = "\n".join(lines)
    res = re.sub(r"\n{3,}", "\n\n", res)
    return res.strip()


# Format of each entry:
# (source_spec, clean_title, author, birth, death, year, collection, era, style)
# source_spec:
#   ("ws", page_title) or ("ws", page_title, section)
#   ("pg", ebook_id, start_anchor, end_anchor) or ("pg_gv", ebook_id, start_anchor, end_anchor)
CANDIDATES = [
    # =========================================================================
    # ERA 1: trovadorismo_classicismo (Target ~58 poems)
    # =========================================================================
    # Paio Soares de Taveirós (c. 1180–1245)
    (("ws", "No mundo non me sei parelha"), "Cantiga da Garvaia («No mundo non me sei parelha»)", "Paio Soares de Taveirós", 1180, 1245, 1198, "Cancioneiro da Ajuda", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Como morreu quen nunca ben"), "Como morreu quen nunca ben", "Paio Soares de Taveirós", 1180, 1245, 1220, "Cancioneiro da Ajuda", "trovadorismo_classicismo", "lirica_amorosa"),

    # Bernal de Bonaval (c. 1205–1275)
    (("ws", "A dona que eu am’e tenho por senhor"), "A dona que eu am’e tenho por senhor", "Bernal de Bonaval", 1205, 1275, 1245, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),
    (("ws", "Ai Deus! e quem mi tolherá"), "Ai Deus! e quem mi tolherá", "Bernal de Bonaval", 1205, 1275, 1245, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),

    # João Garcia de Guilhade (c. 1220–1285)
    (("ws", "Ai, dona fea, fostes-vos queixar"), "Ai, dona fea, fostes-vos queixar", "João Garcia de Guilhade", 1220, 1285, 1260, "Cancioneiro da Biblioteca Nacional", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Amigos, non poss'eu negar"), "Amigos, non poss’eu negar", "João Garcia de Guilhade", 1220, 1285, 1260, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Cada que ven o meu amig'aquí"), "Cada que ven o meu amig’aquí", "João Garcia de Guilhade", 1220, 1285, 1260, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),

    # Martim Codax (c. 1230–1300)
    (("ws", "Ondas do mar de Vigo"), "Ondas do mar de Vigo", "Martim Codax", 1230, 1300, 1270, "Pergaminho Vindel", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Mandad'hei comigo"), "Mandad’hei comigo", "Martim Codax", 1230, 1300, 1270, "Pergaminho Vindel", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Mia irmana fremosa, treides comigo"), "Mia irmana fremosa, treides comigo", "Martim Codax", 1230, 1300, 1270, "Pergaminho Vindel", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Quantas sabedes amar amigo"), "Quantas sabedes amar amigo", "Martim Codax", 1230, 1300, 1270, "Pergaminho Vindel", "trovadorismo_classicismo", "lirica_amorosa"),
    (("ws", "Ai Deus, se sab'ora meu amigo"), "Ai Deus, se sab’ora meu amigo", "Martim Codax", 1230, 1300, 1270, "Pergaminho Vindel", "trovadorismo_classicismo", "cancao_redondilha"),

    # Mendinho (c. 1240–1300)
    (("ws", "Sedia-m'eu na ermida de San Simón"), "Sedia-m’eu na ermida de San Simón", "Mendinho", 1240, 1300, 1275, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "narrativo_moderno"),

    # Airas Nunes (c. 1230–1293)
    (("ws", "Bailemos nós ja todas tres, ai amigas"), "Bailemos nós já todas três, ai amigas", "Airas Nunes", 1230, 1293, 1284, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Oí hoj'eu ũa pastor cantar"), "Oí hoj’eu ũa pastor cantar", "Airas Nunes", 1230, 1293, 1284, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "narrativo_moderno"),
    (("ws", "Amor faz a min amar tal senhor"), "Amor faz a min amar tal senhor", "Airas Nunes", 1230, 1293, 1284, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),

    # Dom Dinis (1261–1325)
    (("ws", "Ai flores, ai flores do verde pino"), "Ai flores, ai flores do verde pino", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Levantou-s'a velida"), "Levantou-s’a velida", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "De que morredes, filha, a do corpo velido?"), "De que morredes, filha, a do corpo velido?", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Non chegou, madre, o meu amigo"), "Non chegou, madre, o meu amigo", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),
    (("ws", "Quer'eu em maneira de proençal"), "Quer’eu em maneira de proençal", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),
    (("ws", "Proençaes soen mui ben trobar"), "Proençaes soen mui ben trobar", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),
    (("ws", "Amad'e meu amigo"), "Amad’e meu amigo", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Ũa pastor ben talhada"), "Ũa pastor ben talhada", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "narrativo_moderno"),
    (("ws", "Que trist'hoj'é meu amigo"), "Que trist’hoj’é meu amigo", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "elegia_meditacao"),
    (("ws", "Amiga, muit'ha gran sazón"), "Amiga, muit’ha gran sazón", "Dom Dinis", 1261, 1325, 1300, "Cancioneiro da Vaticana", "trovadorismo_classicismo", "lirica_amorosa"),

    # João Roiz de Castel-Branco (c. 1450–1515)
    (("ws", "Cantiga Sua Partindo-se"), "Cantiga sua partindo-se («Senhora, partem tão tristes»)", "João Roiz de Castelo Branco", 1450, 1515, 1516, "Cancioneiro Geral", "trovadorismo_classicismo", "cancao_redondilha"),

    # Gil Vicente (1465–1536)
    (("pg_gv", "28399", "Garrido amor!\n      ¶ Hum amigo", "\nFalado.\n"), "Cantiga («Um amigo que eu havia»)", "Gil Vicente", 1465, 1536, 1527, "Tragicomédia Pastoril da Serra da Estrela", "trovadorismo_classicismo", "cancao_redondilha"),
    (("pg_gv", "28399", "esperay ora & vereis:\n", "\n¶ Esta cantiga cantarão"), "Cantiga («Já não quer minha senhora»)", "Gil Vicente", 1465, 1536, 1527, "Tragicomédia Pastoril da Serra da Estrela", "trovadorismo_classicismo", "cancao_redondilha"),
    (("pg_gv", "28399", "a letra he a seguinte:\n", "\n¶ E com esta chacota"), "Chacota («Não me firais, madre»)", "Gil Vicente", 1465, 1536, 1527, "Tragicomédia Pastoril da Serra da Estrela", "trovadorismo_classicismo", "cancao_redondilha"),

    # Bernardim Ribeiro (1482–1552)
    (("ws", "Cantiga sua a senhora Maria Coresma"), "Cantiga («Não sou casado, senhora»)", "Bernardim Ribeiro", 1482, 1552, 1516, "Cancioneiro Geral", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Hontem pos-se a sol"), "Romance («Ontem pôs-se o sol»)", "Bernardim Ribeiro", 1482, 1552, 1554, "Menina e Moça", "trovadorismo_classicismo", "narrativo_moderno"),

    # Francisco de Sá de Miranda (1481–1558)
    (("ws", "O sol é grande, caem co'a calma as aves"), "O sol é grande, caem co’a calma as aves", "Francisco de Sá de Miranda", 1481, 1558, 1550, "Poesias", "trovadorismo_classicismo", "soneto"),
    (("ws", "Comiguo me desavym"), "Cantiga («Comigo me desavim»)", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Quando eu, senhora, em vós os olhos ponho"), "Quando eu, Senhora, em vós os olhos ponho", "Francisco de Sá de Miranda", 1481, 1558, 1550, "Poesias", "trovadorismo_classicismo", "soneto"),
    (("ws", "Aquela fé tão clara e verdadeira"), "Aquela fé tão clara e verdadeira", "Francisco de Sá de Miranda", 1481, 1558, 1550, "Poesias", "trovadorismo_classicismo", "soneto"),
    (("ws", "Antre temor e desejo"), "Entre temor e desejo", "Francisco de Sá de Miranda", 1481, 1558, 1550, "Poesias", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Cerra a serpente os ouvidos"), "Cerra a serpente os ouvidos", "Francisco de Sá de Miranda", 1481, 1558, 1550, "Poesias", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Que rremedio tomarey"), "Que remédio tomarei", "Francisco de Sá de Miranda", 1481, 1558, 1516, "Cancioneiro Geral", "trovadorismo_classicismo", "elegia_meditacao"),
    (("ws", "Ledo em minha tristura"), "Ledo em minha tristura", "Francisco de Sá de Miranda", 1481, 1558, 1550, "Poesias", "trovadorismo_classicismo", "elegia_meditacao"),

    # Francisco de Sá de Meneses (1515–1584) & Diogo Bernardes (1530–1605)
    (("ws", "Ja não posso ser contente (Francisco de Sá de Meneses)"), "Já não posso ser contente", "Francisco de Sá de Meneses", 1515, 1584, 1580, "Cancioneiro Quinhentista", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "Já não posso ser contente (Diogo Bernardes)"), "Glosa («Já não posso ser contente»)", "Diogo Bernardes", 1530, 1605, 1596, "Rimas Várias — Flores do Lima", "trovadorismo_classicismo", "cancao_redondilha"),

    # Luís de Camões (1524–1580) — max 14 masterpieces
    (("ws", "Amor he hum fogo que arde sem se ver"), "Amor é um fogo que arde sem se ver", "Luís de Camões", 1524, 1580, 1598, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Obras completas de Luis de Camões/Alma minha gentil, que te partiste"), "Alma minha gentil, que te partiste", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("pg", "31509", "as ágoas.\n\n\nLVII.\n\n", "\n\n\nLVIII.\n"), "Mudam-se os tempos, mudam-se as vontades", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Sete annos de pastor Jacob servia"), "Sete anos de pastor Jacob servia", "Luís de Camões", 1524, 1580, 1598, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Tanto de meu estado me acho incerto"), "Tanto de meu estado me acho incerto", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Transforma-se o amador na cousa amada"), "Transforma-se o amador na cousa amada", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Aquella triste e leda madrugada"), "Aquela triste e leda madrugada", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Busque Amor novas artes, novo engenho"), "Busque Amor novas artes, novo engenho", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Erros meus, ma Fortuna, Amor ardente"), "Erros meus, má Fortuna, Amor ardente", "Luís de Camões", 1524, 1580, 1598, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Em quanto quiz fortuna que tivesse"), "Enquanto quis Fortuna que tivesse", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "soneto"),
    (("ws", "Doces e claras águas do Mondego"), "Doces e claras águas do Mondego", "Luís de Camões", 1524, 1580, 1595, "Rimas", "trovadorismo_classicismo", "elegia_meditacao"),
    (("ws", "Menina dos olhos verdes (Luís Vaz de Camões)"), "Verdes são os campos («Menina dos olhos verdes»)", "Luís de Camões", 1524, 1580, 1595, "Rimas — Redondilhas", "trovadorismo_classicismo", "cancao_redondilha"),
    (("pg", "37192", "ENDECHAS A BARBARA ESCRAVA.\n", "      *      *      *"), "Endechas a Bárbara Escrava («Aquela cativa»)", "Luís de Camões", 1524, 1580, 1595, "Rimas — Redondilhas", "trovadorismo_classicismo", "cancao_redondilha"),
    (("pg", "37192", "Descalça vai pela neve:\n", "      *      *      *"), "Descalça vai pela neve", "Luís de Camões", 1524, 1580, 1595, "Rimas — Redondilhas", "trovadorismo_classicismo", "cancao_redondilha"),
    (("ws", "A formosura desta fresca serra"), "A formosura desta fresca serra", "Luís de Camões", 1524, 1580, 1598, "Rimas", "trovadorismo_classicismo", "elegia_meditacao"),
    (("ws", "Que levas, cruel Morte? Hum claro dia"), "Que levas, cruel Morte? Um claro dia", "Luís de Camões", 1524, 1580, 1598, "Rimas", "trovadorismo_classicismo", "elegia_meditacao"),

    # =========================================================================
    # ERA 2: barroco_arcadismo (Target ~56 poems)
    # =========================================================================
    # Gregório de Matos (1636–1696)
    (("pg", "71724", "caracteres tremulos o grande soneto que offerecemos:", "Assistiu-lhe o piedoso bispo"), "A Jesus Cristo Nosso Senhor («Pequei, Senhor»)", "Gregório de Matos", 1636, 1696, 1695, "Poesia Sacra", "barroco_arcadismo", "soneto"),
    (("ws", "Ó poder sempre infinito"), "Glosa a Soror Violante do Céu («Ó poder sempre infinito»)", "Gregório de Matos", 1636, 1696, 1690, "Poesia Sacra", "barroco_arcadismo", "ode_hino"),
    (("ws", "Buscando a Cristo"), "Buscando a Cristo («A vós correndo vou, braços sagrados»)", "Gregório de Matos", 1636, 1696, 1690, "Poesia Sacra", "barroco_arcadismo", "soneto"),
    (("ws", "Nasce o Sol"), "Desenganos da Vida Humana («Nasce o Sol, e não dura mais que um dia»)", "Gregório de Matos", 1636, 1696, 1685, "Poesia Filosófica", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Define sua Cidade"), "Define a Sua Cidade", "Gregório de Matos", 1636, 1696, 1685, "Poesia Satírica", "barroco_arcadismo", "soneto"),
    (("ws", "A cada Canto"), "A cada canto um grande conselheiro", "Gregório de Matos", 1636, 1696, 1685, "Poesia Satírica", "barroco_arcadismo", "soneto"),
    (("ws", "Neste mundo é mais rico"), "Neste mundo é mais rico o que mais rapa", "Gregório de Matos", 1636, 1696, 1685, "Poesia Satírica", "barroco_arcadismo", "soneto"),
    (("ws", "Carregado de Mim"), "Carregado de mim ando no mundo", "Gregório de Matos", 1636, 1696, 1690, "Poesia Lírica", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Anjo no Nome"), "Anjo no nome, Angélica na cara", "Gregório de Matos", 1636, 1696, 1685, "Poesia Lírica", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "À Margem de uma Fonte"), "À Margem de uma Fonte", "Gregório de Matos", 1636, 1696, 1685, "Poesia Lírica", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Senhora Dona Bahia"), "Senhora Dona Bahia", "Gregório de Matos", 1636, 1696, 1685, "Poesia Satírica", "barroco_arcadismo", "ode_hino"),
    (("ws", "No dia em que fazia anos"), "No Dia em que Fazia Anos", "Gregório de Matos", 1636, 1696, 1690, "Poesia Filosófica", "barroco_arcadismo", "elegia_meditacao"),

    # Manuel Botelho de Oliveira (1636–1711)
    (("ws", "Ao sono"), "Ao Sono", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Ao ouro"), "Ao Ouro", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Anarda vendo-se a um espelho"), "Anarda Vendo-se a um Espelho", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Anarda colhendo neve"), "Anarda Colhendo Neve", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Anarda chorando"), "Anarda Chorando", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Amante preso"), "Amante Preso", "Manuel Botelho de Oliveira", 1636, 1711, 1705, "Música do Parnaso", "barroco_arcadismo", "cancao_redondilha"),

    # Cláudio Manuel da Costa (1729–1789)
    (("ws", "Onde estou? Este sítio desconheço"), "Onde estou? Este sítio desconheço", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto"),
    (("ws", "Para cantar de amor tenros cuidados"), "Para cantar de amor tenros cuidados", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto"),
    (("ws", "Leia a posteridade, ó pátrio Rio"), "Leia a posteridade, ó pátrio Rio", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "ode_hino"),
    (("ws", "Quem deixa o trato pastoril amado"), "Quem deixa o trato pastoril amado", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Nise? Nise? onde estás? Aonde espera"), "Nise? Nise? onde estás? Aonde espera", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Este é o rio, a montanha é esta"), "Este é o rio, a montanha é esta", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto"),
    (("ws", "Brandas ribeiras, quanto estou contente"), "Brandas ribeiras, quanto estou contente", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto"),
    (("ws", "Aqui sobre esta pedra, áspera, e dura"), "Aqui sobre esta pedra, áspera e dura", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Não vês, Nise, este vento desabrido"), "Não vês, Nise, este vento desabrido", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Destes penhascos fez a natureza"), "Destes penhascos fez a natureza", "Cláudio Manuel da Costa", 1729, 1789, 1768, "Obras Poéticas", "barroco_arcadismo", "soneto"),

    # Basílio da Gama (1741–1795) & Alvarenga Peixoto (1744–1793)
    (("ws", "Obras poeticas de Ignacio José de Alvarenga Peixoto (1865)/Advertencia sobre a presente edição/(A idade, aquella idade, que primeiro)"), "A idade, aquela idade, que primeiro", "Basílio da Gama", 1741, 1795, 1775, "Poesias", "barroco_arcadismo", "soneto"),
    (("ws", "Obras poeticas de Ignacio José de Alvarenga Peixoto (1865)/A Alléa"), "A Aleia", "Alvarenga Peixoto", 1744, 1793, 1785, "Obras Poéticas", "barroco_arcadismo", "soneto"),

    # Tomás António Gonzaga (1744–1810)
    (("ws", "Marília de Dirceu/I/I"), "Lira I («Eu, Marília, não sou algum vaqueiro»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Marília de Dirceu/I/II"), "Lira II («Pintam, Marília, os poetas»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Marília de Dirceu/I/III"), "Lira III («Tu não verás, Marília, cem cativos»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Marília de Dirceu/I/VII"), "Lira VII («Vou retratar a Marília»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Marília de Dirceu/I/XIV"), "Lira XIV («Minha bela Marília, tudo passa»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Marília de Dirceu/I/XIX"), "Lira XIX («Enquanto pasta alegre o manso gado»)", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Marília de Dirceu/I/XXIII"), "Lira XXIII", "Tomás António Gonzaga", 1744, 1810, 1792, "Marília de Dirceu", "barroco_arcadismo", "cancao_redondilha"),
    (("ws", "Marília de Dirceu/II/I"), "Lira I, Parte II («Já não cinjo de louro a minha testa»)", "Tomás António Gonzaga", 1744, 1810, 1799, "Marília de Dirceu", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Marília de Dirceu/II/XV"), "Lira XV, Parte II", "Tomás António Gonzaga", 1744, 1810, 1799, "Marília de Dirceu", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Marília de Dirceu/II/XXVI"), "Lira XXVI, Parte II", "Tomás António Gonzaga", 1744, 1810, 1799, "Marília de Dirceu", "barroco_arcadismo", "narrativo_moderno"),

    # Manuel Maria Barbosa du Bocage (1765–1805)
    (("ws", "Auto-Retrato"), "Autorretrato («Magro, de olhos azuis, carão moreno»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1801, "Rimas", "barroco_arcadismo", "soneto"),
    (("ws", "Epitáfio (Bocage)"), "Epitáfio", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1805, "Rimas", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "Incultas produções da mocidade"), "Incultas produções da mocidade", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1791, "Rimas", "barroco_arcadismo", "soneto"),
    (("ws", "O Ciúme (Bocage)"), "O Ciúme", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1791, "Rimas", "barroco_arcadismo", "cancao_redondilha"),
    (("ws", "À morte de Leandro e Hero"), "À Morte de Leandro e Hero", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "narrativo_moderno"),
    (("ws", "Chorosos versos meus desentoados"), "Chorosos versos meus desentoados", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "elegia_meditacao"),
    (("ws", "A Ulina"), "A Ulina", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Convite a Marília"), "Convite a Marília", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "lirica_amorosa"),
    (("ws", "Improviso (Bocage)"), "Improviso", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1805, "Improvisos de Bocage", "barroco_arcadismo", "cancao_redondilha"),
    (("ws", "De cerúleo gabão não bem coberto"), "De cerúleo gabão não bem coberto", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1799, "Rimas", "barroco_arcadismo", "soneto"),
    (("pg", "23109", "+SONETO II.+", "+SONETO III.+"), "Soneto («Se o Grande, o que nos Orbes diamantinos»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1805, "Improvisos de Bocage", "barroco_arcadismo", "ode_hino"),
    (("pg", "23109", "+SONETO III.+", "+SONETO IV.+"), "Soneto («Pela voz do Trovão Corisco intenso»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1805, "Improvisos de Bocage", "barroco_arcadismo", "ode_hino"),
    (("pg", "23109", "+SONETO VIII.+", "+SONETO IX.+"), "Adeus ao Tejo («Não mais, ó Tejo meu, formoso e brando»)", "Manuel Maria Barbosa du Bocage", 1765, 1805, 1805, "Improvisos de Bocage", "barroco_arcadismo", "elegia_meditacao"),

    # =========================================================================
    # ERA 3: romantismo (Target ~65 poems)
    # =========================================================================
    # Almeida Garrett (1799–1854)
    (("ws", "Este inferno de amar"), "Este Inferno de Amar", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "lirica_amorosa"),
    (("ws", "Cascais"), "Cascais", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "elegia_meditacao"),
    (("ws", "Não te amo"), "Não Te Amo", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "lirica_amorosa"),
    (("ws", "Os cinco sentidos"), "Os Cinco Sentidos", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "lirica_amorosa"),
    (("ws", "Barca Bela"), "Barca Bela («Pescador da barca bela»)", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha"),
    (("ws", "Quando eu sonhava"), "Quando Eu Sonhava", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "lirica_amorosa"),
    (("ws", "Gozo e dor"), "Gozo e Dor", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "elegia_meditacao"),
    (("ws", "Rosa sem espinhos"), "Rosa sem Espinhos", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha"),
    (("ws", "Saudades (Almeida Garrett)"), "Saudades", "Almeida Garrett", 1799, 1854, 1853, "Folhas Caídas", "romantismo", "cancao_redondilha"),

    # Alexandre Herculano (1810–1877)
    (("pg", "25925", "\nDEUS.\n", "\nA TEMPESTADE.\n"), "Deus", "Alexandre Herculano", 1810, 1877, 1838, "A Harpa do Crente", "romantismo", "ode_hino"),
    (("pg", "25925", "\nA ROSA.\n", "\nO MENDIGO.\n"), "A Rosa", "Alexandre Herculano", 1810, 1877, 1850, "Poesias", "romantismo", "lirica_amorosa"),
    (("pg", "25925", "\nO BOM PESCADOR.\n", "\nTRISTEZAS DO DESTERRO.\n"), "O Bom Pescador", "Alexandre Herculano", 1810, 1877, 1850, "Poesias", "romantismo", "narrativo_moderno"),
    (("pg", "25925", "\nA FELICIDADE.\n", "\nOS INFANTES EM CEUTA.\n"), "A Felicidade", "Alexandre Herculano", 1810, 1877, 1850, "Poesias", "romantismo", "elegia_meditacao"),

    # Gonçalves de Magalhães (1811–1882)
    (("pg", "70764", "A FLOR SUSPIRO\n", "D. J. GONÇALVES MAGALHÃES"), "A Flor Suspiro", "Gonçalves de Magalhães", 1811, 1882, 1836, "Suspiros Poéticos e Saudades", "romantismo", "elegia_meditacao"),

    # João de Lemos (1819–1890)
    (("pg", "70764", "A LUA DE LONDRES\n", "Londres 30 de março"), "A Lua de Londres", "João de Lemos", 1819, 1890, 1858, "Cancioneiro", "romantismo", "elegia_meditacao"),

    # Gonçalves Dias (1823–1864)
    (("ws", "Canção do Exílio (Gonçalves Dias)"), "Canção do Exílio («Minha terra tem palmeiras»)", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "cancao_redondilha"),
    (("ws", "O Canto do Guerreiro"), "O Canto do Guerreiro", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "ode_hino"),
    (("ws", "O Canto do Piaga"), "O Canto do Piaga", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "narrativo_moderno"),
    (("ws", "O Canto do Índio"), "O Canto do Índio", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "ode_hino"),
    (("ws", "Leito de Folhas Verdes"), "Leito de Folhas Verdes", "Gonçalves Dias", 1823, 1864, 1851, "Últimos Cantos", "romantismo", "lirica_amorosa"),
    (("ws", "I-Juca-Pirama/Canto IV"), "Canto de Morte (I-Juca-Pirama, IV)", "Gonçalves Dias", 1823, 1864, 1851, "Últimos Cantos", "romantismo", "ode_hino"),
    (("ws", "Ainda uma vez - Adeus"), "Ainda uma Vez — Adeus!", "Gonçalves Dias", 1823, 1864, 1857, "Novos Cantos", "romantismo", "lirica_amorosa"),
    (("ws", "A Noite (Gonçalves Dias)"), "A Noite", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "elegia_meditacao"),
    (("ws", "Desejo (Gonçalves Dias)"), "Desejo", "Gonçalves Dias", 1823, 1864, 1846, "Primeiros Cantos", "romantismo", "lirica_amorosa"),
    (("ws", "Inocência (Gonçalves Dias)"), "Inocência", "Gonçalves Dias", 1823, 1864, 1848, "Segundos Cantos", "romantismo", "cancao_redondilha"),
    (("ws", "Recordação (Gonçalves Dias)"), "Recordação", "Gonçalves Dias", 1823, 1864, 1848, "Segundos Cantos", "romantismo", "lirica_amorosa"),

    # Camilo Castelo Branco (1825–1890)
    (("pg", "34952", "(Na morte quasi simultânea dos dois filhos unicos de Theophilo Braga)\n", "\n\n\n\nIV\n"), "A Maior Dor Humana", "Camilo Castelo Branco", 1825, 1890, 1890, "Nas Trevas", "romantismo", "soneto"),
    (("pg", "34952", "\nV\n\nLagrimas\n", "\n\n\n\nVI\n"), "Lágrimas", "Camilo Castelo Branco", 1825, 1890, 1890, "Nas Trevas", "romantismo", "soneto"),
    (("pg", "34952", "\nXXXI\n\nO ultimo romantico\n", "\n\n\n\nEPILOGO\n"), "O Último Romântico", "Camilo Castelo Branco", 1825, 1890, 1890, "Nas Trevas", "romantismo", "narrativo_moderno"),
    (("pg", "34952", "\nXXXII\n\nEpilogo\n", "\n\n\n\nINDICE"), "Epílogo («Paroxismos da luz! tristes cantares!»)", "Camilo Castelo Branco", 1825, 1890, 1890, "Nas Trevas", "romantismo", "elegia_meditacao"),

    # Bernardo Guimarães (1825–1884)
    (("pg", "70764", "BERNARDO GUIMARÃES\n\n\nCANTIGA\n", "MACHADO ASSIS"), "Cantiga", "Bernardo Guimarães", 1825, 1884, 1852, "Cantos da Solidão", "romantismo", "cancao_redondilha"),
    (("ws", "Poesias (Bernardo Guimarães, 1865)/Inspirações da tarde"), "Inspirações da Tarde", "Bernardo Guimarães", 1825, 1884, 1865, "Poesias", "romantismo", "elegia_meditacao"),

    # Soares de Passos (1826–1860)
    (("pg", "39992", "O NOIVADO DO SEPULCHRO\n\nBALLADA\n", "\n\n\n\nDESEJO"), "O Noivado do Sepulcro", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "narrativo_moderno"),
    (("pg", "39992", "\n\n\n\nCANÇÃO\n", "\n\n\n\nÁ PATRIA"), "Canção", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "cancao_redondilha"),
    (("pg", "39992", "\n\n\n\nANHELOS\n", "\n\n\n\nO FILHO MORTO"), "Anelos", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "elegia_meditacao"),
    (("pg", "39992", "\n\n\n\nSAUDADE\n", "\n\n\n\nAMOR E ETERNIDADE"), "Saudade", "Soares de Passos", 1826, 1860, 1856, "Poesias", "romantismo", "lirica_amorosa"),

    # Luís Gama (1830–1882)
    (("ws", "A Cativa"), "A Cativa", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "lirica_amorosa"),
    (("ws", "Junto à Estátua"), "Junto à Estátua", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "ode_hino"),
    (("ws", "Lá Vai Verso"), "Lá Vai Verso!", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "cancao_redondilha"),
    (("ws", "Coleirinho"), "O Coleirinho", "Luís Gama", 1830, 1882, 1859, "Primeiras Trovas Burlescas de Getulino", "romantismo", "cancao_redondilha"),

    # Álvares de Azevedo (1831–1852)
    (("ws", "Lembrança de morrer"), "Lembrança de Morrer", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "elegia_meditacao"),
    (("ws", "Se eu morresse amanhã"), "Se Eu Morresse Amanhã!", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "elegia_meditacao"),
    (("ws", "Pálida, a luz da lâmpada sombria"), "Soneto («Pálida, à luz da lâmpada sombria»)", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "soneto"),
    (("ws", "Já da morte o palor me cobre o rosto"), "Soneto («Já da morte o palor me cobre o rosto»)", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "soneto"),
    (("ws", "Anima mea (Álvares de Azevedo)"), "Anima Mea", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "lirica_amorosa"),
    (("ws", "Meu anjo"), "Meu Anjo", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "lirica_amorosa"),
    (("ws", "Namoro a cavalo"), "Namoro a Cavalo", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "narrativo_moderno"),
    (("ws", "Cantiga (Álvares de Azevedo)"), "Cantiga", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "cancao_redondilha"),
    (("ws", "Crepúsculo nas montanhas"), "Crepúsculo nas Montanhas", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "elegia_meditacao"),
    (("ws", "Meu sonho (Álvares de Azevedo)"), "Meu Sonho («Cavaleiro das armas escuras»)", "Álvares de Azevedo", 1831, 1852, 1853, "Lira dos Vinte Anos", "romantismo", "narrativo_moderno"),

    # Junqueira Freire (1832–1855)
    (("ws", "Inspirações do Claustro/Por que canto?"), "Por que Canto?", "Junqueira Freire", 1832, 1855, 1855, "Inspirações do Claustro", "romantismo", "elegia_meditacao"),
    (("ws", "Inspirações do Claustro/A flor murcha do altar"), "A Flor Murcha do Altar", "Junqueira Freire", 1832, 1855, 1855, "Inspirações do Claustro", "romantismo", "elegia_meditacao"),
    (("ws", "Inspirações do Claustro/Pedido"), "Pedido", "Junqueira Freire", 1832, 1855, 1855, "Inspirações do Claustro", "romantismo", "lirica_amorosa"),

    # Casimiro de Abreu (1839–1860)
    (("ws", "Meus oito anos"), "Meus Oito Anos", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "cancao_redondilha"),
    (("ws", "Minha Terra"), "Minha Terra", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "cancao_redondilha"),
    (("pg", "70764", "AMOR E MEDO\n", "CASEMIRO DE ABREU"), "Amor e Medo", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "lirica_amorosa"),
    (("ws", "Juriti"), "A Juriti", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "cancao_redondilha"),
    (("ws", "Na rede"), "Na Rede", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "lirica_amorosa"),
    (("ws", "Se eu tenho de morrer na flor dos anos"), "No Lar / Se Eu Tenho de Morrer", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "elegia_meditacao"),
    (("ws", "Primaveras"), "Primaveras", "Casimiro de Abreu", 1839, 1860, 1859, "As Primaveras", "romantismo", "cancao_redondilha"),

    # Fagundes Varela (1841–1875)
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/O sabiá"), "O Sabiá", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "cancao_redondilha"),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/Tristeza"), "Tristeza", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "elegia_meditacao"),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/Não te esqueças de mim!"), "Não Te Esqueças de Mim!", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "lirica_amorosa"),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/Elegia"), "Elegia", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "elegia_meditacao"),
    (("ws", "Obras completas de Fagundes Varela (1920)/Vozes da América/O vagalume"), "O Vagalume", "Fagundes Varela", 1841, 1875, 1864, "Vozes da América", "romantismo", "cancao_redondilha"),

    # Castro Alves (1847–1871)
    (("ws", "Espumas Flutuantes (1913)/O «Adeus» de Thereza"), "O «Adeus» de Teresa", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "lirica_amorosa"),
    (("ws", "Adormecida (Castro Alves)"), "Adormecida", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "lirica_amorosa"),
    (("ws", "Boa-noite"), "Boa-Noite", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "lirica_amorosa"),
    (("ws", "Espumas Flutuantes (1913)/O Gondoleiro do Amor"), "O Gondoleiro do Amor", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "cancao_redondilha"),
    (("ws", "Espumas Flutuantes (1913)/Mocidade e morte"), "Mocidade e Morte", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "elegia_meditacao"),
    (("ws", "Espumas Flutuantes (1913)/O livro e a America"), "O Livro e a América", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "ode_hino"),
    (("ws", "Espumas Flutuantes (1913)/O laço de fita"), "O Laço de Fita", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "lirica_amorosa"),
    (("ws", "São duas flores unidas"), "As Duas Flores", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "cancao_redondilha"),
    (("ws", "Quando Eu Morrer (Castro Alves)"), "Quando Eu Morrer", "Castro Alves", 1847, 1871, 1870, "Espumas Flutuantes", "romantismo", "elegia_meditacao"),
    (("ws", "A canção do africano"), "A Canção do Africano", "Castro Alves", 1847, 1871, 1883, "Os Escravos", "romantismo", "ode_hino"),
    (("ws", "A cruz da estrada"), "A Cruz da Estrada", "Castro Alves", 1847, 1871, 1883, "Os Escravos", "romantismo", "narrativo_moderno"),
    (("ws", "Vozes d'África"), "Vozes d’África", "Castro Alves", 1847, 1871, 1880, "Os Escravos", "romantismo", "ode_hino"),

    # =========================================================================
    # ERA 4: realismo_parnasianismo (Target ~65 poems)
    # =========================================================================
    # João de Deus (1830–1896)
    (("pg", "70764", "ADORAÇÃO\n", "JOÃO DE DEUS, _Folhas"), "Adoração", "João de Deus", 1830, 1896, 1868, "Campo de Flores", "realismo_parnasianismo", "lirica_amorosa"),
    (("pg", "27599", "    Beijo na face\n", "\n      *      *      *"), "Beijo na Face", "João de Deus", 1830, 1896, 1868, "Flores do Campo", "realismo_parnasianismo", "cancao_redondilha"),
    (("pg", "27599", "\n\n\nAMOR\n\n", "\n\n\nA DONZELLA E O MUSGO"), "Amor", "João de Deus", 1830, 1896, 1868, "Flores do Campo", "realismo_parnasianismo", "lirica_amorosa"),
    (("pg", "27599", "\n\n\nROSAS\n\n", "\n\n\nROSA E ROSAS"), "Rosas", "João de Deus", 1830, 1896, 1868, "Flores do Campo", "realismo_parnasianismo", "cancao_redondilha"),
    (("pg", "27599", "\n\n\nPRESENTIMENTO\n\n", "\n\n\nMARINA"), "Pressentimento", "João de Deus", 1830, 1896, 1868, "Flores do Campo", "realismo_parnasianismo", "lirica_amorosa"),

    # João Penha (1839–1919) & Guilherme de Azevedo (1839–1882)
    (("pg", "70764", "NOVO PETRARCHA\n", "JOÃO PENHA."), "Novo Petrarca", "João Penha", 1839, 1919, 1877, "Rimas", "realismo_parnasianismo", "soneto"),
    (("ws", "A Mãe (Guilherme de Azevedo)"), "A Mãe", "Guilherme de Azevedo", 1839, 1882, 1874, "A Alma Nova", "realismo_parnasianismo", "ode_hino"),

    # Machado de Assis (1839–1908)
    (("pg", "67935", "A Carolina\n", "\n\n\n\nPae contra Mãe"), "A Carolina", "Machado de Assis", 1839, 1908, 1906, "Relíquias de Casa Velha", "realismo_parnasianismo", "soneto"),
    (("ws", "A Mosca Azul"), "A Mosca Azul", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Circulo vicioso"), "Círculo Vicioso", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto"),
    (("ws", "Soneto de Natal"), "Soneto de Natal", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto"),
    (("ws", "No Alto"), "No Alto", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Mundo Interior"), "Mundo Interior", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Spinoza"), "Spinoza", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "soneto"),
    (("ws", "Suave Mari Magno"), "Suave Mari Magno", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Uma Criatura"), "Uma Criatura", "Machado de Assis", 1839, 1908, 1901, "Ocidentais", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Quando ela fala"), "Quando Ela Fala", "Machado de Assis", 1839, 1908, 1870, "Falenas", "realismo_parnasianismo", "lirica_amorosa"),

    # Antero de Quental (1842–1891)
    (("ws", "Na mão de Deus"), "Na Mão de Deus", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto"),
    (("ws", "Sonetos (Antero de Quental, 1880)/Mors - Amor"), "Mors-Amor", "Antero de Quental", 1842, 1891, 1880, "Os Sonetos Completos", "realismo_parnasianismo", "soneto"),
    (("ws", "Tormanto do Ideal"), "Tormento do Ideal", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto"),
    (("ws", "O Palácio da Ventura"), "O Palácio da Ventura", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Noturno (Antero de Quental)"), "Noturno", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Hino à Razão"), "Hino à Razão", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Ignoto Deo (Antero de Quental)"), "Ignoto Deo", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Redenção"), "Redenção", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto"),
    (("ws", "Sonetos (Antero de Quental, 1880)/Transcendentalismo"), "Transcendentalismo", "Antero de Quental", 1842, 1891, 1880, "Os Sonetos Completos", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Sonho oriental"), "Sonho Oriental", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "soneto"),
    (("ws", "A um poeta (Antero de Quental)"), "A um Poeta («Surge et ambula!»)", "Antero de Quental", 1842, 1891, 1886, "Os Sonetos Completos", "realismo_parnasianismo", "ode_hino"),

    # Gonçalves Crespo (1846–1883)
    (("pg", "44211", "OLHOS DE JUDIA\n", "H. HEINE"), "Olhos de Judia", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "soneto"),
    (("pg", "44211", "O VELHINHO\n", "ANIMAL BRAVIO"), "O Velhinho", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "narrativo_moderno"),
    (("pg", "44211", "AD AGROS\n", "A NUVEM"), "Ad Agros", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "ode_hino"),
    (("pg", "44211", "A NUVEM\n", "O JURAMENTO"), "A Nuvem", "Gonçalves Crespo", 1846, 1883, 1882, "Noturnos", "realismo_parnasianismo", "elegia_meditacao"),

    # Gomes Leal (1848–1921)
    (("pg", "20940", "*A BELLA FLOR AZUL*\n", "*HORA DO MEIO DIA*"), "A Bela Flor Azul", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "soneto"),
    (("pg", "20940", "*SONETO D'UM POETA MORTO*\n", "*A UMA JUDIA*"), "Soneto dum Poeta Morto", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "soneto"),
    (("pg", "20940", "*Á POMBA QUE VOOU*\n", "*TRISTISSIMA*"), "À Pomba que Voou", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "lirica_amorosa"),
    (("pg", "20940", "*PALACIOS ANTIGOS*\n", "*CAIN*"), "Palácios Antigos", "Gomes Leal", 1848, 1921, 1875, "Claridades do Sul", "realismo_parnasianismo", "elegia_meditacao"),

    # Guerra Junqueiro (1850–1923)
    (("ws", "A moleirinha"), "A Moleirinha", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "cancao_redondilha"),
    (("pg", "17534", "EIRAS AO LUAR*\n\n\nEIRAS AO LUAR\n", "\n\n\n\n*IV--AS ERMIDAS*"), "Eiras ao Luar", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "cancao_redondilha"),
    (("pg", "17534", "CANÇÃO PERDIDA*\n\n\nCANÇÃO PERDIDA\n", "\n\n\n\n*VI--O PASTOR*"), "Canção Perdida", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "cancao_redondilha"),
    (("pg", "17534", "*EPILOGO*\n\n\nREGRESSO AO LAR\n", "\n\n\n\n*NOTA*"), "Regresso ao Lar", "Guerra Junqueiro", 1850, 1923, 1892, "Os Simples", "realismo_parnasianismo", "elegia_meditacao"),

    # Cesário Verde (1855–1886)
    (("ws", "De tarde"), "De Tarde", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Num bairro moderno"), "Num Bairro Moderno", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Contrariedades"), "Contrariedades", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "A Débil"), "A Débil", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Deslumbramentos (Cesário Verde)"), "Deslumbramentos", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Esplêndida"), "Esplêndida", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Setentrional"), "Setentrional", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Cristalizações"), "Cristalizações", "Cesário Verde", 1855, 1886, 1887, "O Livro de Cesário Verde", "realismo_parnasianismo", "narrativo_moderno"),

    # Alberto de Oliveira (1857–1937)
    (("ws", "Vaso chinês"), "Vaso Chinês", "Alberto de Oliveira", 1857, 1937, 1884, "Meridionais", "realismo_parnasianismo", "soneto"),
    (("ws", "Vaso grego"), "Vaso Grego", "Alberto de Oliveira", 1857, 1937, 1885, "Sonetos e Poemas", "realismo_parnasianismo", "soneto"),
    (("ws", "Aspiração (Alberto de Oliveira)"), "Aspiração", "Alberto de Oliveira", 1857, 1937, 1895, "Versos e Rimas", "realismo_parnasianismo", "ode_hino"),
    (("ws", "A janela e o sol"), "A Janela e o Sol", "Alberto de Oliveira", 1857, 1937, 1895, "Versos e Rimas", "realismo_parnasianismo", "soneto"),

    # Raimundo Correia (1859–1911)
    (("ws", "As Pombas..."), "As Pombas", "Raimundo Correia", 1859, 1911, 1883, "Sinfonias", "realismo_parnasianismo", "soneto"),
    (("ws", "Mal Secreto"), "Mal Secreto", "Raimundo Correia", 1859, 1911, 1883, "Sinfonias", "realismo_parnasianismo", "soneto"),
    (("ws", "Plenilúnio (Raimundo Correia)"), "Plenilúnio", "Raimundo Correia", 1859, 1911, 1887, "Versos e Versões", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Banzo (Raimundo Correia)"), "Banzo", "Raimundo Correia", 1859, 1911, 1887, "Versos e Versões", "realismo_parnasianismo", "soneto"),
    (("ws", "A Cavalgada"), "A Cavalgada", "Raimundo Correia", 1859, 1911, 1883, "Sinfonias", "realismo_parnasianismo", "narrativo_moderno"),
    (("ws", "Saudade (Raimundo Correia)"), "Saudade", "Raimundo Correia", 1859, 1911, 1891, "Aleluias", "realismo_parnasianismo", "lirica_amorosa"),

    # António Feijó (1859–1917)
    (("ws", "Cysne branco"), "Cisne Branco", "António Feijó", 1859, 1917, 1915, "Sol de Inverno", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Cabellos brancos"), "Cabelos Brancos", "António Feijó", 1859, 1917, 1915, "Sol de Inverno", "realismo_parnasianismo", "soneto"),
    (("ws", "Hymno á Belleza"), "Hino à Beleza", "António Feijó", 1859, 1917, 1915, "Sol de Inverno", "realismo_parnasianismo", "ode_hino"),

    # Olavo Bilac (1865–1918)
    (("ws", "Profissão de Fé"), "Profissão de Fé", "Olavo Bilac", 1865, 1918, 1888, "Poesias", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Via Láctea", "XIII"), "Via Láctea, XIII («Ora (direis) ouvir estrelas!»)", "Olavo Bilac", 1865, 1918, 1888, "Via Láctea", "realismo_parnasianismo", "soneto"),
    (("ws", "Via Láctea", "I"), "Via Láctea, I («Talvez sonhasse, quando a vi»)", "Olavo Bilac", 1865, 1918, 1888, "Via Láctea", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Nel Mezzo Del Camin..."), "Nel Mezzo del Camin…", "Olavo Bilac", 1865, 1918, 1888, "Sarças de Fogo", "realismo_parnasianismo", "soneto"),
    (("ws", "Língua Portuguesa"), "Língua Portuguesa", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Música Brasileira"), "Música Brasileira", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Tarde (1919)A um poeta"), "A um Poeta («Longe do estéril turbilhão da rua»)", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Pátria (Olavo Bilac)"), "Pátria", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Beijo Eterno"), "Beijo Eterno", "Olavo Bilac", 1865, 1918, 1888, "Sarças de Fogo", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Dualismo"), "Dualismo", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "As Estrelas (Olavo Bilac)"), "As Estrelas", "Olavo Bilac", 1865, 1918, 1919, "Tarde", "realismo_parnasianismo", "soneto"),

    # Vicente de Carvalho (1866–1924)
    (("ws", "Rosa, rosa de amor (1902)/Olhos verdes"), "Olhos Verdes", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Rosa, rosa de amor (1902)/Manhã de sol"), "Manhã de Sol", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "lirica_amorosa"),
    (("ws", "Rosa, rosa de amor (1902)/Cahir das folhas"), "Cair das Folhas", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "elegia_meditacao"),
    (("ws", "Rosa, rosa de amor (1902)/Serenata"), "Serenata", "Vicente de Carvalho", 1866, 1924, 1902, "Rosa, Rosa de Amor", "realismo_parnasianismo", "cancao_redondilha"),

    # Francisca Júlia (1871–1920)
    (("ws", "Marmores (1895)/Musa impassivel"), "Musa Impassível", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "ode_hino"),
    (("ws", "Marmores (1895)/Os argonautas"), "Os Argonautas", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "soneto"),
    (("ws", "Marmores (1895)/Inverno"), "Inverno", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "soneto"),
    (("ws", "Marmores (1895)/A Noite"), "A Noite", "Francisca Júlia", 1871, 1920, 1895, "Mármores", "realismo_parnasianismo", "elegia_meditacao"),

    # =========================================================================
    # ERA 5: simbolismo_saudosismo (Target ~61 poems)
    # =========================================================================
    # Cruz e Sousa (1861–1898)
    (("ws", "Antífona (Cruz e Sousa)"), "Antífona", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_saudosismo", "ode_hino"),
    (("ws", "Acrobata da Dor"), "Acrobata da Dor", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_saudosismo", "soneto"),
    (("ws", "Violões Que Choram..."), "Violões que Choram", "Cruz e Sousa", 1861, 1898, 1900, "Faróis", "simbolismo_saudosismo", "cancao_redondilha"),
    (("ws", "Cárcere das almas"), "Cárcere das Almas", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "soneto"),
    (("ws", "Sorriso interior"), "Sorriso Interior", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "soneto"),
    (("ws", "Vida obscura"), "Vida Obscura", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "soneto"),
    (("ws", "Triunfo supremo"), "Triunfo Supremo", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "soneto"),
    (("ws", "Assim seja!"), "Assim Seja!", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Supremo Verbo"), "Supremo Verbo", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "ode_hino"),
    (("ws", "Cristais"), "Cristais", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_saudosismo", "lirica_amorosa"),
    (("ws", "Lésbia (Cruz e Sousa)"), "Lésbia", "Cruz e Sousa", 1861, 1898, 1893, "Broquéis", "simbolismo_saudosismo", "soneto"),
    (("ws", "Cavador do Infinito"), "Cavador do Infinito", "Cruz e Sousa", 1861, 1898, 1905, "Últimos Sonetos", "simbolismo_saudosismo", "elegia_meditacao"),

    # António Nobre (1867–1900)
    (("pg", "17193", "MEMORIA Á MINHA MÃE AO MEU PAE\n", "\n\n\n\n*Antonio*"), "Memória («Aquele que partiu no brigue Boa Nova»)", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "soneto"),
    (("pg", "17193", "*Menino e Moço*\n", "\n\n\n\n*Os Cavalleiros*"), "Menino e Moço", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "elegia_meditacao"),
    (("pg", "17193", "7\n\nÓ Virgens!\n", "\n\n8\n"), "Ó Virgens! («Ó virgens que passais, ao sol-poente»)", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "soneto"),
    (("pg", "17193", "8\n\nÁ Luz de Lua!\n", "\n\n9\n"), "À Luz da Lua!", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "lirica_amorosa"),
    (("pg", "17193", "11\n\nPoveiro\n", "\n\n12\n"), "Poveiro", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "soneto"),
    (("pg", "17193", "21\n\nPaz!\n", "\n\n22\n"), "Paz! («Cair, morrer, dormir! Que bom, Senhor!»)", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "elegia_meditacao"),
    (("pg", "17193", "*Ballada do Caixão*\n", "\n\n\n\n*Á Toa*"), "Balada do Caixão", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "cancao_redondilha"),
    (("pg", "17193", "*Enterro de Ophelia*\n", "\n\n\n\n*Ballada do Caixão*"), "Enterro de Ofélia", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "narrativo_moderno"),
    (("pg", "17193", "*Os Figos Pretos*\n", "\n\n\n\n*Febre Vermelha*"), "Os Figos Pretos", "António Nobre", 1867, 1900, 1892, "Só", "simbolismo_saudosismo", "narrativo_moderno"),

    # Camilo Pessanha (1867–1926)
    (("ws", "Incripção"), "Inscrição («Eu vi a luz em um país perdido»)", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Imagens que passaes pela retina"), "Imagens que passais pela retina", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "soneto"),
    (("ws", "Floriram por engano as rosas bravas"), "Floriram por engano as rosas bravas", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "soneto"),
    (("ws", "Quem polluiu, quem rasgou os meus lençoes de linho"), "Quem poluiu, quem rasgou os meus lençóis de linho", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Chorae arcadas"), "Violoncelo («Chorai, arcadas»)", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "cancao_redondilha"),
    (("ws", "Foi um dia de inuteis agonias"), "Foi um dia de inúteis agonias", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "soneto"),
    (("ws", "Ao longe os barcos de flores"), "Ao longe os barcos de flores", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "cancao_redondilha"),
    (("ws", "Passou o outono já, já torna o frio"), "Paisagens de Inverno («Passou o outono já»)", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Phonographo"), "Fonógrafo", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "narrativo_moderno"),
    (("ws", "Estatua"), "Estátua", "Camilo Pessanha", 1867, 1926, 1920, "Clepsidra", "simbolismo_saudosismo", "soneto"),

    # Alphonsus de Guimaraens (1870–1921)
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Ysmalia"), "Ismália", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_saudosismo", "cancao_redondilha"),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Hão de chorar por ella os cinnamomos"), "Hão de chorar por ela os cinamomos", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_saudosismo", "soneto"),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/A Cathedral"), "A Catedral", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_saudosismo", "soneto"),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Cysnes brancos"), "Cisnes Brancos", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_saudosismo", "lirica_amorosa"),
    (("ws", "Pastoral aos crentes do amor e da morte (1923)/Minh’alma é a torre de uma egreja"), "Minh’alma é a torre de uma igreja", "Alphonsus de Guimaraens", 1870, 1921, 1923, "Pastoral aos Crentes do Amor e da Morte", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Mãos de finada, aquelas mãos de neve"), "Mãos de finada, aquelas mãos de neve", "Alphonsus de Guimaraens", 1870, 1921, 1899, "Dona Mística", "simbolismo_saudosismo", "soneto"),
    (("ws", "Sempre vivi com a morte dentro da alma"), "Sempre vivi com a morte dentro da alma", "Alphonsus de Guimaraens", 1870, 1921, 1899, "Kiriale", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Pulchra ut Luna"), "Pulchra ut Luna", "Alphonsus de Guimaraens", 1870, 1921, 1899, "Septenário das Dores de Nossa Senhora", "simbolismo_saudosismo", "ode_hino"),

    # Auta de Souza (1876–1901)
    (("ws", "Horto (1910)/Ao cahir da noite"), "Ao Cair da Noite", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Horto (1910)/Supplica"), "Súplica", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_saudosismo", "ode_hino"),
    (("ws", "Horto (1910)/Agonia do coração"), "Agonia do Coração", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Horto (1910)/Na capellinha"), "Na Capelinha", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_saudosismo", "cancao_redondilha"),
    (("ws", "Horto (1910)/Natal"), "Natal", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_saudosismo", "cancao_redondilha"),
    (("ws", "Horto (1910)/A’ alma de minha mãe"), "À Alma de Minha Mãe", "Auta de Souza", 1876, 1901, 1900, "Horto", "simbolismo_saudosismo", "elegia_meditacao"),

    # Teixeira de Pascoaes (1877–1952, poems <= 1920)
    (("ws", "Marános/Canto 1"), "Marânus — Invocação", "Teixeira de Pascoaes", 1877, 1952, 1911, "Marânus", "simbolismo_saudosismo", "ode_hino"),

    # Augusto dos Anjos (1884–1914)
    (("ws", "Eu (Augusto dos Anjos, 1912)/Psychologia de um Vencido"), "Psicologia de um Vencido", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "soneto"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Versos intimos"), "Versos Íntimos", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "soneto"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/O Morcêgo"), "O Morcego", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "soneto"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Monologo de uma Sombra"), "Monólogo de uma Sombra", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Budhismo Moderno"), "Budismo Moderno", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/A Ideia"), "A Ideia", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "soneto"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/O Deus-Verme"), "O Deus-Verme", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Eterna Magua"), "Eterna Mágoa", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "elegia_meditacao"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Vandalismo"), "Vandalismo", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "soneto"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Solitario"), "Solitário", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "soneto"),
    (("ws", "Eu (Augusto dos Anjos, 1912)/Debaixo do Tamarindo"), "Debaixo do Tamarindo", "Augusto dos Anjos", 1884, 1914, 1912, "Eu", "simbolismo_saudosismo", "elegia_meditacao"),

    # Eduardo Guimaraens (1892–1928) & Ronald de Carvalho (1893–1935)
    (("pg", "23621", "_SOBRE O CYSNE DE STÉPHANE MALLARMÉ_\n", "\n\n\n\n_FOLHAS MORTAS_"), "Sobre o Cisne de Stéphane Mallarmé", "Eduardo Guimaraens", 1892, 1928, 1915, "Orpheu Nº 2", "simbolismo_saudosismo", "soneto"),
    (("pg", "23620", "*I--Sentido*\n", "\n\n*II--Legenda*"), "A Alma que Passa — Sentido", "Ronald de Carvalho", 1893, 1935, 1915, "Orpheu Nº 1", "simbolismo_saudosismo", "soneto"),
    (("pg", "23620", "*LAMPADA NOCTURNA*\n", "\n\n*TORRE IGNOTA*"), "Lâmpada Noturna", "Ronald de Carvalho", 1893, 1935, 1915, "Orpheu Nº 1", "simbolismo_saudosismo", "elegia_meditacao"),
    (("pg", "23620", "*TORRE IGNOTA*\n", "\n\n*O ELOGIO DOS REPUXOS*"), "Torre Ignota", "Ronald de Carvalho", 1893, 1935, 1915, "Orpheu Nº 1", "simbolismo_saudosismo", "soneto"),

    # =========================================================================
    # ERA 6: modernismo (Target ~60 poems)
    # =========================================================================
    # Ângelo de Lima (1872–1921)
    (("pg", "23621", "_*NINIVE*_\n", "\n\n\n\nNa Camara Longinqua"), "Nínive", "Ângelo de Lima", 1872, 1921, 1915, "Orpheu Nº 2", "modernismo", "narrativo_moderno"),
    (("pg", "23621", "Aos meus amigos d'ORPPHEU\n", "\n\n\n\n--Estes Versos Antigos"), "Edd’ora Addio… — Mia Soave!…", "Ângelo de Lima", 1872, 1921, 1915, "Orpheu Nº 2", "modernismo", "lirica_amorosa"),

    # Fernando Pessoa (1888–1935) — ONLY poems published or explicitly dated <= 1930
    (("ws", "Ó sino da minha aldeia"), "Ó sino da minha aldeia", "Fernando Pessoa", 1888, 1935, 1914, "A Renascença (Cancioneiro)", "modernismo", "cancao_redondilha"),
    (("ws", "Ela canta, pobre ceifeira"), "Ela canta, pobre ceifeira", "Fernando Pessoa", 1888, 1935, 1924, "Athena (Cancioneiro)", "modernismo", "cancao_redondilha"),
    (("ws", "Abdicação"), "Abdicação", "Fernando Pessoa", 1888, 1935, 1920, "Ressurreição (Cancioneiro)", "modernismo", "soneto"),
    (("ws", "Mar Português"), "Mar Português", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea (Mar Português)", "modernismo", "ode_hino"),
    (("ws", "O Mostrengo"), "O Mostrengo", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea (Mar Português)", "modernismo", "narrativo_moderno"),
    (("ws", "Padrão"), "Padrão", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea (Mar Português)", "modernismo", "ode_hino"),
    (("ws", "Prece (Fernando Pessoa)"), "Prece («Senhor, a noite veio e a alma é vil»)", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea (Mar Português)", "modernismo", "ode_hino"),
    (("ws", "A Ultima Nau"), "A Última Nau", "Fernando Pessoa", 1888, 1935, 1922, "Contemporânea (Mar Português)", "modernismo", "narrativo_moderno"),
    (("ws", "No plaino abandonado"), "O Menino da Sua Mãe", "Fernando Pessoa", 1888, 1935, 1926, "Contemporânea (Cancioneiro)", "modernismo", "elegia_meditacao"),
    (("pg", "23621", "*Chuva obliqua*\n\n*I*", "Illumina-se a egreja"), "Chuva Oblíqua, I", "Fernando Pessoa", 1888, 1935, 1915, "Orpheu Nº 2", "modernismo", "narrativo_moderno"),
    (("ws", "Abat-jour"), "Abat-jour", "Fernando Pessoa", 1888, 1935, 1925, "Cancioneiro (1919–1930)", "modernismo", "elegia_meditacao"),
    (("ws", "Chove. É dia de Natal"), "Chove. É dia de Natal", "Fernando Pessoa", 1888, 1935, 1926, "Poesias (1919–1930)", "modernismo", "elegia_meditacao"),

    # Alberto Caeiro (Fernando Pessoa, 1888–1935) — O Guardador de Rebanhos (written 1914, publ. Athena 1925)
    (("ws", "Eu nunca guardei rebanhos"), "O Guardador de Rebanhos, I («Eu nunca guardei rebanhos»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "narrativo_moderno"),
    (("ws", "O meu olhar é nítido como um girassol"), "O Guardador de Rebanhos, II («O meu olhar é nítido como um girassol»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "narrativo_moderno"),
    (("ws", "Da minha aldeia vejo quanto a terra"), "O Guardador de Rebanhos, VII («Da minha aldeia vejo quanto da terra»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "elegia_meditacao"),
    (("ws", "Sou um guardador de rebanhos"), "O Guardador de Rebanhos, IX («Sou um guardador de rebanhos»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "narrativo_moderno"),
    (("ws", "Olá, guardador de rebanhos"), "O Guardador de Rebanhos, X («Olá, guardador de rebanhos»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "narrativo_moderno"),
    (("ws", "Acho tão natural que não se pense"), "O Guardador de Rebanhos, XIV («Não me importo com as rimas»)", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos (Athena)", "modernismo", "narrativo_moderno"),
    (("ws", "A espantosa realidade das cousas"), "A espantosa realidade das cousas", "Alberto Caeiro", 1888, 1935, 1925, "Poemas Inconjuntos (Athena)", "modernismo", "elegia_meditacao"),
    (("ws", "Se eu morrer novo"), "Se eu morrer novo", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos", "modernismo", "elegia_meditacao"),
    (("ws", "Quando vier a Primavera"), "Quando vier a Primavera", "Alberto Caeiro", 1888, 1935, 1925, "O Guardador de Rebanhos", "modernismo", "elegia_meditacao"),

    # Ricardo Reis (Fernando Pessoa, 1888–1935) — Odes (1914–1924, publ. Athena Oct 1924)
    (("ws", "Mestre, são plácidas"), "Mestre, são plácidas", "Ricardo Reis", 1888, 1935, 1914, "Odes", "modernismo", "ode_hino"),
    (("ws", "As rosas amo dos jardins de Adónis"), "As rosas amo dos jardins de Adónis", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino"),
    (("ws", "Vem sentar-te comigo, Lídia, à beira do rio"), "Vem sentar-te comigo, Lídia, à beira do rio", "Ricardo Reis", 1888, 1935, 1914, "Odes", "modernismo", "lirica_amorosa"),
    (("ws", "Seguro assento na coluna firme"), "Seguro assento na coluna firme", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino"),
    (("ws", "Segue o teu destino"), "Segue o teu destino", "Ricardo Reis", 1888, 1935, 1916, "Odes", "modernismo", "ode_hino"),
    (("ws", "Coroai-me de rosas"), "Coroai-me de rosas", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino"),
    (("ws", "Não só quem nos odeia ou nos inveja"), "Não só quem nos odeia ou nos inveja", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "ode_hino"),
    (("ws", "Como se cada beijo"), "Como se cada beijo", "Ricardo Reis", 1888, 1935, 1924, "Odes, Livro Primeiro (Athena)", "modernismo", "lirica_amorosa"),

    # Álvaro de Campos (Fernando Pessoa, 1888–1935) — poems published/dated <= 1930
    (("ws", "Aniversário"), "Aniversário", "Álvaro de Campos", 1888, 1935, 1930, "Presença (1929–1930)", "modernismo", "narrativo_moderno"),
    (("ws", "Lisbon Revisited (1923)"), "Lisbon Revisited (1923)", "Álvaro de Campos", 1888, 1935, 1923, "Contemporânea", "modernismo", "narrativo_moderno"),
    (("ws", "Lisbon Revisited (1926)"), "Lisbon Revisited (1926)", "Álvaro de Campos", 1888, 1935, 1926, "Contemporânea", "modernismo", "narrativo_moderno"),
    (("ws", "Soneto Já Antigo"), "Soneto Já Antigo («Olha, Daisy»)", "Álvaro de Campos", 1888, 1935, 1924, "Athena", "modernismo", "soneto"),
    (("ws", "Ah, um Soneto..."), "Ah, um Soneto… («Meu coração é um almirante louco»)", "Álvaro de Campos", 1888, 1935, 1928, "Poesias", "modernismo", "soneto"),
    (("ws", "Apontamento"), "Apontamento («A minha alma partiu-se como um vaso vazio»)", "Álvaro de Campos", 1888, 1935, 1929, "Presença", "modernismo", "narrativo_moderno"),
    (("ws", "Se te Queres"), "Se te queres matar, por que não te queres matar?", "Álvaro de Campos", 1888, 1935, 1926, "Contemporânea", "modernismo", "elegia_meditacao"),
    (("ws", "O Binômio de Newton"), "O Binómio de Newton", "Álvaro de Campos", 1888, 1935, 1928, "Poesias", "modernismo", "elegia_meditacao"),
    (("ws", "Acordar"), "Acordar da Cidade de Lisboa", "Álvaro de Campos", 1888, 1935, 1923, "Poesias", "modernismo", "narrativo_moderno"),

    # Mário de Sá-Carneiro (1890–1916)
    (("ws", "Partida"), "Partida", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "ode_hino"),
    (("ws", "Dispersão (poema)"), "Dispersão", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia_meditacao"),
    (("pg", "21799", "VIII--Quasi\n\n\n\n\nQUASI\n", "\n\n\n\nIX--Como eu"), "Quase", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia_meditacao"),
    (("ws", "Estátua Falsa"), "Estátua Falsa", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia_meditacao"),
    (("ws", "Alcool"), "Álcool", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "elegia_meditacao"),
    (("pg", "21799", "XII--A Queda", "_Paris 1913"), "A Queda", "Mário de Sá-Carneiro", 1890, 1916, 1914, "Dispersão", "modernismo", "narrativo_moderno"),
    (("pg", "23620", "*TACITURNO*\n", "\n\n\n*SALOMÉ*"), "Taciturno", "Mário de Sá-Carneiro", 1890, 1916, 1915, "Indícios de Oiro (Orpheu Nº 1)", "modernismo", "elegia_meditacao"),
    (("pg", "23620", "*SALOMÉ*\n", "\n\n\n*CERTA VOZ"), "Salomé", "Mário de Sá-Carneiro", 1890, 1916, 1915, "Indícios de Oiro (Orpheu Nº 1)", "modernismo", "soneto"),
    (("pg", "23620", "*NOSSA SENHORA DE PARIS*\n", "\n\n\n*16*"), "Nossa Senhora de Paris", "Mário de Sá-Carneiro", 1890, 1916, 1915, "Indícios de Oiro (Orpheu Nº 1)", "modernismo", "narrativo_moderno"),

    # Florbela Espanca (1894–1930)
    (("ws", "Eu (Livro das Mágoas)"), "Eu («Eu sou a que no mundo anda perdida»)", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto"),
    (("ws", "Vaidade"), "Vaidade («Sonho que sou a Poetisa eleita»)", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto"),
    (("ws", "Lágrimas Ocultas"), "Lágrimas Ocultas", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto"),
    (("ws", "A Maior Tortura"), "A Maior Tortura", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "soneto"),
    (("ws", "Amiga"), "Amiga", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "lirica_amorosa"),
    (("ws", "Castelã da Tristeza"), "Castelã da Tristeza", "Florbela Espanca", 1894, 1930, 1919, "Livro de Mágoas", "modernismo", "elegia_meditacao"),
    (("ws", '"Sóror Saudade"'), "Sóror Saudade", "Florbela Espanca", 1894, 1930, 1923, "Livro de Sóror Saudade", "modernismo", "soneto"),
    (("ws", "Fanatismo"), "Fanatismo («Minh’alma, de sonhar-te, anda perdida»)", "Florbela Espanca", 1894, 1930, 1923, "Livro de Sóror Saudade", "modernismo", "lirica_amorosa"),
    (("ws", "Fumo"), "Fumo", "Florbela Espanca", 1894, 1930, 1923, "Livro de Sóror Saudade", "modernismo", "elegia_meditacao"),
    (("ws", "Horas Rubras"), "Horas Rubras", "Florbela Espanca", 1894, 1930, 1923, "Livro de Sóror Saudade", "modernismo", "lirica_amorosa"),
    (("ws", "Princesa Desalento"), "Princesa Desalento", "Florbela Espanca", 1894, 1930, 1923, "Livro de Sóror Saudade", "modernismo", "soneto"),
    (("ws", "Caravelas"), "Caravelas", "Florbela Espanca", 1894, 1930, 1923, "Livro de Sóror Saudade", "modernismo", "ode_hino"),

    # Mário de Andrade (1893–1945) — poems published 1917–1926
    (("ws", "Ha uma Gota de Sangue em Cada Poema/Primavera"), "Primavera", "Mário de Andrade", 1893, 1945, 1917, "Há uma Gota de Sangue em Cada Poema", "modernismo", "ode_hino"),
    (("ws", "A Revista/Ano 1/Número 3/Sambinha"), "Sambinha", "Mário de Andrade", 1893, 1945, 1925, "A Revista (Clã do Jabuti)", "modernismo", "cancao_redondilha"),
    (("ws", "Losango Cáqui/I"), "Losango Cáqui, I", "Mário de Andrade", 1893, 1945, 1926, "Losango Cáqui", "modernismo", "narrativo_moderno"),
    (("ws", "Losango Cáqui/II"), "Losango Cáqui, II", "Mário de Andrade", 1893, 1945, 1926, "Losango Cáqui", "modernismo", "narrativo_moderno"),
    (("ws", "Losango Cáqui/III"), "Losango Cáqui, III", "Mário de Andrade", 1893, 1945, 1926, "Losango Cáqui", "modernismo", "narrativo_moderno"),
    (("ws", "Losango Cáqui/V"), "Losango Cáqui, V", "Mário de Andrade", 1893, 1945, 1926, "Losango Cáqui", "modernismo", "narrativo_moderno"),

    # Oswald de Andrade (1890–1954) — Pau-Brasil (1925)
    (("pg", "79326", "=Pronominaes=", "=Bibliotheca Nacional="), "Pronominais", "Oswald de Andrade", 1890, 1954, 1925, "Pau-Brasil", "modernismo", "narrativo_moderno"),
    (("pg", "79326", "=Canto do regresso a Patria=", "=Tarde de partida="), "Canto de Regresso à Pátria", "Oswald de Andrade", 1890, 1954, 1925, "Pau-Brasil", "modernismo", "cancao_redondilha"),
    (("pg", "79326", "=Vicio na fala=", "PRINCIPE DOM PEDRO"), "Vício na Fala", "Oswald de Andrade", 1890, 1954, 1925, "Pau-Brasil", "modernismo", "cancao_redondilha"),
    (("pg", "79326", "=Relicario=", "=Senhor feudal="), "Relicário", "Oswald de Andrade", 1890, 1954, 1925, "Pau-Brasil", "modernismo", "cancao_redondilha"),
    (("pg", "79326", "=Atelier=", "=Musica de manivella="), "Atelier", "Oswald de Andrade", 1890, 1954, 1925, "Pau-Brasil", "modernismo", "lirica_amorosa"),
    (("pg", "79326", "=Pobre alimaria=", "=Jardim da Luz="), "Pobre Alimária", "Oswald de Andrade", 1890, 1954, 1925, "Pau-Brasil", "modernismo", "narrativo_moderno"),
]


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\W_]+", "", s)


def main():
    print(f"Total curated candidates in manifest: {len(CANDIDATES)}")
    # Batch-fetch all ws wikitexts in chunks of 45 first!
    ws_pages = [c[0][1] for c in CANDIDATES if c[0][0] == "ws"]
    print(f"Batch-fetching wikitext for {len(set(ws_pages))} unique pt.wikisource pages...")
    wt_map = pt_ws.batch_wikitext(ws_pages)
    print(f"Got wikitext for {len(wt_map)} pages.")

    valid = []
    rejected = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()

    for idx, (spec, title, author, birth, death, year, collection, era, style) in enumerate(CANDIDATES, 1):
        kind = spec[0]
        text = None
        src_url = ""
        if kind == "ws":
            page = spec[1]
            sec = spec[2] if len(spec) > 2 else None
            wt = wt_map.get(page)
            # Build expected author token check
            last_tok = author.split()[-1]
            exp_tok = f"{last_tok}|Pessoa" if author in ("Alberto Caeiro", "Ricardo Reis", "Álvaro de Campos") else last_tok
            if page not in wt_map:
                rejected.append((author, title, f"missing ws page '{page}'"))
                continue
            text = ex.extract_from_wikitext_or_html(page, wt, title=title, section=sec, expected_author_substr=exp_tok)
            src_url = f"https://pt.wikisource.org/wiki/{page.replace(' ', '_')}"
        elif kind == "pg":
            _, gid, s_anc, e_anc = spec
            text = ex.extract_gutenberg_slice(gid, s_anc, e_anc, title=title)
            src_url = f"https://www.gutenberg.org/ebooks/{gid}"
        elif kind == "pg_gv":
            _, gid, s_anc, e_anc = spec
            raw = ex.extract_gutenberg_slice(gid, s_anc, e_anc, title=title)
            text = clean_vicente_play_song(raw) if raw else None
            src_url = f"https://www.gutenberg.org/ebooks/{gid}"

        if not text:
            rejected.append((author, title, "empty/failed extraction"))
            continue

        lines = [ln for ln in text.split("\n") if ln.strip()]
        if len(lines) < 6 or len(lines) > 120:
            rejected.append((author, title, f"line count {len(lines)} outside [6, 120]"))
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
        if ta_k in seen_ta:
            rejected.append((author, title, "duplicate (author, title)"))
            continue
        if t_k in seen_text:
            rejected.append((author, title, "duplicate full text"))
            continue
        if len(o_k) >= 30 and o_k in seen_open:
            rejected.append((author, title, "duplicate opening"))
            continue

        seen_ta.add(ta_k)
        seen_text.add(t_k)
        seen_open.add(o_k)

        valid.append({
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
        })

    out_file = PT_DIR / "pool_pt.json"
    out_file.write_text(json.dumps(valid, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nVALID POEMS: {len(valid)} | REJECTED: {len(rejected)}")
    for a, t, reason in rejected:
        print(f"  [REJECT] {a} — {t}: {reason}")

    print("\nBy era:", dict(Counter(p["era"] for p in valid)))
    print("By style:", dict(Counter(p["style"] for p in valid)))
    print("Distinct poets:", len(Counter(p["author"] for p in valid)))
    print("Top poets:", Counter(p["author"] for p in valid).most_common(12))


if __name__ == "__main__":
    main()
