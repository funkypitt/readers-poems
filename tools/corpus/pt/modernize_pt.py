#!/usr/bin/env python3
"""
Book-grade philological cleaner and orthography moderniser for the Portuguese (pt) anthology.
- Enforces post-AO90 European Portuguese (PT-PT) for Portuguese, Angolan, and São Toméan poets.
- Enforces post-AO90 Brazilian Portuguese (PT-BR) for Brazilian poets.
- Modernises 16th–early-20th-century orthography verified against /usr/share/dict/portuguese
  and /usr/share/dict/brazilian while preserving metric elisions (minh’alma, d’alma, co’a, p’ra, esprito).
- Strips editorial paratext (dedications, epigraphs, Mote/Glosa/Voltas rubrics, wiki ':' markup,
  Gutenberg markers, dotted separators, continuation guillemets, place/date footers).
"""

import re
import unicodedata
from collections import defaultdict
from pathlib import Path

# Explicit national orthographic standard for every poet in the Lusophone canon:
# "PT" = Portugal, Angola, São Tomé e Príncipe
# "BR" = Brazil
POET_NORM: dict[str, str] = {
    # Trovadorismo (Galician-Portuguese medieval lyric — preserved in cached PD edition spelling)
    "Dom Dinis": "PT",
    "Martim Codax": "PT",
    "Nuno Fernandes Torneol": "PT",
    "Airas Nunes": "PT",
    "Mendinho": "PT",
    # Renaissance & Mannerism (Portugal)
    "João Roiz de Castelo Branco": "PT",
    "Gil Vicente": "PT",
    "Bernardim Ribeiro": "PT",
    "D. Francisco de Portugal": "PT",
    "Cristóvão Falcão": "PT",
    "Francisco de Sá de Miranda": "PT",
    "António Ferreira": "PT",
    "Pedro de Andrade Caminha": "PT",
    "D. Manuel de Portugal": "PT",
    "Francisco de Sá de Meneses": "PT",
    "Diogo Bernardes": "PT",
    "Luís de Camões": "PT",
    "Francisco Rodrigues Lobo": "PT",
    # Baroque & Arcadism (Portugal & Brazil)
    "D. Francisco Manuel de Melo": "PT",
    "Fernão Correia de Lacerda": "PT",
    "Soror Violante do Céu": "PT",
    "Gregório de Matos": "BR",
    "Manuel Botelho de Oliveira": "BR",
    "Pedro António Correia Garção": "PT",
    "Cláudio Manuel da Costa": "BR",
    "Alvarenga Peixoto": "BR",
    "Tomás António Gonzaga": "BR",
    "Nicolau Tolentino": "PT",
    "Marquesa de Alorna": "PT",
    "Manuel Maria Barbosa du Bocage": "PT",
    # Romanticism (Portugal, Brazil, Angola)
    "Almeida Garrett": "PT",
    "Alexandre Herculano": "PT",
    "João de Lemos": "PT",
    "Gonçalves Dias": "BR",
    "Maria Firmina dos Reis": "BR",
    "Bernardo Guimarães": "BR",
    "Laurindo Rabelo": "BR",
    "Soares de Passos": "PT",
    "Raimundo de Bulhão Pato": "PT",
    "José da Silva Maia Ferreira": "PT",  # Luanda, Angola (1827–1881)
    "Luís Gama": "BR",
    "Álvares de Azevedo": "BR",
    "Junqueira Freire": "BR",
    "Sousândrade": "BR",
    "Franklin Dória": "BR",
    "Bettencourt Sampaio": "BR",
    "Joaquim Serra": "BR",
    "Júlio Dinis": "PT",
    "Casimiro de Abreu": "BR",
    "Tobias Barreto": "BR",
    "Fagundes Varela": "BR",
    "José Simões Dias": "PT",
    "Castro Alves": "BR",
    "Narcisa Amália": "BR",
    "Lúcio de Mendonça": "BR",
    # Realism & Parnassianism (Portugal, Brazil, São Tomé)
    "João de Deus": "PT",
    "Machado de Assis": "BR",
    "Antero de Quental": "PT",
    "Maria Amália Vaz de Carvalho": "PT",
    "Luís Guimarães Júnior": "BR",
    "Adelino Fontoura": "BR",
    "Gonçalves Crespo": "PT",
    "Gomes Leal": "PT",
    "Guerra Junqueiro": "PT",
    "Cesário Verde": "PT",
    "Alberto de Oliveira": "BR",
    "Raimundo Correia": "BR",
    "António Feijó": "PT",
    "Caetano da Costa Alegre": "PT",  # São Tomé (1864–1890)
    "Olavo Bilac": "BR",
    "Vicente de Carvalho": "BR",
    "Emílio de Menezes": "BR",
    "Francisca Júlia": "BR",
    # Symbolism & Decadentism (Portugal & Brazil)
    "Cruz e Sousa": "BR",
    "António Nobre": "PT",
    "Camilo Pessanha": "PT",
    "Eugénio de Castro": "PT",
    "Alphonsus de Guimaraens": "BR",
    "Auta de Souza": "BR",
    "Augusto dos Anjos": "BR",
    "Eduardo Guimaraens": "BR",
    "Ronald de Carvalho": "BR",
    "Raul de Leoni": "BR",
    # Modernism (Portugal & Brazil)
    "Ângelo de Lima": "PT",
    "Fernando Pessoa": "PT",
    "Alberto Caeiro": "PT",
    "Ricardo Reis": "PT",
    "Álvaro de Campos": "PT",
    "Mário de Sá-Carneiro": "PT",
    "Florbela Espanca": "PT",
    "Mário de Andrade": "BR",
}


def _skeleton(s: str) -> str:
    """Strip vowel diacritics while preserving ç."""
    out = []
    for ch in s:
        if ch in "çÇ":
            out.append("ç")
        else:
            d = unicodedata.normalize("NFD", ch)
            out.append("".join(c for c in d if unicodedata.category(c) != "Mn").lower())
    return "".join(out)


def _normalize_br_ao90(w: str) -> str:
    """Normalize pre-2009 Brazilian dictionary forms to current AO90 PT-BR."""
    w = w.replace("ü", "u").replace("Ü", "U")
    w = re.sub(r"ôo(s?)$", r"oo\1", w)
    w = re.sub(r"êem$", "eem", w)
    # Open diphthongs in paroxytones (idéia -> ideia, heróico -> heroico, jibóia -> jiboia)
    if len(w) >= 5 and not w.endswith(("éia", "éias")) or w.endswith(("idéia", "idéias", "assembléia", "epopéia", "epopéias", "odisséia", "platéia", "alcatéia", "colméia", "aléia", "aléias", "dulcinéia", "européia", "hebréia", "plebéia", "sereia")):
        pass
    w = re.sub(r"(.+)éia(s?)$", r"\1eia\2", w)
    w = re.sub(r"(.+)óico(s?)$", r"\1oico\2", w)
    w = re.sub(r"(.+)óica(s?)$", r"\1oica\2", w)
    w = re.sub(r"(.+)óide(s?)$", r"\1oide\2", w)
    if w in ("pára", "pêlo", "pêlos", "pólo", "pólos", "pêra"):
        w = {"pára": "para", "pêlo": "pelo", "pêlos": "pelos", "pólo": "polo", "pólos": "polos", "pêra": "pera"}[w]
    return w


def _load_dicts():
    pt_set: set[str] = set()
    pt_all: set[str] = set()
    for raw in Path("/usr/share/dict/portuguese").read_text(encoding="utf-8").splitlines():
        w = raw.strip()
        if not w:
            continue
        pt_all.add(w.lower())
        if not w[0].isupper():
            pt_set.add(w.lower())

    br_set: set[str] = set()
    br_all: set[str] = set()
    for raw in Path("/usr/share/dict/brazilian").read_text(encoding="utf-8").splitlines():
        w = raw.strip()
        if not w:
            continue
        wn = _normalize_br_ao90(w.lower())
        br_all.add(wn)
        if not w[0].isupper():
            br_set.add(wn)

    # Supplement valid modern literary/poetic words absent from basic spellcheck lists
    literary_common = {
        "sutilmente", "cetro", "cetros", "ceptro", "ceptros", "aléia", "aléias", "aleia", "aleias",
        "giolhos", "giôlhos", "mançana", "mançanas", "rutilos", "mi", "masto",
        "water-proof", "petit-pavé", "rendez-vous", "majoration", "temporaire", "armenoville",
        "champanhações", "alcantilações", "aplaudires", "tripinga", "tustune", "ragazzini",
        "fieramosca", "curul", "ya", "snr", "tambéns",
        "esquálida", "esquálido", "esquálidas", "esquálidos",
        "dulio", "dulia", "dulios", "dulias", "dúlio", "dúlia", "dúlios", "dúlias",
        "pegureiro", "inexperto", "prudentaço", "chiton", "satirizaras", "poetizaras", "falaras",
        "manitô", "manitôs", "boré", "arasoia",
        "bogari", "jatir", "tupã", "tupi", "tupis", "piaga", "tacape", "maracá",
        "urucungo", "candimba", "caiumbas", "caiumba", "galfarros", "galfarro",
        "papa-ceia", "poracé", "xiba", "jongo", "baobá", "guarás", "guaraz",
        "poleá", "nairas", "naira", "etíopes", "etíope", "indostão", "cachemira",
        "visnu", "aloé", "cardamomo", "hemistíquio", "hemistíquios",
        "volúpico", "volúpicos", "volúpica", "volúpicas", "tantálico", "tantálicos",
        "diafaneidade", "diafaneidades", "triunfamento", "triunfamentos",
        "caçoilas", "caçoila", "éolos", "éolo",
        "alampadário", "alampadários", "sororal", "sororais", "arlequinal", "arlequinais",
        "pauliceia", "sapiroquentas", "sapiroquenta", "ítalo-brasileira", "áfrico-brasileira",
        "costureirinhas", "costureirinha", "friozinho", "sombrais", "cainçalha",
        "uiara", "dlorom", "cantabona", "subalar", "correntia", "gavroche",
        "clown", "trotar", "landau", "trottoir", "coterie", "blague", "réclame", "boy", "cam",
        "trintanário", "soabre", "esfrolando", "afla", "aflar", "cícia", "clícia",
        "eterizo", "eterizar", "intermitentemente", "relógios", "estátuas",
        "esprito", "espritual", "espritos", "imigo", "imiga", "imigos", "imigas",
        "desaventura", "soía", "tresvaliando", "avergonho", "mudaves", "asinha",
        "sostinha", "sostida", "beatilha", "soqueixada", "fraldilha", "pucarinho",
        "benguelinha", "alvinitente", "sacrossanto", "sacrossanta", "toutinegra",
        "selvática", "selvático", "acetinada", "acetinado",
        "aspeito", "lájea", "lájeas", "simiesco", "fôri", "intieiro", "sinhora",
        "poveirinhos", "pongos", "cousa", "cousas", "inda", "oiro", "doirado", "doira",
        "doudo", "doudas", "doudeja", "endoudecido", "noute", "soidão", "soidões",
        "férvido", "férvidos", "férvida", "férvidas", "fúlgido", "fúlgidos", "fúlgida", "fúlgidas",
        "púrpuro", "láurea", "perdões", "ludíbrio", "falaz", "minaz", "suez", "páris",
    }
    pt_set |= literary_common
    br_set |= literary_common
    pt_all |= literary_common
    br_all |= literary_common
    # «Teos» (Anacreon's city) is valid only capitalised; lowercase «teos» is the old spelling of «teus»
    pt_all.add("teos")
    br_all.add("teos")
    pt_set |= {"vergóntea", "noctâmbula", "noctâmbulo", "epigénesis"}
    pt_all |= {"vergóntea", "noctâmbula", "noctâmbulo", "epigénesis"}
    br_set |= {"vergôntea", "notâmbula", "notâmbulo", "epigênesis"}
    br_all |= {"vergôntea", "notâmbula", "notâmbulo", "epigênesis"}
    br_set.discard("noctâmbula")
    br_set.discard("noctâmbulo")
    br_all.discard("noctâmbula")
    br_all.discard("noctâmbulo")

    # Remove pre-AO90 or cross-norm leaks from each target set
    for br_only in ("gênio", "gênios", "demônio", "demônios", "tênue", "tênues", "sutil", "sutis", "sutilmente",
                    "úmido", "úmida", "úmidos", "úmidas", "umedece", "umedecer", "umidade", "conosco",
                    "trêmulo", "trêmula", "trêmulos", "trêmulas", "efêmero", "efêmera", "efêmeros", "efêmeras",
                    "ingênuo", "ingênua", "ingênuos", "ingênuas", "vênus", "adônis", "milênio", "milênios",
                    "matrimônio", "patrimônio", "antônio", "anônimo", "anônima", "fenômeno", "fenômenos",
                    "harmônico", "harmônica", "irônico", "irônica", "boêmio", "boêmia"):
        pt_set.discard(br_only)

    for pt_only in ("génio", "génios", "demónio", "demónios", "ténue", "ténues", "subtil", "subtis", "subtilmente",
                    "húmido", "húmida", "húmidos", "húmidas", "humedece", "humedecer", "humidade", "connosco",
                    "trémulo", "trémula", "trémulos", "trémulas", "efémero", "efémera", "efémeros", "efémeras",
                    "ingénuo", "ingénua", "ingénuos", "ingénuas", "vénus", "adónis", "milénio", "milénios",
                    "matrimónio", "património", "antónio", "anónimo", "anónima", "fenómeno", "fenómenos",
                    "harmónico", "harmónica", "irónico", "irónica", "boémio", "boémia", "ceptro", "ceptros"):
        br_set.discard(pt_only)

    pt_skel = defaultdict(set)
    for w in pt_set:
        pt_skel[_skeleton(w)].add(w)
    br_skel = defaultdict(set)
    for w in br_set:
        br_skel[_skeleton(w)].add(w)

    return pt_set, br_set, pt_all, br_all, pt_skel, br_skel


PT_SET, BR_SET, PT_ALL, BR_ALL, PT_SKEL, BR_SKEL = _load_dicts()

# High-confidence universal archaic -> modern Portuguese word map (shared across PT-PT and PT-BR)
EXACT_COMMON_MAP: dict[str, str] = {
    # Articles, pronouns, demonstratives, conjunctions, adverbs
    "hum": "um", "hũa": "uma", "hua": "uma", "ũa": "uma", "ua": "uma",
    "huma": "uma", "huns": "uns", "humas": "umas", "nenhũa": "nenhuma", "algũa": "alguma",
    "he": "é", "nam": "não", "nom": "não", "tam": "tão", "quam": "quão", "sam": "são", "saum": "são",
    "elle": "ele", "ella": "ela", "elles": "eles", "ellas": "elas",
    "aquelle": "aquele", "aquella": "aquela", "aquelles": "aqueles", "aquellas": "aquelas", "aquillo": "aquilo",
    "delle": "dele", "della": "dela", "delles": "deles", "dellas": "delas",
    "nelle": "nele", "nella": "nela", "nelles": "neles", "nellas": "nelas",
    "daquelle": "daquele", "daquella": "daquela", "daquelles": "daqueles", "daquellas": "daquelas", "daquillo": "daquilo",
    "naquelle": "naquele", "naquella": "naquela", "naquelles": "naqueles", "naquellas": "naquelas", "naquillo": "naquilo",
    "meo": "meu", "meos": "meus", "teo": "teu", "seo": "seu", "seos": "seus",
    "emquanto": "enquanto", "emfim": "enfim", "emtanto": "entanto",
    "comtigo": "contigo", "commigo": "comigo", "comvosco": "convosco",
    "comiguo": "comigo", "comyguo": "comigo", "mym": "mim", "fym": "fim", "syguo": "sigo",
    "traguo": "trago", "perygo": "perigo", "desavym": "desavim", "tevesse": "tivesse",
    "fugya": "fugia", "fugyrya": "fugiria", "podesse": "pudesse", "podera": "pudera",
    "aguora": "agora", "cuydado": "cuidado", "cuydar": "cuidar", "asygura": "assegura",
    "assy": "assim", "estaa": "está", "daa": "dá", "vaa": "vá", "jaa": "já",
    "rremedio": "remédio", "rrepartido": "repartido", "tomarey": "tomarei",
    "yrey": "irei", "vyvirey": "viverei", "vyver": "viver", "fogir": "fugir",
    "çerta": "certa", "estremos": "extremos", "estremo": "extremo",
    "corrydo": "corrido", "desacorrydo": "desacorrido", "descanssos": "descansos", "canssado": "cansado",
    "postoque": "posto que", "hasde": "hás de", "hade": "há de",
    "quasi": "quase", "quazi": "quase", "siquer": "sequer",
    "tambem": "também", "alguem": "alguém", "ninguem": "ninguém",
    "alem": "além", "àlem": "além", "aquem": "aquém", "àquem": "aquém", "àmanhã": "amanhã",
    "alli": "ali", "ahi": "aí", "aquí": "aqui", "hontem": "ontem",
    "amanhan": "amanhã", "manhan": "manhã", "manhans": "manhãs",
    "irman": "irmã", "irmans": "irmãs", "louçan": "louçã", "afan": "afã",
    "van": "vã", "vans": "vãs", "vãa": "vã", "vãas": "vãs", "chan": "chã",
    "christan": "cristã", "cristan": "cristã", "christã": "cristã",
    "christão": "cristão", "christãos": "cristãos",
    "bençam": "bênção", "benção": "bênção", "bençãos": "bênçãos",
    "orpham": "órfã", "orphã": "órfã", "orphão": "órfão",
    "trez": "três", "tres": "três",
    # Nouns, adjectives, verbs with archaic spelling or missing/obsolete accents
    "deos": "Deus", "deoses": "deuses",
    "céo": "céu", "céos": "céus", "ceo": "céu", "ceos": "céus",
    "véo": "véu", "véos": "véus", "veo": "véu", "veos": "véus",
    "réo": "réu", "réos": "réus", "chapéo": "chapéu", "troféo": "troféu", "troféos": "troféus",
    "orpheo": "Orfeu", "orfèo": "Orfeu", "sichéo": "Siqueu", "enéas": "Eneias",
    "máo": "mau", "máos": "maus", "mao": "mau", "páo": "pau", "páos": "paus",
    "deo": "deu", "vio": "viu", "ouvio": "ouviu", "sentio": "sentiu", "partio": "partiu",
    "cahio": "caiu", "sahio": "saiu", "surgio": "surgiu", "influio": "influiu", "abrio": "abriu",
    "ferio": "feriu", "vestio": "vestiu", "pedio": "pediu", "seguio": "seguiu", "fugío": "fugiu",
    "pae": "pai", "paes": "pais", "mãi": "mãe", "mãis": "mães",
    "vae": "vai", "sae": "sai", "sáe": "sai", "cae": "cai", "cahe": "cai", "trae": "trai", "trahe": "trai",
    "vaes": "vais", "saes": "sais", "caes": "cais",
    "azues": "azuis", "paúes": "pauis", "paues": "pauis",
    "taes": "tais", "quaes": "quais", "mortaes": "mortais", "immortaes": "imortais",
    "reaes": "reais", "leaes": "leais", "fieis": "fiéis", "infieis": "infiéis", "crueis": "cruéis",
    "anneis": "anéis", "coraes": "corais", "iguales": "iguais", "eguaes": "iguais", "egual": "igual",
    "ideaes": "ideais", "divinaes": "divinais", "virginaes": "virginais", "infernaes": "infernais",
    "triumphaes": "triunfais", "occidentaes": "ocidentais", "orientaes": "orientais",
    "musicaes": "musicais", "vesperaes": "vesperais", "ogivaes": "ogivais", "filiaes": "filiais",
    "sensuaes": "sensuais", "espirituaes": "espirituais", "sororaes": "sororais",
    "laranjaes": "laranjais", "salgueiraes": "salgueirais", "coqueiraes": "coqueirais",
    "juncaes": "juncais", "trigaes": "trigais", "pombaes": "pombais", "cristaes": "cristais",
    "aza": "asa", "azas": "asas", "braza": "brasa", "brazas": "brasas",
    "agonisando": "agonizando", "agonisar": "agonizar",
    "thalia": "Talia", "bayona": "Baiona", "christandade": "cristandade",
    "egualar": "igualar", "eguala": "iguala", "pegaso": "Pégaso",
    "vicio": "vício", "vicios": "vícios",
    "falláras": "falaras", "satyrisáras": "satirizaras", "poetisáras": "poetizaras",
    "fôras": "foras", "receiosos": "receosos", "sizudos": "sisudos", "sizudo": "sisudo",
    "abrazado": "abrasado", "abrazador": "abrasador", "abrazára": "abrasara",
    "pezar": "pesar", "pezares": "pesares", "pezado": "pesado", "pezo": "peso", "péza": "pesa",
    "pizar": "pisar", "pizes": "pises", "deslisa": "desliza", "deslisava": "deslizava",
    "matisando": "matizando", "matisa": "matiza", "humanisou": "humanizou", "aromatisa-me": "aromatiza-me",
    "pozeram": "puseram", "poseram": "puseram", "poz": "pôs", "puz": "pus", "puz-me": "pus-me", "pos": "pôs",
    "poz-se": "pôs-se", "pos-se": "pôs-se", "compôr": "compor", "compôr-me": "compor-me",
    "quiz": "quis", "quizer": "quiser", "quizera": "quisera", "quizesse": "quisesse", "quizeres": "quiseres",
    "fôra": "fora", "fôr": "for", "fôreis": "fôreis",
    "côr": "cor", "côres": "cores", "dôr": "dor", "dôres": "dores", "dór": "dor",
    "flôr": "flor", "flôres": "flores", "amôr": "amor", "amôres": "amores", "amóres": "amores",
    "alvôr": "alvor", "primôr": "primor", "amargôr": "amargor", "redór": "redor",
    "fórma": "forma", "fórmas": "formas", "fôrça": "força", "fôrças": "forças",
    "pôrto": "porto", "môrto": "morto", "gôsto": "gosto", "rôsto": "rosto", "rôxa": "roxa", "roixa": "roxa",
    "sôbre": "sobre", "tôda": "toda", "tôdas": "todas", "dôce": "doce", "côro": "coro", "côlmo": "colmo",
    "êsse": "esse", "êste": "este", "nêste": "neste", "êles": "eles", "êlo": "elo", "fêz": "fez", "vêz": "vez",
    "sózinhos": "sozinhos", "ráio": "raio", "essos": "esses",
    "mêdo": "medo", "sêde": "sede", "pêna": "pena", "bôca": "boca", "sôltos": "soltos",
    "póde": "pode", "pódem": "podem", "pódes": "podes", "sól": "sol", "sóes": "sóis", "soes": "sóis",
    "ár": "ar", "sólo": "solo", "córte": "corte", "rôa": "roa", "esbrôa": "esbroa",
    "lagôa": "lagoa", "corôa": "coroa", "vôo": "voo", "prôas": "proas", "garôas": "garoas", "garôa": "garoa",
    "págão": "pagam", "derramão": "derramam", "chórão": "choram",
    "entôa": "entoa", "entôe": "entoe", "rebôa": "reboa", "rebôão": "reboam", "vôão": "voam", "escôão": "escoam",
    "sôa": "soa", "soão": "soam", "girão": "giram", "principião": "principiam", "espalhavão": "espalhavam",
    "fallão": "falam", "gerão": "geram", "estimão": "estimam", "vinhão": "vinham", "levão-me": "levam-me",
    "mudão-se": "mudam-se", "ficão": "ficam", "formárão": "formaram", "puderão": "puderam",
    "conjurárão": "conjuraram", "sobejárão": "sobejaram", "havião": "haviam",
    "accrescentão": "acrescentam", "gostão": "gostam", "cantão": "cantam",
    "bocca": "boca", "boccas": "bocas", "secco": "seco", "secca": "seca", "seccos": "secos", "seccas": "secas", "seccar": "secar",
    "peccado": "pecado", "peccados": "pecados", "accende": "acende", "accesos": "acesos", "acceza": "acesa",
    "accórda": "acorda", "accórdo": "acordo", "accordareis": "acordareis", "soccorro": "socorro",
    "occulta": "oculta", "occulto": "oculto", "occultou": "ocultou", "occultaes": "ocultais", "occultas": "ocultas",
    "occupação": "ocupação", "accolhe": "acolhe", "succumbe": "sucumbe", "succumbiu": "sucumbiu", "succedêra": "sucedera",
    "egreja": "igreja", "egrejas": "igrejas", "edade": "idade", "edades": "idades",
    "agoa": "água", "agoas": "águas", "augua": "água", "auguas": "águas", "aguas": "águas", "agua": "água",
    "magoa": "mágoa", "magua": "mágoa", "maguas": "mágoas", "maguado": "magoado",
    "lingoa": "língua", "lingua": "língua", "linguas": "línguas",
    "memoria": "memória", "gloria": "glória", "glorias": "glórias", "historia": "história",
    "victoria": "vitória", "victorias": "vitórias", "miseria": "miséria", "materia": "matéria",
    "mysterio": "mistério", "mysterios": "mistérios", "misterio": "mistério",
    "mystico": "místico", "mystica": "mística", "mysticos": "místicos", "mysticas": "místicas",
    "chimera": "quimera", "chymera": "quimera", "chimeras": "quimeras", "chymeras": "quimeras",
    "chiméricos": "quiméricos", "chymericos": "quiméricos",
    "panthera": "pantera", "panthéra": "pantera", "phosphoro": "fósforo",
    "cathedral": "catedral", "cathedraes": "catedrais",
    "eburnea": "ebúrnea", "eburneo": "ebúrneo",
    "lucto": "luto", "lucta": "luta", "fructo": "fruto", "fructos": "frutos",
    "desfructe": "desfrute", "desfructa": "desfruta", "desfructaveis": "desfrutáveis",
    "fluctua": "flutua", "fluctúa": "flutua", "fluctuantes": "flutuantes",
    "nocturno": "noturno", "nocturna": "noturna", "nocturnos": "noturnos", "nocturnas": "noturnas",
    "somno": "sono", "insomnia": "insónia", "outomno": "outono",
    "columna": "coluna", "columnas": "colunas", "alumno": "aluno", "alumnos": "alunos",
    "damno": "dano", "damnos": "danos", "damna": "dana", "damnosos": "danosos", "damninhas": "daninhas",
    "condemna": "condena", "condemnado": "condenado", "condemnavel": "condenável", "condemnam-me": "condenam-me",
    "hymno": "hino", "hymnos": "hinos", "hynos": "hinos",
    "phantasma": "fantasma", "phantasmas": "fantasmas", "phantastica": "fantástica", "phantasticos": "fantásticos", "phantasiava": "fantasiava",
    "immundo": "imundo", "immunda": "imunda", "immenso": "imenso", "immensa": "imensa", "immensos": "imensos", "immensas": "imensas", "immensidade": "imensidade",
    "immortal": "imortal", "immortalidade": "imortalidade", "immutaveis": "imutáveis", "immaculado": "imaculado", "immaculada": "imaculada",
    "bella": "bela", "bello": "belo", "bellas": "belas", "bellos": "belos", "belleza": "beleza", "bellezas": "belezas",
    "chamma": "chama", "chammas": "chamas", "chammejando": "chamejando", "flamma": "flama", "flammas": "flamas", "flammejantes": "flamejantes", "inflamme": "inflame",
    "patrio": "pátrio", "patria": "pátria", "pallida": "pálida", "pallido": "pálido", "pallidas": "pálidas", "pallidos": "pálidos", "pallio": "pálio",
    "estrella": "estrela", "estrellas": "estrelas", "estrellado": "estrelado", "estrellinha": "estrelinha", "constellações": "constelações", "constellarmente": "constelarmente",
    "donzella": "donzela", "donzellas": "donzelas", "castello": "castelo", "castellos": "castelos", "castellãs": "castelãs",
    "cabello": "cabelo", "cabellos": "cabelos", "cavallo": "cavalo", "cavalleiro": "cavaleiro", "cavalleiros": "cavaleiros",
    "velludo": "veludo", "velludos": "veludos", "tranquillo": "tranquilo", "tranquilla": "tranquila", "tranquillas": "tranquilas",
    "crystallina": "cristalina", "crystallino": "cristalino", "crystallinos": "cristalinos", "crystalinas": "cristalinas",
    "illusão": "ilusão", "illuzão": "ilusão", "illusões": "ilusões", "illumina": "ilumina", "illuminado": "iluminado", "illuminou": "iluminou", "illuminaste": "iluminaste", "illustre": "ilustre",
    "collo": "colo", "collar": "colar", "molle": "mole", "pelle": "pele", "tella": "tela", "tellas": "telas", "salla": "sala", "sallas": "salas",
    "valle": "vale", "valles": "vales", "calla": "cala", "callado": "calado", "callaram-se": "calaram-se", "callosa": "calosa",
    "falla": "fala", "fallas": "falas", "fallar": "falar", "fallei": "falei", "fallece": "falece", "fallecem": "falecem", "fallaz": "falaz",
    "capella": "capela", "capellas": "capelas", "capellinha": "capelinha", "janella": "janela", "janellas": "janelas",
    "amarello": "amarelo", "singella": "singela", "singello": "singelo", "pucella": "pucela", "queimadella": "queimadela",
    "annos": "anos", "anno": "ano", "annosa": "anosa", "annuncia": "anuncia", "annunciado": "anunciado", "annunciador": "anunciador",
    "innocente": "inocente", "innocentes": "inocentes", "innocencia": "inocência", "innumeros": "inúmeros", "innundando": "inundando", "innundará": "inundará",
    "penna": "pena", "pennas": "penas", "tyranno": "tirano", "tyrannos": "tiranos", "tyrannisa": "tiraniza", "tyrannizar": "tiranizar",
    "soffre": "sofre", "soffro": "sofro", "soffrimento": "sofrimento", "offerece": "oferece", "offerecemos": "oferecemos", "offerecer": "oferecer", "offertados": "ofertados",
    "offendido": "ofendido", "offendeu": "ofendeu", "offensa": "ofensa", "officio": "ofício", "officios": "ofícios",
    "affecto": "afeto", "affectos": "afetos", "affectadas": "afetadas", "affeições": "afeições", "affeita": "afeita",
    "afflicção": "aflição", "afflicto": "aflito", "afflicta": "aflita", "affligir": "afligir",
    "affronta": "afronta", "affronte": "afronte", "affrontosas": "afrontosas", "affrontasses": "afrontasses",
    "affirmais": "afirmais", "affagaste": "afagaste", "effeito": "efeito", "effeitos": "efeitos",
    "effluvio": "eflúvio", "effluvios": "eflúvios", "ineffavel": "inefável", "ineffaveis": "inefáveis", "diffunde": "difunde", "difficilmente": "dificilmente", "differente": "diferente", "differença": "diferença",
    "indifferentes": "indiferentes", "indifferença": "indiferença",
    "supplico": "suplico", "supplica": "súplica", "supplicantes": "suplicantes", "supplicio": "suplício", "supponho-me": "suponho-me",
    "apparece": "aparece", "apparrecer": "aparecer", "appellos": "apelos", "appeteces": "apeteces", "applausos": "aplausos", "apprehensão": "apreensão",
    "opprime": "oprime", "opprime-lhe": "oprime-lhe", "oppõe": "opõe",
    "attenta": "atenta", "attentais": "atentais", "attende": "atende", "attonita": "atónita",
    "attracções": "atrações", "attractivos": "atrativos", "attrahir": "atrair", "attribui": "atribui",
    "promettida": "prometida", "prometteste": "prometeste", "prometto": "prometo", "promettido": "prometido", "permitta": "permita", "admitte": "admite", "transmittem": "transmitem", "commetter": "cometer", "commettida": "cometida",
    "gotta": "gota", "gottas": "gotas", "setta": "seta", "settas": "setas", "ottomana": "otomana",
    "aggregado": "agregado", "abstracto": "abstrato", "abstracta": "abstrata", "abstractos": "abstratos", "abstractas": "abstratas",
    "cysne": "cisne", "cysnes": "cisnes", "lyra": "lira", "lyras": "liras", "lyrio": "lírio", "lyrios": "lírios", "lirio": "lírio", "lirios": "lírios",
    "sylphos": "silfos", "nympha": "ninfa", "nymphas": "ninfas", "nymphaes": "ninfais",
    "martyr": "mártir", "martyrio": "martírio", "martyrios": "martírios", "martyriza": "martiriza", "martyrisar-lhe": "martirizar-lhe",
    "abysmo": "abismo", "abysmos": "abismos", "lagrymas": "lágrimas", "lagrimas": "lágrimas", "lagrima": "lágrima", "lacrymosa": "lacrimosa",
    "zephyros": "zéfiros", "saphyra": "safira", "porphyro": "pórfiro", "myrtos": "mirtos", "myrrha": "mirra",
    "cypreste": "cipreste", "cyprestes": "ciprestes", "hyalino": "hialino", "empyrio": "empírio", "empyreo": "empíreo",
    "gyros": "giros", "gyro": "giro", "ays": "ais", "jurity": "juriti", "tupy": "tupi",
    "hypocritas": "hipócritas", "symbolo": "símbolo", "rythmo": "ritmo", "cyclamen": "ciclame",
    "asylo": "asilo", "estylo": "estilo", "stylete": "estilete", "elysio": "elísio",
    "egypto": "Egito", "babylonio": "babilónio", "babylonicas": "babilónicas", "chaldaica": "caldaica",
    "lybia": "Líbia", "abyddo": "Abido", "abydo": "Abido", "stygio": "estígio", "estygio": "estígio", "cynthia": "Cíntia", "phebo": "Febo", "apollo": "Apolo",
    "philosophia": "filosofia", "philtros": "filtros", "phanal": "fanal", "phalenas": "falenas",
    "esphera": "esfera", "espheras": "esferas", "athmospheras": "atmosferas", "tropheus": "troféus",
    "propheta": "profeta", "prophecias": "profecias", "blasphemia": "blasfémia",
    "triumpho": "triunfo", "triumphante": "triunfante", "diaphaneidades": "diafaneidades", "nenuphares": "nenúfares",
    "polyphonias": "polifonias", "amphoras": "ânforas", "phenol": "fenol",
    "throno": "trono", "thronos": "tronos", "thesouro": "tesouro", "thezouro": "tesouro", "thezouros": "tesouros",
    "theatro": "teatro", "theorias": "teorias", "thiara": "tiara", "thalamo": "tálamo",
    "thuribulos": "turíbulos", "thuricremos": "turícremos", "lothus": "lótus",
    "etherea": "etérea", "ethérea": "etérea", "ethereo": "etéreo", "ethereas": "etéreas", "ethereos": "etéreos", "éther": "éter",
    "lethal": "letal", "lethargos": "letargos", "lethargo": "letargo",
    "catholico": "católico", "monarchico": "monárquico", "anarchico": "anárquico", "orchestra": "orquestra",
    "sepulchro": "sepulcro", "sepulchros": "sepulcros", "archanjo": "arcanjo", "archanjos": "arcanjos", "archaica": "arcaica",
    "chronicas": "crónicas", "echo": "eco", "echos": "ecos", "eccos": "ecos", "eschola": "escola",
    "bacchica": "báquica", "eucharistica": "eucarística", "eucharisticas": "eucarísticas",
    "cháos": "caos", "cahos": "caos", "christo": "Cristo",
    "magdalena": "Madalena", "thereza": "Teresa", "ignez": "Inês", "luiz": "Luís", "brazileira": "brasileira", "brazil": "Brasil",
    "scismas": "cismas", "scisma": "cisma", "scismando": "cismando", "scismar": "cismar", "scismadores": "cismadores",
    "sciencia": "ciência", "sciencias": "ciências", "scintillantes": "cintilantes", "scentelhas": "centelhas", "scenário": "cenário",
    "sceptro": "cetro", "ceptro": "cetro", "psalmo": "salmo", "psalmos": "salmos",
    "grangeia": "granjeia", "enleiada": "enleada",
    "socego": "sossego", "socegas": "sossegas", "canceira": "canseira", "cançado": "cansado", "cançam": "cansam", "cançadas": "cansadas",
    "descanças": "descansas", "descança": "descansa", "descançarei": "descansarei",
    "anceios": "anseios", "anceia": "anseia", "ancia": "ânsia", "ancias": "ânsias",
    "pretensão": "pretensão", "pretenção": "pretensão", "defensão": "defensão", "ascensão": "ascensão",
    "dansa": "dança", "dansas": "danças", "zeloza": "zelosa", "enganosas": "enganosas", "enganozas": "enganosas",
    "presa": "presa", "despresando": "desprezando",
    "espertesa": "esperteza", "formozura": "formosura", "fermosura": "formosura", "fermoso": "formoso", "fermosa": "formosa", "fermosos": "formosos",
    "juizo": "juízo", "juiso": "juízo", "paraiso": "paraíso", "sorriso": "sorriso", "surriso": "sorriso",
    "rizadas": "risadas", "escarneos": "escárnios", "geito": "jeito", "ageitarás": "ajeitarás",
    "sojeito": "sujeito", "sugeytarã": "sujeitará", "lisongeado": "lisonjeado",
    "gorgeião": "gorjeiam", "gorgeios": "gorjeios", "gorgeyos": "gorjeios",
    "larangeiras": "laranjeiras", "larangeira": "laranjeira", "cerejeira": "cerejeira",
    "gayola": "gaiola", "jóias": "joias", "boiar": "boiar", "heroe": "herói", "heroes": "heróis", "heróico": "heroico",
    "sósinho": "sozinho", "sósinha": "sozinha", " visinho": "vizinho",
    "atraz": "atrás", "atravez": "através", "paiz": "país", "paizes": "países",
    "portuguez": "português", "portugueza": "portuguesa", "portuguezes": "portugueses", "portuguezas": "portuguesas",
    "francez": "francês", "francezes": "franceses", "inglez": "inglês", "ingleza": "inglesa",
    "logar": "lugar", "logarejo": "lugarejo", "logares": "lugares",
    "creança": "criança", "creanças": "crianças", "creada": "criada", "creados": "criados",
    "creador": "criador", "creaturas": "criaturas", "creou-me": "criou-me",
    "edade": "idade", "egual": "igual", "herva": "erva", "hervas": "ervas", "hombros": "ombros", "hombro": "ombro",
    "humilde": "humilde", "exhala": "exala", "exhalava": "exalava", "exhalou": "exalou", "exhalam": "exalam", "anhelos": "anelos", "anhélas": "anelas", "anhelantes": "anelantes",
    "inhibe": "inibe", "comprehende": "compreende", "comprehendo": "compreendo", "comprehender": "compreender", "comprehendidas": "compreendidas", "vehemente": "veemente",
    "cahir": "cair", "caír": "cair", "cahida": "caída", "cahido": "caído", "cahidas": "caídas", "cahistes": "caístes", "cahindo": "caindo", "recahida": "recaída", "descahirá": "descairá",
    "sahir": "sair", "sahia": "saía", "sahistes": "saístes", "sahirás": "sairás", "sairam": "saíram",
    "trahi-me": "traí-me", "esvaiu-se-lhe": "esvaiu-se-lhe",
    # v1.1.2 (audit 3): h marking a hiatus = stressed í (cahi = caí, cahia = caía; the subjunctive was printed «cáia»)
    "cahi": "caí", "cahia": "caía", "cahiam": "caíam", "sahi": "saí", "sahiam": "saíam",
    # v1.1.2 (audit 3): regular spellings that slipped through (d105, d314, d261, d239, d213, d246, d157)
    "socega": "sossega", "socegam": "sossegam", "socegar": "sossegar",
    "signal": "sinal", "signaes": "sinais", "officiantes": "oficiantes", "imiguo": "imigo",
    "merencorio": "merencório", "bréjeira": "brejeira",
    "adeos": "adeus", "chiméra": "quimera", "chimera": "quimera", "chiméras": "quimeras", "chimeras": "quimeras",
    "egéa": "egeia", "explendor": "esplendor", "explendores": "esplendores",
    # Herculano, Poesias 1860 (A Tempestade, whole)
    "volcões": "vulcões", "volcão": "vulcão", "accendêra": "acendera", "areiaes": "areais", "erguèra": "erguera",
    "podéra": "pudera", "cançada": "cansada", "accésso": "acesso", "misero": "mísero",
    # «carmatello» (sic, Parnaso Portuguez Moderno 1877): only ll -> l; the word itself is left as printed
    "carmatello": "carmatelo",
    "bemdito": "bendito", "bemdita": "bendita", "bemdicta": "bendita", "maldicto": "maldito", "maldicta": "maldita",
    "escripto": "escrito", "escriptura": "escritura", "victima": "vítima", "victimas": "vítimas",
    "extinctos": "extintos", "extincto": "extinto", "instincto": "instinto",
    "sanctuario": "santuário", "sanctidade": "santidade", "sancto": "santo", "sancta": "santa", "sanctos": "santos",
    "prompta": "pronta", "prompto": "pronto", "assumpto": "assunto", "assumptos": "assuntos",
    "redemptor": "redentor", "uncção": "unção", "extrema-uncção": "extrema-unção",
    "subtil": "subtil", "projecto": "projeto", "objecto": "objeto", "objectos": "objetos",
    "direito": "direito", "dereito": "direito", "sospeitas": "suspeitas", "perfia": "porfia", "aperfia": "aporfia",
    "fantesia": "fantasia", "pertendia": "pretendia", "comprende": "compreende",
    "tẽe": "têm", "teem": "têm", "poem": "põe",
    "vêr": "ver", "vêr-te": "ver-te", "vér": "ver", "vér-te": "ver-te",
    "olhar": "olhar", "olhae": "olhai", "chorae": "chorai", "ficae": "ficai", "voae": "voai",
    "cobrae-a": "cobrai-a", "deixae-o": "deixai-o", "tomae": "tomai", "alegrae": "alegrai",
    "inspirae-me": "inspirai-me", "escutáe": "escutai", "auxiliae-me": "auxiliai-me", "lembrae-vos": "lembrai-vos", "derribae-os": "derribai-os",
    "levaes": "levais", "medraes": "medrais", "debruçaes-vos": "debruçais-vos", "daes": "dais",
    "andaes": "andais", "esperaes": "esperais", "desejaes": "desejais", "isentaes": "isentais", "estaes": "estais", "sintaes": "sintais",
    "walsa": "valsa", "kermesse": "quermesse", "billiões": "bilhões", "milreis": "mil-réis", "suissa": "Suíça",
    # Missing mandatory accents on frequent literary words (incl. verb-homograph nouns)
    "solitario": "solitário", "solitaria": "solitária", "solitarios": "solitários", "solitarias": "solitárias",
    "esqualida": "esquálida", "premio": "prémio", "unico": "único", "unica": "única", "unicos": "únicos", "unicas": "únicas",
    "ultimo": "último", "ultima": "última", "ultimos": "últimos", "ultimas": "últimas",
    "musica": "música", "musicas": "músicas", "lagrima": "lágrima", "lagrimas": "lágrimas",
    "arvore": "árvore", "arvores": "árvores", "passaro": "pássaro", "passaros": "pássaros",
    "palpebra": "pálpebra", "palpebras": "pálpebras", "lampada": "lâmpada", "lampadas": "lâmpadas",
    "celula": "célula", "céllula": "célula", "ovulo": "óvulo", "cryptógama": "criptógama",
    "perpetuo": "perpétuo", "perpetua": "perpétua", "perpetuos": "perpétuos", "perpetuas": "perpétuas",
    "inutil": "inútil", "inuteis": "inúteis", "futil": "fútil", "futeis": "fúteis",
    "facil": "fácil", "faceis": "fáceis", "fragil": "frágil", "frageis": "frágeis", "debil": "débil", "debeis": "débeis",
    "esteril": "estéril", "fertil": "fértil", "gracil": "grácil",
    "impossivel": "impossível", "possivel": "possível", "terrivel": "terrível", "horrivel": "horrível", "invisivel": "invisível", "indefiniveis": "indefiníveis", "inexoravel": "inexorável", "implacavel": "implacável", "lamentavel": "lamentável", "miseravel": "miserável", "comparavel": "comparável", "agradavel": "agradável", "formidavel": "formidável", "sensivel": "sensível", "amavel": "amável",
    "seculo": "século", "seculos": "séculos", "palacio": "palácio", "palacios": "palácios",
    "imperio": "império", "cimiterio": "cemitério", "cemiterio": "cemitério",
    "silencio": "silêncio", "ausencia": "ausência", "auscencia": "ausência", "essencia": "essência",
    "existencia": "existência", "infancia": "infância", "distancia": "distância", "ancia": "ânsia", "ansia": "ânsia", "ansias": "ânsias",
    "consciencia": "consciência", "experiencia": "experiência", "paciencia": "paciência", "violencia": "violência",
    "cadencia": "cadência", "cadencias": "cadências", "dolencias": "dolências", "dormencias": "dormências",
    "transparencia": "transparência", "adolescencia": "adolescência", "negligencia": "negligência",
    "delirio": "delírio", "delirios": "delírios", "murmurio": "murmúrio", "perjurio": "perjúrio",
    "sacrario": "santuário",  # wait: sacrário IS a word! Fix below!
    "estatuas": "estátuas", "estatua": "estátua", "reliquias": "relíquias", "reliquia": "relíquia",
    "delicias": "delícias", "caricias": "carícias", "premicias": "primícias", "primicias": "primícias",
    "malicia": "malícia", "justiça": "justiça", "preguiça": "preguiça",
    "espirito": "espírito", "espiritos": "espíritos", "intimo": "íntimo", "intima": "íntima",
    "principe": "príncipe", "principio": "princípio", "principios": "princípios",
    "prodígio": "prodígio", "prodigio": "prodígio", "vestigios": "vestígios", "prestigio": "prestígio",
    "naufragio": "naufrágio", "naufragios": "naufrágios", "relogio": "relógio", "relogios": "relógios",
    "orpheu": "Orfeu", "apotheose": "apoteose", "extasis": "êxtase", "extase": "êxtase",
    "estrêla": "estrela", "estrêlas": "estrelas", "myrto": "mirto", "rôjo": "rojo", "ulysséa": "Ulisseia",
    "jubilo": "júbilo", "subito": "súbito", "timido": "tímido", "timida": "tímida",
    "limpido": "límpido", "limpida": "límpida", "humido": "húmido", "placido": "plácido", "placidas": "plácidas",
    "lucido": "lúcido", "lucidos": "lúcidos", "lucida": "lúcida", "lucidas": "lúcidas", "lúcído": "lúcido",
    "lugubre": "lúgubre", "funebre": "fúnebre", "lurido": "lúrido", "plumbeo": "plúmbeo", "floreo": "flóreo",
    "aureo": "áureo", "aurea": "áurea", "aureos": "áureos", "aureas": "áureas",
    "roseo": "róseo", "rosea": "rósea", "roseos": "róseos", "roseas": "róseas",
    "argenteo": "argênteo", "argentea": "argêntea", "argenteas": "argênteas",
    "cerulea": "cerúlea", "cerula": "cérula", "cerulas": "cérulas",
    "niveo": "níveo", "nivea": "nívea", "niveos": "níveos", "niveas": "níveas",
    "igneo": "ígneo", "ignea": "ígnea", "ferreo": "férreo", "ferrea": "férrea",
    "marmore": "mármore", "marmoreo": "marmóreo", "purpureo": "purpúreo", "purpurea": "purpúrea",
    "arido": "árido", "arida": "árida", "barbaro": "bárbaro", "barbara": "bárbara",
    "tragico": "trágico", "tragica": "trágica", "tragicos": "trágicos", "tragicas": "trágicas",
    "magico": "mágico", "magica": "mágica", "magicos": "mágicos", "magicas": "mágicas",
    "gothico": "gótico", "gothica": "gótica", "gothicas": "góticas",
    "perfida": "pérfida", "perfido": "pérfido", "candido": "cândido", "candida": "cândida", "candidos": "cândidos", "candidas": "cândidas",
    "rapido": "rápido", "rapida": "rápida", "rapidos": "rápidos", "rapidas": "rápidas",
    "splendido": "esplêndido", "esplendido": "esplêndido", "esplendida": "esplêndida",
    "languido": "lânguido", "languida": "lânguida", "languidas": "lânguidas",
    "soffrego": "sôfrego", "sofrego": "sôfrego", "tristissimo": "tristíssimo", "singularissima": "singularíssima", "lindissima": "lindíssima", "ardentissimas": "ardentíssimas",
    "numero": "número", "numeros": "números",
    "musica": "música", "unico": "único", "unica": "única",
    "alcool": "álcool", "cinnamomos": "cinamomos", "cinamomos": "cinamomos", "cinnamomo": "cinamomo",
    "regio": "régio", "regios": "régios", "egregia": "egrégia", "proprio": "próprio", "propria": "própria",
    "irrisorios": "irrisórios", "finorios": "finórios", "sacrario": "sacrário", "rosario": "rosário", "calvario": "Calvário", "campanario": "campanário", "funeraria": "funerária", "mortuaria": "mortuária",
    "invio": "ínvio", "invios": "ínvios", "tibio": "tíbio", "ebrio": "ébrio", "ludibrio": "ludíbrio", "triclinio": "triclínio",
    "arabe": "árabe", "italia": "Itália", "bactria": "Báctria", "libia": "Líbia", "india": "Índia", "america": "América", "africa": "África",
    "jubilo": "júbilo", "túmulo": "túmulo", "tumulo": "túmulo", "orvalho": "orvalho",
    "núa": "nua", "núas": "nuas", "nú": "nu", "nús": "nus", "nüa": "nua", "súa": "sua",
    "urubú": "urubu", "baú": "baú", "saüdades": "saudades", "saüdade": "saudade", "ùnicamente": "unicamente",
    "víôloncello": "violoncelo", "viôloncello": "violoncelo", "violoncello": "violoncelo",
    "volupia": "volúpia", "volupias": "volúpias", "volupicos": "volúpicos",
    "fúljam": "fuljam", "sonóramente": "sonoramente", "tropél": "tropel", "corcél": "corcel", "docél": "dossel",
    "dispérsos": "dispersos", "extrêmas": "extremas", "pédem-te": "pedem-te", "despréza": "despreza",
    "retéza": "retesa", "piruêtas": "piruetas", "embóra": "embora", "cáias": "caias",
    "córando": "corando", "tréva": "treva", "briza": "brisa", "resava": "rezava", "resa": "reza",
    "caprixoso": "caprichoso", "atêa": "ateia", "cadêa": "cadeia", "cadêas": "cadeias",
    "alhêas": "alheias", "serêas": "sereias", "aldêa": "aldeia", "arêas": "areias", "vêas": "veias", "colmêa": "colmeia", "epopéa": "epopeia", "idéa": "ideia", "idéas": "ideias", "idea": "ideia",
    "élos": "elos", "estúa": "estua", "frexa": "frecha", "frexados": "frechados",
    "asul": "azul", "pittorescos": "pitorescos", "fimbria": "fímbria", "adeante": "adiante", "deante": "diante",
    "parvoice": "parvoíce", "presentires": "pressentires", "presinto": "pressinto", "presagio": "presságio",
    "emmudecêra": "emudecera", "emmudeceu": "emudeceu", "perdêra": "perdera", "batêra": "batera", "torrára": "torrara", "queimára": "queimara", "queimáras": "queimaras", "abrazára": "abrasara", "machucára": "machucara", "perguntáras": "perguntaras", "dedicára": "dedicara", "decantára": "decantara", "filháram": "filharam", "calcára": "calcara", "passára": "passara",
    "dispertada": "despertada", "dispertado": "despertado", "enchugando": "enxugando", "gubrirás": "cobrirás",
    "resequidos": "ressequidos", "adevinho": "adivinho", "setim": "cetim", "hollanda": "holanda",
    "isempção": "isenção", "cançasso": "cansaço", "degráos": "degraus", "córas": "coras", "córes": "cores", "córar": "corar", "córada": "corada", "gramma": "grama", "cecem": "cecém", "hybernal": "hibernal", "procella": "procela", "pennugem": "penugem", "inconhos": "risonhos", "sorpresa": "surpresa", "resabio": "ressábio", "cherubim": "querubim", "outomnal": "outonal", "outróra": "outrora", "rúo": "ruo", "ruíu": "ruiu",
    "benedictino": "beneditino", "póllen": "pólen", "requiem": "réquiem", "occidente": "ocidente", "occaso": "ocaso", "occasos": "ocasos",
    "indisi": "indizíveis", "acucenas": "açucenas", "escarcéo": "escarcéu", "escarcéos": "escarcéus", "pégo": "pego", "gello": "gelo", "rölla": "rola", "rôla": "rola", "róla": "rola", "dilecta": "dileta", "predilecto": "predileto", "repellente": "repelente",
    # Second-pass exhaustive corpus audit additions
    "mudão": "mudam", "brilhão": "brilham", "sejão": "sejam", "enamoravão": "enamoravam", "encurvão": "encurvam",
    "tee": "tem", "assi": "assim", "apos": "após", "porêm": "porém", "comtudo": "contudo", "apezar": "apesar",
    "bailae": "bailai", "cantae": "cantai", "deixae": "deixai", "desatterrae": "desaterrai",
    "inspirae": "inspirai", "cobrae": "cobrai", "fallae": "falai",
    "cáe": "cai", "esvae": "esvai", "attrae": "atrai", "attráia": "atraia", "cáia": "caia",
    "sahe": "sai", "sahem": "saem", "sahira": "saíra", "moe": "mói", "detem": "detém", "vas": "vás",
    "quêda": "queda", "ensópa": "ensopa", "véla": "vela", "hástas": "hastas", "cóme": "come",
    "vôa": "voa", "demóra": "demora", "esflóra": "esflora", "arôma": "aroma", "ecôa": "ecoa",
    "resôa": "ressoa", "revôa": "revoa", "sêda": "seda", "guéla": "goela", "zóte": "zote",
    "confórma": "conforma", "pômas": "pomas", "saguí": "sagui", "engá": "ingá", "simiêsco": "simiesco",
    "invernía": "invernia", "pára": "para",
    "trocára": "trocara", "lembrára": "lembrara", "amára": "amara", "chegára": "chegara",
    "pousára": "pousara", "servíra": "servira", "conseguíra": "conseguira", "valêra": "valera",
    "funereo": "funéreo", "funerea": "funérea", "marmoreá": "marmórea", "plumeo": "plúmeo",
    "virgineas": "virgíneas", "empyreos": "empíreos", "asperrimo": "aspérrimo",
    "inexorabilissimos": "inexorabilíssimos", "mirificas": "miríficas", "tumidas": "túmidas",
    "rachitica": "raquítica", "opalica": "opálica", "chimerica": "quimérica", "dolencia": "dolência",
    "rutilancia": "rutilância", "connubio": "conúbio", "contubernio": "contubérnio",
    "necrologios": "necrológios", "scenario": "cenário", "inexgotaveis": "inesgotáveis",
    "princepe": "príncipe", "algido": "álgido", "naiade": "náiade", "horacio": "Horácio", "flebil": "flébil",
    "acantho": "acanto", "accendam": "acendam", "accendiam": "acendiam", "accidente": "acidente",
    "augmenta": "aumenta", "bençams": "bênçãos", "borborinho": "burburinho", "brazões": "brasões",
    "cabedaes": "cabedais", "calix": "cálix", "cançados": "cansados", "cancei": "cansei",
    "carcassa": "carcaça", "caza": "casa", "cherubins": "querubins", "circumscripto": "circunscrito",
    "creação": "criação", "creou": "criou", "creoula": "crioula", "cubrirá": "cobrirá", "cubriu": "cobriu",
    "dahlias": "dálias", "dáhlia": "dália", "descanço": "descanso", "divans": "divãs",
    "emmurcheceu": "emurcheceu", "empreza": "empresa", "escalpello": "escalpelo", "esvasada": "esvaziada",
    "exhausta": "exausta", "extranha": "estranha", "freguezias": "freguesias", "gerico": "jerico",
    "girasoes": "girassóis", "gorgeando": "gorjeando", "gorgeio": "gorjeio",
    "gosar": "gozar", "goses": "gozes", "goso": "gozo", "gosou": "gozou", "gôso": "gozo", "gôsos": "gozos",
    "hervaçal": "ervaçal", "hydra": "hidra", "hydrópicos": "hidrópicos", "illuzões": "ilusões",
    "jasmin": "jasmim", "joven": "jovem", "lagea": "lájea", "laureis": "lauréis", "láthyros": "látiros",
    "liz": "lis", "magestoso": "majestoso", "magestosa": "majestosa", "máguas": "mágoas",
    "melancolisava": "melancolizava", "milhor": "melhor", "náos": "naus", "obcessão": "obsessão",
    "paizagens": "paisagens", "pallor": "palor", "pinhaes": "pinhais", "platêa": "plateia",
    "pobresinho": "pobrezinho", "poderam": "puderam", "prendeo": "prendeu", "escureceo": "escureceu",
    "presentida": "pressentida", "princeza": "princesa", "princezas": "princesas",
    "procelloso": "proceloso", "psychogenética": "psicogenética", "rechans": "rechãs",
    "recrêas": "recreias", "recúa": "recua", "rial": "real", "semidea": "semideia",
    "socegados": "sossegados", "successivos": "sucessivos", "surprehende": "surpreende",
    "tribus": "tribos", "umbella": "umbela", "vasio": "vazio", "volcão": "vulcão",
    "allemanha": "Alemanha", "alléa": "aleia", "baptisar": "batizar", "bazilicas": "basílicas",
    "egipto": "Egito", "endeixas": "endechas", "hallucinado": "alucinado", "hespanha": "Espanha",
    "hindustão": "Indostão", "imponderalisou": "imponderalizou", "mattozinhos": "Matosinhos",
    "nazareth": "Nazaré", "rheno": "Reno", "sacrosanto": "sacrossanto", "sphinge": "Esfinge",
    "triumphos": "triunfos", "zéfyros": "Zéfiros", "drinou": "trinou", "emilia": "Emília",
    # Third-pass audit: explicit non-homograph accents & archaic stems
    "oficio": "ofício", "oficios": "ofícios", "inventario": "inventário",
    "marmorea": "marmórea", "abobada": "abóbada", "laurea": "láurea", "laureá": "láurea",
    "fulgida": "fúlgida", "fulgidas": "fúlgidas", "fulgido": "fúlgido", "fulgidos": "fúlgidos",
    "fervida": "férvida", "fervidas": "férvidas", "fervido": "férvido", "fervidos": "férvidos",
    "obliquo": "oblíquo", "obliqua": "oblíqua",
    "translucida": "translúcida", "translucidas": "translúcidas", "translucido": "translúcido",
    "industria": "indústria", "angustia": "angústia", "angustias": "angústias",
    "construidos": "construídos", "construido": "construído",
    "penitencia": "penitência", "balsamo": "bálsamo", "purpura": "púrpura", "purpuro": "púrpuro",
    "rutila": "rútila", "aureola": "auréola",
    "róe": "rói", "roe": "rói", "dóe": "dói", "involve": "envolve", "coresma": "quaresma",
    "presago": "pressago", "lilazes": "lilases", "deshoras": "desoras",
    "vagalume": "vaga-lume", "vagalumes": "vaga-lumes",
    "bemvindo": "bem-vindo", "bemvinda": "bem-vinda", "bemvindos": "bem-vindos",
    "viadante": "viandante", "vêem": "veem",
    # Pass-2 surgical polish additions
    "flórido": "florido", "orgão": "órgão", "orgãos": "órgãos",
    "has": "hás", "lilaz": "lilás", "apoz": "após", "payz": "país",
    "dissonáncias": "dissonâncias", "flúem": "fluem", "páris": "Páris",
}

# European Portuguese (PT-PT) specific forms (used for Portuguese, Angolan, São Toméan poets)
EXACT_PT_MAP: dict[str, str] = {
    "genio": "génio", "gênio": "génio", "genios": "génios", "gênios": "génios",
    "demonio": "demónio", "demônio": "demónio", "demonios": "demónios", "demônios": "demónios",
    "tenue": "ténue", "tênue": "ténue", "tenues": "ténues", "tênues": "ténues",
    "sutil": "subtil", "subtil": "subtil", "sutis": "subtis", "subtis": "subtis",
    "sutilmente": "subtilmente", "subtilmente": "subtilmente",
    "cetro": "cetro", "sceptro": "cetro", "ceptro": "cetro",
    "humido": "húmido", "úmido": "húmido", "humida": "húmida", "úmida": "húmida",
    "humidos": "húmidos", "úmidos": "húmidos", "humidas": "húmidas", "úmidas": "húmidas",
    "humedece": "humedece", "umedece": "humedece", "humedecer-se": "humedecer-se",
    "humidade": "humidade", "umidade": "humidade",
    "conosco": "connosco", "comnosco": "connosco",
    "tremulo": "trémulo", "trêmulo": "trémulo", "tremula": "trémula", "trêmula": "trémula",
    "tremulos": "trémulos", "trêmulos": "trémulos", "tremulas": "trémulas", "trêmulas": "trémulas",
    "efemero": "efémero", "efêmero": "efémero", "efemera": "efémera", "efêmera": "efémera",
    "ingenuo": "ingénuo", "ingênuo": "ingénuo", "ingenua": "ingénua", "ingênua": "ingénua",
    "ingenuos": "ingénuos", "ingênuos": "ingénuos", "ingenuas": "ingénuas", "ingênuas": "ingénuas",
    "venus": "Vénus", "vênus": "Vénus", "adonis": "Adónis", "adônis": "Adónis",
    "antonio": "António", "antônio": "António",
    "milenios": "milénios", "milênios": "milénios", "milenio": "milénio", "milênio": "milénio",
    "matrimonio": "matrimónio", "matrimônio": "matrimónio", "matrimónios": "matrimónios",
    "patrimonio": "património", "patrimônio": "património",
    "anonimo": "anónimo", "anônimo": "anónimo", "anonima": "anónima", "anônima": "anónima",
    "harmonico": "harmónico", "harmônico": "harmónico", "harmonica": "harmónica", "harmônica": "harmónica",
    "fenomeno": "fenómeno", "fenômeno": "fenómeno",
    "premio": "prémio", "prêmio": "prémio",
    "macedonia": "Macedónia", "macedônia": "Macedónia",
    "babilonicas": "babilónicas", "babylonicas": "babilónicas",
    "insomnia": "insónia", "insônia": "insónia", "attonita": "atónita",
    "chronicas": "crónicas", "crônicas": "crónicas",
    "blasphemia": "blasfémia", "blasfêmia": "blasfémia",
    "venia": "vénia", "vênia": "vénia",
    "vergontea": "vergóntea", "vergôntea": "vergóntea",
    "epopéia": "epopeia", "idéia": "ideia", "idéias": "ideias",
    "cinqüenta": "cinquenta",
}

# Brazilian Portuguese (PT-BR) specific forms (used for Brazilian poets)
EXACT_BR_MAP: dict[str, str] = {
    "genio": "gênio", "génio": "gênio", "genios": "gênios", "génios": "gênios",
    "demonio": "demônio", "demónio": "demônio", "demonios": "demônios", "demónios": "demônios",
    "tenue": "tênue", "ténue": "tênue", "tenues": "tênues", "ténues": "tênues",
    "subtil": "sutil", "sutil": "sutil", "subtis": "sutis", "sutis": "sutis",
    "subtilmente": "sutilmente", "sutilmente": "sutilmente",
    "ceptro": "cetro", "sceptro": "cetro", "cetro": "cetro",
    "humido": "úmido", "húmido": "úmido", "humida": "úmida", "húmida": "úmida",
    "humidos": "úmidos", "húmidos": "úmidos", "humidas": "úmidas", "húmidas": "úmidas",
    "humedece": "umedece", "umedece": "umedece",
    "humidade": "umidade", "umidade": "umidade",
    "connosco": "conosco", "comnosco": "conosco",
    "tremulo": "trêmulo", "trémulo": "trêmulo", "tremula": "trêmula", "trémula": "trêmula",
    "tremulos": "trêmulos", "trémulos": "trêmulos", "tremulas": "trêmulas", "trémulas": "trêmulas",
    "efemero": "efêmero", "efémero": "efêmero", "efemera": "efêmera", "efémera": "efêmera",
    "ingenuo": "ingênuo", "ingénuo": "ingênuo", "ingenua": "ingênua", "ingénua": "ingênua",
    "ingenuos": "ingênuos", "ingénuos": "ingênuos", "ingenuas": "ingênuas", "ingénuas": "ingênuas",
    "venus": "Vênus", "vénus": "Vênus", "adonis": "Adônis", "adónis": "Adônis",
    "antonio": "Antônio", "antónio": "Antônio",
    "milenios": "milênios", "milénios": "milênios", "milenio": "milênio", "milénio": "milênio",
    "matrimonio": "matrimônio", "matrimónio": "matrimônio", "matrimónios": "matrimônios",
    "patrimonio": "patrimônio", "património": "patrimônio",
    "anonimo": "anônimo", "anónimo": "anônimo", "anonima": "anônima", "anónima": "anônima",
    "harmonico": "harmônico", "harmónico": "harmônico", "harmonica": "harmônica", "harmónica": "harmônica",
    "fenomeno": "fenômeno", "fenómeno": "fenômeno",
    "premio": "prêmio", "prémio": "prêmio",
    "pantheon": "Panteão",
    "babilonio": "babilônio", "babylonio": "babilônio",
    "indômita": "indômita", "indomita": "indômita",
    "elegáncias": "elegâncias", "escándalos": "escândalos", "auséncias": "ausências",
    "permanéncias": "permanências", "triángulo": "triângulo", "infámia": "infâmia", "ciclico": "cíclico",
    "paulicea": "Pauliceia", "tambens": "tambéns",
    "odio": "ódio", "fóra": "fora", "ciumes": "ciúmes", "gôsto": "gosto", "horisonte": "horizonte", "horisontes": "horizontes",
    "pús": "pus", "jôrros": "jorros", "lingua": "língua", "agua-benta": "água-benta",
    "epopéia": "epopeia", "idéia": "ideia", "idéias": "ideias", "dulcinéia": "Dulcineia",
    "vergontea": "vergôntea", "vergóntea": "vergôntea",
    "noctâmbula": "notâmbula", "noctâmbulo": "notâmbulo",
    "epigénesis": "epigênesis", "epigenesis": "epigênesis",
    "tranqüilo": "tranquilo", "tranqüila": "tranquila", "freqüentado": "frequentado", "ensangüentado": "ensanguentado", "cinqüenta": "cinquenta",
}


def _apply_case(orig: str, repl: str) -> str:
    if not orig:
        return repl
    if orig.isupper() and len(orig) > 1:
        return repl.upper()
    if orig[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl


def _modernize_archaic_stem(low: str) -> list[str]:
    """Generate candidate modern stems from pre-1911/1943 Portuguese spelling."""
    s = low
    s = s.replace("ph", "f").replace("th", "t").replace("rh", "r")
    s = s.replace("y", "i").replace("ü", "u")
    s = re.sub(r"ch(?=[rl])", "c", s)
    for dbl in ("ll", "mm", "nn", "pp", "tt", "ff", "bb", "dd", "gg"):
        s = s.replace(dbl, dbl[0])
    s = re.sub(r"cc(?=[aou])", "c", s)
    s = re.sub(r"c(?=[ç])", "", s)
    s = re.sub(r"^sc(?=i)", "c", s)
    s = re.sub(r"([aeo])h([ií])", r"\1\2", s)
    s = re.sub(r"aes$", "ais", s)
    s = re.sub(r"oes$", "ois", s)
    s = re.sub(r"ues$", "uis", s)
    s = re.sub(r"oens$", "ões", s)
    s = re.sub(r"aens$", "ães", s)
    if len(s) >= 4 and s.endswith("ae") and not s.endswith(("mãe", "cãe")):
        s = s[:-2] + "ai"

    cands = [s]
    # Pre-1943 accented pluperfects (-ára -> -ara, -êra -> -era, -íra -> -ira)
    s_plup = re.sub(r"ár(a|as|am)$", r"ar\1", s)
    s_plup = re.sub(r"êr(a|as|am)$", r"er\1", s_plup)
    s_plup = re.sub(r"ír(a|as|am)$", r"ir\1", s_plup)
    if s_plup != s:
        cands.append(s_plup)
    # Silent consonants (ct->t, pt->t, mn->n, gm->m, pc->c, pç->ç, cç->ç)
    s2 = re.sub(r"[cp]t", "t", s)
    s2 = re.sub(r"[cp]ç", "ç", s2)
    s2 = s2.replace("mn", "n")
    if s2 != s:
        cands.append(s2)
    return cands


_VOWEL_DIACRITICS = set("áéíóúâêôãõàũẽĩ")


def _safe_skeleton_candidate(unaccented_src: str, dict_word: str) -> bool:
    """
    Guard skeleton accent-restoration against destructive shifts:
    Never add a word-final oxytone/nasal accent (-á, -ê, -ó, -ãs, etc.) onto an unaccented
    word ending in -a/-e/-o/-as/-es/-os (prevents treno->trenó, galas->galãs, marmorea->marmoreá, roe->roê).
    """
    if re.search(r"[aeo]s?$", unaccented_src) and re.search(r"[áéíóúâêôãõ]s?$", dict_word):
        return False
    return True


_PROTECTED_PROPER_ACCENTS = {
    "páris", "ísis", "césar", "vénus", "vênus", "júpiter", "félix", "tâmisa",
    "adónis", "adônis", "bóreas", "cípria", "délio", "cróton", "lésbia",
}


def _can_drop_obsolete_paroxytone_accent(token: str, src_low: str, dict_word: str) -> bool:
    """
    Allow stripping pre-1911/1943 obsolete differential accents (e.g. segrêdo->segredo, pôdre->podre,
    rêde->rede, sómente->somente, trôno->trono, Pédem->Pedem, Vêde->Vede) ONLY when:
    1. Token is not an accented classical/proper noun (Páris, Ísis, César, Vénus/Vênus, etc.) and has no nasal tilde ã/õ,
    2. Target dict_word is 100% unaccented (never shift accent to another syllable like láurea->laureá!),
    3. Source word's accent is on the last or penultimate vowel group (NOT a proparoxytone like férvidas/fúlgidas!).
    """
    if src_low in _PROTECTED_PROPER_ACCENTS:
        return False
    if "ã" in src_low or "õ" in src_low:
        return False
    if any(c in _VOWEL_DIACRITICS for c in dict_word):
        return False
    vowel_groups = list(re.finditer(r"[aeiouáéíóúâêôãõàü]+", src_low))
    acc_idx = [i for i, m in enumerate(vowel_groups) if any(c in _VOWEL_DIACRITICS for c in m.group(0))]
    if len(acc_idx) != 1:
        return False
    # If accented vowel group has >= 2 vowel groups after it, it's a proparoxytone (unless -mente adverb like sómente)
    if len(vowel_groups) - 1 - acc_idx[0] >= 2 and not src_low.endswith("mente"):
        return False
    return True


def modernize_word(token: str, norm: str) -> str:
    """Modernise a single alphabetic word token to PT-PT or PT-BR."""
    low = token.lower()
    norm_map = EXACT_PT_MAP if norm == "PT" else EXACT_BR_MAP
    target_set = PT_SET if norm == "PT" else BR_SET
    target_all = PT_ALL if norm == "PT" else BR_ALL
    target_skel = PT_SKEL if norm == "PT" else BR_SKEL

    # Pre-1911 3rd-plural preterite -árão -> -aram BEFORE any accent stripping!
    m_arao = re.match(r"^([a-zà-öø-ÿ]+)árão$", low)
    if m_arao:
        cand_aram = m_arao.group(1) + "aram"
        return _apply_case(token, modernize_word(cand_aram, norm))

    if token == "teos":
        return "teus"
    if low in norm_map:
        return _apply_case(token, norm_map[low])
    if low in EXACT_COMMON_MAP:
        mapped = EXACT_COMMON_MAP[low]
        # Re-check norm_map in case common mapped to a norm-divergent word (e.g. premio, humido, subtil)
        if mapped.lower() in norm_map:
            mapped = norm_map[mapped.lower()]
        return _apply_case(token, mapped)

    # Pre-2009 trema or open-diphthong cleanup even for words otherwise modern
    if norm == "BR":
        ao90 = _normalize_br_ao90(low)
        if ao90 != low and ao90 in target_all:
            return _apply_case(token, ao90)
    else:
        if "ü" in low:
            no_u = low.replace("ü", "u")
            if no_u in target_all:
                return _apply_case(token, no_u)

    # Already a valid modern word in target norm? Keep untouched!
    if low in target_set or (token[0].isupper() and low in target_all):
        return token

    has_existing_diacritic = any(c in _VOWEL_DIACRITICS for c in low)

    # Try algorithmic pre-1911/1943 stem modernisation verified against dictionary!
    for cand in _modernize_archaic_stem(low):
        if cand in norm_map:
            return _apply_case(token, norm_map[cand])
        if cand in EXACT_COMMON_MAP:
            m2 = EXACT_COMMON_MAP[cand]
            if m2.lower() in norm_map:
                m2 = norm_map[m2.lower()]
            return _apply_case(token, m2)
        if cand in target_set:
            return _apply_case(token, cand)
        if len(cand) >= 3:
            sk_hits = target_skel.get(_skeleton(cand), set())
            if len(sk_hits) == 1:
                only = next(iter(sk_hits))
                if not has_existing_diacritic and _safe_skeleton_candidate(cand, only):
                    return _apply_case(token, only)
                if has_existing_diacritic and _can_drop_obsolete_paroxytone_accent(token, cand, only):
                    return _apply_case(token, only)

    # Direct unique accent restoration or obsolete paroxytone accent removal (>=3-letter words only)
    if len(low) >= 3:
        sk_orig = target_skel.get(_skeleton(low), set())
        if len(sk_orig) == 1:
            only = next(iter(sk_orig))
            if not has_existing_diacritic and _safe_skeleton_candidate(low, only):
                return _apply_case(token, only)
            if has_existing_diacritic and _can_drop_obsolete_paroxytone_accent(token, low, only):
                return _apply_case(token, only)

    return token


def _modernize_enclitics_and_contractions(text: str, norm: str) -> str:
    # Normalize primes and straight apostrophes to typographic ’ first
    text = text.replace("′", "’").replace("´", "’").replace("`", "’").replace("'", "’")

    # E’s MUST run BEFORE E’ so E’s -> És (never 'É s'!)
    text = re.sub(r"\bE’s\b", "És", text)
    text = re.sub(r"\bE’[ \t]*(?=[a-záéíóúâêôãõçA-ZÁÉÍÓÚÂÊÔÃÕÇ—«“])", "É ", text)
    text = re.sub(r"\bE’(?=\b)", "É", text)
    text = re.sub(r"(?m)\bO’(?=[ \t]|$)", "Ó", text)
    text = re.sub(r"\bA’[ \t]*s\b", "Às", text)
    text = re.sub(r"\bA’(?=[ \t])", "À", text)
    text = re.sub(r"\bÁ(?=[ \t]+[A-Za-zÀ-ÖØ-öø-ÿ’«])", "À", text)
    text = re.sub(r"\bÁs(?=[ \t]+[A-Za-zÀ-ÖØ-öø-ÿ’«])", "Às", text)
    text = re.sub(r"(?m)^á(?=[ \t]+[A-Za-zÀ-ÖØ-öø-ÿ’«])", "à", text)
    text = re.sub(r"(?<=[ \t(«—])á(?=[ \t]+[A-Za-zÀ-ÖØ-öø-ÿ’«])", "à", text)
    text = re.sub(r"(?<=[ \t(«])â(?=[ \t]+[a-záéíóúâêôãõçA-Z])", "à", text)
    text = re.sub(r"(?<=[ \t(«])ás(?=[ \t]+[a-záéíóúâêôãõçA-Z])", "às", text)
    # Modernise archaic consonant clusters around apostrophe elisions (off’rece -> of’rece, compr’hende -> compr’ende)
    text = re.sub(r"\b([Oo])ff’", r"\1f’", text)
    text = re.sub(r"([Cc]ompr)’hend", r"\1’end", text)

    # Old enclitic forms: vel-a -> vê-la, desfolhal-as -> desfolhá-las, pol-o -> pô-lo, ouvil-o -> ouvi-lo, eil-a -> ei-la
    def _fix_enclitic(m: re.Match) -> str:
        stem, vowel, pron = m.group(1), m.group(2), m.group(3)
        v_low = vowel.lower()
        if stem.lower() == "ei" and v_low == "":
            return f"{stem}-l{pron}"
        v_map = {"a": "á", "á": "á", "e": "ê", "ê": "ê", "é": "ê", "i": "i", "í": "i", "o": "ô", "ô": "ô", "ó": "ô", "u": "u", "ú": "u"}
        new_v = v_map.get(v_low, vowel)
        if vowel.isupper():
            new_v = new_v.upper()
        # Modernise archaic stem before attaching -lo/-la (e.g. envolvel-a, apreçal-o, recebel-as)
        full_inf = modernize_word(stem + v_low + "r", norm)
        if full_inf.lower().endswith("r") and len(full_inf) >= 3:
            base = full_inf[:-2]
            last_v = full_inf[-2]
            nv = v_map.get(last_v.lower(), last_v)
            return f"{base}{nv}-l{pron}"
        return f"{stem}{new_v}-l{pron}"

    text = re.sub(r"\b([Ee]i)l-(o|a|os|as)\b", r"\1-l\2", text)
    text = re.sub(r"\b([A-Za-zÀ-ÿ]*?)([aáeêéiíoôóuú])l-(o|a|os|as)\b", _fix_enclitic, text)
    # Missing mandatory accent on infinitive + -lo/-la (fixa-la -> fixá-la, debate-lo -> debatê-lo, bebe-lo -> bebê-lo; skip -mo-lo/-vo-lo)
    text = re.sub(
        r"\b([A-Za-zÀ-ÿ]+?)([ae])-(lo|la|los|las)\b",
        lambda m: m.group(0)
        if (m.group(1) + m.group(2)).lower().endswith(("mo", "vo", "no", "to"))
        else m.group(1) + ("á" if m.group(2) == "a" else "ê") + "-" + m.group(3),
        text,
    )

    # Apostrophe contractions d'elle -> dele, n'aquella -> naquela, d'este -> deste, lh'o -> lho
    contr_map = [
        (r"\b([DdNn])’aquell(e|a|es|as)\b", r"\1aquel\2"),
        (r"\b([DdNn])’aquel(e|a|es|as)\b", r"\1aquel\2"),
        (r"\b([DdNn])’aquillo\b", r"\1aquilo"),
        (r"\b([DdNn])’aquilo\b", r"\1aquilo"),
        (r"\b([DdNn])’ell(e|a|es|as)\b", r"\1el\2"),
        (r"\b([DdNn])’el(e|a|es|as)\b", r"\1el\2"),
        (r"\b([DdNn])’est(e|a|es|as)\b", r"\1est\2"),
        (r"\b([DdNn])’ess(e|a|es|as)\b", r"\1ess\2"),
        (r"\b([DdNn])’ist(o)\b", r"\1ist\2"),
        (r"\b([DdNn])’iss(o)\b", r"\1iss\2"),
        (r"\b([DdNn])’alli\b", r"\1ali"),
        (r"\b([DdNn])’ali\b", r"\1ali"),
        (r"\b([DdNn])’ah?[ií]\b", r"\1aí"),
        (r"\b([DdNn])’aqui\b", r"\1aqui"),
        (r"\b([DdNn])’onde\b", r"\1onde"),
        (r"\b([DdNn])’antes\b", r"\1antes"),
        (r"\b([DdNn])’outro(s?)\b", r"\1outro\2"),
        (r"\b([DdNn])’outra(s?)\b", r"\1outra\2"),
        (r"\b([Oo]utr)’ora\b", r"\1ora"),
        (r"\b([Nn])’ess’hora\b", r"\1ess’hora"),
        (r"\b([Nn])’h?um’hora\b", r"\1um’hora"),
        (r"\b([Nn])’h?um\b", r"\1um"),
        (r"\b([Nn])’h?uma\b", r"\1uma"),
        (r"\b([Nn])’h?uns\b", r"\1uns"),
        (r"\b([Nn])’h?umas\b", r"\1umas"),
        (r"\b([Qq])’um\b", r"\1u’um"),
        (r"\b([Ll]h)’(o|a|os|as)\b", r"\1\2"),
        (r"\b([MmTt])’(o|a|os|as)\b", r"\1\2"),
        (r"\b([A-Za-zÀ-ÿ]+)-t’(o|a|os|as)\b", r"\1-t\2"),
        (r"\b([Dd]ir-se)-h[aá]\b", r"\1-á"),
    ]
    for pat, rep in contr_map:
        text = re.sub(pat, rep, text)

    return text


def clean_typography(text: str) -> str:
    """Book-grade Lusophone typography cleaner."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    for bad in ("\u00ad", "\ufeff", "\u200b", "\u200c", "\u200d", "\u200e", "\u200f", "\u2060"):
        text = text.replace(bad, "")
    text = text.replace("ſ", "s").replace("\ufb01", "fi").replace("\ufb02", "fl").replace("\u2015", "—")
    text = text.replace("¿", "").replace("¡", "")
    text = text.replace("_", "")

    # Strip MediaWiki leading ':' indentation and dotted separator lines
    cleaned_lines = []
    for ln in text.split("\n"):
        s = ln.strip()
        if s.startswith(":"):
            s = s.lstrip(":").strip()
        # Strip horizontal separator lines of dots, middle-dots, asterisks, or multiple dashes
        if re.match(r"^[·.*\-—–\s]{5,}$", s) and not re.match(r"^—\s*[A-Za-zÀ-ÿ]", s):
            continue
        # Strip Gutenberg +HEADER+ or =HEADER=
        if re.match(r"^(?:\+[^+]+\+|=[^=]+=)$", s):
            continue
        cleaned_lines.append(s)
    text = "\n".join(cleaned_lines)

    # Normalise apostrophes
    text = text.replace("′", "’").replace("'", "’")

    # Normalise ellipses (.., ..., . . ., !.., ?.., ..,) -> … (HORIZONTAL space [ \t] only!)
    text = re.sub(r"(?:\.[ \t]*){3,}", "…", text)
    text = re.sub(r"\.\.+", "…", text)
    text = text.replace("…,", "…")

    # Normalise dashes (--, en-dash –, spaced hyphen ' - ', leading '- ', trailing ' -' or word-final '-')
    text = re.sub(r"[ \t]*—{2,}[ \t]*", " — ", text)
    text = re.sub(r"[ \t]*--[ \t]*", " — ", text)
    text = re.sub(r"…[-–][ \t]*", "… — ", text)
    text = re.sub(r"—([ \t]*[^—\n]+?)[ \t]+[-–](?=[,;:.!?])", r"—\1 —", text)
    text = re.sub(r"[ \t]+[-–][ \t]+", " — ", text)
    text = re.sub(r"(?m)^[-–][ \t]*", "— ", text)
    text = re.sub(r"(?m)^—(?=[A-Za-zÀ-ÿ«“])", "— ", text)
    text = re.sub(r"(?m)[ \t]+[-–]$", " —", text)
    text = re.sub(r"(?m)([a-záéíóúâêôãõç])-$", r"\1 —", text)
    # Space tight em-dashes cleanly (e.g. 'cor,—frio', 'esparze—quanta flor—', 'agro!—tocando')
    text = re.sub(r"([A-Za-zÀ-ÿ0-9,!?;:…])—(?=[A-Za-zÀ-ÿ0-9«])", r"\1 — ", text)
    text = re.sub(r"([A-Za-zÀ-ÿ0-9])—(?=[.,!?;:…\n]|$)", r"\1 —", text)
    text = re.sub(r"([,!?;:…])—(?=\n|$)", r"\1 —", text)

    # Convert straight double quotes "..." and curly “...” to paired «…» and strip continuation quotes
    text = text.replace("“", "«").replace("”", "»")
    # Fix broken Bilac closing-for-opening quote: direi:”Amai -> direi: «Amai
    text = re.sub(r":[ \t]*»(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])", ": «", text)

    # Convert straight " line by line / across poem keeping open/close state
    if '"' in text:
        lines = text.split("\n")
        new_lines = []
        in_q = False
        for ln in lines:
            # Strip 19th-c. continuation '"' at start of stanza/line when already inside an open quote!
            if in_q and ln.startswith('"'):
                if ln.count('"') == 1 and not ln.rstrip().endswith(('"', '".', '"!', '"?', '";', '",', '"…')):
                    ln = ln[1:].lstrip()
                elif ln.count('"') == 2 and ln.rstrip().endswith(('"', '".', '"!', '"?', '"…')):
                    ln = ln[1:].lstrip()
            out_chars = []
            for idx, ch in enumerate(ln):
                if ch == '"':
                    if not in_q:
                        out_chars.append("«")
                        in_q = True
                    else:
                        out_chars.append("»")
                        in_q = False
                else:
                    out_chars.append(ch)
            new_lines.append("".join(out_chars))
        text = "\n".join(new_lines)

    # Strip 19th-c. continuation « or » at the start of consecutive verse lines inside a single speech
    lines = text.split("\n")
    fixed_q_lines = []
    open_guil = 0
    for i, ln in enumerate(lines):
        # Leading » used as continuation quote (Garrett Rosa sem Espinhos)
        if ln.startswith("» ") or (ln.startswith("»") and len(ln) > 1 and ln[1].isalpha()):
            ln = ln[1:].lstrip()
        # Leading « when previous quote is still unclosed and this line doesn't close then reopen
        if open_guil > 0 and ln.startswith("«"):
            # Only strip if it's a continuation guillemet (no matching » before another «)
            ln = ln[1:].lstrip()
        open_guil += ln.count("«") - ln.count("»")
        if open_guil < 0:
            open_guil = 0
        fixed_q_lines.append(ln)
    text = "\n".join(fixed_q_lines)

    # Clean punctuation spacing (HORIZONTAL space [ \t] only — never collapse newlines!)
    text = re.sub(r"[ \t]+([!?;:,])", r"\1", text)
    text = re.sub(r"([«(])[ \t]+", r"\1", text)
    text = re.sub(r"[ \t]+([»)])", r"\1", text)
    text = re.sub(r"([A-Za-zÀ-ÿ!?])[ \t]+…", r"\1…", text)
    text = re.sub(r"…(?=[A-Za-zÀ-ÿ])", "… ", text)
    text = re.sub(r":«", ": «", text)
    text = re.sub(r" {2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# Phrases in another language inside a Portuguese poem: never run through the Portuguese moderniser.
FOREIGN_PHRASES = [
    "Can you dance the tarantella",
    # Nobre, «Poveiro»: the fishermen's vow is printed in italics, in their own speech («si», «fôri», «intieiro»)
    "si o barco fôri intieiro",
]


def modernize_poem_text(text: str, author: str) -> str:
    """Clean typography and modernise orthography according to the poet's national norm."""
    norm = POET_NORM.get(author, "PT")
    text = clean_typography(text)
    text = _modernize_enclitics_and_contractions(text, norm)

    # Pre-map 16th-c. nasal tildes (ũa, algũa, nenhũa, tẽe) before tokenization
    text = re.sub(r"\b([UuŨũ])a(s?)\b", lambda m: ("U" if m.group(1).isupper() else "u") + "ma" + m.group(2), text)
    text = re.sub(r"\b([Hh])ũa(s?)\b", lambda m: ("U" if m.group(1).isupper() else "u") + "ma" + m.group(2), text)
    text = re.sub(r"\b([Aa]lg)ũa(s?)\b", r"\1uma\2", text)
    text = re.sub(r"\b([Nn]enh)ũa(s?)\b", r"\1uma\2", text)
    text = re.sub(r"\btẽe\b", "têm", text)

    # AO90 auxiliary/compound normalisations & contextual verb/preposition disambiguations
    text = re.sub(
        r"\b([Hh])(a|á|as|ás|ei|ão)-de\b",
        lambda m: m.group(1) + {"a": "á", "as": "ás"}.get(m.group(2), m.group(2)) + " de",
        text,
    )
    text = re.sub(r"\bhades\b", "hás de", text)
    text = re.sub(r"\b([Ee]ntre)-(abr(?:ir|indo|iu)|abert[oa]s?)\b", r"\1\2", text)
    text = re.sub(r"\b([Ss]emi)-deia\b", r"\1deia", text)
    text = re.sub(r"\b([Mm]eia)[ \t]+noite\b", r"\1-noite", text)
    text = re.sub(r"\bPor-do-Sol\b", "Pôr do Sol", text)
    text = re.sub(r"\bpor-do-sol\b", "pôr do sol", text)
    text = re.sub(r"\b([Pp]or)[ \t]+traz\b", r"\1 trás", text)
    text = re.sub(r"\b(que|e)[ \t]+doe\b", r"\1 dói", text)
    text = re.sub(r"\b(à|À)[ \t]+mingua\b", r"\1 míngua", text)

    # Contextual closed-class disambiguations BEFORE word-by-word pass:
    # 1. Clause-initial 'Si ' (= 'Se ') in pre-1943 Brazilian/Portuguese spelling (not 'para si', 'em si', 'de si'!)
    text = re.sub(r"(?m)^Si\s+(?=[a-záéíóúâêôãõç])", "Se ", text)
    text = re.sub(r"([.!?;:—]\s+)Si\s+(?=[a-záéíóúâêôãõç])", r"\1Se ", text)

    # 2. Unaccented 'ha'/'Ha' verb (= 'há'/'Há') and 'ja'/'Ja' (= 'já'/'Já') and 'ca'/'Ca' (= 'cá') and 'la'
    text = re.sub(r"\bHa\b", "Há", text)
    text = re.sub(r"\bha\b", "há", text)
    text = re.sub(r"\bJa\b", "Já", text)
    text = re.sub(r"\bja\b", "já", text)
    # Unaccented «es tu» of the 1840s–60s prints (= «és tu»); «es» alone is not a Portuguese word
    text = re.sub(r"\b([Ee])s(?=[ \t]+tu\b)", lambda m: ("É" if m.group(1) == "E" else "é") + "s", text)

    # 3. Conjunction 'Porem'/'porem' (guard against 'a porem', 'de porem', 'para porem', 'sem porem', 'por porem')
    text = re.sub(r"(?m)^Porem\b", "Porém", text)
    text = re.sub(r"(?<![a-záéíóúâêôãõç])\bporem\b", lambda m: "porém", text)
    text = re.sub(r"\b(a|de|para|sem|por|em)\s+porém\b", r"\1 porem", text, flags=re.IGNORECASE)

    # 4. Prepositional tonic 'vós' ('em vos', 'de vos', 'a vos', 'por vos', 'ante vos', 'entre vos', 'para vos', 'contra vos', 'sem vos', 'sobre vos')
    text = re.sub(
        r"\b(em|de|por|ante|entre|para|contra|sem|sobre)\s+vos\b(?=\s*[,.;:!?—\n]|\s+(?:os|as|o|a|um|uma|não|nao|nam|nom|meus|minha|sois|estão|vejo|ponho|confia|mesmo))",
        r"\1 vós",
        text,
        flags=re.IGNORECASE,
    )

    # 4b. Foreign-language phrases are shielded from the Portuguese word pass (audit 3, d85: «the tarantella»
    #     had become «te tarantela»). Each phrase is restored byte for byte afterwards.
    shielded: list[str] = []

    def _shield(m: re.Match) -> str:
        shielded.append(m.group(0))
        return f"\ue000{len(shielded) - 1}\ue001"

    for foreign in FOREIGN_PHRASES:
        text = re.sub(re.escape(foreign), _shield, text)

    # 5. Word-by-word dictionary-verified pass (handling hyphenated compounds cleanly too)
    def _repl_word(m: re.Match) -> str:
        tok = m.group(0)
        # Do not alter enclitic pronoun tails after hyphen (-lo, -la, -los, -las, -no, -na, -me, -te, -se, -lhe, -nos, -vos)
        if "-" in tok:
            parts = tok.split("-")
            if len(parts) == 2 and parts[1].lower() in ("lo", "la", "los", "las", "no", "na", "nos", "nas", "me", "te", "se", "lhe", "lhes", "vos", "o", "a", "os", "as"):
                return modernize_word(parts[0], norm) + "-" + parts[1]
            return "-".join(modernize_word(p, norm) for p in parts)
        return modernize_word(tok, norm)

    # Match words (including 16th-c. nasal tildes ũ/ẽ and internal hyphens, NOT apostrophes so d’alma / minh’alma stay metric!)
    text = re.sub(r"[A-Za-zÀ-ÖØ-öø-ÿũŨẽẼĩĨõÕ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿũŨẽẼĩĨõÕ]+)*", _repl_word, text)

    text = re.sub(r"\ue000(\d+)\ue001", lambda m: shielded[int(m.group(1))], text)

    # Final typography polish
    text = clean_typography(text)
    return text


def format_sonnet_4433(text: str) -> str:
    """Split a 14-line single-block or mis-grouped sonnet cleanly into 4+4+3+3 stanzas."""
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    if len(lines) != 14:
        return text
    return "\n\n".join([
        "\n".join(lines[0:4]),
        "\n".join(lines[4:8]),
        "\n".join(lines[8:11]),
        "\n".join(lines[11:14]),
    ])


def regroup_uniform_stanzas(text: str, size: int | list[int]) -> str:
    """Regroup non-empty verse lines into exact strophic pattern (e.g. 6 or [5, 4, 5, 4, ...])."""
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    if isinstance(size, int):
        if len(lines) % size != 0:
            return text
        chunks = ["\n".join(lines[i : i + size]) for i in range(0, len(lines), size)]
        return "\n\n".join(chunks)
    else:
        if sum(size) != len(lines):
            return text
        chunks = []
        pos = 0
        for sz in size:
            chunks.append("\n".join(lines[pos : pos + sz]))
            pos += sz
        return "\n\n".join(chunks)
