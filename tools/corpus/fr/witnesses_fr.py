#!/usr/bin/env python3
"""
Second witnesses for the French corpus (Reader's Poems).

Every reading that departs from the cached source of a poem, and every pre-1931 publication that the
cached source page does not itself prove, is tied here to a public-domain piece held in the local cache
(tools/.cache, fetched through wikisource_helper). `verify_witnesses()` is called by build_fr.py: the
build stops if a witness is missing from the cache or no longer carries the quoted words.

Nothing in this file is typed from memory: each quote was copied out of the cached piece named beside it.
"""

import re
import unicodedata

import wikisource_helper as wh
from bs4 import BeautifulSoup


def _ws(page: str) -> tuple[str, str]:
    return ("ws", page)


def _ia(item: str) -> tuple[str, str]:
    return ("ia", item)


# Short names used in WITNESSES, SOURCES.md and philology_fr.py
PM1904 = _ws("Les Poètes maudits/Arthur Rimbaud")  # Verlaine, Œuvres complètes, t. IV, Vanier (Messein), 1904
B1912_118 = _ws("Page:Berrichon - Jean-Arthur Rimbaud, 1912.djvu/118")  # Mercure de France, 1912
B1912_120 = _ws("Page:Berrichon - Jean-Arthur Rimbaud, 1912.djvu/120")
B1912_164 = _ws("Page:Berrichon - Jean-Arthur Rimbaud, 1912.djvu/164")
ILLUM_MS = _ws("Page:Rimbaud - Les Illuminations, ms, NAF 14123.djvu/54")  # autograph, BnF NAF 14123, f. 24
HERICAULT_418 = _ws("Page:Charles d Orléans - Poésies complètes, Flammarion, 1915.djvu/418")
HERICAULT_419 = _ws("Page:Charles d Orléans - Poésies complètes, Flammarion, 1915.djvu/419")
DELIE_1862 = _ia("delieobjetdeplu00scgoog")  # Délie, Lyon, Scheuring, 1862 (OCR of the scan)
NRF_1919_06 = _ia("la-nouvelle-revue-francaise_1919-06-01_6_69")  # NRF n° 69, 1er juin 1919
NRF_1929_12 = _ia("la-nouvelle-revue-francaise_1929-12_33_195")  # NRF n° 195, 1er décembre 1929
THIBAUDET_1923 = _ia("paulvalry00thibuoft")  # A. Thibaudet, Paul Valéry, Grasset (Les Cahiers verts), 1923
LIVRE_SONNETS_1893 = _ws("Le Livre des sonnets/Tant que mes yeus pourront larmes espandre")  # Lemerre, 1893
SAVOIR_AIMER_1904 = _ws("Savoir aimer/Les Mains")  # G.-N. Humilis, Savoir aimer, 1904
CREPET_1861_AVRIL = _ws("Les Poëtes français/Avril (Belleau)")  # Les Poëtes français, dir. E. Crépet, Gide, 1861
NELLIGAN_1903_PREFACE = _ws("Page:Émile Nelligan et son œuvre.djvu/26")  # préface de L. Dantin, 1903, p. X
VALERY_OC3_1933 = _ws("Livre:Valéry - Œuvres de Paul Valery, Vol 3, 1933.djvu")  # table of the edition followed

# (author, title) -> list of (what it proves, witness, words that must be found in the cached witness)
WITNESSES: dict[tuple[str, str], list[tuple[str, tuple[str, str], str]]] = {
    ("Arthur Rimbaud", "Le Bateau ivre"): [
        ("« Planche folle » (source : Plante)", PM1904, "Planche folle, escorté des hippocampes noirs"),
        ("« Planche folle »", B1912_120, "Planche folle, escorté des hippocampes noirs"),
        ("« Presque île » (source : Presqu’île)", PM1904, "Presque île, ballottant sur mes bords"),
        ("« tristesses » (source : tristesse)", PM1904, "plein de tristesses, lâche"),
        ("« lenteurs » (source : lenteur)", PM1904, "des mers avec lenteurs"),
        ("« mufle » (source : muffle)", PM1904, "forcer le mufle aux Océans"),
        ("« lactescent » (source : latescent)", B1912_118, "et lactescent"),
    ],
    ("Arthur Rimbaud", "Voyelles"): [
        ("« bombinent » (source : bombillent)", B1912_164, "Qui bombinent autour des puanteurs cruelles"),
    ],
    ("Arthur Rimbaud", "Aube"): [
        ("« blond », absent de l’imprimé de 1886", ILLUM_MS, "Je ris au wasserfall blond qui s’échevela"),
    ],
    ("Louise Labé", "Tant que mes yeux pourront larmes épandre"): [
        ("« tes grâces » (source : ces graces)", LIVRE_SONNETS_1893, "Du mignart Lut, pour tes graces chanter"),
    ],
    ("Germain Nouveau", "Les Mains"): [
        ("« leurs pâleurs » (source : leur pâleurs)", SAVOIR_AIMER_1904, "fondant leurs pâleurs mates"),
        ("« Celles » (source : Celle)", SAVOIR_AIMER_1904, "Celles de l’humble vieille"),
        ("« Ce sont vos mains » (source : Ce sont-vos)", SAVOIR_AIMER_1904, "Ce sont vos mains qui font la caresse"),
    ],
    ("Remy Belleau", "Avril"): [
        ("« Émaillent » (source : Emaillant)", CREPET_1861_AVRIL, "Emaillent de mille fleurs"),
        ("« babillards » (source : labillars)", CREPET_1861_AVRIL, "Mille fredons babillars"),
        ("« féconde » (source : ſeconde)", CREPET_1861_AVRIL, "Et sa féconde rosée"),
    ],
    ("Émile Nelligan", "Clair de lune intellectuel"): [
        ("« des fontaines » (source : de fontaines)", NELLIGAN_1903_PREFACE, "En un jardin sonore, au soupir des fontaines"),
    ],
    ("Charles d’Orléans", "Allez-vous-en, allez, allez"): [
        ("texte d’Héricault, même leçon sur la page du fac-similé", HERICAULT_418, "Soussy, Soing et Merencolie"),
        ("fin du rondeau", HERICAULT_419, "Et ce par qui vous revendrez"),
    ],
    ("Maurice Scève", "Délie, XXIV (« Quand l’œil aux champs est d’éclairs ébloui »)"): [
        ("dizain XXIV dans l’édition de 1862 (OCR)", DELIE_1862, "Des foubdaitts feuz du Cielfe contregarde"),
        ("dernier vers (OCR)", DELIE_1862, "Car feulement pour t' adorer te vis"),
    ],
    ("Catherine Pozzi", "Ave"): [
        ("paru dans la NRF du 1er décembre 1929", NRF_1929_12, "le DÉCEMBRE 1929"),
        ("texte (OCR)", NRF_1929_12, "Feu sans foyer dont j'ai fait tout mon jour"),
        ("sommaire : Ave, Karin Pozzi", NRF_1929_12, "KARIN POZZI"),
    ],
    ("Paul Valéry", "Palme"): [
        ("paru dans la NRF du 1er juin 1919", NRF_1919_06, "le JUIN 1919"),
        ("texte", NRF_1919_06, "De sa grâce redoutable"),
        ("texte, dernière strophe", NRF_1919_06, "A s’accroître de ses dons"),
        ("Palme clôt Charmes", THIBAUDET_1923, "Palme, sur lequel se terminent Charmes"),
    ],
    ("Paul Valéry", "Le Vin perdu"): [
        ("sonnet cité en entier en 1923", THIBAUDET_1923, "Jeté, comme offrande au néant"),
        ("dernier vers", THIBAUDET_1923, "Les figures les plus profondes"),
    ],
    ("Paul Valéry", "La Dormeuse"): [
        ("premier quatrain cité en 1923", THIBAUDET_1923, "Quels secrets dans son cœur brûle ma jeune amie"),
        ("sonnet de Charmes", THIBAUDET_1923, "le thème de la Dormeuse dans un des sonnets de Charmes"),
    ],
    ("Paul Valéry", "Les Pas"): [
        ("dernier quatrain cité en 1923", THIBAUDET_1923, "Car j'ai vécu de vous attendre"),
    ],
    ("Paul Valéry", "Les Grenades"): [
        ("pièce nommée en 1923 (texte non cité)", THIBAUDET_1923, "la Ceinture, les Grenades, le Sylphe"),
    ],
    ("Paul Valéry", "Cantique des colonnes"): [
        ("pièce nommée en 1923 (texte non cité)", THIBAUDET_1923, "Lisez le Cantique des Colonnes"),
    ],
}

# Proofs that hold for a whole recueil
GENERAL_WITNESSES: list[tuple[str, tuple[str, str], str]] = [
    ("Charmes existe comme livre en 1923", THIBAUDET_1923, "il écrivit les poèmes de Charmes"),
    ("Thibaudet, Grasset, 1923", THIBAUDET_1923, "Copyright by Bernard Grasset 1923"),
    ("section « Charmes » de l’édition de 1933 suivie pour le texte", VALERY_OC3_1933, "Charmes"),
]


def witness_url(w: tuple[str, str]) -> str:
    kind, ref = w
    if kind == "ws":
        return "https://fr.wikisource.org/wiki/" + ref.replace(" ", "_")
    return f"https://archive.org/details/{ref}"


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).replace("’", "'").replace("ʼ", "'").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()


_TEXT_CACHE: dict[tuple[str, str], str] = {}


def witness_text(w: tuple[str, str]) -> str:
    """Plain text of a cached witness (cache only: wikisource_helper never refetches what it holds)."""
    if w in _TEXT_CACHE:
        return _TEXT_CACHE[w]
    kind, ref = w
    if kind == "ws":
        data = wh.ws_api("fr", {"action": "parse", "page": ref, "prop": "text", "redirects": "1"})
        raw = data.get("parse", {}).get("text", {}).get("*", "")
        txt = BeautifulSoup(raw, "html.parser").get_text(" ") if raw else ""
    else:
        txt = wh._cached_get(f"https://archive.org/download/{ref}/{ref}_djvu.txt")
    _TEXT_CACHE[w] = _fold(txt)
    return _TEXT_CACHE[w]


def verify_witnesses() -> list[str]:
    """Return the list of witness quotes that are NOT found in the cache (empty list = all proven)."""
    missing: list[str] = []
    rows = [(f"{a} — {t}", what, w, q) for (a, t), lst in WITNESSES.items() for what, w, q in lst]
    rows += [("(recueil)", what, w, q) for what, w, q in GENERAL_WITNESSES]
    for label, what, w, quote in rows:
        if _fold(quote) not in witness_text(w):
            missing.append(f"{label}: {what}: « {quote} » introuvable dans {witness_url(w)}")
    return missing


if __name__ == "__main__":
    bad = verify_witnesses()
    for b in bad:
        print("MISSING", b)
    print(f"{sum(len(v) for v in WITNESSES.values()) + len(GENERAL_WITNESSES)} witness quotes checked, {len(bad)} missing")
