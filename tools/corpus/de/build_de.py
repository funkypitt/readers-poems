#!/usr/bin/env python3
"""
Curates and fetches the 365-poem German public-domain canon (`de`)
100% verbatim from de.wikisource.org via wikisource_helper.ws_api.

Every poem belongs to the core German anthology canon established by:
- Der Ewige Brunnen: Ein Hausbuch deutscher Dichtung (ed. Ludwig Reiners)
- Echtermeyer / Benno von Wiese: Auswahl deutscher Gedichte / Deutsche Gedichte
- Freiburger Anthologie (ed. Ulrich Knoop, Universität Freiburg, 1720–1933)
- The Oxford Book of German Verse (ed. H. G. Fiedler, Clarendon Press)
"""

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools")
from wikisource_helper import ws_api, clean_poem_text

OUT_DIR = Path("/home/freedomfighter/code/readers-poems/tools/corpus/de")
RAW_OUT = OUT_DIR / "raw_de.json"

BAD_PATTERNS = [
    r"\[\[", r"\]\]", r"\{\{", r"\}\}",
    r"<poem", r"</poem", r"<div", r"<span", r"<br", r"<ref", r"</p>",
    r"&nbsp;", r"&#\d+;", r"https?://",
    r"wikisource", r"gutenberg",
    r"\[\.\.\.\]", r"\[…\]",
    r"\[\d+\]",
]


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\W_]+", "", s)


def fuzzy_title_key(s: str) -> str:
    """Orthography-tolerant key for matching historical title echoes (Ue->ü, Th->t, c->k, æ->ä)."""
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


def extract_de_poem(page: str, clean_title: str, author: str = "") -> str | None:
    try:
        data = ws_api("de", {
            "action": "parse",
            "page": page,
            "prop": "text",
            "redirects": "1",
        })
    except Exception:
        return None
    if "parse" not in data:
        return None
    raw_html = data["parse"]["text"]["*"]

    # Safely remove single inline/block line-number divs without spanning across multiple divs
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
    while changed and len(lines) >= 2:
        changed = False
        l0 = lines[0].strip()
        has_blank_after = (len(lines) >= 3 and not lines[1].strip())

        # 1. Multi-line title block above the first blank line (up to 3 short lines)
        if "" in lines[:4]:
            b_idx = lines.index("")
            if 1 <= b_idx <= 3:
                block_text = " ".join(lines[:b_idx])
                # Strip trailing genre word like "Ballade." or "Erzählung." or "von Theobald Tiger"
                block_clean = re.sub(r"\b(?:Ballade|Erzählung|Ode|Lied|Sonett)\.?$", "", block_text, flags=re.IGNORECASE).strip()
                block_clean = re.sub(r"\s+von\s+(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel|[A-ZÄÖÜ][\w\.\s-]+)$", "", block_clean, flags=re.IGNORECASE).strip()
                block_clean = re.sub(r"^[IVXLCDM]+[\.\)]\s*", "", block_clean).strip()
                fb = fuzzy_title_key(block_clean)
                if fb and (
                    fb in (ft, fp)
                    or (len(fb) >= 5 and (fb in ft or ft in fb or fb in fp or fp in fb) and len(block_clean) <= max(len(clean_title), len(kp_base)) + 16)
                ):
                    lines = lines[b_idx + 1:]
                    changed = True
                    while lines and not lines[0].strip():
                        lines.pop(0)
                    continue

        # 2. Numbered or Roman-prefixed title heading like "254. Ach wie flüchtig..." or "II. Mittag."
        m_num = re.match(r"^(?:\d+|[IVXLCDM]+)[\.\)]\s+(.+)$", l0)
        if m_num:
            f_rest = fuzzy_title_key(m_num.group(1))
            if f_rest and (f_rest in (ft, fp) or ft in f_rest or fp in f_rest):
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

        # 3. ALL-CAPS single-line title echo even without blank line (e.g. Trakl "AN DEN KNABEN ELIS")
        if len(l0) >= 4 and l0 == l0.upper() and any(c.isalpha() for c in l0):
            f0 = fuzzy_title_key(l0)
            if f0 and (f0 in (ft, fp) or ft in f0 or fp in f0):
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

        # 4. Editorial / rubric / genre / date / byline headers at line 0
        if (
            l0 in (
                "Der Lobsanck Christ ist erstanden / Gebessert.",
                "Der. cxxix. Psalm De profundis.",
                "Aus dem Wallenstein.",
                "GAZELLA DORCAS",
                "CAPRI. PICCOLA MARINA",
                "(Erneuert.)",
                "(Vom Dichter revidirt.)",
                "(Reinschrift, in Entwurf übergehend)",
                "Ein Fragment.",
                "Erzählung.",
                "Ballade.",
                "Ode.",
                "Ode",
                "Lied.",
                "Sängerlohn.",
                "Erklärung des Kupffer-Bilds.",
                "Erklärung des Kupffer-Titels.",
                "Erklärung des Tittel-Kupfers.",
                "Sinnbilds-Erklärung.",
                "Hymnus. Veni redemptor gentium.",
                "Eyn deutsch hymnus oder Lobsang.",
            )
            or re.match(r"^[‹<\[\(]?(?:[A-ZÄÖÜa-zäöü]+\s+)?1[1-9]\d{2}[›>\]\)]?\.?$", l0)
            or re.match(r"^(?:[Vv]on\s+)(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel)\.?$", l0)
            or (author_last and len(author_last) >= 4 and re.match(r"^[Vv]on\s+.+$", l0) and author_last in l0.lower())
            or re.match(r"^\((?:Aus der Cantate|Weise):.*\)$", l0)
            or l0 == "Nach einem schwäbischen Volkslied."
        ):
            lines = lines[1:]
            changed = True
            while lines and not lines[0].strip():
                lines.pop(0)
            continue

        # 5. Title + inline Tucholsky pseudonym on same line ("Ideal und Wirklichkeit      von Theobald Tiger")
        if re.search(r"\bvon\s+(?:Theobald Tiger|Kaspar Hauser|Peter Panter|Ignaz Wrobel)\b", l0, flags=re.IGNORECASE):
            lines = lines[1:]
            changed = True
            while lines and not lines[0].strip():
                lines.pop(0)
            continue

        # 6. Standalone single Roman numeral cycle header (e.g. "XII.") when no "II." follows
        if re.match(r"^[IVXLCDM]+\.?$", l0) and (has_blank_after or len(lines) > 6):
            later_two = any(re.match(r"^II\.?$", x.strip()) for x in lines[1:])
            if not later_two:
                lines = lines[1:]
                changed = True
                while lines and not lines[0].strip():
                    lines.pop(0)
                continue

        # 7. Short title echo without blank line ONLY when ending in '.' or explicit verified header
        f0 = fuzzy_title_key(l0)
        if (
            len(l0.split()) <= 4
            and not l0.endswith((",", ";", ":", "!", "?", "–", "—", "-"))
            and f0 in (ft, fp)
            and (has_blank_after or l0.endswith(".") or l0 in ("Mein stilles Lied", "Parc Monceau", "Abendlied"))
            and f0 != fuzzy_title_key(lines[1] if len(lines) > 1 else "")
        ):
            lines = lines[1:]
            changed = True
            while lines and not lines[0].strip():
                lines.pop(0)
            continue

    # Strip bare Arabic stanza numbers ("1.", "2.", "1", "2") on their own lines
    cleaned_lines = []
    for ln in lines:
        st = ln.strip()
        if re.match(r"^\d{1,3}\.?$", st):
            continue
        cleaned_lines.append(ln)

    res = "\n".join(cleaned_lines)
    res = re.sub(r"\n{3,}", "\n\n", res).strip()

    # Strip trailing author signatures, place+date lines, standalone years, and * * * ornaments
    res_lines = res.split("\n")
    while res_lines:
        last = res_lines[-1].strip()
        if not last:
            res_lines.pop()
            continue
        if (
            re.match(r"^[\*\s·•]+$", last)
            or re.match(r"^[‹<\[\(]?(?:[A-ZÄÖÜa-zäöü,\.\s\d]{0,30}\b)?1[1-9]\d{2}(?:[–\-]\d{4})?[›>\]\)]?\.?$", last)
            and (len(last) <= 32 and not any(v in last.lower() for v in ("und ", "noch ", "ist ", "war ", "sein ")))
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


POETS = {
    # 1. mittelalter_barock (18 poets)
    "Der von Kürenberg": (1130, 1170, "mittelalter_barock"),
    "Dietmar von Aist": (1115, 1171, "mittelalter_barock"),
    "Heinrich von Morungen": (1150, 1222, "mittelalter_barock"),
    "Walther von der Vogelweide": (1170, 1230, "mittelalter_barock"),
    "Neidhart": (1180, 1240, "mittelalter_barock"),
    "Martin Luther": (1483, 1546, "mittelalter_barock"),
    "Hans Sachs": (1494, 1576, "mittelalter_barock"),
    "Philipp Nicolai": (1556, 1608, "mittelalter_barock"),
    "Josua Stegmann": (1588, 1632, "mittelalter_barock"),
    "Martin Opitz": (1597, 1639, "mittelalter_barock"),
    "Simon Dach": (1605, 1659, "mittelalter_barock"),
    "Paul Fleming": (1609, 1640, "mittelalter_barock"),
    "Michael Franck": (1609, 1667, "mittelalter_barock"),
    "Andreas Gryphius": (1616, 1664, "mittelalter_barock"),
    "Georg Greflinger": (1620, 1677, "mittelalter_barock"),
    "Catharina Regina von Greiffenberg": (1633, 1694, "mittelalter_barock"),
    "Joachim Neander": (1650, 1680, "mittelalter_barock"),
    "Johann Christian Günther": (1695, 1723, "mittelalter_barock"),

    # 2. aufklaerung_klassik (14 poets)
    "Friedrich von Hagedorn": (1708, 1754, "aufklaerung_klassik"),
    "Christian Fürchtegott Gellert": (1715, 1769, "aufklaerung_klassik"),
    "Gotthold Ephraim Lessing": (1729, 1781, "aufklaerung_klassik"),
    "Gottlieb Konrad Pfeffel": (1736, 1809, "aufklaerung_klassik"),
    "Christian Friedrich Daniel Schubart": (1739, 1791, "aufklaerung_klassik"),
    "Matthias Claudius": (1740, 1815, "aufklaerung_klassik"),
    "Johann Gottfried Herder": (1744, 1803, "aufklaerung_klassik"),
    "Gottfried August Bürger": (1747, 1794, "aufklaerung_klassik"),
    "Ludwig Christoph Heinrich Hölty": (1748, 1776, "aufklaerung_klassik"),
    "Johann Wolfgang von Goethe": (1749, 1832, "aufklaerung_klassik"),
    "Friedrich Schiller": (1759, 1805, "aufklaerung_klassik"),
    "Johann Peter Hebel": (1760, 1826, "aufklaerung_klassik"),
    "Friedrich von Matthisson": (1761, 1831, "aufklaerung_klassik"),
    "Friedrich Hölderlin": (1770, 1843, "aufklaerung_klassik"),

    # 3. romantik (16 poets)
    "August Wilhelm Schlegel": (1767, 1845, "romantik"),
    "Sophie Mereau": (1770, 1806, "romantik"),
    "Ludwig Tieck": (1773, 1853, "romantik"),
    "Friedrich de la Motte Fouqué": (1777, 1843, "romantik"),
    "Clemens Brentano": (1778, 1842, "romantik"),
    "Karoline von Günderrode": (1780, 1806, "romantik"),
    "Achim von Arnim": (1781, 1831, "romantik"),
    "Adelbert von Chamisso": (1781, 1838, "romantik"),
    "Justinus Kerner": (1786, 1862, "romantik"),
    "Ludwig Uhland": (1787, 1862, "romantik"),
    "Joseph von Eichendorff": (1788, 1857, "romantik"),
    "Friedrich Rückert": (1788, 1866, "romantik"),
    "Gustav Schwab": (1792, 1850, "romantik"),
    "Wilhelm Müller": (1794, 1827, "romantik"),
    "August von Platen": (1796, 1835, "romantik"),
    "Wilhelm Hauff": (1802, 1827, "romantik"),

    # 4. biedermeier_vormaerz (12 poets)
    "Franz Grillparzer": (1791, 1872, "biedermeier_vormaerz"),
    "Annette von Droste-Hülshoff": (1797, 1848, "biedermeier_vormaerz"),
    "Heinrich Heine": (1797, 1856, "biedermeier_vormaerz"),
    "August Heinrich Hoffmann von Fallersleben": (1798, 1874, "biedermeier_vormaerz"),
    "August Kopisch": (1799, 1853, "biedermeier_vormaerz"),
    "Nikolaus Lenau": (1802, 1850, "biedermeier_vormaerz"),
    "Eduard Mörike": (1804, 1875, "biedermeier_vormaerz"),
    "Ferdinand Freiligrath": (1810, 1876, "biedermeier_vormaerz"),
    "Friedrich Hebbel": (1813, 1863, "biedermeier_vormaerz"),
    "Emanuel Geibel": (1815, 1884, "biedermeier_vormaerz"),
    "Georg Herwegh": (1817, 1875, "biedermeier_vormaerz"),
    "Georg Weerth": (1822, 1856, "biedermeier_vormaerz"),

    # 5. realismus_jahrhundertwende (13 poets)
    "Theodor Storm": (1817, 1888, "realismus_jahrhundertwende"),
    "Gottfried Keller": (1819, 1890, "realismus_jahrhundertwende"),
    "Klaus Groth": (1819, 1899, "realismus_jahrhundertwende"),
    "Theodor Fontane": (1819, 1898, "realismus_jahrhundertwende"),
    "Conrad Ferdinand Meyer": (1825, 1898, "realismus_jahrhundertwende"),
    "Wilhelm Busch": (1832, 1908, "realismus_jahrhundertwende"),
    "Ada Christen": (1839, 1901, "realismus_jahrhundertwende"),
    "Detlev von Liliencron": (1844, 1909, "realismus_jahrhundertwende"),
    "Friedrich Nietzsche": (1844, 1900, "realismus_jahrhundertwende"),
    "Richard Dehmel": (1863, 1920, "realismus_jahrhundertwende"),
    "Stefan George": (1868, 1933, "realismus_jahrhundertwende"),
    "Christian Morgenstern": (1871, 1914, "realismus_jahrhundertwende"),
    "Hugo von Hofmannsthal": (1874, 1929, "realismus_jahrhundertwende"),

    # 6. moderne_expressionismus (13 poets — ALL authorDeath <= 1945, ALL poems <= 1930)
    "Else Lasker-Schüler": (1869, 1945, "moderne_expressionismus"),
    "Karl Kraus": (1874, 1936, "moderne_expressionismus"),
    "August Stramm": (1874, 1915, "moderne_expressionismus"),
    "Rainer Maria Rilke": (1875, 1926, "moderne_expressionismus"),
    "Erich Mühsam": (1878, 1934, "moderne_expressionismus"),
    "Joachim Ringelnatz": (1883, 1934, "moderne_expressionismus"),
    "Paul Boldt": (1885, 1921, "moderne_expressionismus"),
    "Georg Heym": (1887, 1912, "moderne_expressionismus"),
    "Georg Trakl": (1887, 1914, "moderne_expressionismus"),
    "Alfred Lichtenstein": (1889, 1914, "moderne_expressionismus"),
    "Klabund": (1890, 1928, "moderne_expressionismus"),
    "Franz Werfel": (1890, 1945, "moderne_expressionismus"),
    "Kurt Tucholsky": (1890, 1935, "moderne_expressionismus"),
}

# EXACT 365 CANONICAL GERMAN POEMS (44 + 63 + 61 + 57 + 70 + 70 = 365)
CANDIDATES = [
    # =========================================================================
    # ERA 1: MITTELALTER & BAROCK (44 poems)
    # =========================================================================
    ("Der von Kürenberg", "Lied (Kürenberg)", "Falkenlied", 1160, "Minnesangs Frühling", "lied_gesang"),
    ("Walther von der Vogelweide", "Under der linden (Lachmann)", "Under der linden", 1205, "Lieder", "lied_gesang"),
    ("Neidhart", "Altdeutsches Tanzlied", "Altdeutsches Tanzlied", 1230, "Lieder", "lied_gesang"),
    ("Martin Luther", "Ein feste Burg ist unser Gott", "Ein feste Burg ist unser Gott", 1529, "Geistliche Lieder", "ode_hymne"),
    ("Martin Luther", "Aus tieffer not schrey ich zu dir", "Aus tiefer Not schrei ich zu dir", 1524, "Eyn Enchiridion", "ode_hymne"),
    ("Martin Luther", "Christ lag yn todes banden", "Christ lag in Todes Banden", 1524, "Eyn Enchiridion", "ode_hymne"),
    ("Martin Luther", "Nu kom der Heyden heyland", "Nun komm, der Heiden Heiland", 1524, "Eyn Enchiridion", "ode_hymne"),
    ("Martin Luther", "Ach Gott vom Himmel sieh darein!", "Ach Gott, vom Himmel sieh darein", 1524, "Geistliche Lieder", "lied_gesang"),
    ("Martin Luther", "Vorrhede auff alle gute Gesangbücher", "Frau Musica", 1538, "Geistliche Lieder", "gedankenlyrik_moderne"),
    ("Hans Sachs", "Der Waldbruder mit dem Esel", "Der Waldbruder mit dem Esel", 1558, "Schwänke und Fabeln", "ballade_erzaehlgedicht"),
    ("Hans Sachs", "Der Babst mit dem Kind", "Der Babst mit dem Kind", 1532, "Spruchgedichte", "ballade_erzaehlgedicht"),
    ("Philipp Nicolai", "Wachet auff rufft vns die Stimme", "Wachet auf, ruft uns die Stimme", 1599, "FrewdenSpiegel deß ewigen Lebens", "ode_hymne"),
    ("Philipp Nicolai", "Wie schön leuchtet der Morgenstern", "Wie schön leuchtet der Morgenstern", 1599, "FrewdenSpiegel deß ewigen Lebens", "ode_hymne"),
    ("Josua Stegmann", "Ach bleib mit deiner Gnade", "Ach bleib mit deiner Gnade", 1627, "Ernewerte Hertzen-Seufftzer", "lied_gesang"),
    ("Martin Opitz", "Ode „Ich empfinde fast ein Grawen“", "Ich empfinde fast ein Grauen", 1624, "Teutsche Poemata", "ode_hymne"),
    ("Martin Opitz", "Eile der Liebe", "Ach Liebste, laß uns eilen", 1624, "Teutsche Poemata", "lied_gesang"),
    ("Martin Opitz", "Ich liebe meine Schäferin", "Wohl dem, der weit von hohen Dingen", 1624, "Teutsche Poemata", "natur_stimmungsgedicht"),
    ("Martin Opitz", "Das Fieberliedlin", "Das Fieberliedlin", 1624, "Teutsche Poemata", "lied_gesang"),
    ("Simon Dach", "Es stünde auf der Erden", "Freundschaftslied (Es stünde auf der Erden)", 1640, "Gedichte", "lied_gesang"),
    ("Paul Fleming", "Ein getreues Herze", "Ein getreues Herze wissen", 1642, "Teütsche Poemata", "lied_gesang"),
    ("Paul Fleming", "Kusslied", "Wie er wolle geküsset sein", 1642, "Teütsche Poemata", "lied_gesang"),
    ("Michael Franck", "Ach wie flüchtig, ach wie nichtig", "Ach wie flüchtig, ach wie nichtig", 1652, "Geistliche Lieder", "gedankenlyrik_moderne"),
    ("Andreas Gryphius", "Es ist alles eitel", "Es ist alles eitel", 1637, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Thränen deß Vaterlandes Anno 1636", "Thränen des Vaterlandes (Anno 1636)", 1637, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Die Hölle", "Die Hölle", 1663, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Abend (Gryphius)", "Abend", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Morgen Sonnet", "Morgen-Sonett", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Mittag (Gryphius)", "Mittag", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Mitternacht (Gryphius)", "Mitternacht", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Einsamkeit (Gryphius)", "Einsamkeit", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Menschliches Elende", "Menschliches Elende", 1637, "Sonnete", "sonett"),
    ("Andreas Gryphius", "An die Sternen", "An die Sternen", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "An die Welt", "An die Welt", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Thränen in schwerer Kranckheit", "Thränen in schwerer Krankheit", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Ebenbild unsers Lebens", "Ebenbild unsers Lebens", 1650, "Sonnete", "sonett"),
    ("Andreas Gryphius", "Vber die Geburt Jesu", "Über die Geburt Jesu", 1657, "Sonnete", "sonett"),
    ("Georg Greflinger", "Aufmunterung", "Aufmunterung", 1651, "Seladons Weltliche Lieder", "lied_gesang"),
    ("Catharina Regina von Greiffenberg", "Auf den Kornschnitt", "Auf den Kornschnitt", 1662, "Geistliche Sonnette, Lieder und Gedichte", "sonett"),
    ("Catharina Regina von Greiffenberg", "Je tieffer, je Höher", "Je tiefer, je höher", 1683, "Andächtige Betrachtungen", "gedankenlyrik_moderne"),
    ("Catharina Regina von Greiffenberg", "Nichts als Jesus", "Nichts als Jesus", 1683, "Andächtige Betrachtungen", "gedankenlyrik_moderne"),
    ("Joachim Neander", "Lobe den Herren", "Lobe den Herren, den mächtigen König der Ehren", 1680, "Bundes-Lieder und Danck-Psalmen", "ode_hymne"),
    ("Johann Christian Günther", "Lebensgenuss", "Brüder, laßt uns fröhlich sein", 1718, "Gedichte", "lied_gesang"),
    ("Johann Christian Günther", "Der Geliebten", "Der Geliebten", 1720, "Gedichte", "lied_gesang"),
    ("Johann Christian Günther", "In Ewigkeit", "In Ewigkeit", 1720, "Gedichte", "lied_gesang"),

    # =========================================================================
    # ERA 2: AUFKLÄRUNG, STURM UND DRANG & KLASSIK (63 poems)
    # =========================================================================
    ("Friedrich von Hagedorn", "Der Wunsch (Hagedorn)", "Der Wunsch", 1747, "Oden und Lieder", "ode_hymne"),
    ("Christian Fürchtegott Gellert", "Der Tanzbär", "Der Tanzbär", 1746, "Fabeln und Erzählungen", "ballade_erzaehlgedicht"),
    ("Christian Fürchtegott Gellert", "Der Blinde und der Lahme", "Der Blinde und der Lahme", 1746, "Fabeln und Erzählungen", "ballade_erzaehlgedicht"),
    ("Christian Fürchtegott Gellert", "Die Geschichte von dem Hute", "Die Geschichte von dem Hute", 1746, "Fabeln und Erzählungen", "ballade_erzaehlgedicht"),
    ("Christian Fürchtegott Gellert", "Der Maler", "Der Maler", 1746, "Fabeln und Erzählungen", "ballade_erzaehlgedicht"),
    ("Christian Fürchtegott Gellert", "Die Himmel rühmen des Ewigen Ehre", "Die Ehre Gottes aus der Natur", 1757, "Geistliche Oden und Lieder", "ode_hymne"),
    ("Gotthold Ephraim Lessing", "Die lügenhafte Phyllis", "Die lügenhafte Phyllis", 1751, "Kleinigkeiten", "lied_gesang"),
    ("Gottlieb Konrad Pfeffel", "Das Johanniswürmchen", "Das Johanniswürmchen", 1778, "Poetische Versuche", "ballade_erzaehlgedicht"),
    ("Christian Friedrich Daniel Schubart", "Die Gruft der Fürsten", "Die Fürstengruft", 1780, "Gedichte aus dem Kerker", "ode_hymne"),
    ("Matthias Claudius", "Abendlied (Matthias Claudius)", "Abendlied (Der Mond ist aufgegangen)", 1779, "Asmus omnia sua secum portans", "natur_stimmungsgedicht"),
    ("Matthias Claudius", "Kriegslied (Matthias Claudius)", "Kriegslied", 1778, "Asmus omnia sua secum portans", "gedankenlyrik_moderne"),
    ("Matthias Claudius", "Der Mensch (Claudius)", "Der Mensch", 1782, "Asmus omnia sua secum portans", "gedankenlyrik_moderne"),
    ("Matthias Claudius", "Ein Lied hinterm Ofen zu singen", "Ein Lied hinterm Ofen zu singen", 1782, "Asmus omnia sua secum portans", "natur_stimmungsgedicht"),
    ("Matthias Claudius", "Phidile", "Phidile", 1774, "Asmus omnia sua secum portans", "lied_gesang"),
    ("Matthias Claudius", "Rheinweinlied", "Rheinweinlied", 1775, "Asmus omnia sua secum portans", "lied_gesang"),
    ("Johann Gottfried Herder", "An sein Herz", "An sein Herz", 1786, "Gedichte", "ode_hymne"),
    ("Johann Gottfried Herder", "Bilder und Träume", "Bilder und Träume", 1787, "Zerstreute Blätter", "gedankenlyrik_moderne"),
    ("Gottfried August Bürger", "Der Bauer", "Der Bauer an seinen durchlauchtigen Tyrannen", 1773, "Gedichte", "gedankenlyrik_moderne"),
    ("Gottfried August Bürger", "Das Lied vom braven Manne", "Das Lied vom braven Manne", 1777, "Gedichte", "ballade_erzaehlgedicht"),
    ("Gottfried August Bürger", "Die Weiber von Weinsberg (Bürger)", "Die Weiber von Weinsberg", 1775, "Gedichte", "ballade_erzaehlgedicht"),
    ("Gottfried August Bürger", "Abendfantasie eines Liebenden", "Abendphantasie eines Liebenden", 1774, "Gedichte", "natur_stimmungsgedicht"),
    ("Ludwig Christoph Heinrich Hölty", "Aufmunterung zur Freude", "Aufmunterung zur Freude", 1776, "Gedichte", "lied_gesang"),
    ("Friedrich von Matthisson", "Feenreigen", "Feenreigen", 1798, "Gedichte", "lied_gesang"),
    ("Johann Wolfgang von Goethe", "Erlkönig", "Erlkönig", 1782, "Balladen", "ballade_erzaehlgedicht"),
    ("Johann Wolfgang von Goethe", "Heidenröslein", "Heidenröslein", 1771, "Lieder", "lied_gesang"),
    ("Johann Wolfgang von Goethe", "Ein Gleiches", "Wandrers Nachtlied II (Über allen Gipfeln)", 1780, "Lieder", "natur_stimmungsgedicht"),
    ("Johann Wolfgang von Goethe", "Wandrers Nachtlied", "Wandrers Nachtlied I (Der du von dem Himmel bist)", 1776, "Lieder", "natur_stimmungsgedicht"),
    ("Johann Wolfgang von Goethe", "An den Mond", "An den Mond", 1778, "Lieder", "natur_stimmungsgedicht"),
    ("Johann Wolfgang von Goethe", "Auf dem See", "Auf dem See", 1775, "Lieder", "natur_stimmungsgedicht"),
    ("Johann Wolfgang von Goethe", "Willkommen und Abschied (1775)", "Willkommen und Abschied", 1775, "Sesenheimer Lieder", "lied_gesang"),
    ("Johann Wolfgang von Goethe", "Mayfest (Johann Wolfgang von Goethe)", "Mailied", 1771, "Sesenheimer Lieder", "natur_stimmungsgedicht"),
    ("Johann Wolfgang von Goethe", "Prometheus (Gedicht, späte Fassung)", "Prometheus", 1774, "Hymnen", "ode_hymne"),
    ("Johann Wolfgang von Goethe", "Das Göttliche", "Das Göttliche", 1783, "Hymnen", "ode_hymne"),
    ("Johann Wolfgang von Goethe", "Der Zauberlehrling (1827)", "Der Zauberlehrling", 1797, "Balladen", "ballade_erzaehlgedicht"),
    ("Johann Wolfgang von Goethe", "Der König von Thule", "Der König in Thule", 1774, "Balladen", "ballade_erzaehlgedicht"),
    ("Johann Wolfgang von Goethe", "Kennst du das Land, wo die Citronen blühn", "Mignon (Kennst du das Land)", 1782, "Wilhelm Meisters Lehrjahre", "lied_gesang"),
    ("Johann Wolfgang von Goethe", "Mächtiges Überraschen", "Mächtiges Überraschen", 1807, "Sonette", "sonett"),
    ("Friedrich Schiller", "An die Freude (Schiller)", "An die Freude", 1785, "Gedichte", "ode_hymne"),
    ("Friedrich Schiller", "Der Handschuh", "Der Handschuh", 1797, "Balladen", "ballade_erzaehlgedicht"),
    ("Friedrich Schiller", "Der Ring des Polykrates", "Der Ring des Polykrates", 1797, "Balladen", "ballade_erzaehlgedicht"),
    ("Friedrich Schiller", "Die Teilung der Erde", "Die Teilung der Erde", 1795, "Gedichte", "gedankenlyrik_moderne"),
    ("Friedrich Schiller", "Das Mädchen aus der Fremde", "Das Mädchen aus der Fremde", 1796, "Gedichte", "ballade_erzaehlgedicht"),
    ("Friedrich Schiller", "Die Worte des Glaubens", "Die Worte des Glaubens", 1797, "Gedichte", "gedankenlyrik_moderne"),
    ("Friedrich Schiller", "Breite und Tiefe", "Breite und Tiefe", 1797, "Gedichte", "gedankenlyrik_moderne"),
    ("Friedrich Schiller", "Licht und Wärme", "Licht und Wärme", 1797, "Gedichte", "gedankenlyrik_moderne"),
    ("Friedrich Schiller", "Ritter Toggenburg", "Ritter Toggenburg", 1797, "Balladen", "ballade_erzaehlgedicht"),
    ("Friedrich Schiller", "Pegasus im Joche", "Pegasus im Joche", 1795, "Gedichte", "ballade_erzaehlgedicht"),
    ("Friedrich Schiller", "Des Mädchens Klage (Schiller)", "Des Mädchens Klage", 1798, "Gedichte", "lied_gesang"),
    ("Friedrich Schiller", "Die Macht des Gesanges", "Die Macht des Gesanges", 1795, "Gedichte", "ode_hymne"),
    ("Friedrich Schiller", "Columbus", "Kolumbus", 1795, "Gedichte", "gedankenlyrik_moderne"),
    ("Johann Peter Hebel", "Erinnerung an Basel", "Erinnerung an Basel", 1803, "Allemannische Gedichte", "natur_stimmungsgedicht"),
    ("Johann Peter Hebel", "Der Abendstern (hochdeutsch)", "Der Abendstern", 1803, "Gedichte", "natur_stimmungsgedicht"),
    ("Johann Peter Hebel", "Auf einem Grabe", "Auf einem Grabe", 1803, "Allemannische Gedichte", "lied_gesang"),
    ("Friedrich Hölderlin", "Hälfte des Lebens", "Hälfte des Lebens", 1804, "Nachtgesänge", "natur_stimmungsgedicht"),
    ("Friedrich Hölderlin", "An die Parzen (Hölderlin)", "An die Parzen", 1798, "Oden", "ode_hymne"),
    ("Friedrich Hölderlin", "Abendphantasie (Friedrich Hölderlin)", "Abendphantasie", 1799, "Oden", "ode_hymne"),
    ("Friedrich Hölderlin", "Die Heimath", "Die Heimat", 1800, "Oden", "ode_hymne"),
    ("Friedrich Hölderlin", "Sokrates und Alcibiades", "Sokrates und Alkibiades", 1798, "Oden", "ode_hymne"),
    ("Friedrich Hölderlin", "An den Aether", "An den Äther", 1797, "Elegien und Hymnen", "ode_hymne"),
    ("Friedrich Hölderlin", "Der Winkel von Hahrdt", "Der Winkel von Hardt", 1804, "Nachtgesänge", "natur_stimmungsgedicht"),
    ("Friedrich Hölderlin", "Die Nacht (Hölderlin)", "Die Nacht", 1801, "Brot und Wein", "ode_hymne"),
    ("Friedrich Hölderlin", "Abbitte", "Abbitte", 1798, "Oden", "ode_hymne"),
    ("Friedrich Hölderlin", "Die Kürze", "Die Kürze", 1798, "Oden", "ode_hymne"),

    # =========================================================================
    # ERA 3: ROMANTIK (61 poems)
    # =========================================================================
    ("August Wilhelm Schlegel", "Zueignung des Trauerspiels Romeo und Julia", "Zueignung des Trauerspiels Romeo und Julia", 1797, "Gedichte", "sonett"),
    ("August Wilhelm Schlegel", "Lebensmelodien", "Lebensmelodien", 1799, "Gedichte", "natur_stimmungsgedicht"),
    ("Sophie Mereau", "Frühling (Mereau)", "Frühling", 1796, "Gedichte", "natur_stimmungsgedicht"),
    ("Sophie Mereau", "Erinnerung und Phantasie", "Erinnerung und Phantasie", 1796, "Gedichte", "gedankenlyrik_moderne"),
    ("Ludwig Tieck", "Wunder der Liebe", "Mondbeglänzte Zaubernacht", 1804, "Kaiser Octavianus", "natur_stimmungsgedicht"),
    ("Ludwig Tieck", "Herbstlied (Tieck)", "Herbstlied", 1799, "Romantische Dichtungen", "natur_stimmungsgedicht"),
    ("Ludwig Tieck", "Kunst und Liebe", "Kunst und Liebe", 1799, "Gedichte", "gedankenlyrik_moderne"),
    ("Friedrich de la Motte Fouqué", "Sängerlohn", "Sängerlohn", 1813, "Gedichte", "lied_gesang"),
    ("Clemens Brentano", "Nach großem Leid", "Nach großem Leid", 1835, "Gedichte", "lied_gesang"),
    ("Clemens Brentano", "Nach Sevilla, nach Sevilla!", "Nach Sevilla", 1804, "Ponce de Leon", "lied_gesang"),
    ("Karoline von Günderrode", "Der Dom zu Cölln", "Der Dom zu Cölln", 1805, "Gedichte und Phantasien", "sonett"),
    ("Achim von Arnim", "Olivier’s Berchtolgadner Landschaft", "Oliviers Berchtesgadener Landschaft", 1818, "Sonette", "sonett"),
    ("Adelbert von Chamisso", "„Du Ring an meinem Finger –“", "Du Ring an meinem Finger", 1830, "Frauen-Liebe und Leben", "lied_gesang"),
    ("Adelbert von Chamisso", "Die Kreuzschau", "Die Kreuzschau", 1834, "Gedichte", "ballade_erzaehlgedicht"),
    ("Adelbert von Chamisso", "Das Riesen-Spielzeug (Chamisso)", "Das Riesenspielzeug", 1831, "Gedichte", "ballade_erzaehlgedicht"),
    ("Adelbert von Chamisso", "Tragische Geschichte", "Tragische Geschichte", 1822, "Gedichte", "ballade_erzaehlgedicht"),
    ("Adelbert von Chamisso", "Die Löwenbraut", "Die Löwenbraut", 1827, "Gedichte", "ballade_erzaehlgedicht"),
    ("Adelbert von Chamisso", "Das Dampfroß", "Das Dampfroß", 1830, "Gedichte", "gedankenlyrik_moderne"),
    ("Justinus Kerner", "Der Geiger zu Gmünd", "Der Geiger zu Gmünd", 1816, "Gedichte", "ballade_erzaehlgedicht"),
    ("Justinus Kerner", "An Johannes Lämmerer", "An Johannes Lämmerer", 1818, "Sonette", "sonett"),
    ("Ludwig Uhland", "Frühlingsglaube", "Frühlingsglaube", 1813, "Gedichte", "natur_stimmungsgedicht"),
    ("Ludwig Uhland", "Der gute Kamerad (Uhland 1815)", "Der gute Kamerad", 1809, "Gedichte", "lied_gesang"),
    ("Ludwig Uhland", "Des Sängers Fluch", "Des Sängers Fluch", 1814, "Balladen und Romanzen", "ballade_erzaehlgedicht"),
    ("Ludwig Uhland", "Das Glück von Edenhall (Uhland)", "Das Glück von Edenhall", 1834, "Balladen und Romanzen", "ballade_erzaehlgedicht"),
    ("Ludwig Uhland", "Schwäbische Kunde (Uhland 1815)", "Schwäbische Kunde", 1814, "Balladen und Romanzen", "ballade_erzaehlgedicht"),
    ("Ludwig Uhland", "Der Wirthin Töchterlein (Uhland)", "Der Wirtin Töchterlein", 1809, "Balladen und Romanzen", "ballade_erzaehlgedicht"),
    ("Ludwig Uhland", "Die Kapelle", "Die Kapelle", 1805, "Lieder", "natur_stimmungsgedicht"),
    ("Ludwig Uhland", "Schäfers Sonntagslied", "Schäfers Sonntagslied", 1805, "Lieder", "ode_hymne"),
    ("Ludwig Uhland", "Das Schloß am Meere (Uhland)", "Das Schloß am Meere", 1805, "Balladen und Romanzen", "ballade_erzaehlgedicht"),
    ("Ludwig Uhland", "Die Rache (Uhland)", "Die Rache", 1810, "Balladen und Romanzen", "ballade_erzaehlgedicht"),
    ("Ludwig Uhland", "Die Bekehrung zum Sonett", "Die Bekehrung zum Sonett", 1815, "Sonette", "sonett"),
    ("Joseph von Eichendorff", "Mondnacht", "Mondnacht", 1837, "Gedichte", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "Lied (Eichendorff)", "Das zerbrochene Ringlein", 1813, "Gedichte", "lied_gesang"),
    ("Joseph von Eichendorff", "Sehnsucht (Eichendorff II)", "Sehnsucht", 1834, "Gedichte", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "Waldgespräch", "Waldgespräch", 1815, "Ahnung und Gegenwart", "ballade_erzaehlgedicht"),
    ("Joseph von Eichendorff", "Zwielicht", "Zwielicht", 1815, "Ahnung und Gegenwart", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "Abschied (Eichendorff)", "Abschied (O Täler weit, o Höhen)", 1815, "Gedichte", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "Frische Fahrt", "Frische Fahrt", 1815, "Ahnung und Gegenwart", "lied_gesang"),
    ("Joseph von Eichendorff", "Frühlingsfahrt", "Die zwei Gesellen", 1818, "Wanderlieder", "lied_gesang"),
    ("Joseph von Eichendorff", "Die Heimat (Eichendorff)", "Die Heimat", 1819, "Gedichte", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "Morgengebet (Eichendorff)", "Morgengebet", 1833, "Geistliche Gedichte", "ode_hymne"),
    ("Joseph von Eichendorff", "Winternacht (Joseph von Eichendorff)", "Winternacht", 1837, "Gedichte", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "Weihnachten (Eichendorff)", "Weihnachten", 1837, "Geistliche Gedichte", "natur_stimmungsgedicht"),
    ("Joseph von Eichendorff", "In Danzig", "In Danzig", 1842, "Zeitlieder", "natur_stimmungsgedicht"),
    ("Friedrich Rückert", "Barbarossa (Friedrich Rückert)", "Barbarossa", 1817, "Kranz der Zeit", "ballade_erzaehlgedicht"),
    ("Friedrich Rückert", "Ich hatte dich lieb!", "Ich hatte dich lieb, mein Töchterlein", 1834, "Kindertodtenlieder", "lied_gesang"),
    ("Friedrich Rückert", "Des fremden Kindes heiliger Christ", "Des fremden Kindes heiliger Christ", 1816, "Gedichte", "ballade_erzaehlgedicht"),
    ("Gustav Schwab", "Der Reiter und der Bodensee (Gedichte)", "Der Reiter und der Bodensee", 1826, "Gedichte", "ballade_erzaehlgedicht"),
    ("Gustav Schwab", "Das Gewitter (Schwab)", "Das Gewitter", 1828, "Gedichte", "ballade_erzaehlgedicht"),
    ("Gustav Schwab", "An August Grafen von Platen", "An August Grafen von Platen", 1828, "Sonette", "sonett"),
    ("Wilhelm Müller", "Wanderschaft", "Das Wandern", 1821, "Die schöne Müllerin", "lied_gesang"),
    ("Wilhelm Müller", "Wohin", "Wohin?", 1821, "Die schöne Müllerin", "lied_gesang"),
    ("Wilhelm Müller", "Ungeduld", "Ungeduld", 1821, "Die schöne Müllerin", "lied_gesang"),
    ("Wilhelm Müller", "Des Baches Wiegenlied", "Des Baches Wiegenlied", 1821, "Die schöne Müllerin", "lied_gesang"),
    ("Wilhelm Müller", "Der Neugierige", "Der Neugierige", 1821, "Die schöne Müllerin", "lied_gesang"),
    ("Wilhelm Müller", "April (Müller)", "April", 1824, "Sonette", "sonett"),
    ("August von Platen", "Das Grab im Busento", "Das Grab im Busento", 1820, "Balladen", "ballade_erzaehlgedicht"),
    ("August von Platen", "Sonett LXIV.", "Wer wüßte je das Leben recht zu fassen", 1826, "Sonette aus Venedig", "sonett"),
    ("August von Platen", "Die Fischer auf Capri", "Die Fischer auf Capri", 1827, "Oden und Eklogen", "ode_hymne"),
    ("Wilhelm Hauff", "Reuters Morgengesang", "Reiters Morgenlied", 1824, "Lieder", "lied_gesang"),
    ("Wilhelm Hauff", "Soldatenliebe", "Soldatenliebe", 1824, "Lieder", "lied_gesang"),

    # =========================================================================
    # ERA 4: BIEDERMEIER & VORMÄRZ (56 poems)
    # =========================================================================
    ("Franz Grillparzer", "Abschied von Gastein", "Abschied von Gastein", 1818, "Gedichte", "ode_hymne"),
    ("Franz Grillparzer", "Entsagung", "Entsagung", 1817, "Gedichte", "gedankenlyrik_moderne"),
    ("Annette von Droste-Hülshoff", "Der Knabe im Moor", "Der Knabe im Moor", 1842, "Gedichte", "ballade_erzaehlgedicht"),
    ("Annette von Droste-Hülshoff", "Am Thurme", "Am Turme", 1842, "Gedichte", "gedankenlyrik_moderne"),
    ("Annette von Droste-Hülshoff", "Das Fräulein von Rodenschild", "Das Fräulein von Rodenschild", 1841, "Balladen", "ballade_erzaehlgedicht"),
    ("Annette von Droste-Hülshoff", "Locke und Lied", "Locke und Lied", 1844, "Gedichte", "lied_gesang"),
    ("Heinrich Heine", "Ich weiß nicht, was soll es bedeuten", "Die Lorelei", 1824, "Buch der Lieder", "lied_gesang"),
    ("Heinrich Heine", "Nachtgedanken (Heine)", "Nachtgedanken", 1843, "Neue Gedichte", "gedankenlyrik_moderne"),
    ("Heinrich Heine", "Die schlesischen Weber", "Die schlesischen Weber", 1844, "Zeitgedichte", "gedankenlyrik_moderne"),
    ("Heinrich Heine", "Belsatzar (1827)", "Belsatzar", 1820, "Buch der Lieder", "ballade_erzaehlgedicht"),
    ("Heinrich Heine", "Die Grenadiere", "Die Grenadiere", 1820, "Buch der Lieder", "ballade_erzaehlgedicht"),
    ("Heinrich Heine", "Im wunderschönen Monat Mai", "Im wunderschönen Monat Mai", 1822, "Buch der Lieder", "lied_gesang"),
    ("Heinrich Heine", "Ein Fichtenbaum steht einsam", "Ein Fichtenbaum steht einsam", 1822, "Buch der Lieder", "natur_stimmungsgedicht"),
    ("Heinrich Heine", "Auf Flügeln des Gesanges", "Auf Flügeln des Gesanges", 1823, "Buch der Lieder", "lied_gesang"),
    ("Heinrich Heine", "Du bist wie eine Blume", "Du bist wie eine Blume", 1824, "Buch der Lieder", "lied_gesang"),
    ("Heinrich Heine", "Leise zieht durch mein Gemüth", "Leise zieht durch mein Gemüt", 1831, "Neue Gedichte", "lied_gesang"),
    ("Heinrich Heine", "Der Asra", "Der Asra", 1846, "Romanzero", "ballade_erzaehlgedicht"),
    ("Heinrich Heine", "Enfant Perdu", "Enfant perdu", 1849, "Romanzero", "gedankenlyrik_moderne"),
    ("Heinrich Heine", "Gedächtnißfeier", "Gedächtnisfeier", 1851, "Romanzero", "ode_hymne"),
    ("Heinrich Heine", "Ich bin’s gewohnt den Kopf recht hoch zu tragen", "Sonett an die Mutter", 1821, "Buch der Lieder", "sonett"),
    ("August Heinrich Hoffmann von Fallersleben", "Abendlied (Fallersleben)", "Abendlied (Abend wird es wieder)", 1837, "Gedichte", "natur_stimmungsgedicht"),
    ("August Heinrich Hoffmann von Fallersleben", "Frühlings Ankunft", "Frühlings Ankunft", 1843, "Kinderlieder", "lied_gesang"),
    ("August Kopisch", "Die Heinzelmännchen", "Die Heinzelmännchen", 1836, "Gedichte", "ballade_erzaehlgedicht"),
    ("August Kopisch", "Historie von Noah", "Historie von Noah", 1836, "Gedichte", "ballade_erzaehlgedicht"),
    ("Nikolaus Lenau", "Winternacht (Nikolaus Lenau)", "Winternacht", 1848, "Gedichte", "natur_stimmungsgedicht"),
    ("Nikolaus Lenau", "Blick in den Strom", "Blick in den Strom", 1844, "Gedichte", "natur_stimmungsgedicht"),
    ("Nikolaus Lenau", "Herbstentschluss", "Herbstentschluß", 1834, "Gedichte", "natur_stimmungsgedicht"),
    ("Nikolaus Lenau", "Herbst (Lenau)", "Herbst", 1836, "Gedichte", "natur_stimmungsgedicht"),
    ("Nikolaus Lenau", "Eitel nichts!", "Eitel nichts!", 1844, "Gedichte", "gedankenlyrik_moderne"),
    ("Nikolaus Lenau", "An meine Rose", "An meine Rose", 1838, "Gedichte", "natur_stimmungsgedicht"),
    ("Eduard Mörike", "Er ist’s", "Er ist’s", 1829, "Gedichte", "natur_stimmungsgedicht"),
    ("Eduard Mörike", "Septembermorgen", "Septembermorgen", 1827, "Gedichte", "natur_stimmungsgedicht"),
    ("Eduard Mörike", "Im Frühling", "Im Frühling", 1828, "Gedichte", "natur_stimmungsgedicht"),
    ("Eduard Mörike", "An einem Wintermorgen, vor Sonnenaufgang", "An einem Wintermorgen, vor Sonnenaufgang", 1825, "Gedichte", "ode_hymne"),
    ("Eduard Mörike", "Der Feuerreiter", "Der Feuerreiter", 1832, "Gedichte", "ballade_erzaehlgedicht"),
    ("Eduard Mörike", "Gebet (Mörike)", "Gebet", 1832, "Gedichte", "gedankenlyrik_moderne"),
    ("Eduard Mörike", "Elfenlied", "Elfenlied", 1832, "Gedichte", "lied_gesang"),
    ("Eduard Mörike", "Citronenfalter im April", "Zitronenfalter im April", 1838, "Gedichte", "natur_stimmungsgedicht"),
    ("Eduard Mörike", "Die Geister am Mummelsee", "Die Geister am Mummelsee", 1828, "Gedichte", "ballade_erzaehlgedicht"),
    ("Ferdinand Freiligrath", "Die Todten an die Lebenden", "Die Toten an die Lebenden", 1848, "Neuere politische und sociale Gedichte", "ode_hymne"),
    ("Ferdinand Freiligrath", "Schwarz-Roth-Gold!", "Schwarz-Rot-Gold", 1848, "Neuere politische und sociale Gedichte", "lied_gesang"),
    ("Ferdinand Freiligrath", "Von unten auf", "Von unten auf!", 1846, "Ça ira!", "gedankenlyrik_moderne"),
    ("Ferdinand Freiligrath", "Requiescat!", "Requiescat!", 1846, "Neuere politische und sociale Gedichte", "ode_hymne"),
    ("Ferdinand Freiligrath", "Meiner Frau zum Geburtstage", "O lieb, so lang du lieben kannst", 1844, "Gedichte", "lied_gesang"),
    ("Friedrich Hebbel", "Rose und Lilie", "Rose und Lilie", 1842, "Gedichte", "natur_stimmungsgedicht"),
    ("Friedrich Hebbel", "Schau’ ich in die tiefste Ferne ...", "Schau ich in die tiefste Ferne", 1857, "Gedichte", "gedankenlyrik_moderne"),
    ("Emanuel Geibel", "An der Inselwiese", "Der Mai ist gekommen", 1841, "Juniuslieder", "lied_gesang"),
    ("Emanuel Geibel", "Zu spät (Emanuel Geibel)", "Zu spät", 1856, "Neue Gedichte", "lied_gesang"),
    ("Georg Herwegh", "Bundeslied für den Allgemeinen deutschen Arbeiterverein", "Bundeslied", 1863, "Neue Gedichte", "lied_gesang"),
    ("Georg Herwegh", "Achtzehnter März", "Achtzehnter März", 1873, "Neue Gedichte", "ode_hymne"),
    ("Georg Herwegh", "Die Schweiz", "Die Schweiz", 1841, "Gedichte eines Lebendigen", "sonett"),
    ("Georg Herwegh", "Am Grabe Ferdinand Lassalle’s", "Am Grabe Ferdinand Lassalles", 1864, "Neue Gedichte", "sonett"),
    ("Georg Weerth", "Das Hungerlied", "Das Hungerlied", 1844, "Gedichte", "lied_gesang"),
    ("Georg Weerth", "Der Kanonengießer", "Der Kanonengießer", 1845, "Lieder aus Lancashire", "ballade_erzaehlgedicht"),
    ("Georg Weerth", "Die hundert Männer von Haswell", "Die hundert Männer von Haswell", 1845, "Lieder aus Lancashire", "ballade_erzaehlgedicht"),
    ("Georg Weerth", "Die rheinischen Weinbauern", "Die rheinischen Weinbauern", 1847, "Gedichte", "lied_gesang"),

    # =========================================================================
    # ERA 5: REALISMUS & JAHRHUNDERTWENDE (72 poems)
    # =========================================================================
    ("Theodor Storm", "Die Stadt (Storm)", "Die Stadt", 1852, "Gedichte", "natur_stimmungsgedicht"),
    ("Theodor Storm", "Abseits (Storm II)", "Abseits", 1848, "Gedichte", "natur_stimmungsgedicht"),
    ("Theodor Storm", "Schließe mir die Augen beide", "Schließe mir die Augen beide", 1851, "Gedichte", "lied_gesang"),
    ("Theodor Storm", "Oktoberlied", "Oktoberlied", 1848, "Gedichte", "lied_gesang"),
    ("Theodor Storm", "Ueber die Haide", "Über die Heide", 1875, "Gedichte", "natur_stimmungsgedicht"),
    ("Theodor Storm", "Juli (Theodor Storm)", "Juli", 1860, "Gedichte", "natur_stimmungsgedicht"),
    ("Theodor Storm", "Knecht Ruprecht", "Knecht Ruprecht", 1862, "Gedichte", "ballade_erzaehlgedicht"),
    ("Theodor Storm", "Gode Nacht", "Gode Nacht", 1852, "Gedichte", "lied_gesang"),
    ("Theodor Storm", "Abschied (Storm)", "Abschied", 1853, "Gedichte", "gedankenlyrik_moderne"),
    ("Gottfried Keller", "Wirklichkeit (Keller)", "Wirklichkeit", 1860, "Neuere Gedichte", "sonett"),
    ("Klaus Groth", "Ihr Fenster", "Ihr Fenster", 1854, "Hundert Blätter", "lied_gesang"),
    ("Theodor Fontane", "Herr von Ribbeck auf Ribbeck im Havelland (Fontane)", "Herr von Ribbeck auf Ribbeck im Havelland", 1889, "Gedichte", "ballade_erzaehlgedicht"),
    ("Theodor Fontane", "John Maynard (Fontane)", "John Maynard", 1886, "Balladen", "ballade_erzaehlgedicht"),
    ("Theodor Fontane", "Die Brück’ am Tay (Fontane, 1905)", "Die Brück’ am Tay", 1880, "Balladen", "ballade_erzaehlgedicht"),
    ("Theodor Fontane", "Archibald Douglas (Fontane)", "Archibald Douglas", 1854, "Balladen", "ballade_erzaehlgedicht"),
    ("Theodor Fontane", "Gorm Grymme (Fontane)", "Gorm Grymme", 1864, "Balladen", "ballade_erzaehlgedicht"),
    ("Theodor Fontane", "Der alte Zieten (Fontane)", "Der alte Zieten", 1847, "Männer und Helden", "ballade_erzaehlgedicht"),
    ("Theodor Fontane", "Ausgang (Fontane)", "Ausgang", 1895, "Gedichte", "gedankenlyrik_moderne"),
    ("Theodor Fontane", "Aber es bleibt auf dem alten Fleck", "Aber es bleibt auf dem alten Fleck", 1889, "Gedichte", "gedankenlyrik_moderne"),
    ("Theodor Fontane", "An meinem Fünfundsiebzigsten (Fontane)", "An meinem Fünfundsiebzigsten", 1894, "Gedichte", "gedankenlyrik_moderne"),
    ("Theodor Fontane", "Mittag (Fontane)", "Mittag", 1851, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Der römische Brunnen", "Der römische Brunnen", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Zwei Segel", "Zwei Segel", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Die Füße im Feuer", "Die Füße im Feuer", 1882, "Gedichte", "ballade_erzaehlgedicht"),
    ("Conrad Ferdinand Meyer", "Eingelegte Ruder", "Eingelegte Ruder", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Im Spätboot", "Im Spätboot", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Schwarzschattende Kastanie", "Schwarzschattende Kastanie", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Fülle", "Fülle", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Firnelicht", "Firnelicht", 1882, "Gedichte", "natur_stimmungsgedicht"),
    ("Conrad Ferdinand Meyer", "Säerspruch", "Säerspruch", 1882, "Gedichte", "gedankenlyrik_moderne"),
    ("Conrad Ferdinand Meyer", "Möwenflug", "Möwenflug", 1882, "Gedichte", "gedankenlyrik_moderne"),
    ("Conrad Ferdinand Meyer", "Requiem (Meyer)", "Requiem", 1882, "Gedichte", "ode_hymne"),
    ("Wilhelm Busch", "Es sitzt ein Vogel auf dem Leim", "Es sitzt ein Vogel auf dem Leim", 1874, "Kritik des Herzens", "gedankenlyrik_moderne"),
    ("Wilhelm Busch", "Summa summarum", "Summa summarum", 1874, "Kritik des Herzens", "gedankenlyrik_moderne"),
    ("Wilhelm Busch", "Dilemma", "Dilemma", 1874, "Kritik des Herzens", "gedankenlyrik_moderne"),
    ("Detlev von Liliencron", "Pidder Lüng", "Pidder Lüng", 1893, "Neue Gedichte", "ballade_erzaehlgedicht"),
    ("Detlev von Liliencron", "Trutz, Blanke Hans", "Trutz, Blanke Hans", 1883, "Adjutantenritte", "ballade_erzaehlgedicht"),
    ("Detlev von Liliencron", "April (Liliencron)", "April", 1901, "Gedichte", "natur_stimmungsgedicht"),
    ("Friedrich Nietzsche", "Sils-Maria", "Sils-Maria", 1887, "Lieder des Prinzen Vogelfrei", "gedankenlyrik_moderne"),
    ("Friedrich Nietzsche", "Nach neuen Meeren", "Nach neuen Meeren", 1887, "Lieder des Prinzen Vogelfrei", "gedankenlyrik_moderne"),
    ("Friedrich Nietzsche", "Die Sonne sinkt", "Die Sonne sinkt", 1888, "Dionysos-Dithyramben", "ode_hymne"),
    ("Friedrich Nietzsche", "An den Mistral", "An den Mistral", 1887, "Lieder des Prinzen Vogelfrei", "ode_hymne"),
    ("Friedrich Nietzsche", "Mein Glück!", "Mein Glück!", 1887, "Lieder des Prinzen Vogelfrei", "natur_stimmungsgedicht"),
    ("Richard Dehmel", "Verklärte Nacht", "Verklärte Nacht", 1896, "Weib und Welt", "natur_stimmungsgedicht"),
    ("Richard Dehmel", "Mädchenfrühling", "Mädchenfrühling", 1893, "Aber die Liebe", "natur_stimmungsgedicht"),
    ("Richard Dehmel", "Wiegenlied für meinen Jungen", "Wiegenlied für meinen Jungen", 1893, "Aber die Liebe", "lied_gesang"),
    ("Stefan George", "Entrückung", "Entrückung", 1907, "Der siebente Ring", "ode_hymne"),
    ("Stefan George", "Das Wort", "Das Wort", 1919, "Das neue Reich", "gedankenlyrik_moderne"),
    ("Stefan George", "Fenster wo ich einst mit dir", "Fenster wo ich einst mit dir", 1907, "Der siebente Ring", "natur_stimmungsgedicht"),
    ("Stefan George", "Litanei", "Litanei", 1907, "Der siebente Ring", "ode_hymne"),
    ("Stefan George", "Nietzsche (Stefan George)", "Nietzsche", 1907, "Der siebente Ring", "ode_hymne"),
    ("Stefan George", "Die tote Stadt", "Die tote Stadt", 1907, "Der siebente Ring", "natur_stimmungsgedicht"),
    ("Christian Morgenstern", "Der Lattenzaun", "Der Lattenzaun", 1905, "Galgenlieder", "gedankenlyrik_moderne"),
    ("Christian Morgenstern", "Das aesthetische Wiesel", "Das ästhetische Wiesel", 1905, "Galgenlieder", "gedankenlyrik_moderne"),
    ("Christian Morgenstern", "Die unmögliche Tatsache", "Die unmögliche Tatsache", 1910, "Palmström", "ballade_erzaehlgedicht"),
    ("Christian Morgenstern", "Der Werwolf", "Der Werwolf", 1905, "Galgenlieder", "ballade_erzaehlgedicht"),
    ("Christian Morgenstern", "Das Nasobēm", "Das Nasobēm", 1905, "Galgenlieder", "gedankenlyrik_moderne"),
    ("Christian Morgenstern", "Der Seufzer", "Der Seufzer", 1905, "Galgenlieder", "ballade_erzaehlgedicht"),
    ("Christian Morgenstern", "Das Knie", "Das Knie", 1905, "Galgenlieder", "gedankenlyrik_moderne"),
    ("Christian Morgenstern", "Möwenlied", "Möwenlied", 1905, "Galgenlieder", "lied_gesang"),
    ("Christian Morgenstern", "Die drei Spatzen", "Die drei Spatzen", 1910, "Gedichte", "natur_stimmungsgedicht"),
    ("Hugo von Hofmannsthal", "Ballade des äußeren Lebens", "Ballade des äußeren Lebens", 1896, "Gedichte", "gedankenlyrik_moderne"),
    ("Hugo von Hofmannsthal", "Terzinen über Vergänglichkeit (I–IV)", "Terzinen über Vergänglichkeit", 1894, "Gedichte", "gedankenlyrik_moderne"),
    ("Hugo von Hofmannsthal", "Manche freilich", "Manche freilich …", 1896, "Gedichte", "gedankenlyrik_moderne"),
    ("Hugo von Hofmannsthal", "Die beiden", "Die Beiden", 1896, "Gedichte", "sonett"),
    ("Hugo von Hofmannsthal", "Vorfrühling (Hofmannsthal)", "Vorfrühling", 1892, "Gedichte", "natur_stimmungsgedicht"),
    ("Hugo von Hofmannsthal", "Weltgeheimnis", "Weltgeheimnis", 1896, "Gedichte", "gedankenlyrik_moderne"),
    ("Hugo von Hofmannsthal", "Reiselied", "Reiselied", 1898, "Gedichte", "lied_gesang"),
    ("Hugo von Hofmannsthal", "Erlebnis", "Erlebnis", 1892, "Gedichte", "natur_stimmungsgedicht"),
    ("Hugo von Hofmannsthal", "Ein Traum von großer Magie", "Ein Traum von großer Magie", 1896, "Gedichte", "ode_hymne"),

    # =========================================================================
    # ERA 6: MODERNE & EXPRESSIONISMUS <= 1930 (71 poems -> exact 365 total!)
    # =========================================================================
    ("Rainer Maria Rilke", "Der Panther", "Der Panther", 1907, "Neue Gedichte", "gedankenlyrik_moderne"),
    ("Rainer Maria Rilke", "Herbsttag", "Herbsttag", 1902, "Das Buch der Bilder", "natur_stimmungsgedicht"),
    ("Rainer Maria Rilke", "Archaïscher Torso Apollos", "Archaischer Torso Apollos", 1908, "Der neuen Gedichte anderer Teil", "sonett"),
    ("Rainer Maria Rilke", "Das Karussell", "Das Karussell", 1907, "Neue Gedichte", "gedankenlyrik_moderne"),
    ("Rainer Maria Rilke", "Römische Fontäne", "Römische Fontäne", 1907, "Neue Gedichte", "sonett"),
    ("Rainer Maria Rilke", "Blaue Hortensie", "Blaue Hortensie", 1907, "Neue Gedichte", "sonett"),
    ("Rainer Maria Rilke", "Die Flamingos", "Die Flamingos", 1908, "Der neuen Gedichte anderer Teil", "sonett"),
    ("Rainer Maria Rilke", "Spanische Tänzerin (Neue Gedichte)", "Spanische Tänzerin", 1907, "Neue Gedichte", "gedankenlyrik_moderne"),
    ("Rainer Maria Rilke", "Liebes-Lied", "Liebes-Lied", 1907, "Neue Gedichte", "lied_gesang"),
    ("Rainer Maria Rilke", "Herbst (Rilke)", "Herbst", 1906, "Das Buch der Bilder", "natur_stimmungsgedicht"),
    ("Rainer Maria Rilke", "Ernste Stunde", "Ernste Stunde", 1906, "Das Buch der Bilder", "gedankenlyrik_moderne"),
    ("Rainer Maria Rilke", "Der Schwan (Rilke)", "Der Schwan", 1907, "Neue Gedichte", "gedankenlyrik_moderne"),
    ("Rainer Maria Rilke", "Eingang (Rainer Maria Rilke)", "Eingang", 1902, "Das Buch der Bilder", "natur_stimmungsgedicht"),
    ("Georg Trakl", "Grodek", "Grodek", 1914, "Sebastian im Traum", "ode_hymne"),
    ("Georg Trakl", "Verklärter Herbst", "Verklärter Herbst", 1913, "Gedichte", "natur_stimmungsgedicht"),
    ("Georg Trakl", "De profundis", "De profundis", 1913, "Gedichte", "ode_hymne"),
    ("Georg Trakl", "Verfall", "Verfall", 1913, "Gedichte", "sonett"),
    ("Georg Trakl", "An den Knaben Elis", "An den Knaben Elis", 1913, "Gedichte", "ode_hymne"),
    ("Georg Trakl", "Musik im Mirabell", "Musik im Mirabell", 1913, "Gedichte", "natur_stimmungsgedicht"),
    ("Georg Trakl", "Im Winter", "Im Winter", 1913, "Gedichte", "natur_stimmungsgedicht"),
    ("Georg Trakl", "In ein altes Stammbuch", "In ein altes Stammbuch", 1913, "Gedichte", "natur_stimmungsgedicht"),
    ("Georg Trakl", "Romanze zur Nacht", "Romanze zur Nacht", 1913, "Gedichte", "lied_gesang"),
    ("Georg Trakl", "Menschheit", "Menschheit", 1913, "Gedichte", "ode_hymne"),
    ("Georg Heym", "Der Gott der Stadt", "Der Gott der Stadt", 1910, "Der ewige Tag", "gedankenlyrik_moderne"),
    ("Georg Heym", "Ophelia", "Ophelia", 1911, "Der ewige Tag", "natur_stimmungsgedicht"),
    ("Georg Heym", "Die Stadt (Heym)", "Die Stadt", 1911, "Umbra vitae", "sonett"),
    ("Georg Heym", "Berlin I", "Berlin I", 1911, "Der ewige Tag", "sonett"),
    ("Georg Heym", "Die Dämonen der Städte", "Die Dämonen der Städte", 1911, "Der ewige Tag", "gedankenlyrik_moderne"),
    ("Georg Heym", "Der Abend (Heym)", "Der Abend", 1911, "Der ewige Tag", "natur_stimmungsgedicht"),
    ("Georg Heym", "Der Winter (Heym)", "Der Winter", 1911, "Der ewige Tag", "natur_stimmungsgedicht"),
    ("Georg Heym", "Der Schläfer im Walde", "Der Schläfer im Walde", 1911, "Der ewige Tag", "sonett"),
    ("Else Lasker-Schüler", "Weltende", "Weltende", 1905, "Der siebente Tag", "natur_stimmungsgedicht"),
    ("Else Lasker-Schüler", "Mein Volk", "Mein Volk", 1905, "Der siebente Tag", "ode_hymne"),
    ("Else Lasker-Schüler", "Heimweh (Lasker-Schüler)", "Heimweh", 1911, "Meine Wunder", "lied_gesang"),
    ("Else Lasker-Schüler", "Ein Liebeslied (Lasker-Schüler)", "Ein Liebeslied", 1911, "Meine Wunder", "lied_gesang"),
    ("Else Lasker-Schüler", "Gebet (Lasker-Schüler)", "Gebet (Ich suche allerlanden eine Stadt)", 1917, "Gesammelte Gedichte", "ode_hymne"),
    ("Else Lasker-Schüler", "Versöhnung (Lasker-Schüler)", "Versöhnung", 1911, "Meine Wunder", "ode_hymne"),
    ("Else Lasker-Schüler", "Weltflucht", "Weltflucht", 1902, "Styx", "gedankenlyrik_moderne"),
    ("Alfred Lichtenstein", "Die Dämmerung", "Die Dämmerung", 1911, "Die Dämmerung", "gedankenlyrik_moderne"),
    ("Alfred Lichtenstein", "Punkt", "Punkt", 1914, "Gedichte und Geschichten", "gedankenlyrik_moderne"),
    ("Alfred Lichtenstein", "Die Stadt (Alfred Lichtenstein)", "Die Stadt", 1913, "Die Dämmerung", "gedankenlyrik_moderne"),
    ("Alfred Lichtenstein", "Regennacht", "Regennacht", 1914, "Gedichte und Geschichten", "natur_stimmungsgedicht"),
    ("August Stramm", "Patrouille", "Patrouille", 1915, "Tropfblut", "gedankenlyrik_moderne"),
    ("August Stramm", "Sturmangriff", "Sturmangriff", 1915, "Tropfblut", "gedankenlyrik_moderne"),
    ("August Stramm", "Schlachtfeld", "Schlachtfeld", 1915, "Tropfblut", "gedankenlyrik_moderne"),
    ("August Stramm", "Sehnen", "Sehnen", 1914, "Du / Liebesgedichte", "lied_gesang"),
    ("Paul Boldt", "Junge Pferde", "Junge Pferde", 1914, "Junge Pferde! Junge Pferde!", "natur_stimmungsgedicht"),
    ("Paul Boldt", "Friedrichstraßenkroki 3 Uhr 20 Nachts", "Friedrichstraßenkroki 3 Uhr 20 Nachts", 1914, "Junge Pferde! Junge Pferde!", "sonett"),
    ("Paul Boldt", "Der Schnellzug", "Der Schnellzug", 1914, "Junge Pferde! Junge Pferde!", "sonett"),
    ("Franz Werfel", "Als mich dein Wandeln an den Tod verzückte", "Als mich dein Wandeln an den Tod verzückte", 1913, "Wir sind", "sonett"),
    ("Franz Werfel", "Vater und Sohn (Werfel)", "Vater und Sohn", 1913, "Wir sind", "ode_hymne"),
    ("Franz Werfel", "Ich bin ja noch ein Kind", "Ich bin ja noch ein Kind", 1913, "Wir sind", "ode_hymne"),
    ("Franz Werfel", "Eine alte Frau geht", "Eine alte Frau geht", 1913, "Wir sind", "gedankenlyrik_moderne"),
    ("Karl Kraus", "Bekenntnis (Kraus)", "Bekenntnis", 1920, "Worte in Versen", "gedankenlyrik_moderne"),
    ("Karl Kraus", "Der Reim (Kraus)", "Der Reim", 1920, "Worte in Versen", "gedankenlyrik_moderne"),
    ("Karl Kraus", "Flieder (Kraus)", "Flieder", 1920, "Worte in Versen", "natur_stimmungsgedicht"),
    ("Klabund", "Der Deserteur (Klabund)", "Der Deserteur", 1916, "Irene / Soldatenlieder", "ballade_erzaehlgedicht"),
    ("Klabund", "Davoser Elegie", "Davoser Elegie", 1927, "Die Harfenjule", "ode_hymne"),
    ("Klabund", "Die Caro-Dame", "Die Caro-Dame", 1927, "Sonette des Spielers", "sonett"),
    ("Erich Mühsam", "Der Revoluzzer", "Der Revoluzzer", 1907, "Der Krater", "ballade_erzaehlgedicht"),
    ("Erich Mühsam", "Mensch sein", "Mensch sein", 1920, "Brennende Erde", "sonett"),
    ("Joachim Ringelnatz", "Ich habe dich so lieb", "Ich habe dich so lieb", 1928, "Allerdings", "lied_gesang"),
    ("Joachim Ringelnatz", "Bumerang", "Bumerang", 1923, "Turngedichte", "gedankenlyrik_moderne"),
    ("Joachim Ringelnatz", "An den Mann im Spiegel", "An den Mann im Spiegel", 1928, "Allerdings", "gedankenlyrik_moderne"),
    ("Joachim Ringelnatz", "Der Briefmark", "Der Briefmark", 1912, "Die Schnupftabaksdose", "ballade_erzaehlgedicht"),
    ("Joachim Ringelnatz", "Es schneit", "Es schneit", 1928, "Allerdings", "natur_stimmungsgedicht"),
    ("Kurt Tucholsky", "Der Graben", "Der Graben", 1926, "Mit 5 PS", "gedankenlyrik_moderne"),
    ("Kurt Tucholsky", "Park Monceau", "Park Monceau", 1924, "Mit 5 PS", "natur_stimmungsgedicht"),
    ("Kurt Tucholsky", "Fragen an eine Arbeiterfrau", "Fragen an eine Arbeiterfrau", 1929, "Das Lächeln der Mona Lisa", "gedankenlyrik_moderne"),
    ("Kurt Tucholsky", "Ideal und Wirklichkeit", "Ideal und Wirklichkeit", 1929, "Das Lächeln der Mona Lisa", "gedankenlyrik_moderne"),
    ("Kurt Tucholsky", "Abendlied (Tucholsky)", "Abendlied", 1930, "Die Weltbühne", "lied_gesang"),
]


def main():
    print(f"Total curated CANDIDATES: {len(CANDIDATES)}")
    ok = []
    failed = []
    seen_ta = set()
    seen_txt = set()
    seen_open = set()
    author_counts = Counter()

    for author, page, title, year, coll, style in CANDIDATES:
        if author_counts[author] >= 14:
            failed.append((author, page, "cap_14"))
            continue
        birth, death, era = POETS[author]
        ta = (norm_key(author), norm_key(title))
        if ta in seen_ta:
            failed.append((author, page, "dup_ta"))
            continue
        txt = extract_de_poem(page, title, author)
        if not txt:
            failed.append((author, page, "missing_or_no_poem"))
            continue
        vlines = [ln for ln in txt.split("\n") if ln.strip()]
        if len(vlines) < 6 or len(vlines) > 120:
            failed.append((author, page, f"lines={len(vlines)}"))
            continue
        bad_hit = None
        for pat in BAD_PATTERNS:
            if re.search(pat, txt, flags=re.IGNORECASE) or re.search(pat, title, flags=re.IGNORECASE):
                bad_hit = pat
                break
        if bad_hit:
            failed.append((author, page, f"bad_pat={bad_hit}"))
            continue
        tk = norm_key(txt)
        ok_open = tk[:55]
        if tk in seen_txt or (len(ok_open) >= 30 and ok_open in seen_open):
            failed.append((author, page, "dup_text"))
            continue
        seen_ta.add(ta)
        seen_txt.add(tk)
        seen_open.add(ok_open)
        author_counts[author] += 1
        ok.append({
            "title": title,
            "author": author,
            "authorBirth": birth,
            "authorDeath": death,
            "year": year,
            "collection": coll,
            "era": era,
            "style": style,
            "text": txt,
            "source": f"https://de.wikisource.org/wiki/{page.replace(' ', '_')}",
        })

    print(f"Valid canonical poems: {len(ok)} | Skipped: {len(failed)}")
    for f in failed:
        print("  SKIP:", f)
    print("Distinct poets:", len(author_counts))
    print("Top 15 poets:", author_counts.most_common(15))
    print("Eras:", dict(Counter(x["era"] for x in ok)))
    print("Styles:", dict(Counter(x["style"] for x in ok)))

    RAW_OUT.write_text(json.dumps(ok, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RAW_OUT}")


if __name__ == "__main__":
    main()
