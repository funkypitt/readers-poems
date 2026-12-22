#!/usr/bin/env python3
"""
Builds the philologically verified 365-poem German public-domain anthology (`de`)
for Reader's Poems v1.1.0 (`tools/corpus/de/raw_de.json`).

Sources (100% local-cache backed via `wikisource_helper`, zero `Die zehnte Muse` / `poetrydb.org`):
1. `curated_texts_de.py`: 114 proofread, orthographically harmonised pre-1750 Reformation & Baroque
   masterpieces and newly added canonical German/Austrian/Swiss anthology poems from public-domain
   editions (`de.wikisource.org`, Project Gutenberg, and pre-1931 Internet Archive editions).
2. `de.wikisource.org` (`WIKISOURCE_ITEMS`): 251 verified poems from scholarly/first-edition
   Wikisource transcriptions, with systematic repair of DjVu page-break stanza splits, collapsed
   stanzas, paratext/dedication headers, Fraktur continuation quotes, typography, and 18th/19th-c.
   orthographic inconsistencies.

Uniform worldwide copyright compliance:
- Every poet has `authorDeath <= 1945`.
- Every poem has verified first printed publication `year <= 1930` (with `posthumousPre1931: True`
  whenever `year > authorDeath`).
"""

import json
import re
import sys
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools")
sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools/corpus/de")

from wikisource_helper import ws_api, clean_poem_text
from schedule_corpus import schedule_poems
from curated_texts_de import CURATED_POEMS

OUT_DIR = Path("/home/freedomfighter/code/readers-poems/tools/corpus/de")
RAW_OUT = OUT_DIR / "raw_de.json"
POEMS_OUT = Path("/home/freedomfighter/code/readers-poems/poems/poems_de.json")

# Complete poet biographical registry (ALL authorDeath <= 1945)
POETS: dict[str, tuple[int, int]] = {
    # Renaissance, Reformation & Barock
    "Martin Luther": (1483, 1546),
    "Philipp Nicolai": (1556, 1608),
    "Josua Stegmann": (1588, 1632),
    "Martin Opitz": (1597, 1639),
    "Friedrich von Logau": (1605, 1655),
    "Simon Dach": (1605, 1659),
    "Paul Gerhardt": (1607, 1676),
    "Paul Fleming": (1609, 1640),
    "Michael Franck": (1609, 1667),
    "Andreas Gryphius": (1616, 1664),
    "Christian Hoffmann von Hofmannswaldau": (1616, 1679),
    "Hans Jakob Christoffel von Grimmelshausen": (1622, 1676),
    "Angelus Silesius": (1624, 1677),
    "Catharina Regina von Greiffenberg": (1633, 1694),
    "Joachim Neander": (1650, 1680),
    "Johann Christian Günther": (1695, 1723),

    # Aufklärung, Empfindsamkeit, Sturm und Drang & Klassik
    "Christian Fürchtegott Gellert": (1715, 1769),
    "Friedrich Gottlieb Klopstock": (1724, 1803),
    "Gotthold Ephraim Lessing": (1729, 1781),
    "Gottlieb Konrad Pfeffel": (1736, 1809),
    "Christian Friedrich Daniel Schubart": (1739, 1791),
    "Matthias Claudius": (1740, 1815),
    "Johann Gottfried Herder": (1744, 1803),
    "Gottfried August Bürger": (1747, 1794),
    "Ludwig Christoph Heinrich Hölty": (1748, 1776),
    "Johann Wolfgang von Goethe": (1749, 1832),
    "Friedrich Schiller": (1759, 1805),
    "Johann Gaudenz von Salis-Seewis": (1762, 1834),
    "Friedrich Hölderlin": (1770, 1843),

    # Romantik
    "Sophie Mereau": (1770, 1806),
    "Novalis": (1772, 1801),
    "Ludwig Tieck": (1773, 1853),
    "Clemens Brentano": (1778, 1842),
    "Karoline von Günderrode": (1780, 1806),
    "Adelbert von Chamisso": (1781, 1838),
    "Justinus Kerner": (1786, 1862),
    "Ludwig Uhland": (1787, 1862),
    "Joseph von Eichendorff": (1788, 1857),
    "Friedrich Rückert": (1788, 1866),
    "Gustav Schwab": (1792, 1850),
    "Wilhelm Müller": (1794, 1827),
    "August von Platen": (1796, 1835),
    "Louise Hensel": (1798, 1876),
    "Wilhelm Hauff": (1802, 1827),

    # Biedermeier, Vormärz, Realismus & Neunzehntes Jahrhundert
    "Franz Grillparzer": (1791, 1872),
    "Annette von Droste-Hülshoff": (1797, 1848),
    "Heinrich Heine": (1797, 1856),
    "August Heinrich Hoffmann von Fallersleben": (1798, 1874),
    "August Kopisch": (1799, 1853),
    "Nikolaus Lenau": (1802, 1850),
    "Eduard Mörike": (1804, 1875),
    "Ferdinand Freiligrath": (1810, 1876),
    "Friedrich Hebbel": (1813, 1863),
    "Emanuel Geibel": (1815, 1884),
    "Theodor Storm": (1817, 1888),
    "Georg Herwegh": (1817, 1875),
    "Gottfried Keller": (1819, 1890),
    "Theodor Fontane": (1819, 1898),
    "Georg Weerth": (1822, 1856),
    "Conrad Ferdinand Meyer": (1825, 1898),
    "Marie von Ebner-Eschenbach": (1830, 1916),
    "Wilhelm Busch": (1832, 1908),
    "Ada Christen": (1839, 1901),
    "Detlev von Liliencron": (1844, 1909),
    "Friedrich Nietzsche": (1844, 1900),
    "Carl Spitteler": (1845, 1924),

    # Moderne & Expressionismus (ALL authorDeath <= 1945, ALL poems <= 1930)
    "Arno Holz": (1863, 1929),
    "Richard Dehmel": (1863, 1920),
    "Stefan George": (1868, 1933),
    "Else Lasker-Schüler": (1869, 1945),
    "Christian Morgenstern": (1871, 1914),
    "Hugo von Hofmannsthal": (1874, 1929),
    "Karl Kraus": (1874, 1936),
    "August Stramm": (1874, 1915),
    "Rainer Maria Rilke": (1875, 1926),
    "Erich Mühsam": (1878, 1934),
    "Joachim Ringelnatz": (1883, 1934),
    "Ernst Stadler": (1883, 1914),
    "Paul Boldt": (1885, 1921),
    "Hugo Ball": (1886, 1927),
    "Georg Heym": (1887, 1912),
    "Georg Trakl": (1887, 1914),
    "Jakob van Hoddis": (1887, 1942),
    "Alfred Lichtenstein": (1889, 1914),
    "Klabund": (1890, 1928),
    "Franz Werfel": (1890, 1945),
    "Kurt Tucholsky": (1890, 1935),
}


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFD", s).lower()
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\W_]+", "", s)


def fuzzy_title_key(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = (
        s.replace("æ", "ae")
        .replace("œ", "oe")
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("ß", "ss")
        .replace("th", "t")
        .replace("c", "k")
        .replace("ph", "f")
    )
    return re.sub(r"[\W_]+", "", s)


# Pages whose first verses repeat the title (the generic heading stripper would eat them).
# page -> exact printed heading line to remove.
OPENING_REPEATS_TITLE: dict[str, str] = {
    # Source opens: "John Maynard!" / „Wer ist John Maynard?“ / „John Maynard war unser Steuermann,
    "John Maynard (Fontane)": "John Maynard.",
}


def extract_de_poem(page: str, clean_title: str, author: str = "") -> str | None:
    data = ws_api("de", {
        "action": "parse",
        "page": page,
        "prop": "text",
        "redirects": "1",
    })
    if "parse" not in data:
        return None
    raw_html = data["parse"]["text"]["*"]

    # Check #textdaten to guarantee zero Maximilian Bern / Die zehnte Muse contamination
    soup_meta = BeautifulSoup(raw_html, "html.parser")
    td = soup_meta.select_one("#textdaten")
    if td:
        td_txt = td.get_text(" ", strip=True).lower()
        if "zehnte muse" in td_txt or "maximilian bern" in td_txt:
            raise RuntimeError(f"BANNED SOURCE (Die zehnte Muse) detected on page '{page}'!")

    raw_html = re.sub(
        r'(?:</p>\s*)?<div[^>]*class="[^"]*ws-noexport[^"]*"[^>]*>\s*<span[^>]*class="[^"]*zeilennummer[^"]*"[^>]*>[^<]*</span>\s*</div>\s*(?:<p>)?',
        "",
        raw_html,
    )

    soup = BeautifulSoup(raw_html, "html.parser")
    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .zeilennummer, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, .footnote, "
        "table.navbox, .sister-project, #ws-data, #textdaten, .ws-summary, .headertemplate, "
        ".footertemplate, .quality-msg, .interwiki-info, .references, ol.references"
    ):
        bad.decompose()

    poem_divs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
    parts = []
    if poem_divs:
        for div in poem_divs:
            txt_preview = div.get_text().strip()
            if txt_preview.startswith(("Anmerk.", "Anmerkung:", "Fußnote")):
                continue
            for p in div.find_all("p"):
                p.insert_after("\n\n")
                p.unwrap()
            for br in div.find_all("br"):
                nxt = br.next_sibling
                if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
                    br.decompose()
                else:
                    br.replace_with("\n")
            t = div.get_text()
            lines = [ln.strip() for ln in t.split("\n")]
            out_lines = []
            prev_empty = True
            for ln in lines:
                if not ln:
                    if not prev_empty:
                        out_lines.append("")
                    prev_empty = True
                else:
                    out_lines.append(ln)
                    prev_empty = False
            while out_lines and not out_lines[-1]:
                out_lines.pop()
            if out_lines:
                parts.append("\n".join(out_lines))
    else:
        root = soup.select_one(".mw-parser-output") or soup
        dls = root.find_all("dl", recursive=False)
        for dl in dls:
            dds = dl.find_all("dd", recursive=False)
            stanza_lines = []
            for dd in dds:
                for sub_dl in dd.find_all("dl"):
                    sub_dl.decompose()
                s = dd.get_text().strip()
                if s:
                    stanza_lines.append(s)
            if stanza_lines:
                parts.append("\n".join(stanza_lines))

    if not parts:
        return None

    text = clean_poem_text("\n\n".join(parts))
    lines = text.split("\n")

    kp_base = re.sub(r"\s*\([^)]*\)\s*$", "", page)
    ft = fuzzy_title_key(clean_title)
    fp = fuzzy_title_key(kp_base)
    author_last = author.split()[-1].lower() if author else ""

    changed = True
    if page in OPENING_REPEATS_TITLE:
        # The poem itself opens with lines that repeat its title: strip the printed heading only
        # (one exact line), never the verses below it.
        heading = OPENING_REPEATS_TITLE[page]
        assert lines[0].strip() == heading, f"{page}: expected heading {heading!r}, got {lines[0]!r}"
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines.pop(0)
        changed = False
    while changed and len(lines) >= 2:
        changed = False
        l0 = lines[0].strip()
        has_blank_after = len(lines) >= 3 and not lines[1].strip()

        if "" in lines[:4]:
            b_idx = lines.index("")
            if 1 <= b_idx <= 3:
                block_text = " ".join(lines[:b_idx])
                block_clean = re.sub(r"\b(?:Ballade|Erzählung|Ode|Lied|Sonett)\.?$", "", block_text, flags=re.IGNORECASE).strip()
                block_clean = re.sub(
                    r"\s+von\s+(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel|[A-ZÄÖÜ][\w\.\s-]+)$",
                    "",
                    block_clean,
                    flags=re.IGNORECASE,
                ).strip()
                block_clean = re.sub(r"^[IVXLCDM]+[\.\)]\s*", "", block_clean).strip()
                fb = fuzzy_title_key(block_clean)
                if fb and (
                    fb in (ft, fp)
                    or (
                        len(fb) >= 5
                        and (fb in ft or ft in fb or fb in fp or fp in fb)
                        and len(block_clean) <= max(len(clean_title), len(kp_base)) + 16
                    )
                ):
                    lines = lines[b_idx + 1 :]
                    changed = True
                    while lines and not lines[0].strip():
                        lines.pop(0)
                    continue

        m_num = re.match(r"^(?:\d+|[IVXLCDM]+)[\.\)]\s+(.+)$", l0)
        if m_num:
            f_rest = fuzzy_title_key(m_num.group(1))
            if f_rest and (f_rest in (ft, fp) or ft in f_rest or fp in f_rest):
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

        if len(l0) >= 4 and l0 == l0.upper() and any(c.isalpha() for c in l0):
            f0 = fuzzy_title_key(l0)
            if f0 and (f0 in (ft, fp) or ft in f0 or fp in f0):
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

        if (
            l0
            in (
                "Aus dem Wallenstein.",
                "GAZELLA DORCAS",
                "CAPRI. PICCOLA MARINA",
                "IM JARDIN DES PLANTES, PARIS",
                "JARDIN DU LUXEMBOURG",
                "PARIS, JARDIN DES PLANTES",
                "Im Walde bei Lubowitz.",
                "An meinen Bruder.",
                "Der deutschen Sozialdemokratie gewidmet",
                "(Erneuert.)",
                "(Vom Dichter revidirt.)",
                "(Reinschrift, in Entwurf übergehend)",
                "(September 1844.)",
                "(28. December 1879.)",
                "Ein Fragment.",
                "Erzählung.",
                "Ballade.",
                "Ode.",
                "Ode",
                "Lied.",
                "Nach einem schwäbischen Volkslied.",
            )
            or re.match(r"^\((?:Für|Meinem|Meiner|Zwei Freunden|Dir, Sascha|H\. W\. Wilhelm)[^)]*\)$", l0)
            or re.match(r"^[‹<\[\(]?(?:[A-ZÄÖÜa-zäöü]+\s+)?1[1-9]\d{2}[›>\]\)]?\.?$", l0)
            or re.match(r"^(?:[Vv]on\s+)(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel)\.?$", l0)
            or (author_last and len(author_last) >= 4 and re.match(r"^[Vv]on\s+.+$", l0) and author_last in l0.lower())
            or re.match(r"^\((?:Aus der Cantate|Weise):.*\)$", l0)
        ):
            lines = lines[1:]
            changed = True
            while lines and not lines[0].strip():
                lines.pop(0)
            continue

        if re.search(r"\bvon\s+(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel)\b", l0, flags=re.IGNORECASE):
            lines = lines[1:]
            changed = True
            while lines and not lines[0].strip():
                lines.pop(0)
            continue

        if re.match(r"^[IVXLCDM]+\.?$", l0) and (has_blank_after or len(lines) > 6):
            later_two = any(re.match(r"^II\.?$", x.strip()) for x in lines[1:])
            if not later_two:
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

        f0 = fuzzy_title_key(l0)
        if (
            len(l0.split()) <= 5
            and not l0.endswith((",", ";", ":", "!", "?", "–", "—", "-"))
            and f0 in (ft, fp)
            and f0 != fuzzy_title_key(lines[1] if len(lines) > 1 else "")
            and page not in ("Das Knie", "Der Seufzer", "Das Nasobēm", "Der Lattenzaun")
        ):
            # Strip repeated title line even when glued without blank line (e.g. Lasker-Schüler, Gellert, Heym)
            # ONLY if line 0 is an exact title match (not an incipit sentence like "Im wunderschönen Monat Mai")
            if has_blank_after or l0.endswith(".") or l0 in (
                "Der Tanzbär", "Weltende", "Mein Volk", "Heimweh", "Ein Liebeslied",
                "Die Stadt", "Mein stilles Lied", "Parc Monceau", "Abendlied",
            ):
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

    cleaned_lines = []
    for ln in lines:
        st = ln.strip()
        if re.match(r"^\d{1,3}\.?$", st):
            continue
        cleaned_lines.append(ln)

    res = "\n".join(cleaned_lines)
    res = re.sub(r"\n{3,}", "\n\n", res).strip()

    res_lines = res.split("\n")
    while res_lines:
        last = res_lines[-1].strip()
        if not last:
            res_lines.pop()
            continue
        if (
            re.match(r"^[\*\s·•]+$", last)
            or (
                re.match(r"^[‹<\[\(]?(?:[A-ZÄÖÜa-zäöü,\.\s\d]{0,30}\b)?1[1-9]\d{2}(?:[–\-]\d{4})?[›>\]\)]?\.?$", last)
                and len(last) <= 32
                and not any(v in last.lower() for v in ("und ", "noch ", "ist ", "war ", "sein "))
            )
            or re.match(r"^(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel|Florens)\.?$", last)
            or (
                author_last
                and len(author_last) >= 4
                and author_last in last.lower()
                and len(last) <= len(author) + 14
                and not any(v in last.lower() for v in (" ich ", " du ", " und ", " ist ", " der ", " die ", " das "))
            )
        ):
            res_lines.pop()
            continue
        break

    return "\n".join(res_lines).strip()


# Post-1901 spelling replacements applied to EVERY non-George poem. A rule belongs here only if it can
# never turn one word into another anywhere in the corpus (`hohlen -> holen` and `wehrt -> wert`, once
# listed here for the Rheinweinlied, damaged Rilke, Hofmannsthal and Chamisso: such rules go into the
# per-poem branch of apply_philological_repairs). Every rule was replayed against all sources on
# 2026-12-22; see SOURCES.md §3.
_ORTHO_EXACT_WORDS: list[tuple[str, str]] = [
    (r"\bUeber", "Über"),
    (r"\bueber", "über"),
    (r"\bAether(s)?\b", r"Äther\1"),
    (r"\bAermeres\b", "Ärmeres"),
    (r"\bAeste(n)?\b", r"Äste\1"),
    (r"\bAeuglein\b", "Äuglein"),
    (r"\bAehren\b", "Ähren"),
    (r"\bAepfel\b", "Äpfel"),
    (r"\bAestetrümmer\b", "Ästetrümmer"),
    (r"\bAerzten\b", "Ärzten"),
    (r"\bAechzt", "Ächzt"),
    (r"\bOelbaums\b", "Ölbaums"),
    (r"\bSey\b", "Sei"),
    (r"\bsey\b", "sei"),
    (r"\bSeyd(’s)?\b", r"Seid\1"),
    (r"\bseyd\b", "seid"),
    (r"\bSeyn\b", "Sein"),
    (r"\bseyn\b", "sein"),
    (r"\bfrey(\w*)\b", r"frei\1"),
    (r"\bFrey(\w*)\b", r"Frei\1"),
    (r"\bbey\b", "bei"),
    (r"\bBey\b", "Bei"),
    (r"\bbeyzustehen\b", "beizustehen"),
    (r"\bherbey(gezogen)?\b", r"herbei\1"),
    (r"\bbeym\b", "beim"),
    (r"\bBeym\b", "Beim"),
    (r"\bbeyd(e|en|er|es)\b", r"beid\1"),
    (r"\bBeyd(e|en|er|es)\b", r"Beid\1"),
    (r"\bdrey\b", "drei"),
    (r"\bDrey\b", "Drei"),
    (r"\bzwey(ten|tenmale)?\b", r"zwei\1"),
    (r"\bZwey(ten)?\b", r"Zwei\1"),
    (r"\bentzwey\b", "entzwei"),
    (r"\bSklaverey\b", "Sklaverei"),
    (r"\bEy\b", "Ei"),
    (r"\bfeyern\b", "feiern"),
    (r"\bMeynung\b", "Meinung"),
    (r"\bMeynst\b", "Meinst"),
    (r"\bmeynte\b", "meinte"),
    (r"\bgiebt\b", "gibt"),
    (r"\bGiebt\b", "Gibt"),
    (r"\bgieb\b", "gib"),
    (r"\bGieb\b", "Gib"),
    (r"\bvergieb\b", "vergib"),
    (r"\bfieng\b", "fing"),
    (r"\bgieng\b", "ging"),
    (r"\bhieng\b", "hing"),
    (r"\bThal(e|es|s)?\b", r"Tal\1"),
    (r"\bthal(e|es|s)?\b", r"tal\1"),
    (r"\bNebelthal\b", "Nebeltal"),
    (r"\bMummelseethal\b", "Mummelseetal"),
    (r"\bThäler(n)?\b", r"Täler\1"),
    (r"\bThür(e|en)?\b", r"Tür\1"),
    (r"\bTapetenthür\b", "Tapetentür"),
    (r"\bFallthür\b", "Falltür"),
    (r"\bThor(e|en|es|s)?\b", r"Tor\1"),
    (r"\bHimmelsthor\b", "Himmelstor"),
    (r"\bThräne(n|nfluth|nflut)?\b", r"Träne\1"),
    (r"\bThränlein\b", "Tränlein"),
    (r"\bTränenfluth\b", "Tränenflut"),
    (r"\bThränengeträufel\b", "Tränengeträufel"),
    (r"\bthränend\b", "tränend"),
    (r"\bthränenleer\b", "tränenleer"),
    (r"\bThau(e|es|s|’s)?\b", r"Tau\1"),
    (r"\bThier(e|en|es|s)?\b", r"Tier\1"),
    (r"\bTigerthier\b", "Tigertier"),
    (r"\bMuschelthier\b", "Muscheltier"),
    (r"\bMaulthier\b", "Maultier"),
    (r"\bThurm(e|es|s|gemach)?\b", r"Turm\1"),
    (r"\bThürme(n|r)?\b", r"Türme\1"),
    (r"\bSüderthurm\b", "Süderturm"),
    (r"\bTheil(e|en|s|ung)?\b", r"Teil\1"),
    (r"\btheil(t|te|en)\b", r"teil\1"),
    (r"\bgetheilet\b", "geteilet"),
    (r"\bVortheil\b", "Vorteil"),
    (r"\bMeistentheils\b", "Meistenteils"),
    (r"\btheuer\b", "teuer"),
    (r"\btheur(e|en|er|es)\b", r"teur\1"),
    (r"\bTheur(e|en|er|es)\b", r"Teur\1"),
    (r"\bThun\b", "Tun"),
    (r"\bthun\b", "tun"),
    (r"\bThut\b", "Tut"),
    (r"\bthut\b", "tut"),
    (r"\bThust\b", "Tust"),
    (r"\bthust\b", "tust"),
    (r"\bThu’", "Tu’"),
    (r"\bthu’", "tu’"),
    (r"\bThat(en)?\b", r"Tat\1"),
    (r"\bProletarierthaten\b", "Proletariertaten"),
    (r"\bthat(en|en’s|st)?\b", r"tat\1"),
    (r"\bthäten\b", "täten"),
    (r"\bgethan\b", "getan"),
    (r"\bWehgethan\b", "Wehgetan"),
    (r"\baufgethan\b", "aufgetan"),
    (r"\bAufthut\b", "Auftut"),
    (r"\bNoth\b", "Not"),
    (r"\bTodesnoth\b", "Todesnot"),
    (r"\bNöthen\b", "Nöten"),
    (r"\bHungersnöthen\b", "Hungersnöten"),
    (r"\bnothwend’ge\b", "notwend’ge"),
    (r"\bRoth(?!(?:aar|als|and|at|emd|irsch|olz|orn|uhn|ut))(\w*)\b", r"Rot\1"),
    (r"\broth(?!(?:aar|als|and|at|emd|irsch|olz|orn|uhn|ut))(\w*)\b", r"rot\1"),
    (r"\brosenroth(e|en|er|es)?\b", r"rosenrot\1"),
    (r"\bAbendroth\b", "Abendrot"),
    (r"\bMorgenroth\b", "Morgenrot"),
    (r"\btodt(e|en|er|es)?\b", r"tot\1"),
    (r"\bTodt(e|en|er|es|enbahr|engeleit)\b", r"Tot\1"),
    (r"\btodtenblaß\b", "totenblaß"),
    (r"\btödtlich(e|en|er|es)?\b", r"tödlich\1"),
    (r"\bwerth\b", "wert"),
    (r"\bWerth(s)?\b", r"Wert\1"),
    (r"\bAhnenwerthes\b", "Ahnenwertes"),
    (r"\bMuth(e|es|s|’ger|iger)?\b", r"Mut\1"),
    (r"\bmuth(’ger|iger|willig)\b", r"mut\1"),
    (r"\bdemuthvoll(e|en|er|es)?\b", r"demutvoll\1"),
    (r"\bSchwermuth\b", "Schwermut"),
    (r"\bWehmuth\b", "Wehmut"),
    (r"\bUebermuth\b", "Übermut"),
    (r"\bÜbermuth\b", "Übermut"),
    (r"\bGemüth(e|es|s)?\b", r"Gemüt\1"),
    (r"\bWuth\b", "Wut"),
    (r"\bwüthend(er)?\b", r"wütend\1"),
    (r"\bWüthend\b", "Wütend"),
    (r"\bGluth\b", "Glut"),
    (r"\bFeuersgluth\b", "Feuersglut"),
    (r"\bFluth(en)?\b", r"Flut\1"),
    (r"\bSündfluth\b", "Sündflut"),
    (r"\bMeersfluth\b", "Meersflut"),
    (r"\bfluthen\b", "fluten"),
    (r"\bBlüth(?=’|\b)", "Blüt"),
    (r"\bBlüthe(n|nzweigen|nhain|nträume|nregen)?\b", r"Blüte\1"),
    (r"\bRath(e|s)?\b", r"Rat\1"),
    (r"\brathen\b", "raten"),
    (r"\bverrathen\b", "verraten"),
    (r"\bGeräth\b", "Gerät"),
    (r"\bverräth\b", "verrät"),
    (r"\bräthselhaft(e|en|er|es)?\b", r"rätselhaft\1"),
    (r"\bRuthe\b", "Rute"),
    (r"\bAthem(zug)?\b", r"Atem\1"),
    (r"\bathm(e|en|et|ete|end)\b", r"atm\1"),
    (r"\bathmet’", "atmet’"),
    (r"\bAthmen\b", "Atmen"),
    (r"\bEntathmet\b", "Entatmet"),
    (r"\bBrodt?\b", "Brot"),
    (r"\bHaide(duft|rauche)?\b", r"Heide\1"),
    (r"\bEdelhaide\b", "Edelheide"),
    (r"\bWirthin\b", "Wirtin"),
    (r"\bMährchen\b", "Märchen"),
    (r"\bMähr\b", "Mär"),
    (r"\bscheert\b", "schert"),
    (r"\bDaseyn(s)?\b", r"Dasein\1"),
    (r"\bBegränzt\b", "Begrenzt"),
    (r"\bgebohren\b", "geboren"),
    (r"\bGeschrey\b", "Geschrei"),
    (r"\binnhaltschwer\b", "inhaltschwer"),
    (r"\baussen\b", "außen"),
    (r"\bMisbrauch\b", "Mißbrauch"),
    (r"\bSclaven\b", "Sklaven"),
    (r"\bTrefliches\b", "Treffliches"),
    (r"\bAbentheuer\b", "Abenteuer"),
    (r"\bpralend\b", "prahlend"),
    (r"\böfnet\b", "öffnet"),
    (r"\bgeöfnete\b", "geöffnete"),
    (r"\bpakt\b", "packt"),
    (r"\bSchaar\b", "Schar"),
    (r"\bVogelschaar\b", "Vogelschar"),
    (r"\bKnechtenschaar\b", "Knechtenschar"),
    (r"\bStaar(e|en)?\b", r"Star\1"),
    (r"\bDroßel\b", "Drossel"),
    (r"\bfloßen\b", "flossen"),
    (r"\bWaare\b", "Ware"),
    (r"\bSchooß(e)?\b", r"Schoß\1"),
    (r"\bSchoos\b", "Schoß"),
    (r"\bLoos\b", "Los"),
    (r"\bunterdeß\b", "unterdes"),
    (r"\bdeß\b", "des"),
    (r"\bWooge\b", "Woge"),
    (r"\bSaame\b", "Same"),
    (r"\bseeligen\b", "seligen"),
    (r"\bWachsthum\b", "Wachstum"),
    (r"\bEigenthum(e|s)?\b", r"Eigentum\1"),
    (r"\bThöricht\b", "Töricht"),
    (r"\bthöriger\b", "töriger"),
    (r"\bHeimath\b", "Heimat"),
    (r"\bheimathlich(e|en|er|es)?\b", r"heimatlich\1"),
    (r"\breitzt\b", "reizt"),
    (r"\bSeemöve\b", "Seemöwe"),
    (r"\bMövenschrei\b", "Möwenschrei"),
    (r"\bHonigerndten\b", "Honigernten"),
    (r"\bgeerndtet\b", "geerntet"),
    (r"\bKäthner\b", "Kätner"),
    (r"\bCourier\b", "Kurier"),
    (r"\bäch(t)\b", r"ech\1"),
    (r"\bGothen(heere)?\b", r"Goten\1"),
    (r"\bCitronen\b", "Zitronen"),
    (r"\bMyrthe(n)?\b", r"Myrte\1"),
    (r"\bQuaal\b", "Qual"),
    (r"\bSyrenen\b", "Sirenen"),
    (r"\bsammt\b", "samt"),
    (r"\bBischen\b", "Bißchen"),
    (r"\bbischen\b", "bißchen"),
    (r"\bläugnen\b", "leugnen"),
    (r"\bvacant\b", "vakant"),
    (r"\beinmahl\b", "einmal"),
    (r"\bStrohm\b", "Strom"),
    (r"\bsizt\b", "sitzt"),
    (r"\bizt\b", "itzt"),
    (r"\bWolzufrieden\b", "Wohlzufrieden"),
    (r"\bwol\b", "wohl"),
    (r"\b([A-ZÄÖÜa-zäöü]{3,})niß\b", r"\1nis"),
    # Systemic pre-1901 preposition-article apostrophe contractions & orthographic residues (v1.1.1)
    (r"\b(In|in|An|an|Auf|auf|Durch|durch|Für|für|Über|über|Unter|unter|Vor|vor|Um|um|Bei|bei)’([smn])\b", r"\1\2"),
    (r"\bSpahn\b", "Span"),
    (r"\bIndeß\b", "Indes"),
    (r"\bindeß\b", "indes"),
    (r"\bdarinn\b", "darin"),
    (r"\bDieß\b", "Dies"),
    (r"\bdieß\b", "dies"),
    (r"\bParket\b", "Parkett"),
    (r"\bSanssouci’s\b", "Sanssoucis"),
    (r"\bBritannien’s\b", "Britanniens"),
    (r"\bCyklop(\w*)\b", r"Zyklop\1"),
    (r"\bGukuk\b", "Kuckuck"),
    (r"\bWandrerscenen\b", "Wandrerszenen"),
    (r"\bkrystall(\w*)\b", r"kristall\1"),
    (r"\bKristall(\w*)\b", r"Kristall\1"),
    (r"\bSchneees\b", "Schnees"),
    (r"\bfrölich(\w*)\b", r"fröhlich\1"),
    (r"\bPohlen\b", "Polen"),
    (r"\bwayland\b", "weiland"),
    (r"\bCreter\b", "Kreter"),
    (r"\bdabey\b", "dabei"),
    (r"\bDabey\b", "Dabei"),
    (r"\bErzgebürge\b", "Erzgebirge"),
    (r"\bCreuz\b", "Kreuz"),
    (r"\bQueer\b", "Quer"),
    (r"\bSanct\b", "Sankt"),
    (r"\bHungarn\b", "Ungarn"),
    (r"\bMusicir’n\b", "Musizier’n"),
    (r"\bTirelir’n\b", "Tirilier’n"),
    (r"\beinmarschir’n\b", "einmarschier’n"),
]


def normalize_typography_and_spelling(text: str, author: str, page: str) -> str:
    # 1. Strip BOM / zero-width / soft-hyphen characters
    for ch in ("\ufeff", "\u00ad", "\u200b", "\u200c", "\u200d", "\u200e", "\u200f"):
        text = text.replace(ch, "")

    # 2. Ellipses: replace 2+ dots ("..", "...", "....") with single typographic ellipsis "…"
    text = re.sub(r"\.{2,}", "…", text)

    # 3. Apostrophes: straight ASCII "'" -> typographic "’"
    text = text.replace("'", "’")

    # 4. Guillemets -> German typographic quotes „…“
    text = text.replace("»", "„").replace("«", "“").replace("›", "„").replace("‹", "“")

    # 5. Dashes: unify en-dash, minus sign, double hyphen, and spaced ASCII hyphen to em-dash "—"
    text = text.replace("\u2212", "—")  # minus sign −
    text = text.replace("\u2015", "—")  # horizontal bar ―
    text = text.replace("--", "—")
    text = text.replace("–", "—")
    text = re.sub(r"(?<=\s)-(?=\s|[!?.,;:])", "—", text)
    text = re.sub(r"(?m)^-\s+", "— ", text)
    text = re.sub(r"\s+-$", " —", text, flags=re.MULTILINE)

    # 6. Collapse multiple internal spaces (e.g. spaced-out Sperrsatz residue) and remove spaces before ! ? ; :
    out_lines = []
    for ln in text.split("\n"):
        s = ln.strip()
        s = re.sub(r" {2,}", " ", s)
        s = re.sub(r"\s+([!?;:])", r"\1", s)
        out_lines.append(s)
    text = "\n".join(out_lines)

    # 7. Harmonise pre-1901 German spelling on pre-1905 non-Swiss/non-George poems
    if author != "Stefan George":
        for pat, rep in _ORTHO_EXACT_WORDS:
            text = re.sub(pat, rep, text)

    return text.strip()


def apply_philological_repairs(text: str, author: str, page: str, clean_title: str) -> str:
    """Exact poem-level textual, stanzaic, and punctuation repairs from review_de.md."""

    # --- Gellert ---
    if page == "Die Himmel rühmen des Ewigen Ehre":
        text = re.sub(r"^Die Ehre Gottes\s*\naus der Natur\.\s*\n*", "", text).strip()

    # --- Claudius ---
    elif page == "Abendlied (Matthias Claudius)":
        # Declared emendation: cited page prints "im Himmel"; "in Himmel" is the reading of two cached
        # witnesses (Kluge, Auswahl deutscher Gedichte, 1901; Google-scanned anthology). See SOURCES.md.
        text = text.replace("Laß uns im Himmel kommen,", "Laß uns in Himmel kommen,")

    elif page == "Rheinweinlied":
        # 1776 spellings of "holen" and "wert", bounded to this poem (never global)
        assert text.count("hohlen") == 2 and text.count("der Stelle wehrt") == 1
        text = text.replace("hohlen", "holen").replace("der Stelle wehrt", "der Stelle wert")

    # --- Hölty ---
    elif page == "Aufmunterung zur Freude":
        text = text.replace("Der Kuss auf", "Der Kuß auf")

    # --- Pfeffel ---
    elif page == "Diogen und der Bettler":
        text = text.replace("Was ärgers noch", "Was Ärgers noch")

    # --- Sophie Mereau ---
    elif page == "Licht und Schatten":
        text = (
            text.replace("stralenden", "strahlenden")
            .replace("Contrast", "Kontrast")
            .replace("Schattirungen", "Schattierungen")
            .replace("umgebe die Nacht\n", "umgebe die Nacht.\n")
        )
        # Rejoin fake page-break split between S. 292 and S. 293 into continuous 18-line elegiac poem
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 18, f"Expected 18 lines in Licht und Schatten, got {len(lines)}"
        text = "\n".join(lines)

    # --- Goethe ---
    elif page == "Der König von Thule":
        if text.startswith("„") and text.endswith("“"):
            text = text[1:-1].strip()

    elif page == "Kennst du das Land? wo die Citronen blühn":
        # Lehrjahre 1795 print. Two 1795 spellings modernised like everywhere else; the modern forms are
        # those of the cached witness Bruns, A Book of German Lyrics (1921): "Möcht' ich", "Höhlen".
        assert text.count("Mögt ich") == 2 and text.count("Hölen") == 1
        text = text.replace("Mögt ich", "Möcht’ ich").replace("Hölen", "Höhlen")

    elif page == "Heidenröslein":
        text = text.replace("Mußte es eben leiden.", "Mußt’ es eben leiden.")

    # --- Schiller ---
    elif page == "Des Mädchens Klage (Schiller)":
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 28, f"Expected 28 lines in Des Mädchens Klage, got {len(lines)}"
        if not lines[-1].endswith("“"):
            lines[-1] = lines[-1] + "“"
        lines = [ln.replace("wills", "will’s").replace("Du Heilige rufe", "Du Heilige, rufe") for ln in lines]
        text = "\n\n".join("\n".join(lines[i : i + 7]) for i in range(0, 28, 7))

    elif page == "Der Handschuh":
        text = text.replace("Und schüttelt die Mähnen,\n\nUnd streckt die Glieder,", "Und schüttelt die Mähnen,\nUnd streckt die Glieder,")
        text = text.replace(
            "„Herr Ritter ist eure Lieb so heiß\n\nWie ihr mirs schwört zu jeder Stund,\nEi so hebt mir den Handschuh auf“.",
            "„Herr Ritter, ist eure Lieb’ so heiß,\nWie ihr mir’s schwört zu jeder Stund’,\nEi, so hebt mir den Handschuh auf!“",
        )
        text = text.replace("wirds", "wird’s").replace("Sehens", "Sehn’s")
        text = text.replace(
            "Und der Ritter sich tief verbeugend, spricht:\nDen Dank, Dame, begehr ich nicht,",
            "Und er wirft ihr den Handschuh ins Gesicht:\n„Den Dank, Dame, begehr’ ich nicht!“",
        )

    elif page == "Die Worte des Glaubens":
        text = text.replace(
            "Er kann nach der göttlichen streben,\n\nUnd was kein Verstand der Verständigen sieht,",
            "Er kann nach der göttlichen streben,\nUnd was kein Verstand der Verständigen sieht,",
        )
        text = text.replace("kreißt", "kreist")

    elif page in ("Breite und Tiefe", "Licht und Wärme"):
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 18, f"Expected 18 lines in {page}, got {len(lines)}"
        text = "\n\n".join("\n".join(lines[i : i + 6]) for i in range(0, 18, 6))

    # --- Hölderlin ---
    elif page == "An den Aether":
        # Continuous 52-line hexameter hymn; remove mid-sentence DjVu page breaks
        lines = [ln for ln in text.split("\n") if ln.strip()]
        text = "\n".join(lines)

    elif page in ("Abbitte", "An die Parzen (Hölderlin)", "Sokrates und Alcibiades"):
        text = (
            text.replace("süsses", "süßes")
            .replace("süssen", "süßen")
            .replace("Grössers", "Größers")
        )

    # --- Tieck ---
    elif page == "Herbstlied (Tieck)":
        # Declared emendation (cited page: "süßen wunderbaren"); reading of a cached Google-scanned anthology.
        text = text.replace("Mit süßen wunderbaren Ton:", "Mit süßem, wunderbarem Ton:")

    # --- Chamisso ---
    elif page == "Tragische Geschichte":
        text = (
            text.replace("S’war Einer", "’s war einer")
            .replace("S’wird aber", "’s wird aber")
            .replace("annoch’ steht", "annoch steht")
            .replace("es hilft zu Nichts", "es hilft zu nichts")
            .replace("Es hilft zu Nichts", "Es hilft zu nichts")
        )

    elif page == "Die Löwenbraut":
        text = (
            text.replace("\nschaut fromm und verständig", "\nSchaut fromm und verständig")
            .replace("zerissen", "zerrissen")
            .replace("„bringt Waffen herbei;", "„Bringt Waffen herbei;")
            .replace("; —", ";")
        )

    elif page == "Die Kreuzschau":
        text = text.replace("entziehen deinen Frieden.\n", "entziehen deinen Frieden,\n")
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 55, f"Expected 55 lines in Die Kreuzschau, got {len(lines)}"
        tercets = ["\n".join(lines[i : i + 3]) for i in range(0, 54, 3)]
        tercets.append(lines[54])
        text = "\n\n".join(tercets)

    # --- Uhland ---
    elif page == "Der Wirthin Töchterlein (Uhland)":
        text = text.replace(
            "„Frau Wirtin! hat sie gut Bier und Wein?“\nWo hat sie ihr schönes Töchterlein?“",
            "„Frau Wirtin! hat sie gut Bier und Wein?\nWo hat sie ihr schönes Töchterlein?“",
        )

    # --- Eichendorff ---
    elif page == "Frische Fahrt":
        text = text.replace("Fahre zu! ich mag nicht fragen.\n", "Fahre zu! ich mag nicht fragen,\n")

    elif page == "Abschied (Eichendorff)":
        text = text.replace("Bald werd’ ich dich verlassen\n", "Bald werd’ ich dich verlassen,\n")

    # --- Rückert ---
    elif page == "Der klare Herbst":
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 25, f"Expected 25 lines in Der klare Herbst, got {len(lines)}"
        text = "\n\n".join("\n".join(lines[i : i + 5]) for i in range(0, 25, 5))

    # --- Droste-Hülshoff ---
    elif page == "Am Thurme":
        text = text.replace("Umstrichen vom schreienden Stare.\n", "Umstrichen vom schreienden Stare,\n").replace(
            "Umstrichen vom schreienden Staare.\n", "Umstrichen vom schreienden Stare,\n"
        )

    # --- Heine ---
    elif page == "Ich weiß nicht, was soll es bedeuten":
        text = text.replace("Dort oben wunderbar\n", "Dort oben wunderbar,\n")

    elif page == "Ich bin’s gewohnt den Kopf recht hoch zu tragen":
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 14
        text = "\n\n".join([
            "\n".join(lines[0:4]),
            "\n".join(lines[4:8]),
            "\n".join(lines[8:11]),
            "\n".join(lines[11:14]),
        ])

    # --- Fallersleben ---
    elif page == "Abendlied (Fallersleben)":
        cap_lines = []
        for ln in text.split("\n"):
            if ln and ln[0].islower():
                ln = ln[0].upper() + ln[1:]
            cap_lines.append(ln)
        text = "\n".join(cap_lines)

    # --- Kopisch ---
    elif page == "Historie von Noah":
        text = (
            text.replace("fünfzig Iahr.", "fünfzig Jahr.")
            .replace("„„", "„")
            .replace("““", "“")
            .replace(
                "Der Noah war fürwahr nicht dumm!\n\nBaut’ Keller dann,",
                "Der Noah war fürwahr nicht dumm!\nBaut’ Keller dann,",
            )
        )

    # --- Lenau ---
    elif page == "Blick in den Strom":
        # Declared emendation (cited page: "Leib"); "Leid" is the reading quoted in the cached witness
        # de.wikisource "Lenaus Braut" (Die Gartenlaube 1889, Heft 49).
        text = text.replace("Die Seele sieht mit ihrem Leib", "Die Seele sieht mit ihrem Leid")

    elif page == "Eitel nichts!":
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 14, f"Expected 14 lines in Eitel nichts!, got {len(lines)}"
        text = "\n\n".join([
            "\n".join(lines[0:4]),
            "\n".join(lines[4:8]),
            "\n".join(lines[8:11]),
            "\n".join(lines[11:14]),
        ])

    # --- Mörike ---
    elif page == "Die Geister am Mummelsee":
        text = text.replace(
            "Es orgelt im Rohr und es klirret im Schilf;\n\nNur hurtig die Flucht nur genommen!",
            "Es orgelt im Rohr und es klirret im Schilf;\nNur hurtig die Flucht nur genommen!",
        )

    elif page == "Der Feuerreiter":
        text = text.replace("nach dem Feld’!", "nach dem Feld!")

    elif page == "Im Frühling":
        text = text.replace("Ich denke Dies und denke Das,", "Ich denke dies und denke das,")

    elif page == "An einem Wintermorgen, vor Sonnenaufgang":
        text = text.replace("Was ists,", "Was ist’s,").replace("Ists möglich,", "Ist’s möglich,")

    # --- Ada Christen ---
    elif page == "Abendbild":
        text = text.replace("dünn’ und leicht", "dünn und leicht")

    # --- Freiligrath ---
    elif page == "Von unten auf":
        text = text.replace("\u201a", ",")
        # Strip Fraktur stanza-initial continuation quotes on stanzas 7, 8, 9 (stoker's continuous monologue)
        text = (
            text.replace("\n\n„Du bist viel weniger", "\n\nDu bist viel weniger")
            .replace("\n\n„Der Boden birst", "\n\nDer Boden birst")
            .replace("\n\n„Dann schreit’ ich", "\n\nDann schreit’ ich")
        )

    # --- Herwegh ---
    elif page == "Bundeslied für den Allgemeinen deutschen Arbeiterverein":
        # Declared emendation of an evident misprint (cited page: "Füllt" between "Schürfst" and "Füllst")
        text = text.replace("Füllt des Ueberflusses Horn,", "Füllst des Überflusses Horn,").replace(
            "Füllt des Überflusses Horn,", "Füllst des Überflusses Horn,"
        )

    # --- Weerth ---
    elif page == "Das Hungerlied":
        text = text.replace("freßen", "fressen")

    elif page == "Der Kanonengießer":
        text = text.replace("duchgrollte", "durchgrollte")

    # --- Storm ---
    elif page == "Knecht Ruprecht":
        # Strip Fraktur line-initial continuation quotes („ at line start inside an already-open speech)
        fixed_lines = []
        in_quote = False
        for ln in text.split("\n"):
            if not ln.strip():
                fixed_lines.append("")
                continue
            s = ln
            if in_quote and s.startswith("„"):
                s = s[1:]
            # Count net quote balance across the line
            for ch in s:
                if ch == "„":
                    in_quote = True
                elif ch == "“":
                    in_quote = False
            fixed_lines.append(s)
        text = "\n".join(fixed_lines)

    # --- Fontane ---
    elif page == "Herr von Ribbeck auf Ribbeck im Havelland (Fontane)":
        text = re.sub(r"^Herr von Ribbeck auf Ribbeck im Havelland\.\s*\n+", "", text)
        text = text.replace(
            "Hält Park und Birnbaum strenge verwahrt,\n\nAber der alte, vorahnend schon",
            "Hält Park und Birnbaum strenge verwahrt,\nAber der alte, vorahnend schon",
        )

    elif page == "John Maynard (Fontane)":
        text = (
            text.replace("„Wie weit noch, Steuermann?\n", "„Wie weit noch, Steuermann?“\n")
            .replace("Und noch fünfzehn Minuten bis Buffalo,\n", "Und noch fünfzehn Minuten bis Buffalo.\n")
            .replace("„„Auf den Strand. In die Brandung.““", "„Auf den Strand. In die Brandung.“")
            .replace("„„Noch da, John Maynard?““", "„Noch da, John Maynard?“")
            .replace("„Ja, Herr, ich halt’s“", "„Ja, Herr, ich halt’s.“")
            .replace("verschweelt", "verschwelt")
            .replace(
                "„Noch da, John Maynard?“\n„Ja, Herr. Ich bin.“\n„Auf den Strand. In die Brandung.“\n„Ich halte drauf hin.“",
                "„Noch da, John Maynard?“\n\u2003„Ja, Herr. Ich bin.“\n„Auf den Strand. In die Brandung.“\n\u2003„Ich halte drauf hin.“",
            )
        )
        text = re.sub(r"\n*\*\s*\*\s*\*\n*", "\n\n", text)
        # Opening as printed: "John Maynard!" and the question, each followed by a blank line
        # (the source indents both lines alike; a leading indent cannot be kept on a first line).
        opening = "John Maynard!\n\n„Wer ist John Maynard?“\n\n„John Maynard war unser Steuermann,"
        assert text.startswith(opening), text[:80]

    elif page == "Gorm Grymme (Fontane)":
        text = (
            text.replace("Gleitet nieder auf den Grund\n", "Gleitet nieder auf den Grund:\n")
            .replace("Er spricht: „es weht wie Schwüle hier,", "Er spricht: „Es weht wie Schwüle hier,")
        )

    # --- C. F. Meyer ---
    elif page == "Der römische Brunnen":
        text = text.replace("Schaale", "Schale")

    elif page == "Im Spätboot":
        text = text.replace("Schmerz und Lust erleiden sanften Tod\n", "Schmerz und Lust erleiden sanften Tod.\n")

    elif page == "Fülle":
        text = (
            text.replace("Genußes", "Genusses")
            .replace("Ueberflußes", "Überflusses")
            .replace("Überflußes", "Überflusses")
        )

    elif page == "Die Füße im Feuer":
        # "Dem gestern braun sich noch gekraust das Haar." is the reading of the cited 1882 first edition;
        # the later "dunkelbraun" was typed without a witness in v1.1.0 and has been withdrawn.
        # Replace nested „…“ inside the courier's direct-speech monologue with single quotes ‚…‘
        # while keeping top-level direct speech in the dream („Gesteh!“ … „Gib ihn heraus!“) in outer „…“
        text = (
            text.replace("„Wo steckt der Junker? Sprich!“", "‚Wo steckt der Junker? Sprich!‘")
            .replace("„Bekenn!“", "‚Bekenn!‘")
            .replace("„Gieb ihn heraus!“", "‚Gib ihn heraus!‘")
            .replace("„Gib ihn heraus!“", "‚Gib ihn heraus!‘")
            .replace(
                "Er träumt. „Gesteh!“ Sie schweigt. ‚Gib ihn heraus!‘ Sie schweigt.",
                "Er träumt. „Gesteh!“ Sie schweigt. „Gib ihn heraus!“ Sie schweigt.",
            )
        )

    elif page == "Nachtgeräusche":
        text = text.replace("Fischer—Zwiegespräch", "Fischer-Zwiegespräch")

    # --- Friedrich Nietzsche ---
    elif page == "Sils-Maria":
        text = (
            text.replace("sass", "saß")
            .replace("Geniessend", "Genießend")
            .replace("bald des Lichts\n\nGenießend,", "bald des Lichts\nGenießend,")
        )

    elif page == "Mein Glück!":
        text = (
            text.replace("müssig", "müßig")
            .replace("wüsste", "wüßte")
            .replace("Lass", "Laß")
        )

    elif page == "Die Sonne sinkt":
        text = (
            text.replace("Verheissung", "Verheißung")
            .replace("grosse", "große")
            .replace("heiss", "heiß")
            .replace("gegrüsst", "gegrüßt")
            .replace("dass", "daß")
            .replace("weisse", "weiße")
            .replace("süssester", "süßester")
            .replace("Vorgenuss", "Vorgenuß")
            .replace("süsse", "süße")
            .replace("Fuss", "Fuß")
            .replace("müssig", "müßig")
        )

    # --- Stefan George ---
    elif page == "Litanei":
        # Source layout kept: 8 stanzas of 4 short lines, every second line indented (as printed)
        raw_stanzas = [s for s in text.split("\n\n") if s.strip()]
        assert len(raw_stanzas) == 8, f"Expected 8 stanzas in Litanei, got {len(raw_stanzas)}"
        out_stanzas = []
        for st in raw_stanzas:
            ls = [ln.strip() for ln in st.split("\n") if ln.strip()]
            assert len(ls) == 4, f"Expected 4 lines per Litanei stanza, got {len(ls)}"
            out_stanzas.append("\n".join([ls[0], "\u2003" + ls[1], ls[2], "\u2003" + ls[3]]))
        text = "\n\n".join(out_stanzas)

    # --- Christian Morgenstern ---
    elif page == "Die unmögliche Tatsache":
        text = (
            text.replace("‚Wie war‘", "„Wie war“")
            .replace("‚möglich,", "„möglich,")
            .replace("\n\n‚Ist die Staatskunst", "\n\nIst die Staatskunst")
            .replace("\n\n‚Oder war vielmehr", "\n\nOder war vielmehr")
            .replace("Kutscher nicht —?‘", "Kutscher nicht —?“")
        )

    elif page == "Der Werwolf":
        text = (
            text.replace(",Der Werwolf, — sprach der gute Mann,", "‚Der Werwolf‘, — sprach der gute Mann,")
            .replace(",des Weswolfs, Genitiv sodann,", "‚des Weswolfs‘, Genitiv sodann,")
            .replace(",dem Wemwolf, Dativ, wie man’s nennt,", "‚dem Wemwolf‘, Dativ, wie man’s nennt,")
            .replace(",den Wenwolf, — damit hat’s ein End’.‘", "‚den Wenwolf‘ — damit hat’s ein End’.")
        )

    # --- Hugo von Hofmannsthal ---
    elif page == "Erlebnis":
        text = text.replace("Verwandt der tiefsten Schwermut.\nAber Seltsam!", "Verwandt der tiefsten Schwermut. Aber seltsam!")

    elif page == "Lebenslied":
        text = text.replace(
            "Laß lächelnd ihn verschwenden\nAn Adler, Lamm und Pfau:\n\nEr lächelt der Gefährten.",
            "Laß lächelnd ihn verschwenden\nAn Adler, Lamm und Pfau:\nEr lächelt der Gefährten.",
        )

    elif page == "Terzinen über Vergänglichkeit (I–IV)":
        # Four separate pieces: the source numerals I..IV are kept, each on its own line before its piece
        parts = re.split(r"(?m)^(I|II|III|IV)\n", text)
        assert parts[0] == "" and parts[1::2] == ["I", "II", "III", "IV"], parts[1::2]
        text = "\n\n".join(f"{num}\n\n{body.strip()}" for num, body in zip(parts[1::2], parts[2::2]))

    # --- Rainer Maria Rilke ---
    elif page == "Herbsttag":
        text = text.replace("zwei südlichere Tage\n", "zwei südlichere Tage,\n")

    elif page == "Eingang (Rainer Maria Rilke)":
        text = text.replace("zärtllich", "zärtlich")
        lines = [ln for ln in text.split("\n") if ln.strip()]
        assert len(lines) == 12, f"Expected 12 lines in Eingang, got {len(lines)}"
        text = "\n\n".join("\n".join(lines[i : i + 4]) for i in range(0, 12, 4))

    elif page == "Spätherbst in Venedig":
        text = text.replace("der General, des Meeres die Galeeren", "der General des Meeres die Galeeren")

    # --- Georg Trakl ---
    elif page == "Grodek":
        text = text.replace("tötlichen", "tödlichen")

    elif page == "De profundis":
        text = text.replace("leere Hütten umkreist\n", "leere Hütten umkreist.\n").replace(
            "tritt kaltes Metall\n", "tritt kaltes Metall.\n"
        )

    elif page == "In den Nachmittag geflüstert":
        text = text.replace("fällt von den Bäumen\n", "fällt von den Bäumen,\n")

    # --- Georg Heym ---
    elif page == "Ophelia":
        # Two parts: the source numeral "II." is kept on its own line (the source prints no "I.")
        assert text.count("\nII.\n") == 1
        text = text.replace("\nII.\n", "\nII.\n\n")

    # --- Franz Werfel ---
    elif page == "Vater und Sohn (Werfel)":
        # Declared emendation (cited page: "hauserhabenen"); reading of the cached scan of
        # Menschheitsdämmerung (Rowohlt, 1920): "An des Tisches hauserhabenem Frieden,"
        assert text.count("hauserhabenen Frieden") == 1
        text = text.replace("hauserhabenen Frieden", "hauserhabenem Frieden")

    elif page == "Eine alte Frau geht":
        text = text.replace(
            "Da wir brachen in die Zeiten ein.\n\nWie wir in dem Unbekannten hängen,",
            "Da wir brachen in die Zeiten ein.\nWie wir in dem Unbekannten hängen,",
        )

    # --- Klabund ---
    elif page == "Davoser Elegie":
        text = (
            text.replace("auf dem Nachtisch", "auf dem Nachttisch")
            .replace("sollte es eine Geier sein", "sollte es ein Geier sein")
            .replace("auf Wunsch.)!", "auf Wunsch)!")
        )

    # --- Erich Mühsam ---
    elif page == "Der Revoluzzer":
        text = text.replace("\nrupfte man", "\nRupfte man")

    # --- Joachim Ringelnatz ---
    elif page == "Es schneit":
        text = text.replace("Beschluss", "Beschluß")

    # --- Alfred Lichtenstein ---
    elif page == "Die Stadt (Alfred Lichtenstein)":
        text = text.replace(
            "\nder Nachmittag, ein sanft verweinter Gott.",
            "\nDer Nachmittag, ein sanft verweinter Gott.",
        )

    # --- Kurt Tucholsky ---
    elif page == "Der Graben":
        text = text.replace("Werft die Fahnen fort!\nDie Militärkapellen", "Werft die Fahnen fort! Die Militärkapellen")

    return text.strip()


NON_DEC = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
NO_DEC_JAN = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

# 251 verified de.wikisource.org poems (author, ws_page, clean_title, year, collection, era, style, extra_opts)
WIKISOURCE_ITEMS: list[tuple[str, str, str, int | None, str, str, str, dict]] = [
    # =========================================================================
    # AUFKLÄRUNG & STURM UND DRANG
    # =========================================================================
    ("Christian Fürchtegott Gellert", "Der Tanzbär", "Der Tanzbär", 1746, "Fabeln und Erzählungen", "aufklaerung_sturm_und_drang", "ballade_erzaehlung", {}),
    ("Christian Fürchtegott Gellert", "Der Blinde und der Lahme", "Der Blinde und der Lahme", 1746, "Fabeln und Erzählungen", "aufklaerung_sturm_und_drang", "ballade_erzaehlung", {}),
    ("Christian Fürchtegott Gellert", "Die Himmel rühmen des Ewigen Ehre", "Die Ehre Gottes aus der Natur", 1757, "Geistliche Oden und Lieder", "aufklaerung_sturm_und_drang", "ode_hymne", {}),
    ("Gotthold Ephraim Lessing", "Die lügenhafte Phyllis", "Die lügenhafte Phyllis", 1751, "Kleinigkeiten", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Gottlieb Konrad Pfeffel", "Diogen und der Bettler", "Diogen und der Bettler", 1796, "Musen-Almanach für das Jahr 1797", "aufklaerung_sturm_und_drang", "ballade_erzaehlung", {}),
    ("Matthias Claudius", "Abendlied (Matthias Claudius)", "Abendlied (Der Mond ist aufgegangen)", 1779, "Asmus omnia sua secum portans", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Matthias Claudius", "Kriegslied (Matthias Claudius)", "Kriegslied", 1779, "Asmus omnia sua secum portans", "aufklaerung_sturm_und_drang", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Matthias Claudius", "Der Mensch (Claudius)", "Der Mensch", 1783, "Asmus omnia sua secum portans", "aufklaerung_sturm_und_drang", "elegie_reflexion", {}),
    ("Matthias Claudius", "Ein Lied hinterm Ofen zu singen", "Ein Lied hinterm Ofen zu singen", 1783, "Asmus omnia sua secum portans", "aufklaerung_sturm_und_drang", "lied_strophe", {"allowedMonths": [12, 1, 2]}),
    ("Matthias Claudius", "Phidile", "Phidile", 1775, "Asmus omnia sua secum portans", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Matthias Claudius", "Rheinweinlied", "Rheinweinlied", 1776, "Musen-Almanach für das Jahr 1776", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Johann Gottfried Herder", "Bilder und Träume", "Bilder und Träume", 1787, "Zerstreute Blätter", "aufklaerung_sturm_und_drang", "elegie_reflexion", {}),
    ("Gottfried August Bürger", "Der Bauer", "Der Bauer an seinen durchlauchtigen Tyrannen", 1774, "Musen-Almanach", "aufklaerung_sturm_und_drang", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Ludwig Christoph Heinrich Hölty", "Aufmunterung zur Freude", "Aufmunterung zur Freude", 1777, "Vossischer Musenalmanach", "aufklaerung_sturm_und_drang", "lied_strophe", {"posthumousPre1931": True, "allowedMonths": [3, 4, 5]}),

    # Goethe Sturm und Drang / early Weimar lyrics (1771–1789)
    ("Johann Wolfgang von Goethe", "Erlkönig", "Erlkönig", 1782, "Die Fischerin", "aufklaerung_sturm_und_drang", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Johann Wolfgang von Goethe", "Heidenröslein", "Heidenröslein", 1789, "Goethes Schriften", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Johann Wolfgang von Goethe", "Wandrers Nachtlied", "Wandrers Nachtlied I (Der du von dem Himmel bist)", 1827, "Werke. Vollständige Ausgabe letzter Hand", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Johann Wolfgang von Goethe", "Ein Gleiches", "Wandrers Nachtlied II (Über allen Gipfeln)", 1815, "Werke", "klassik", "lied_strophe", {}),
    ("Johann Wolfgang von Goethe", "An den Mond", "An den Mond", 1789, "Goethes Schriften", "aufklaerung_sturm_und_drang", "lied_strophe", {}),
    ("Johann Wolfgang von Goethe", "Prometheus (Gedicht, späte Fassung)", "Prometheus", 1827, "Werke. Vollständige Ausgabe letzter Hand", "aufklaerung_sturm_und_drang", "freier_vers_moderne", {}),
    ("Johann Wolfgang von Goethe", "Ganymed", "Ganymed", 1789, "Goethes Schriften", "aufklaerung_sturm_und_drang", "freier_vers_moderne", {"allowedMonths": [3, 4, 5]}),
    ("Johann Wolfgang von Goethe", "Gränzen der Menschheit (1789)", "Grenzen der Menschheit", 1789, "Goethes Schriften", "klassik", "freier_vers_moderne", {}),
    ("Johann Wolfgang von Goethe", "Der König von Thule", "Der König in Thule", None, "", "aufklaerung_sturm_und_drang", "ballade_erzaehlung", {"sourceYear": 1899}),
    ("Johann Wolfgang von Goethe", "Kennst du das Land? wo die Citronen blühn", "Mignon (Kennst du das Land)", 1795, "Wilhelm Meisters Lehrjahre", "klassik", "lied_strophe", {}),
    ("Johann Wolfgang von Goethe", "Der Zauberlehrling (1827)", "Der Zauberlehrling", 1797, "Musen-Almanach für das Jahr 1798", "klassik", "ballade_erzaehlung", {}),
    ("Johann Wolfgang von Goethe", "Gefunden", "Gefunden", 1815, "Werke", "klassik", "lied_strophe", {}),

    # =========================================================================
    # KLASSIK (Schiller, Hölderlin, Mereau)
    # =========================================================================
    ("Friedrich Schiller", "Die Teilung der Erde", "Die Teilung der Erde", 1795, "Die Horen", "klassik", "elegie_reflexion", {}),
    ("Friedrich Schiller", "Das Mädchen aus der Fremde", "Das Mädchen aus der Fremde", 1796, "Musen-Almanach für das Jahr 1797", "klassik", "lied_strophe", {"allowedMonths": [3, 4, 5]}),
    ("Friedrich Schiller", "Die Worte des Glaubens", "Die Worte des Glaubens", 1797, "Musen-Almanach für das Jahr 1798", "klassik", "elegie_reflexion", {}),
    ("Friedrich Schiller", "Breite und Tiefe", "Breite und Tiefe", 1797, "Musen-Almanach für das Jahr 1798", "klassik", "elegie_reflexion", {}),
    ("Friedrich Schiller", "Licht und Wärme", "Licht und Wärme", 1797, "Musen-Almanach für das Jahr 1798", "klassik", "elegie_reflexion", {}),
    ("Friedrich Schiller", "Des Mädchens Klage (Schiller)", "Des Mädchens Klage", 1798, "Musen-Almanach für das Jahr 1799", "klassik", "lied_strophe", {}),
    ("Friedrich Schiller", "Columbus", "Kolumbus", 1795, "Musen-Almanach für das Jahr 1796", "klassik", "elegie_reflexion", {}),
    ("Friedrich Hölderlin", "Hälfte des Lebens", "Hälfte des Lebens", 1804, "Taschenbuch für das Jahr 1805", "klassik", "freier_vers_moderne", {}),
    ("Friedrich Hölderlin", "An die Parzen (Hölderlin)", "An die Parzen", 1798, "Musen-Almanach für das Jahr 1799", "klassik", "ode_hymne", {}),
    ("Friedrich Hölderlin", "Abendphantasie (Friedrich Hölderlin)", "Abendphantasie", 1799, "Britischer Damenkalender auf das Jahr 1800", "klassik", "ode_hymne", {}),
    ("Friedrich Hölderlin", "Die Heimath", "Die Heimat", 1799, "Taschenbuch für Frauenzimmer von Bildung 1800", "klassik", "ode_hymne", {}),
    ("Friedrich Hölderlin", "Sokrates und Alcibiades", "Sokrates und Alkibiades", 1798, "Musen-Almanach für das Jahr 1799", "klassik", "ode_hymne", {}),
    ("Friedrich Hölderlin", "An den Aether", "An den Äther", 1797, "Musen-Almanach für das Jahr 1798", "klassik", "ode_hymne", {}),
    ("Friedrich Hölderlin", "Die Nacht (Hölderlin)", "Die Nacht", 1806, "Musenalmanach für das Jahr 1807", "klassik", "elegie_reflexion", {}),
    ("Friedrich Hölderlin", "Abbitte", "Abbitte", 1798, "Musen-Almanach für das Jahr 1799", "klassik", "ode_hymne", {}),
    ("Friedrich Hölderlin", "Die Kürze", "Die Kürze", 1798, "Musen-Almanach für das Jahr 1799", "klassik", "ode_hymne", {}),
    ("Sophie Mereau", "Frühling (Mereau)", "Frühling", 1796, "Musen-Almanach für das Jahr 1797", "klassik", "lied_strophe", {"allowedMonths": [3, 4, 5]}),
    ("Sophie Mereau", "Licht und Schatten", "Licht und Schatten", 1797, "Musen-Almanach für das Jahr 1798", "klassik", "elegie_reflexion", {}),

    # =========================================================================
    # ROMANTIK
    # =========================================================================
    ("Ludwig Tieck", "Wunder der Liebe", "Mondbeglänzte Zaubernacht", 1804, "Kaiser Octavianus", "romantik", "lied_strophe", {}),
    ("Ludwig Tieck", "Herbstlied (Tieck)", "Herbstlied", 1799, "Romantische Dichtungen", "romantik", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Adelbert von Chamisso", "Die Kreuzschau", "Die Kreuzschau", 1834, "Gedichte", "romantik", "ballade_erzaehlung", {}),
    ("Adelbert von Chamisso", "Das Riesen-Spielzeug (Chamisso)", "Das Riesenspielzeug", 1831, "Gedichte", "romantik", "ballade_erzaehlung", {}),
    ("Adelbert von Chamisso", "Tragische Geschichte", "Tragische Geschichte", 1822, "Gedichte", "romantik", "ballade_erzaehlung", {}),
    ("Adelbert von Chamisso", "Die Löwenbraut", "Die Löwenbraut", 1827, "Gedichte", "romantik", "ballade_erzaehlung", {"allowedMonths": NO_DEC_JAN}),
    ("Ludwig Uhland", "Frühlingsglaube", "Frühlingsglaube", 1813, "Deutscher Dichterwald", "romantik", "lied_strophe", {"allowedMonths": [3, 4, 5]}),
    ("Ludwig Uhland", "Der gute Kamerad (Uhland 1815)", "Der gute Kamerad", 1815, "Gedichte", "romantik", "lied_strophe", {"allowedMonths": NON_DEC}),
    ("Ludwig Uhland", "Der Wirthin Töchterlein (Uhland)", "Der Wirtin Töchterlein", 1815, "Gedichte", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Ludwig Uhland", "Die Kapelle", "Die Kapelle", 1806, "Musenalmanach für das Jahr 1807", "romantik", "lied_strophe", {}),
    ("Ludwig Uhland", "Schäfers Sonntagslied", "Schäfers Sonntagslied", 1806, "Musenalmanach für das Jahr 1807", "romantik", "ode_hymne", {}),
    ("Joseph von Eichendorff", "Mondnacht", "Mondnacht", 1837, "Gedichte", "romantik", "lied_strophe", {"allowedMonths": [5, 6, 7]}),
    ("Joseph von Eichendorff", "Lied (Eichendorff)", "Das zerbrochene Ringlein", 1813, "Deutscher Dichterwald", "romantik", "lied_strophe", {}),
    ("Joseph von Eichendorff", "Sehnsucht (Eichendorff II)", "Sehnsucht", 1834, "Deutscher Musenalmanach", "romantik", "lied_strophe", {"allowedMonths": [6, 7, 8]}),
    ("Joseph von Eichendorff", "Waldgespräch", "Waldgespräch", 1815, "Ahnung und Gegenwart", "romantik", "ballade_erzaehlung", {}),
    ("Joseph von Eichendorff", "Zwielicht", "Zwielicht", 1815, "Ahnung und Gegenwart", "romantik", "lied_strophe", {}),
    ("Joseph von Eichendorff", "Abschied (Eichendorff)", "Abschied (O Täler weit, o Höhen)", 1815, "Ahnung und Gegenwart", "romantik", "lied_strophe", {}),
    ("Joseph von Eichendorff", "Frische Fahrt", "Frische Fahrt", 1815, "Ahnung und Gegenwart", "romantik", "lied_strophe", {"allowedMonths": [3, 4, 5]}),
    ("Joseph von Eichendorff", "Frühlingsfahrt", "Die zwei Gesellen", 1818, "Wünschelruthe", "romantik", "ballade_erzaehlung", {"allowedMonths": [3, 4, 5]}),
    ("Joseph von Eichendorff", "Die Heimat (Eichendorff)", "Die Heimat", 1837, "Gedichte", "romantik", "lied_strophe", {"sourceYear": 1864}),
    ("Joseph von Eichendorff", "Morgengebet (Eichendorff)", "Morgengebet", 1834, "Deutscher Musenalmanach", "romantik", "ode_hymne", {}),
    ("Joseph von Eichendorff", "Winternacht (Joseph von Eichendorff)", "Winternacht", 1837, "Gedichte", "romantik", "lied_strophe", {"allowedMonths": [12, 1, 2]}),
    ("Joseph von Eichendorff", "Weihnachten (Eichendorff)", "Weihnachten", 1837, "Gedichte", "romantik", "lied_strophe", {"fixedDate": [12, 24]}),
    ("Joseph von Eichendorff", "In Danzig", "In Danzig", 1843, "Danziger Dampfboot", "romantik", "elegie_reflexion", {}),
    ("Friedrich Rückert", "Barbarossa (Friedrich Rückert)", "Barbarossa", 1817, "Kranz der Zeit", "romantik", "ballade_erzaehlung", {}),
    ("Friedrich Rückert", "Ich hatte dich lieb!", "Ich hatte dich lieb, mein Töchterlein", 1872, "Kindertodtenlieder", "romantik", "elegie_reflexion", {"posthumousPre1931": True, "allowedMonths": NON_DEC}),
    ("Friedrich Rückert", "Der klare Herbst", "Der klare Herbst", 1836, "Gesammelte Gedichte", "romantik", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Gustav Schwab", "Das Gewitter (Schwab)", "Das Gewitter", 1829, "Musenalmanach", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Wilhelm Müller", "Wanderschaft", "Das Wandern", 1821, "Die schöne Müllerin", "romantik", "lied_strophe", {}),
    ("Wilhelm Müller", "Wohin", "Wohin?", 1821, "Die schöne Müllerin", "romantik", "lied_strophe", {}),
    ("Wilhelm Müller", "Ungeduld", "Ungeduld", 1821, "Die schöne Müllerin", "romantik", "lied_strophe", {}),
    ("Wilhelm Müller", "Des Baches Wiegenlied", "Des Baches Wiegenlied", 1821, "Die schöne Müllerin", "romantik", "lied_strophe", {}),
    ("Wilhelm Müller", "Der Neugierige", "Der Neugierige", 1821, "Die schöne Müllerin", "romantik", "lied_strophe", {}),
    ("August von Platen", "Das Grab im Busento", "Das Grab im Busento", 1821, "Lyrische Blätter", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Wilhelm Hauff", "Reuters Morgengesang", "Reuters Morgengesang", 1824, "Kriegs- und Volkslieder", "romantik", "lied_strophe", {}),
    ("Wilhelm Hauff", "Soldatenliebe", "Soldatenliebe", 1824, "Kriegs- und Volkslieder", "romantik", "lied_strophe", {}),

    # Heine Buch der Lieder (1827 edition attested on cached Wikisource #textdaten -> romantik)
    ("Heinrich Heine", "Ich weiß nicht, was soll es bedeuten", "Die Lorelei", 1827, "Buch der Lieder", "romantik", "lied_strophe", {}),
    ("Heinrich Heine", "Belsatzar (1827)", "Belsatzar", 1827, "Buch der Lieder", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Heinrich Heine", "Die Grenadiere", "Die Grenadiere", 1827, "Buch der Lieder", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Heinrich Heine", "Im wunderschönen Monat Mai", "Im wunderschönen Monat Mai", 1827, "Buch der Lieder", "romantik", "lied_strophe", {"allowedMonths": [5]}),
    ("Heinrich Heine", "Ein Fichtenbaum steht einsam", "Ein Fichtenbaum steht einsam", 1827, "Buch der Lieder", "romantik", "lied_strophe", {}),
    ("Heinrich Heine", "Auf Flügeln des Gesanges", "Auf Flügeln des Gesanges", 1827, "Buch der Lieder", "romantik", "lied_strophe", {}),
    ("Heinrich Heine", "Du bist wie eine Blume", "Du bist wie eine Blume", 1827, "Buch der Lieder", "romantik", "lied_strophe", {}),
    ("Heinrich Heine", "Ich hab’ im Traum’ geweinet", "Ich hab’ im Traum geweinet", 1827, "Buch der Lieder", "romantik", "lied_strophe", {}),
    ("Heinrich Heine", "Ich bin’s gewohnt den Kopf recht hoch zu tragen", "An meine Mutter B. Heine I", 1827, "Buch der Lieder", "romantik", "sonett", {}),

    # Early Mörike (1825–1841 -> romantik)
    ("Eduard Mörike", "Er ist’s", "Er ist’s", 1832, "Maler Nolten", "romantik", "lied_strophe", {"allowedMonths": [3, 4]}),
    ("Eduard Mörike", "Septembermorgen", "Septembermorgen", 1828, "Morgenblatt für gebildete Stände", "romantik", "elegie_reflexion", {"allowedMonths": [9]}),
    ("Eduard Mörike", "Im Frühling", "Im Frühling", 1829, "Morgenblatt für gebildete Stände", "romantik", "elegie_reflexion", {"allowedMonths": [3, 4, 5]}),
    ("Eduard Mörike", "An einem Wintermorgen, vor Sonnenaufgang", "An einem Wintermorgen, vor Sonnenaufgang", 1838, "Gedichte", "romantik", "ode_hymne", {"allowedMonths": [12, 1, 2]}),
    ("Eduard Mörike", "Der Feuerreiter", "Der Feuerreiter", 1841, "Gedichte", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC, "sourceYear": 1888}),
    ("Eduard Mörike", "Gebet (Mörike)", "Gebet", 1848, "Gedichte", "romantik", "elegie_reflexion", {}),
    ("Eduard Mörike", "Elfenlied", "Elfenlied", 1832, "Maler Nolten", "romantik", "lied_strophe", {}),
    ("Eduard Mörike", "Citronenfalter im April", "Zitronenfalter im April", None, "", "romantik", "lied_strophe", {"allowedMonths": [4], "sourceYear": 1878}),
    ("Eduard Mörike", "Die Geister am Mummelsee", "Die Geister am Mummelsee", 1829, "Damen-Zeitung", "romantik", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),

    # =========================================================================
    # REALISMUS & NEUNZEHNTES JAHRHUNDERT
    # =========================================================================
    ("Franz Grillparzer", "Abschied von Gastein", "Abschied von Gastein", 1819, "Aglaja", "romantik", "ode_hymne", {}),
    ("Franz Grillparzer", "Entsagung", "Entsagung", 1872, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Annette von Droste-Hülshoff", "Der Knabe im Moor", "Der Knabe im Moor", 1842, "Morgenblatt für gebildete Leser", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Annette von Droste-Hülshoff", "Am Thurme", "Am Turme", 1842, "Morgenblatt für gebildete Leser", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Heinrich Heine", "Nachtgedanken (Heine)", "Nachtgedanken", 1843, "Neue Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Heinrich Heine", "Die schlesischen Weber", "Die schlesischen Weber", 1847, "Album. Originalpoesien", "realismus_neunzehntes", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Heinrich Heine", "Leise zieht durch mein Gemüth", "Leise zieht durch mein Gemüt", 1844, "Neue Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [3, 4, 5]}),
    ("Heinrich Heine", "Der Asra", "Der Asra", 1851, "Romanzero", "realismus_neunzehntes", "ballade_erzaehlung", {}),
    ("Heinrich Heine", "Enfant Perdu", "Enfant perdu", 1851, "Romanzero", "realismus_neunzehntes", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Heinrich Heine", "Gedächtnißfeier", "Gedächtnisfeier", 1851, "Romanzero", "realismus_neunzehntes", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("August Heinrich Hoffmann von Fallersleben", "Abendlied (Fallersleben)", "Abendlied (Abend wird es wieder)", 1837, "Gedichte", "realismus_neunzehntes", "lied_strophe", {}),
    ("August Heinrich Hoffmann von Fallersleben", "Frühlings Ankunft", "Frühlings Ankunft", 1843, "Fünfzig Kinderlieder", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [3, 4, 5]}),
    ("August Kopisch", "Historie von Noah", "Historie von Noah", 1836, "Gedichte", "realismus_neunzehntes", "ballade_erzaehlung", {}),
    ("Nikolaus Lenau", "Winternacht (Nikolaus Lenau)", "Winternacht", 1832, "Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [12, 1, 2]}),
    ("Nikolaus Lenau", "Blick in den Strom", "Blick in den Strom", 1858, "Dichterischer Nachlaß", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Nikolaus Lenau", "Herbstentschluss", "Herbstentschluß", 1834, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {"allowedMonths": [9, 10, 11]}),
    ("Nikolaus Lenau", "Herbst (Lenau)", "Herbst", 1836, "Neuere Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Nikolaus Lenau", "Eitel nichts!", "Eitel nichts!", 1858, "Dichterischer Nachlaß", "realismus_neunzehntes", "sonett", {}),
    ("Nikolaus Lenau", "An meine Rose", "An meine Rose", 1838, "Neuere Gedichte", "realismus_neunzehntes", "lied_strophe", {}),
    ("Ferdinand Freiligrath", "Von unten auf", "Von unten auf!", 1846, "Ça ira!", "realismus_neunzehntes", "ode_hymne", {"allowedMonths": NON_DEC}),
    ("Georg Herwegh", "Bundeslied für den Allgemeinen deutschen Arbeiterverein", "Bundeslied", 1863, "Vorwärts (hrsg. von Rudolf Lavant)", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": NON_DEC, "sourceYear": 1886}),
    ("Georg Herwegh", "Achtzehnter März", "Achtzehnter März", 1873, "Der Volksstaat", "realismus_neunzehntes", "ode_hymne", {"fixedDate": [3, 18]}),
    ("Georg Weerth", "Das Hungerlied", "Das Hungerlied", 1848, "Neue Rheinische Zeitung", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": NON_DEC}),
    ("Georg Weerth", "Der Kanonengießer", "Der Kanonengießer", 1846, "Gesellschaftsspiegel", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Georg Weerth", "Die rheinischen Weinbauern", "Die rheinischen Weinbauern", 1847, "Deutsche-Brüsseler-Zeitung", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [9, 10]}),
    ("Theodor Storm", "Die Stadt (Storm)", "Die Stadt", 1852, "Gedichte", "realismus_neunzehntes", "lied_strophe", {}),
    ("Theodor Storm", "Abseits (Storm II)", "Abseits", 1848, "Volksbuch für Schleswig, Holstein und Lauenburg", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [6, 7, 8]}),
    ("Theodor Storm", "Schließe mir die Augen beide", "Schließe mir die Augen beide", 1851, "Sommergeschichten und Lieder", "realismus_neunzehntes", "lied_strophe", {}),
    ("Theodor Storm", "Oktoberlied", "Oktoberlied", 1851, "Sommergeschichten und Lieder", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [10]}),
    ("Theodor Storm", "Ueber die Haide", "Über die Heide", 1875, "Neue Monatshefte für Dichtkunst und Kritik", "realismus_neunzehntes", "elegie_reflexion", {"allowedMonths": [9, 10, 11]}),
    ("Theodor Storm", "Juli (Theodor Storm)", "Juli", 1864, "Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [7]}),
    ("Theodor Storm", "Knecht Ruprecht", "Knecht Ruprecht", 1862, "Unter dem Tannenbaum", "realismus_neunzehntes", "ballade_erzaehlung", {"fixedDate": [12, 6]}),
    ("Theodor Storm", "Abschied (Storm)", "Abschied", 1853, "Argo", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Theodor Fontane", "Herr von Ribbeck auf Ribbeck im Havelland (Fontane)", "Herr von Ribbeck auf Ribbeck im Havelland", 1889, "Gedichte", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": [9, 10]}),
    ("Theodor Fontane", "John Maynard (Fontane)", "John Maynard", 1886, "Lieder und Balladen", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Theodor Fontane", "Gorm Grymme (Fontane)", "Gorm Grymme", 1864, "Argo", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": [12, 1, 2], "sourceYear": 1905}),
    ("Theodor Fontane", "Ausgang (Fontane)", "Ausgang", 1898, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Theodor Fontane", "Mittag (Fontane)", "Mittag", 1851, "Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [6, 7, 8]}),
    ("Theodor Fontane", "Spätherbst", "Spätherbst", 1905, "Gedichte (Nachlaß)", "realismus_neunzehntes", "lied_strophe", {"posthumousPre1931": True, "allowedMonths": [10, 11]}),
    ("Conrad Ferdinand Meyer", "Der römische Brunnen", "Der römische Brunnen", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Conrad Ferdinand Meyer", "Zwei Segel", "Zwei Segel", 1882, "Gedichte", "realismus_neunzehntes", "lied_strophe", {}),
    ("Conrad Ferdinand Meyer", "Die Füße im Feuer", "Die Füße im Feuer", 1882, "Gedichte", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": NO_DEC_JAN}),
    ("Conrad Ferdinand Meyer", "Eingelegte Ruder", "Eingelegte Ruder", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Conrad Ferdinand Meyer", "Im Spätboot", "Im Spätboot", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Conrad Ferdinand Meyer", "Schwarzschattende Kastanie", "Schwarzschattende Kastanie", 1882, "Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [6, 7, 8]}),
    ("Conrad Ferdinand Meyer", "Fülle", "Fülle", 1882, "Gedichte", "realismus_neunzehntes", "ode_hymne", {"allowedMonths": [9, 10]}),
    ("Conrad Ferdinand Meyer", "Firnelicht", "Firnelicht", 1882, "Gedichte", "realismus_neunzehntes", "lied_strophe", {}),
    ("Conrad Ferdinand Meyer", "Säerspruch", "Säerspruch", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Conrad Ferdinand Meyer", "Möwenflug", "Möwenflug", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Conrad Ferdinand Meyer", "Requiem (Meyer)", "Requiem", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Conrad Ferdinand Meyer", "In Harmesnächten", "In Harmesnächten", 1882, "Gedichte", "realismus_neunzehntes", "lied_strophe", {}),
    ("Conrad Ferdinand Meyer", "Nachtgeräusche", "Nachtgeräusche", 1882, "Gedichte", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Ada Christen", "Abendbild", "Abendbild", 1870, "Aus der Asche", "realismus_neunzehntes", "lied_strophe", {}),
    ("Wilhelm Busch", "Es sitzt ein Vogel auf dem Leim", "Es sitzt ein Vogel auf dem Leim", 1874, "Kritik des Herzens", "realismus_neunzehntes", "lied_strophe", {}),
    ("Wilhelm Busch", "Summa summarum", "Summa summarum", 1874, "Dideldum!", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Detlev von Liliencron", "Trutz, Blanke Hans", "Trutz, Blanke Hans", 1883, "Adjutantenritte und andere Gedichte", "realismus_neunzehntes", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Detlev von Liliencron", "April (Liliencron)", "April", 1889, "Gedichte", "realismus_neunzehntes", "lied_strophe", {"allowedMonths": [4]}),
    ("Friedrich Nietzsche", "Sils-Maria", "Sils-Maria", 1887, "Lieder des Prinzen Vogelfrei", "realismus_neunzehntes", "elegie_reflexion", {}),
    ("Friedrich Nietzsche", "Nach neuen Meeren", "Nach neuen Meeren", 1887, "Lieder des Prinzen Vogelfrei", "realismus_neunzehntes", "lied_strophe", {}),
    ("Friedrich Nietzsche", "Die Sonne sinkt", "Die Sonne sinkt", 1891, "Dionysos-Dithyramben", "realismus_neunzehntes", "freier_vers_moderne", {}),
    ("Friedrich Nietzsche", "Mein Glück!", "Mein Glück!", 1887, "Lieder des Prinzen Vogelfrei", "realismus_neunzehntes", "lied_strophe", {}),

    # =========================================================================
    # MODERNE & EXPRESSIONISMUS (ALL <= 1930)
    # =========================================================================
    ("Richard Dehmel", "Verklärte Nacht", "Verklärte Nacht", 1896, "Weib und Welt", "moderne", "elegie_reflexion", {"allowedMonths": [1, 2, 3, 10, 11]}),
    ("Stefan George", "Entrückung", "Entrückung", 1907, "Der siebente Ring", "moderne", "ode_hymne", {}),
    ("Stefan George", "Das Wort", "Das Wort", 1919, "Blätter für die Kunst", "moderne", "elegie_reflexion", {}),
    ("Stefan George", "Litanei", "Litanei", 1907, "Der siebente Ring", "moderne", "ode_hymne", {}),
    ("Stefan George", "Nietzsche (Stefan George)", "Nietzsche", 1907, "Der siebente Ring", "moderne", "ode_hymne", {}),
    ("Stefan George", "Die tote Stadt", "Die tote Stadt", 1907, "Der siebente Ring", "moderne", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Christian Morgenstern", "Der Lattenzaun", "Der Lattenzaun", 1905, "Galgenlieder", "moderne", "ballade_erzaehlung", {}),
    ("Christian Morgenstern", "Das aesthetische Wiesel", "Das ästhetische Wiesel", 1905, "Galgenlieder", "moderne", "lied_strophe", {}),
    ("Christian Morgenstern", "Die unmögliche Tatsache", "Die unmögliche Tatsache", 1910, "Palmström", "moderne", "ballade_erzaehlung", {}),
    ("Christian Morgenstern", "Der Werwolf", "Der Werwolf", 1905, "Galgenlieder", "moderne", "ballade_erzaehlung", {}),
    ("Christian Morgenstern", "Das Nasobēm", "Das Nasobēm", 1905, "Galgenlieder", "moderne", "lied_strophe", {}),
    ("Christian Morgenstern", "Der Seufzer", "Der Seufzer", 1905, "Galgenlieder", "moderne", "ballade_erzaehlung", {}),
    ("Christian Morgenstern", "Das Knie", "Das Knie", 1905, "Galgenlieder", "moderne", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Christian Morgenstern", "Möwenlied", "Möwenlied", 1905, "Galgenlieder", "moderne", "lied_strophe", {}),
    ("Christian Morgenstern", "Die drei Spatzen", "Die drei Spatzen", 1921, "Klein Irmchen", "moderne", "lied_strophe", {"posthumousPre1931": True, "allowedMonths": [12, 1, 2]}),
    ("Hugo von Hofmannsthal", "Ballade des äußeren Lebens", "Ballade des äußeren Lebens", 1896, "Blätter für die Kunst", "moderne", "elegie_reflexion", {}),
    ("Hugo von Hofmannsthal", "Terzinen über Vergänglichkeit (I–IV)", "Terzinen über Vergänglichkeit (I–IV)", 1896, "Pan", "moderne", "elegie_reflexion", {}),
    ("Hugo von Hofmannsthal", "Manche freilich", "Manche freilich …", 1896, "Blätter für die Kunst", "moderne", "elegie_reflexion", {}),
    ("Hugo von Hofmannsthal", "Die beiden", "Die Beiden", 1896, "Die Zeit", "moderne", "sonett", {}),
    ("Hugo von Hofmannsthal", "Vorfrühling (Hofmannsthal)", "Vorfrühling", 1892, "Blätter für die Kunst", "moderne", "lied_strophe", {"allowedMonths": [3]}),
    ("Hugo von Hofmannsthal", "Weltgeheimnis", "Weltgeheimnis", 1896, "Blätter für die Kunst", "moderne", "elegie_reflexion", {}),
    ("Hugo von Hofmannsthal", "Reiselied", "Reiselied", 1898, "Ver Sacrum", "moderne", "lied_strophe", {}),
    ("Hugo von Hofmannsthal", "Erlebnis", "Erlebnis", 1892, "Blätter für die Kunst", "moderne", "elegie_reflexion", {"allowedMonths": [5, 6]}),
    ("Hugo von Hofmannsthal", "Ein Traum von großer Magie", "Ein Traum von großer Magie", 1896, "Blätter für die Kunst", "moderne", "ode_hymne", {}),
    ("Hugo von Hofmannsthal", "Lebenslied", "Lebenslied", 1896, "Wiener Rundschau", "moderne", "ode_hymne", {}),
    ("Rainer Maria Rilke", "Der Panther", "Der Panther", 1907, "Neue Gedichte", "moderne", "elegie_reflexion", {}),
    ("Rainer Maria Rilke", "Herbsttag", "Herbsttag", 1906, "Das Buch der Bilder", "moderne", "elegie_reflexion", {"allowedMonths": [9, 10]}),
    ("Rainer Maria Rilke", "Archaïscher Torso Apollos", "Archaischer Torso Apollos", 1908, "Der neuen Gedichte anderer Teil", "moderne", "sonett", {"allowMidSentenceBreak": True}),
    ("Rainer Maria Rilke", "Das Karussell", "Das Karussell", 1907, "Neue Gedichte", "moderne", "elegie_reflexion", {}),
    ("Rainer Maria Rilke", "Römische Fontäne", "Römische Fontäne", 1907, "Neue Gedichte", "moderne", "sonett", {"allowMidSentenceBreak": True}),
    ("Rainer Maria Rilke", "Blaue Hortensie", "Blaue Hortensie", 1907, "Neue Gedichte", "moderne", "sonett", {"allowMidSentenceBreak": True}),
    ("Rainer Maria Rilke", "Die Flamingos", "Die Flamingos", 1908, "Der neuen Gedichte anderer Teil", "moderne", "sonett", {"allowMidSentenceBreak": True}),
    ("Rainer Maria Rilke", "Früher Apollo", "Früher Apollo", 1907, "Neue Gedichte", "moderne", "sonett", {"allowMidSentenceBreak": True}),
    ("Rainer Maria Rilke", "Spätherbst in Venedig", "Spätherbst in Venedig", 1908, "Der neuen Gedichte anderer Teil", "moderne", "sonett", {"allowMidSentenceBreak": True, "allowedMonths": [10, 11]}),
    ("Rainer Maria Rilke", "Spanische Tänzerin (Neue Gedichte)", "Spanische Tänzerin", 1907, "Neue Gedichte", "moderne", "elegie_reflexion", {}),
    ("Rainer Maria Rilke", "Liebes-Lied", "Liebes-Lied", 1907, "Neue Gedichte", "moderne", "lied_strophe", {}),
    ("Rainer Maria Rilke", "Herbst (Rilke)", "Herbst", 1906, "Das Buch der Bilder", "moderne", "elegie_reflexion", {"allowedMonths": [9, 10, 11]}),
    ("Rainer Maria Rilke", "Ernste Stunde", "Ernste Stunde", 1906, "Das Buch der Bilder", "moderne", "elegie_reflexion", {}),
    ("Rainer Maria Rilke", "Der Schwan (Rilke)", "Der Schwan", 1907, "Neue Gedichte", "moderne", "elegie_reflexion", {}),
    ("Rainer Maria Rilke", "Eingang (Rainer Maria Rilke)", "Eingang", 1906, "Das Buch der Bilder", "moderne", "lied_strophe", {}),
    ("Georg Trakl", "Grodek", "Grodek", 1915, "Der Brenner", "moderne", "freier_vers_moderne", {"posthumousPre1931": True, "allowedMonths": [9, 10, 11]}),
    ("Georg Trakl", "Verklärter Herbst", "Verklärter Herbst", 1913, "Gedichte", "moderne", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Georg Trakl", "De profundis", "De profundis", 1913, "Gedichte", "moderne", "freier_vers_moderne", {"allowedMonths": [9, 10, 11]}),
    ("Georg Trakl", "Verfall", "Verfall", 1913, "Gedichte", "moderne", "sonett", {"allowedMonths": [9, 10, 11]}),
    ("Georg Trakl", "An den Knaben Elis", "An den Knaben Elis", 1913, "Gedichte", "moderne", "freier_vers_moderne", {"allowedMonths": NON_DEC}),
    ("Georg Trakl", "Musik im Mirabell", "Musik im Mirabell", 1913, "Gedichte", "moderne", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Georg Trakl", "Im Winter", "Im Winter", 1913, "Gedichte", "moderne", "lied_strophe", {"allowedMonths": [12, 1, 2]}),
    ("Georg Trakl", "In ein altes Stammbuch", "In ein altes Stammbuch", 1913, "Gedichte", "moderne", "elegie_reflexion", {"allowedMonths": [9, 10, 11]}),
    ("Georg Trakl", "Romanze zur Nacht", "Romanze zur Nacht", 1913, "Gedichte", "moderne", "lied_strophe", {"allowedMonths": NON_DEC}),
    ("Georg Trakl", "Menschheit", "Menschheit", 1913, "Gedichte", "moderne", "ode_hymne", {"allowedMonths": NON_DEC}),
    ("Georg Trakl", "In den Nachmittag geflüstert", "In den Nachmittag geflüstert", 1913, "Gedichte", "moderne", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Georg Heym", "Der Gott der Stadt", "Der Gott der Stadt", 1911, "Der ewige Tag", "moderne", "ode_hymne", {"allowedMonths": NO_DEC_JAN}),
    ("Georg Heym", "Ophelia", "Ophelia", 1911, "Der ewige Tag", "moderne", "elegie_reflexion", {"allowedMonths": NO_DEC_JAN}),
    ("Georg Heym", "Die Stadt (Heym)", "Die Stadt", 1912, "Umbra vitae", "moderne", "sonett", {"posthumousPre1931": True, "allowedMonths": NON_DEC}),
    ("Georg Heym", "Berlin I", "Berlin I", 1911, "Der ewige Tag", "moderne", "sonett", {"allowedMonths": NON_DEC}),
    ("Georg Heym", "Der Abend (Heym)", "Der Abend", 1911, "Der ewige Tag", "moderne", "lied_strophe", {"allowedMonths": [9, 10, 11]}),
    ("Georg Heym", "Der Winter (Heym)", "Der Winter", 1911, "Der ewige Tag", "moderne", "lied_strophe", {"allowedMonths": [1, 2]}),
    ("Else Lasker-Schüler", "Weltende", "Weltende", 1917, "Die gesammelten Gedichte", "moderne", "elegie_reflexion", {}),
    ("Else Lasker-Schüler", "Mein Volk", "Mein Volk", 1917, "Die gesammelten Gedichte", "moderne", "freier_vers_moderne", {}),
    ("Else Lasker-Schüler", "Heimweh (Lasker-Schüler)", "Heimweh", 1917, "Die gesammelten Gedichte", "moderne", "freier_vers_moderne", {"allowMidSentenceBreak": True}),
    ("Else Lasker-Schüler", "Ein Liebeslied (Lasker-Schüler)", "Ein Liebeslied", 1917, "Die gesammelten Gedichte", "moderne", "freier_vers_moderne", {"allowMidSentenceBreak": True, "allowedMonths": [4, 5, 6, 7, 8]}),
    ("Else Lasker-Schüler", "Gebet (Lasker-Schüler)", "Gebet (Ich suche allerlanden eine Stadt)", 1917, "Die gesammelten Gedichte", "moderne", "ode_hymne", {}),
    ("Else Lasker-Schüler", "Versöhnung (Lasker-Schüler)", "Versöhnung", 1917, "Die gesammelten Gedichte", "moderne", "freier_vers_moderne", {}),
    ("Else Lasker-Schüler", "Weltflucht", "Weltflucht", 1917, "Die gesammelten Gedichte", "moderne", "freier_vers_moderne", {}),
    ("Else Lasker-Schüler", "Mein stilles Lied", "Mein stilles Lied", 1917, "Die gesammelten Gedichte", "moderne", "freier_vers_moderne", {"allowMidSentenceBreak": True}),
    ("Alfred Lichtenstein", "Die Dämmerung", "Die Dämmerung", 1911, "Der Sturm", "moderne", "elegie_reflexion", {}),
    ("Alfred Lichtenstein", "Punkt", "Punkt", 1914, "Die Aktion", "moderne", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("Alfred Lichtenstein", "Die Stadt (Alfred Lichtenstein)", "Die Stadt", 1913, "Die Aktion", "moderne", "elegie_reflexion", {"allowedMonths": NON_DEC}),
    ("August Stramm", "Patrouille", "Patrouille", 1915, "Der Sturm", "moderne", "freier_vers_moderne", {"allowedMonths": NO_DEC_JAN}),
    ("August Stramm", "Sturmangriff", "Sturmangriff", 1915, "Der Sturm", "moderne", "freier_vers_moderne", {"allowedMonths": NO_DEC_JAN}),
    ("August Stramm", "Schlachtfeld", "Schlachtfeld", 1915, "Der Sturm", "moderne", "freier_vers_moderne", {"allowedMonths": NO_DEC_JAN, "allowedDays": [d for d in range(365) if d != 226]}),
    ("August Stramm", "Sehnen", "Sehnen", 1915, "Du / Liebesgedichte", "moderne", "freier_vers_moderne", {}),
    ("Paul Boldt", "Junge Pferde", "Junge Pferde", 1914, "Junge Pferde! Junge Pferde!", "moderne", "lied_strophe", {}),
    ("Paul Boldt", "Der Schnellzug", "Der Schnellzug", 1914, "Junge Pferde! Junge Pferde!", "moderne", "sonett", {"allowedMonths": [9, 10, 11]}),
    ("Franz Werfel", "Als mich dein Wandeln an den Tod verzückte", "Als mich dein Wandeln an den Tod verzückte", 1913, "Wir sind", "moderne", "sonett", {"allowedMonths": NON_DEC}),
    ("Franz Werfel", "Vater und Sohn (Werfel)", "Vater und Sohn", 1913, "Wir sind", "moderne", "ode_hymne", {}),
    ("Franz Werfel", "Eine alte Frau geht", "Eine alte Frau geht", 1913, "Wir sind", "moderne", "elegie_reflexion", {"allowedMonths": [10, 11]}),
    ("Karl Kraus", "Bekenntnis (Kraus)", "Bekenntnis", 1920, "Ausgewählte Gedichte", "moderne", "elegie_reflexion", {}),
    ("Karl Kraus", "Flieder (Kraus)", "Flieder", 1920, "Ausgewählte Gedichte", "moderne", "lied_strophe", {"allowedMonths": [5]}),
    ("Klabund", "Der Deserteur (Klabund)", "Der Deserteur", 1916, "Dragoner und Husaren", "moderne", "ballade_erzaehlung", {"allowedMonths": NON_DEC}),
    ("Klabund", "Davoser Elegie", "Davoser Elegie", 1927, "Die Harfenjule", "moderne", "freier_vers_moderne", {"allowedMonths": [1, 2]}),
    ("Erich Mühsam", "Der Revoluzzer", "Der Revoluzzer", 1909, "Der Krater", "moderne", "ballade_erzaehlung", {"sourceYear": 1914}),
    ("Joachim Ringelnatz", "Ich habe dich so lieb", "Ich habe dich so lieb", 1928, "Allerdings", "moderne", "lied_strophe", {}),
    ("Joachim Ringelnatz", "Bumerang", "Bumerang", 1923, "Kuttel Daddeldu", "moderne", "ballade_erzaehlung", {}),
    ("Joachim Ringelnatz", "Der Briefmark", "Der Briefmark", 1912, "Die Schnupftabaksdose", "moderne", "ballade_erzaehlung", {}),
    ("Joachim Ringelnatz", "Es schneit", "Es schneit", 1928, "Allerdings", "moderne", "lied_strophe", {"allowedMonths": [12]}),
    ("Kurt Tucholsky", "Der Graben", "Der Graben", 1926, "Die Weltbühne", "moderne", "ode_hymne", {"allowedMonths": NO_DEC_JAN}),
    ("Kurt Tucholsky", "Park Monceau", "Park Monceau", 1924, "Die Weltbühne", "moderne", "lied_strophe", {"allowedMonths": [4, 5, 6, 7, 8, 9]}),
    ("Kurt Tucholsky", "Ideal und Wirklichkeit", "Ideal und Wirklichkeit", 1929, "Das Lächeln der Mona Lisa", "moderne", "elegie_reflexion", {}),
]


def main() -> None:
    # 1. Start with the 114 proofread poems from CURATED_POEMS (trimming Gryphius 7 -> 6)
    curated_selected = [
        dict(p)
        for p in CURATED_POEMS
        if not (p["author"] == "Andreas Gryphius" and p["title"] == "An die Sternen")
    ]
    print(f"Loaded {len(curated_selected)} curated poems from curated_texts_de.py")
    print(f"Configured {len(WIKISOURCE_ITEMS)} de.wikisource.org items (total target = {len(curated_selected) + len(WIKISOURCE_ITEMS)})")

    out_poems: list[dict] = []
    seen_ta: set[tuple[str, str]] = set()
    seen_txt: set[str] = set()

    # Keep dark/memento-mori curated poems out of December
    CURATED_NON_DEC_TITLES = {
        "Ach wie flüchtig, ach wie nichtig",
        "Menschliches Elend",
        "Der Tod und das Mädchen",
        "Tod in Ähren",
        "Weltende",
    }

    for p in curated_selected:
        author = p["author"]
        if author not in POETS:
            raise KeyError(f"Missing poet in POETS: {author}")
        birth, death = POETS[author]
        entry = dict(p)
        entry["authorBirth"] = birth
        entry["authorDeath"] = death
        if author != "Stefan George" and author != "Hugo Ball":
            entry["text"] = normalize_typography_and_spelling(entry["text"], author, entry["title"])
        if entry.get("year") is not None and entry["year"] > death:
            entry["posthumousPre1931"] = True
        if entry["title"] == "Die frühen Gräber":
            entry["allowedMonths"] = [5, 6, 7, 8]
        elif entry["title"] == "Wachet auf, ruft uns die Stimme":
            entry["allowedMonths"] = [11]
        elif entry["title"] == "Der Krieg":
            entry["allowedMonths"] = list(NO_DEC_JAN)
        elif entry["title"] in CURATED_NON_DEC_TITLES and "allowedMonths" not in entry and "fixedDate" not in entry:
            entry["allowedMonths"] = list(NON_DEC)

        ta = (norm_key(author), norm_key(entry["title"]))
        tk = norm_key(entry["text"])
        if ta in seen_ta or tk in seen_txt:
            raise RuntimeError(f"Duplicate in curated_selected: {author} — {entry['title']}")
        seen_ta.add(ta)
        seen_txt.add(tk)
        out_poems.append(entry)

    # 2. Extract and philologically repair all 251 de.wikisource.org poems
    for author, page, clean_title, year, collection, era, style, opts in WIKISOURCE_ITEMS:
        if author not in POETS:
            raise KeyError(f"Missing poet in POETS: {author}")
        birth, death = POETS[author]
        raw_text = extract_de_poem(page, clean_title, author)
        if not raw_text:
            raise RuntimeError(f"Failed to extract de.wikisource.org page: {page}")
        text = normalize_typography_and_spelling(raw_text, author, page)
        text = apply_philological_repairs(text, author, page, clean_title)

        url = f"https://de.wikisource.org/wiki/{urllib.parse.quote(page.replace(' ', '_'), safe='/:()')}"
        entry = {
            "title": clean_title,
            "author": author,
            "authorBirth": birth,
            "authorDeath": death,
            "year": year,
            "collection": collection,
            "era": era,
            "style": style,
            "text": text,
            "source": url,
        }
        if year is not None and year > death:
            entry["posthumousPre1931"] = True
        for k, v in opts.items():
            entry[k] = v

        ta = (norm_key(author), norm_key(clean_title))
        tk = norm_key(text)
        if ta in seen_ta:
            raise RuntimeError(f"Duplicate (author, title): {author} — {clean_title}")
        if tk in seen_txt:
            raise RuntimeError(f"Duplicate poem text: {author} — {clean_title}")
        seen_ta.add(ta)
        seen_txt.add(tk)
        out_poems.append(entry)

    assert len(out_poems) == 365, f"Expected 365 poems, got {len(out_poems)}"

    eras = Counter(p["era"] for p in out_poems)
    styles = Counter(p["style"] for p in out_poems)
    authors = Counter(p["author"] for p in out_poems)
    print(f"\nBuilt {len(out_poems)} poems across {len(authors)} poets!")
    print("Eras:", dict(eras))
    print("Styles:", dict(styles))
    print("Top 12 poets:", authors.most_common(12))

    RAW_OUT.write_text(json.dumps(out_poems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RAW_OUT}")

    scheduled = schedule_poems(out_poems, "de")
    POEMS_OUT.write_text(json.dumps(scheduled, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Scheduled {len(scheduled)} poems -> {POEMS_OUT}")


if __name__ == "__main__":
    main()
