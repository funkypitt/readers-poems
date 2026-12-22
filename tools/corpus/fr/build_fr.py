#!/usr/bin/env python3
"""
Book-grade French public-domain anthology extractor and builder for Reader's Poems (v1.1).
- Uses wikisource_helper._cached_get() exclusively for all network fetches (100% cache-first + global 1.6s lock).
- Fixes DjVu page-break stanza splitting at the HTML DOM root: joins consecutive .poem divs across
  DjVu page turns with single '\n' unless an explicit vertical break (<br>, <p><br>, heading, asterism)
  separates them or starts/ends the adjacent .poem div.
- Decomposes .references / ol.references so footnote verses (e.g. Vigny Moïse / Le Cor) never leak in.
- Fixes <span ...>...<br/></span>\n double-spacing (e.g. Moreau La Voulzie).
- Extracts prose poems (<p> paragraphs) cleanly when prose=True.
- Preserves structural section Roman numerals (restoring 'I' whenever 'II, III…' are present).
- In a page that holds several untitled poems, takes the poem from its incipit to the next Roman numeral,
  across DjVu page turns (a poem is no longer cut at the first page break).
- Applies philology_fr.apply_philological_edition(): typography, hand-modernised texts (CURATED_TEXTS) and
  patches (TEXT_PATCHES). The output is therefore NOT a purely mechanical copy of the sources; see the
  header of philology_fr.py and SOURCES.md.
- Stops if a second witness named in witnesses_fr.py is missing from the cache.
- A recueil year is shown only when the poem page proves it or when the root page of the edition followed
  proves it (COLLECTION_YEAR_ATTESTATIONS).
- After tools/schedule_corpus.py, applies the declared exchanges of days (CALENDAR_MOVES) and writes the
  same bytes to poems/poems_fr.json and app/src/main/assets/poems/poems_fr.json.
"""

import html
import json
import re
import sys
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

HERE = Path(__file__).resolve().parent
TOOLS_DIR = HERE.parents[1]
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(HERE))

import wikisource_helper as wh
from schedule_corpus import schedule_poems
from poems_spec import SPECS
from philology_fr import CURATED_TEXTS, apply_philological_edition
from witnesses_fr import verify_witnesses

ROMAN_ONLY_RE = re.compile(r"^(?:I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV|XV|XVI|XVII|XVIII|XIX|XX)\.?$")

LIGATURE_MAP = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\ufb05": "st",
    "\ufb06": "st",
    "\u2212": "-",
}


def norm_match(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("ſ", "s").replace("œ", "oe").replace("æ", "ae")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\W_]+", "", s)


def fix_lettrine(first_line: str) -> str:
    """Fix Wikisource {{lettrine}} drop-cap rendering like 'QUEL charme' -> 'Quel charme' or 'J’AI' -> 'J’ai'."""
    stripped = first_line.lstrip()
    indent = first_line[: len(first_line) - len(stripped)]
    stripped = re.sub(r"([’'])IL(?=\s)", r"\1il", stripped)
    m_apos = re.match(r"^([A-ZÀ-ÖØ-ÞŒ]{1,2})([’'])([A-ZÀ-ÖØ-ÞŒ]+)(?=\s|[,;:.!?]|$)", stripped)
    if m_apos:
        prefix, ap, word = m_apos.group(1), m_apos.group(2), m_apos.group(3)
        fixed = prefix[0] + prefix[1:].lower() + ap + word.lower()
        return indent + fixed + stripped[m_apos.end():]
    m_word = re.match(r"^([A-ZÀ-ÖØ-ÞŒ])([A-ZÀ-ÖØ-ÞŒ]+)(?=\s|[,;:.!?’']|$)", stripped)
    if m_word:
        full = m_word.group(0)
        if not ROMAN_ONLY_RE.match(full):
            fixed = m_word.group(1) + m_word.group(2).lower()
            return indent + fixed + stripped[m_word.end():]
    return indent + stripped


def _div_has_leading_blank(div: Tag) -> bool:
    """Return True if a .poem div explicitly begins with a blank line (<p><br/>) indicating a stanza break at top of DjVu page."""
    raw = str(div)
    return bool(re.search(r"^<div[^>]*>\s*(?:<p[^>]*>\s*)?(?:\u00a0|\s)*<br\s*/?>", raw, flags=re.IGNORECASE))


def _div_has_trailing_blank(div: Tag) -> bool:
    """Return True if a .poem div explicitly ends with double <br/> indicating a stanza break at bottom of DjVu page."""
    raw = str(div)
    return bool(re.search(r"<br\s*/?>\s*(?:\u00a0|\s)*<br\s*/?>\s*(?:</p>\s*)?</div>$", raw, flags=re.IGNORECASE))


def _extract_fr_div_lines(div_orig: Tag) -> tuple[list[str], bool, bool]:
    """Extract verse lines from a single .poem div without losing leading/trailing stanza-break signals."""
    div = BeautifulSoup(str(div_orig), "html.parser").select_one(".poem")
    assert div is not None
    has_lead_blank = _div_has_leading_blank(div)
    has_trail_blank = _div_has_trailing_blank(div)

    # Check if the .poem div itself carries margin-left indentation (e.g. Hugo Extase refrain div)
    div_style = (div.get("style") or "").lower()
    div_indent = ""
    m_div_em = re.search(r"(?:margin-left|padding-left)\s*:\s*([0-9.]+)\s*em", div_style)
    if m_div_em and float(m_div_em.group(1)) >= 2.0:
        div_indent = "\u2003" * min(3, max(1, round(float(m_div_em.group(1)) / 3.0)))

    for bad in div.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .zeilennummer, .reference, .references, "
        "ol.references, sup.reference, sup, .mw-editsection, .linenum, .ws-line-number, "
        ".noprint, style, script, .footnote, link, meta"
    ):
        bad.decompose()

    # Replace centered asterism divs (* or * * *) with a blank line marker, and unwrap inline-block long-verse wrappers ({{vers long}})
    for sub_d in list(div.find_all("div")):
        st_sub = (sub_d.get("style") or "").lower().replace(" ", "")
        if sub_d.get_text().strip() in ("*", "* * *", "⁂", "* *"):
            sub_d.replace_with("\n\n")
        elif "display:inline-block" in st_sub:
            sub_d.unwrap()

    for dd in div.find_all("dd"):
        dd.insert_before("\u2003")
        dd.unwrap()

    for sp in div.find_all("span"):
        st = (sp.get("style") or "").lower()
        m_em = re.search(r"(?:margin-left|padding-left|text-indent)\s*:\s*([0-9.]+)\s*em", st)
        if m_em and "margin-left:-" not in st.replace(" ", ""):
            val = float(m_em.group(1))
            if val >= 0.8:
                n_em = min(4, max(1, round(val / 1.5)))
                sp.insert_before("\u2003" * n_em)

    for p in div.find_all("p"):
        p.unwrap()

    # Crucial fix for <span>...<br/></span>\n (e.g. Moreau La Voulzie): check parent's next_sibling too!
    for br in list(div.find_all("br")):
        nxt = br.next_sibling
        parent_nxt = (
            br.parent.next_sibling
            if (nxt is None and br.parent and br.parent.name in ("span", "i", "b", "em"))
            else None
        )
        if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
            br.decompose()
        elif isinstance(parent_nxt, NavigableString) and str(parent_nxt).startswith("\n"):
            br.decompose()
        else:
            br.replace_with("\n")

    t = html.unescape(div.get_text())
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"[\ufeff\u200b\u200e\u200f]", "", t)
    t = t.replace("ſ", "s")
    for k_lig, v_lig in LIGATURE_MAP.items():
        t = t.replace(k_lig, v_lig)

    lines = []
    for raw_ln in t.split("\n"):
        ln = raw_ln.replace("\u00a0", " ")
        # Strip margin line numbers
        ln = re.sub(r"\s+\[\d+\]\s*$", "", ln)
        ln = re.sub(r"(?<=\S)\s+\d{1,3}\s*$", "", ln)
        ln = re.sub(r"^(\s*)\d{1,3}\s*(?=[A-ZÀ-ÖØ-ÞŒ«„\"'’])", r"\1", ln)
        m_nb = re.match(r"^([\u2003 ]+)(.*)$", ln.rstrip())
        if m_nb:
            lead, rest = m_nb.group(1), m_nb.group(2).strip()
            em_n = lead.count("\u2003") + (lead.count(" ") // 4)
            if rest in ("*", "* * *", "⁂", "◯"):
                lines.append("")
            elif rest:
                lines.append((div_indent or ("\u2003" * min(4, em_n))) + rest)
            else:
                lines.append("")
        else:
            s = ln.strip()
            if s in ("*", "* * *", "⁂", "◯"):
                lines.append("")
            else:
                lines.append((div_indent + s) if s else "")

    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    return lines, has_lead_blank, has_trail_blank


def _between_divs_text(d1: Tag, d2: Tag) -> str:
    """Return all visible text in DOM order strictly between d1 and d2."""
    chunks = []
    # Walk next_elements after d1 ends until d2 starts
    d1_desc = set(d1.descendants)
    cur = d1.next_element
    while cur is not None and cur != d2:
        if cur not in d1_desc and isinstance(cur, NavigableString):
            s = str(cur).strip()
            if s:
                chunks.append(s)
        cur = cur.next_element
    return "\n".join(chunks)


def _siblings_indicate_stanza_break(d1: Tag, d2: Tag) -> tuple[bool, str | None]:
    """
    Inspect DOM siblings between d1 and d2 on a single Wikisource page:
    - Returns (is_stanza_break, section_numeral_or_None).
    - Pure DjVu page-turn elements (.pagenum, <figure>, empty spacing divs around illustrations)
      do NOT create a stanza break!
    - Explicit <br>, <p><br></p>, <hr>, or Roman section headings (<h2>/<h3>/<div> II, III...) DO!
    """
    if d1.parent != d2.parent:
        # Check if separated by a section heading elsewhere in tree
        return False, None

    cur = d1.next_sibling
    has_break = False
    sec_num = None
    while cur is not None and cur != d2:
        if isinstance(cur, NavigableString):
            s = str(cur).strip()
            if s and ROMAN_ONLY_RE.match(s):
                sec_num = s.rstrip(".")
                has_break = True
        elif isinstance(cur, Tag):
            cls = " ".join(cur.get("class") or [])
            if "pagenum" in cls or "ws-noexport" in cls or cur.name in ("figure", "style", "link", "meta"):
                pass
            elif cur.select_one(".pagenum") and not cur.get_text().strip():
                pass
            elif cur.name in ("h2", "h3", "h4"):
                ht = cur.get_text().strip().rstrip(".")
                if ROMAN_ONLY_RE.match(ht):
                    sec_num = ht
                has_break = True
            elif cur.name == "br" or cur.name == "hr":
                has_break = True
            elif cur.name in ("p", "div"):
                gt = cur.get_text().strip()
                if not gt:
                    if cur.find("br") is not None:
                        has_break = True
                elif gt in ("*", "* * *", "⁂", "◯"):
                    has_break = True
                elif ROMAN_ONLY_RE.match(gt):
                    sec_num = gt.rstrip(".")
                    has_break = True
        cur = cur.next_sibling
    return has_break, sec_num


def _find_preceding_roman_heading(first_div: Tag) -> str | None:
    """Check if a Roman numeral heading 'I' sits immediately above the first .poem div."""
    cur = first_div.previous_sibling
    steps = 0
    while cur is not None and steps < 8:
        if isinstance(cur, Tag):
            gt = cur.get_text().strip().rstrip(".")
            if gt == "I":
                return "I"
            if gt and len(gt) > 4:
                break
        cur = cur.previous_sibling
        steps += 1
    return None


def extract_prose_from_soup(soup: BeautifulSoup, title: str, incipit: str | None) -> str | None:
    """Extract clean paragraphs for prose poems (Baudelaire, Rimbaud, Bertrand, Segalen)."""
    container = soup.select_one(".prp-pages-output") or soup.select_one(".mw-parser-output") or soup
    for bad in container.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, .references, ol.references, "
        "sup.reference, sup, .mw-editsection, .noprint, style, script, table, .headertemplate, "
        ".footertemplate, #ws-data, #textdaten, .ws-summary, .quality-msg, .interwiki-info, figure"
    ):
        bad.decompose()

    # Ensure block boundaries (<p>, <div>, <br>) become paragraph breaks
    for blk in container.find_all(["p", "div", "br"]):
        blk.insert_before("\n\n")

    raw_blocks = html.unescape(container.get_text()).replace("\u00a0", " ").split("\n\n")
    paras = []
    for raw_b in raw_blocks:
        txt = re.sub(r"\s+", " ", raw_b).strip()
        if not txt:
            continue
        if txt in ("*", "* * *", "⁂", "◯"):
            continue
        if ROMAN_ONLY_RE.match(txt):
            continue
        if norm_match(txt) == norm_match(title) or re.match(r"^[IVXLCDM]+\.?\s+" + re.escape(title[:6]), txt, re.IGNORECASE):
            continue
        if txt.lower().startswith("pour les autres "):
            continue
        if re.match(r"^\d{4}\.?$", txt):
            continue
        paras.append(txt)

    if incipit:
        inc_n = norm_match(incipit)
        for idx, pt in enumerate(paras):
            if inc_n in norm_match(pt):
                paras = paras[idx:]
                break

    if not paras:
        return None
    return "\n\n".join(paras)


def clean_post_extracted_verse(raw_text: str, title: str, incipit: str | None = None, end_marker: str | None = None) -> str:
    t = raw_text
    if end_marker and end_marker in t:
        t = t[: t.index(end_marker)]

    # Rejoin floating woodcut initial letter separated by newline from rest of first word
    t = re.sub(r"^(\s*[«„\"'’]*[A-ZÀ-ÖØ-ÞŒ])\s*\n+\s*([a-zà-öø-ÿœ])", r"\1\2", t.lstrip())

    lines = [ln.rstrip() for ln in t.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    inc_n = norm_match(incipit) if incipit else ""

    # Check whether body contains standalone Roman section headers II, III, IV...
    body_romans = {
        ln.strip().rstrip(".")
        for ln in lines[1:]
        if ROMAN_ONLY_RE.match(ln.strip()) and ln.strip().rstrip(".") in {"II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"}
    }
    has_multi_sections = "II" in body_romans

    # Strip repeated title headers (ONLY when followed by a blank line or not matching incipit!), generic genre headers, pure-dot lines, or lone 'I'
    while len(lines) >= 3:
        top = lines[0].strip()
        top_norm = norm_match(top)
        t_norm = norm_match(title)
        next_is_blank = not lines[1].strip()
        matches_incipit = bool(inc_n and inc_n in top_norm)
        is_rep_title = (
            next_is_blank
            and bool(top_norm and t_norm and (top_norm == t_norm or (len(top_norm) >= 6 and top_norm in t_norm and len(top) < len(title) + 12)))
        ) or (not matches_incipit and top.isupper() and len(top) >= 4 and top_norm and top_norm in t_norm)
        is_lone_roman = bool(ROMAN_ONLY_RE.match(top)) and not (has_multi_sections and top.rstrip(".") == "I")
        is_genre_hdr = (not matches_incipit) and bool(
            re.match(r"^(?:[IVXLCDM]+\s+)?(?:SONNET|ODE|ODELETTE|BALLADE|RONDEAU|STANCES?|ÉLÉGIE|CHANSON|FABLE)\b[^a-zà-öø-ÿ]{0,30}$", top, re.IGNORECASE)
        )
        is_dot_line = bool(re.match(r"^[.\s…]{4,}$", top))
        if is_rep_title or is_lone_roman or is_genre_hdr or is_dot_line:
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
        else:
            break

    # Strip leading dedication line ("À Théophile Gautier.", "À Jean Sève", "À Catulle Mendès.") — NEVER if it matches incipit!
    while len(lines) >= 4:
        top = lines[0].strip()
        if inc_n and inc_n in norm_match(top):
            break
        if re.match(r"^(?:À|Pour)\s+[A-ZÀ-ÖØ-ÞM][^.!?]{1,42}\.?$", top) and len(top) < 40:
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
            continue
        break

    # If poem has 'II' in body, ensure 'I' is present at top AND every Roman numeral has blank lines around it!
    if has_multi_sections:
        if lines and lines[0].strip().rstrip(".") != "I":
            lines = ["I", ""] + lines
        spaced: list[str] = []
        for ln in lines:
            s = ln.strip()
            if ROMAN_ONLY_RE.match(s) and s.rstrip(".") in {"I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"}:
                if spaced and spaced[-1].strip():
                    spaced.append("")
                spaced.append(s.rstrip("."))
                spaced.append("")
            else:
                spaced.append(ln)
        lines = spaced

    # Strip trailing editorial date / place-date / signature / author-name lines
    while len(lines) >= 3:
        last = lines[-1].strip()
        prev_blank = not lines[-2].strip()
        if re.match(r"^[‹<\[\(]?\d{4}(?:\s*[-–]\s*\d{4})?[›>\]\)]?\.?$", last):
            lines.pop()
        elif re.match(
            r"^(?:[A-ZÀ-ÖØ-Þ][\w’'\-\s]+,\s*)?(?:\d{1,2}(?:er)?\s+)?(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s*(?:\d{2,4}|\d{2}\.\.)?\.?,?$",
            last,
            re.IGNORECASE,
        ):
            lines.pop()
        elif prev_blank and re.match(r"^(?:FIN|NOTES?| Québec.*|Entre La Roche.*)\b", last, re.IGNORECASE):
            lines.pop()
        else:
            break
        while lines and not lines[-1].strip():
            lines.pop()

    # Fix drop-cap lettrine on first non-Roman verse line
    for idx, ln in enumerate(lines):
        if ln.strip() and not ROMAN_ONLY_RE.match(ln.strip()):
            lines[idx] = fix_lettrine(ln)
            break

    t = "\n".join(lines)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t


MULTI_POEM_COLLECTION_PAGES = {
    "Les Contrerimes/Contrerimes",
    "Les Contrerimes/Chansons",
    "Le Règne du silence/Cloches du dimanche",
    "Nouvelle Encyclopédie poétique, tome XVIII, 1819/14",
}

MULTI_AUTHOR_ANTHOLOGY_PREFIXES = (
    "Chefs d’œuvre lyriques",
    "Le Livre des sonnets/",
    "Le Livre des ballades/",
    "La Chanson française du XVe au XXe siècle",
    "Plus ne suis ce que j’ai été",
    "Chanson du jour de Noël",
    "Nouvelle Encyclopédie poétique",
    "Anthologie des poètes français contemporains/",
    "Souvenirs poétiques de l’école romantique/",
    "Contre les bucherons de la forest de Gastine",
    "1911 Encyclopædia Britannica/",
)


# Year of a whole recueil, proven by the index / title page of the very edition the poems are taken from
# (root page of that edition on fr.wikisource, held in the cache). Key: (author, collection, root page);
# value: (year, words that must stand on the cached root page). The year shown is therefore the same for
# every poem of the recueil taken from that edition. Nothing here comes from memory: the build stops if the
# words are not found.
COLLECTION_YEAR_ATTESTATIONS: dict[tuple[str, str, str], tuple[int, str]] = {
    # title page of the second edition, the one followed: « SECONDE ÉDITION … 1861 »
    ("Charles Baudelaire", "Les Fleurs du mal", "Les Fleurs du mal (1861)"): (1861, "Poulet-Malassis et de Broise , 1861"),
    # third (posthumous) edition, the one followed for « Recueillement »
    ("Charles Baudelaire", "Les Fleurs du mal", "Les Fleurs du mal (1868)"): (1868, "Michel Lévy frères, Paris, 1868"),
    # bibliographic notice of the Vanier 1902 volume: « Poèmes saturniens (1866) », « Fêtes galantes (1869) »
    ("Paul Verlaine", "Poèmes saturniens", "Poèmes saturniens (1902)"): (1866, "Poèmes saturniens (1866)"),
    ("Paul Verlaine", "Fêtes galantes", "Fêtes galantes (1902)"): (1869, "Fêtes galantes (1869)"),
}

_ROOT_TEXT_CACHE: dict[str, str] = {}


def _root_page_text(root: str) -> str:
    if root not in _ROOT_TEXT_CACHE:
        data = wh.ws_api("fr", {"action": "parse", "page": root, "prop": "text", "redirects": "1"})
        raw = data.get("parse", {}).get("text", {}).get("*", "") if isinstance(data, dict) else ""
        _ROOT_TEXT_CACHE[root] = " ".join(BeautifulSoup(raw, "html.parser").get_text(" ").split()) if raw else ""
    return _ROOT_TEXT_CACHE[root]


def collection_year_from_root(spec: dict) -> int | None:
    root = spec["page"].split("/")[0]
    hit = COLLECTION_YEAR_ATTESTATIONS.get((spec["author"], (spec.get("collection") or "").strip(), root))
    if not hit:
        return None
    year, words = hit
    if words not in _root_page_text(root):
        raise RuntimeError(f"Colophon proof lost: « {words} » not found on cached root page « {root} »")
    return year


def resolve_attested_colophon(spec: dict, raw_html: str) -> tuple[int | None, str, int]:
    """
    Enforce docs/CORPUS_RULES.md §1.2:
    - Always compute `sourceYear` (<= 1930) of the cached primary edition.
    - Only retain `year` when explicitly attested on the cached primary page (or flagged `attestedColophon`).
    - Clear `collection` to "" on multi-author anthologies that do not print the original collection on the page.
    """
    spec_year = spec.get("year")
    collection = (spec.get("collection") or "").strip()
    explicit_sy = spec.get("sourceYear")

    soup = BeautifulSoup(raw_html, "html.parser") if raw_html else None
    hdr = ""
    wsdata = ""
    ws_yr = ""
    body_txt = ""
    if soup is not None:
        if soup.select_one(".headertemplate"):
            hdr = " ".join(soup.select_one(".headertemplate").get_text(" ").split())
        if soup.select_one("#ws-data"):
            wsdata = " ".join(soup.select_one("#ws-data").get_text(" | ").split())
        if soup.select_one(".ws-year"):
            ws_yr = soup.select_one(".ws-year").get_text(" ").strip()
        for bad in soup.select(".headertemplate, .footertemplate, #ws-data, style, script"):
            bad.decompose()
        body_txt = " ".join(soup.get_text(" ").split())

    yrs = [int(y) for y in re.findall(r"\b(1[4-8]\d{2}|19[0-2]\d|1930)\b", f"{ws_yr} {hdr} {wsdata} {spec['page']}")]
    source_year = explicit_sy if isinstance(explicit_sy, int) else (yrs[0] if yrs else (spec_year if isinstance(spec_year, int) else 1929))

    if spec.get("attestedColophon"):
        return spec_year, collection, source_year

    root_year = collection_year_from_root(spec)
    if root_year is not None:
        return root_year, collection, source_year

    page = spec["page"]
    if any(page.startswith(pref) or page == pref for pref in MULTI_AUTHOR_ANTHOLOGY_PREFIXES):
        if not collection or collection.lower() not in body_txt.lower():
            collection = ""

    attested_year: int | None = None
    if isinstance(spec_year, int):
        # (Nerval Chimères attests "1ère éd. 1854" in its notice.) The « (1920) » printed in the notice of the
        # Valéry pages of the 1933 N.R.F. edition is NOT a date of Charmes: those six pieces carry no year and
        # are documented by witnesses_fr.py instead.
        if spec_year == source_year:
            attested_year = spec_year
        elif spec["author"] != "Leconte de Lisle" and str(spec_year) in f"{hdr} {wsdata} {body_txt[-260:]}":
            attested_year = spec_year

    return attested_year, collection, source_year


def extract_from_wikisource(spec: dict) -> tuple[str | None, int | None, str, int]:
    author = spec["author"]
    title = spec["title"]
    page = spec["page"]
    incipit = spec.get("incipit")
    is_prose = bool(spec.get("prose", False))
    end_marker = spec.get("endMarker")
    is_medieval = bool(spec.get("medievalEdition", False))
    src_url = spec.get("sourceUrl", "")

    # Archive.org primary cached DjVu texts
    if src_url.startswith("https://archive.org/details/"):
        aid = src_url.split("/details/", 1)[1].split("/")[0]
        djvu_url = f"https://archive.org/download/{aid}/{aid}_djvu.txt"
        raw_djvu = wh._cached_get(djvu_url)
        if not raw_djvu:
            return None, None, "", 0
        txt = apply_philological_edition(
            author, title, CURATED_TEXTS.get((author, title)),
            style=spec["style"], is_prose=is_prose, medieval_edition=is_medieval,
        )
        return txt, spec.get("year"), (spec.get("collection") or "").strip(), int(spec["sourceYear"])

    ws_lang = "en" if src_url.startswith("https://en.wikisource.org/") else "fr"

    # Always ensure the Wikisource page is fetched/verified in local cache via wikisource_helper
    data = wh.ws_api(ws_lang, {"action": "parse", "page": page, "prop": "text", "redirects": "1"})
    if "parse" not in data:
        return None, None, "", 0

    raw_html = data["parse"]["text"]["*"]
    att_year, att_coll, src_year = resolve_attested_colophon(spec, raw_html)

    # If philology_fr provides a collated modernised text, apply_philological_edition will use it directly
    if (author, title) in CURATED_TEXTS:
        txt = apply_philological_edition(
            author, title, CURATED_TEXTS[(author, title)],
            style=spec["style"], is_prose=is_prose, medieval_edition=is_medieval,
        )
        return txt, att_year, att_coll, src_year

    soup = BeautifulSoup(raw_html, "html.parser")

    if is_prose:
        # Special case: Bertrand's Gaspard de la nuit uses .poem or <p>
        raw_prose = extract_prose_from_soup(soup, title, incipit)
        if not raw_prose:
            pdivs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
            if pdivs:
                pts = [" ".join(ln.strip() for ln in _extract_fr_div_lines(d)[0] if ln.strip()) for d in pdivs]
                raw_prose = "\n\n".join(p for p in pts if p)
        txt = apply_philological_edition(author, title, raw_prose, style=spec["style"], is_prose=True, medieval_edition=is_medieval)
        return txt, att_year, att_coll, src_year

    # Decompose all paratext AND footnote reference lists (.references / ol.references) BEFORE selecting .poem!
    for bad in soup.select(
        ".ws-noexport, .reference, .references, ol.references, .mw-references-wrap, "
        "sup.reference, sup, .mw-editsection, .linenum, .ws-line-number, .noprint, "
        "style, script, table.navbox, .sister-project, #ws-data, #textdaten, "
        ".ws-summary, .headertemplate, .footertemplate, .quality-msg, .interwiki-info"
    ):
        bad.decompose()

    for img in soup.select(".poem img[alt]"):
        alt = (img.get("alt") or "").strip()
        if re.match(r"^[A-ZÀ-ÖØ-ÞŒ]$", alt):
            img.replace_with(NavigableString(alt))

    poem_divs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
    if not poem_divs:
        return None, att_year, att_coll, src_year

    inc_norm = norm_match(incipit) if incipit else ""

    # Single-div multi-poem collection pages (e.g. Toulet Les Contrerimes, Capelle Nouvelle Encyclopédie)
    if page in MULTI_POEM_COLLECTION_PAGES:
        for d in poem_divs:
            lines_d, _, _ = _extract_fr_div_lines(d)
            cand = "\n".join(lines_d)
            if inc_norm and inc_norm in norm_match(cand):
                # A piece may run over a DjVu page turn into the following .poem div(s): keep reading until a
                # heading / numeral / other text separates the divs or the next div opens on a Roman numeral.
                # (v1.1.1 cut Rodenbach's « La langueur du dimanche » after 12 of its 18 lines here.)
                d_idx = poem_divs.index(d)
                prev_div, prev_trail = d, _extract_fr_div_lines(d)[2]
                for nxt in poem_divs[d_idx + 1:]:
                    nxt_lines, _, nxt_trail = _extract_fr_div_lines(nxt)
                    nxt_body = [ln for ln in nxt_lines if ln.strip()]
                    if not nxt_body or ROMAN_ONLY_RE.match(nxt_body[0].strip()):
                        break
                    if _between_divs_text(prev_div, nxt).strip() or _siblings_indicate_stanza_break(prev_div, nxt)[0]:
                        break
                    cand += ("\n\n" if prev_trail else "\n") + "\n".join(nxt_lines).strip("\n")
                    prev_div, prev_trail = nxt, nxt_trail
                cleaned = clean_post_extracted_verse(cand, title, incipit=incipit, end_marker=end_marker)
                txt = apply_philological_edition(author, title, cleaned, style=spec["style"], is_prose=False, medieval_edition=is_medieval)
                return txt, att_year, att_coll, src_year
        return None, att_year, att_coll, src_year

    # Find starting div matching incipit (skipping leading epigraphs or preceding poems on multi-poem pages)
    start_idx = 0
    if inc_norm and len(poem_divs) >= 2:
        for idx, d in enumerate(poem_divs):
            lines_d, _, _ = _extract_fr_div_lines(d)
            if inc_norm in norm_match("\n".join(lines_d)):
                start_idx = idx
                break

    active_divs = poem_divs[start_idx:]
    if not active_divs:
        return None, att_year, att_coll, src_year

    # Check if a Roman 'I' heading precedes active_divs[0]
    lead_sec = _find_preceding_roman_heading(active_divs[0])

    assembled_chunks: list[str] = []
    if lead_sec:
        assembled_chunks.append(lead_sec + "\n\n")

    prev_trail_blank = False
    for i, d in enumerate(active_divs):
        lines_d, has_lead_blank, has_trail_blank = _extract_fr_div_lines(d)
        if not lines_d:
            continue
        # If first div still contains an epigraph stanza before incipit, drop lines before the stanza containing incipit
        if i == 0 and inc_norm:
            stanzas_0 = "\n".join(lines_d).split("\n\n")
            if len(stanzas_0) >= 2 and inc_norm not in norm_match(stanzas_0[0]):
                for st_i, st_txt in enumerate(stanzas_0):
                    if inc_norm in norm_match(st_txt):
                        lines_d = "\n\n".join(stanzas_0[st_i:]).split("\n")
                        break

        chunk_txt = "\n".join(lines_d)
        if i > 0:
            between_txt = _between_divs_text(active_divs[i - 1], d)
            if end_marker:
                em_clean = end_marker.strip()
                if em_clean in between_txt or any(ln.strip().rstrip(".") == em_clean for ln in between_txt.splitlines()):
                    break
            sib_break, sec_num = _siblings_indicate_stanza_break(active_divs[i - 1], d)
            if end_marker and sec_num == end_marker.strip():
                break
            if sec_num:
                assembled_chunks.append(f"\n\n{sec_num}\n\n")
            elif prev_trail_blank or has_lead_blank or sib_break:
                assembled_chunks.append("\n\n")
            else:
                # Pure DjVu page break in the middle of a stanza or continuous tirade!
                assembled_chunks.append("\n")

        assembled_chunks.append(chunk_txt)
        prev_trail_blank = has_trail_blank

        # Stop early if end_marker was reached inside or after this div
        if end_marker and end_marker in "".join(assembled_chunks):
            break

    joined = "".join(assembled_chunks)
    cleaned = clean_post_extracted_verse(joined, title, incipit=incipit, end_marker=end_marker)
    txt = apply_philological_edition(author, title, cleaned, style=spec["style"], is_prose=False, medieval_edition=is_medieval)
    return txt, att_year, att_coll, src_year


# Calendar corrections applied AFTER tools/schedule_corpus.py, so that the 359 other poems keep the day the
# fixed seed gave them (a new fixedDate in poems_spec.py would reshuffle the whole year). Each group is a
# closed exchange of days: (author, title) -> (month, day). The build stops if a group is not a permutation
# of the days its poems hold, or if it creates two neighbours with the same author, era or style.
CALENDAR_MOVES: list[dict[tuple[str, str], tuple[int, int]]] = [
    # Péguy's sonnet is headed « POUR LE VENDREDI 3 JANVIER 1913, FÊTE DE SAINTE GENEVIÈVE » in its source.
    {
        ("Charles Péguy", "Sainte Geneviève (« Comme elle avait gardé les moutons à Nanterre »)"): (1, 3),
        ("Charles d’Orléans", "En regardant vers le pays de France"): (1, 2),
        ("Albert Lozeau", "Musique"): (8, 27),
        ("Pierre de Ronsard", "Ciel, air et vents, plains et monts découverts"): (8, 28),
    },
    # « Et maintenant voici l’hiver » stood on 28 February, the last day of winter.
    {
        ("Max Elskamp", "Et maintenant voici l’hiver"): (12, 8),
        ("Victor Hugo", "Les Djinns"): (2, 28),
    },
]
# Set after the moves, so that tools/validate_corpus.py keeps them in place from now on.
CALENDAR_PINS: dict[tuple[str, str], dict] = {
    ("Charles Péguy", "Sainte Geneviève (« Comme elle avait gardé les moutons à Nanterre »)"): {"fixedDate": [1, 3]},
    ("Max Elskamp", "Et maintenant voici l’hiver"): {"allowedMonths": [12]},
}


def apply_calendar_moves(scheduled: list[dict]) -> None:
    by_key = {(p["author"], p["title"]): p for p in scheduled}
    day_fields = ("day", "month", "dayOfMonth", "id")
    for group in CALENDAR_MOVES:
        poems = [by_key[k] for k in group]
        slot_of = {(p["month"], p["dayOfMonth"]): {f: p[f] for f in day_fields if f in p} for p in poems}
        if set(slot_of) != set(group.values()):
            raise RuntimeError(f"CALENDAR_MOVES: not a closed exchange of days: {sorted(slot_of)} -> {sorted(group.values())}")
        for k, md in group.items():
            by_key[k].update(slot_of[md])
    for k, extra in CALENDAR_PINS.items():
        by_key[k].update(extra)
    scheduled.sort(key=lambda p: p["day"])
    for i, a in enumerate(scheduled):
        b = scheduled[(i + 1) % len(scheduled)]
        if a["author"] == b["author"] or a["era"] == b["era"] or a["style"] == b["style"]:
            raise RuntimeError(f"CALENDAR_MOVES: neighbours clash on days {a['day']} and {b['day']} ({a['title']} / {b['title']})")
        for p in (a,):
            if p.get("fixedDate") and [p["month"], p["dayOfMonth"]] != list(p["fixedDate"]):
                raise RuntimeError(f"CALENDAR_MOVES: fixedDate broken for {p['title']}")
            if p.get("allowedMonths") and p["month"] not in p["allowedMonths"]:
                raise RuntimeError(f"CALENDAR_MOVES: allowedMonths broken for {p['title']}")


def main():
    print(f"Building French anthology from {len(SPECS)} curated specs...")
    lost = verify_witnesses()
    if lost:
        print("ERROR: second witnesses missing from the cache:", file=sys.stderr)
        for ln in lost:
            print("  -", ln, file=sys.stderr)
        sys.exit(1)
    if len(SPECS) != 365:
        print(f"ERROR: SPECS has {len(SPECS)} entries, expected 365!", file=sys.stderr)
        sys.exit(1)

    built = []
    errors = []
    seen_ta = set()
    seen_text = set()

    for idx, spec in enumerate(SPECS, 1):
        author = spec["author"]
        title = spec["title"]
        ta_key = (norm_match(author), norm_match(title))
        if ta_key in seen_ta:
            errors.append(f"[{idx}] Duplicate (author, title): {author} — {title}")
            continue
        seen_ta.add(ta_key)

        text, att_year, att_coll, src_year = extract_from_wikisource(spec)
        if not text:
            errors.append(f"[{idx}] Empty/failed extraction: {author} — {title} ({spec['page']})")
            continue

        inc = spec.get("incipit")
        if inc and norm_match(inc) not in norm_match(text) and (author, title) not in CURATED_TEXTS:
            errors.append(f"[{idx}] Incipit mismatch ('{inc}') in {author} — {title}")

        t_hash = norm_match(text)
        if t_hash in seen_text:
            errors.append(f"[{idx}] Duplicate poem text: {author} — {title}")
            continue
        seen_text.add(t_hash)

        if spec.get("sourceUrl"):
            src = spec["sourceUrl"]
        else:
            url_page = urllib.parse.quote(spec["page"].replace(" ", "_"), safe="/:")
            src = f"https://fr.wikisource.org/wiki/{url_page}"

        item = {
            "title": title,
            "author": author,
            "authorBirth": spec["authorBirth"],
            "authorDeath": spec["authorDeath"],
            "year": att_year,
            "sourceYear": src_year,
            "collection": att_coll,
            "era": spec["era"],
            "style": spec["style"],
            "text": text,
            "source": src,
        }
        if isinstance(att_year, int) and att_year > spec["authorDeath"]:
            item["posthumousPre1931"] = True
        for opt_k in ("prose", "fixedDate", "allowedMonths", "allowLongSummit", "allowSpecialSonnet", "allowMidSentenceBreak", "medievalEdition"):
            if spec.get(opt_k):
                item[opt_k] = spec[opt_k]
        built.append(item)

    if errors:
        print(f"\nBUILD ERRORS ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)

    out_path = HERE / "raw_fr.json"
    out_path.write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Schedule into poems/poems_fr.json and preserve sourceYear + medievalEdition
    scheduled = schedule_poems(built, "fr")
    extra_by_ta = {(p["author"], p["title"]): p for p in built}
    for entry in scheduled:
        orig = extra_by_ta[(entry["author"], entry["title"])]
        if orig.get("sourceYear") is not None:
            entry["sourceYear"] = orig["sourceYear"]
        if orig.get("medievalEdition"):
            entry["medievalEdition"] = True

    apply_calendar_moves(scheduled)

    sched_path = HERE.parents[2] / "poems" / "poems_fr.json"
    payload = json.dumps(scheduled, ensure_ascii=False, indent=2) + "\n"
    sched_path.write_text(payload, encoding="utf-8")
    assets_path = HERE.parents[2] / "app" / "src" / "main" / "assets" / "poems" / "poems_fr.json"
    if assets_path.parent.is_dir():
        assets_path.write_text(payload, encoding="utf-8")

    print(f"\nSuccessfully built {len(built)} poems -> {out_path} & scheduled -> {sched_path}")
    print("Eras:", dict(Counter(p["era"] for p in built)))
    print("Styles:", dict(Counter(p["style"] for p in built)))
    print("Distinct poets:", len(set(p["author"] for p in built)))
    print("Top poets:", Counter(p["author"] for p in built).most_common(10))


if __name__ == "__main__":
    main()
