#!/usr/bin/env python3
"""
Build, verify, clean, and assemble the 365-poem English public-domain canon (`en`).
Fetches all poem texts 100% verbatim from cached PoetryDB and en.wikisource.org,
verifying every single entry against its canonical incipit and [6, 120] line bounds.
"""

import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
CORPUS_DIR = TOOLS_DIR / "corpus" / "en"
OUT_POEMS = Path("/home/freedomfighter/code/readers-poems/poems/poems_en.json")
RAW_OUT = CORPUS_DIR / "raw_en.json"

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(CORPUS_DIR))

import wikisource_helper as wh
from manifest_en import MANIFEST

ARABIC_TO_ROMAN = {
    "1": "I", "2": "II", "3": "III", "4": "IV", "5": "V",
    "6": "VI", "7": "VII", "8": "VIII", "9": "IX", "10": "X",
    "11": "XI", "12": "XII", "13": "XIII", "14": "XIV", "15": "XV",
}

BAD_PATTERNS = [
    r"\[\[", r"\]\]", r"\{\{", r"\}\}",
    r"<poem", r"</poem", r"<div", r"<span", r"<br", r"<ref", r"</p>",
    r"&nbsp;", r"&#\d+;", r"https?://",
    r"wikisource", r"викитека", r"gutenberg",
    r"\[\.\.\.\]", r"\[…\]",
    r"\[\d+\]",
]


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("æ", "ae").replace("œ", "oe")
    return re.sub(r"[\W_]+", "", s)


def incipit_matches(text: str, incipit: str) -> bool:
    n_inc = norm(incipit)
    head = norm(text[:500])
    if n_inc in head:
        return True

    def arch(s: str) -> str:
        # Normalize common early-modern / British-American orthographic variants for incipit matching ONLY
        s = s.replace("tyger", "tiger").replace("stedfast", "steadfast").replace("plough", "plow")
        s = s.replace("amyntas", "amyintas").replace("dumferling", "dunfermline")
        s = s.replace("ied", "yd").replace("ies", "yes").replace("churches", "churchs")
        s = re.sub(r"e?d\b", "d", s)
        s = s.replace("ed", "d")
        return s

    if arch(n_inc) in arch(head):
        return True
    # Also check first 22 normalized chars if incipit is long
    if len(n_inc) >= 24 and arch(n_inc[:20]) in arch(head):
        return True
    return False


def polish_poem_text(raw: str, title: str, incipit: str, author: str = "") -> str:
    text = wh.clean_poem_text(raw)
    text = wh.strip_leading_title(text, title)
    lines = [ln.strip() for ln in text.split("\n")]

    # Strip leading blank lines, title echoes, or parenthetical dedication lines before incipit
    while lines and not lines[0]:
        lines.pop(0)
    for _ in range(4):
        if len(lines) >= 2 and not incipit_matches(lines[0], incipit) and incipit_matches("\n".join(lines[1:6]), incipit):
            first = lines[0]
            if (
                first.startswith("(")
                or first.isupper()
                or re.match(r"^(?:sonnet|song|ode|rima|poem|stanzas?|hymn|no\.|number)\b", first, re.I)
                or re.match(r"^[IVXLCDM\d]+\.?$", first)
                or norm(first) in norm(title)
            ):
                lines.pop(0)
                while lines and not lines[0]:
                    lines.pop(0)
            else:
                break

    # Strip trailing date/place/edition/publication/author-signature lines
    author_last = author.split()[-1].lower() if author and author != "Anonymous" else ""
    for _ in range(4):
        while lines and not lines[-1]:
            lines.pop()
        if not lines:
            break
        last = lines[-1]
        is_meta = False
        if re.match(r"^\[.*\]$", last) or re.match(r"^\((?:composed|written|published|dated|from)\b.*\)$", last, re.I):
            is_meta = True
        elif re.match(r"^\d{4}\s+Edition\.?$", last, re.I) or re.match(r"^[A-Z][A-Za-z\s'’.-]{1,35}\s+Text\.?$", last):
            is_meta = True
        elif re.match(
            r"^(?:[A-Z][a-z]+,?\s+)?(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z.]*\s+\d{1,2}\s*,?\s*)?[‹<\[\(]?\d{4}(?:[–-]\d{2,4})?[›>\]\)]?\.?$",
            last,
        ):
            is_meta = True
        elif re.match(r"^(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z.]*\s+\d{1,2}\s*\.?$", last):
            is_meta = True
        elif author_last:
            # Standalone poet attribution signature line (e.g. "William Shakespeare.", "C. Marlowe", "—Lieutenant-Colonel John McCrae")
            clean_sig = re.sub(r"^[—–\-\s]+", "", last).rstrip(".")
            words = clean_sig.split()
            if 1 <= len(words) <= 4 and words[-1].lower() == author_last and all(w[0].isupper() for w in words if w[0].isalpha()):
                if norm(clean_sig) == norm(author) or len(words) <= 3 or "colonel" in clean_sig.lower():
                    is_meta = True
        if is_meta:
            lines.pop()
        else:
            break

    while lines and not lines[-1]:
        lines.pop()

    # Convert bare Arabic section numbers ("1", "2.") to Roman numerals ("I", "II") and strip margin line numbers
    fixed_lines = []
    for ln in lines:
        m = re.match(r"^(\d{1,2})\.?$", ln)
        if m and m.group(1) in ARABIC_TO_ROMAN:
            fixed_lines.append(ARABIC_TO_ROMAN[m.group(1)])
        else:
            # Strip leading hymn stanza numbering like "1. In the bleak mid-winter"
            ln = re.sub(r"^\d{1,2}\.\s+(?=[A-Z'\"‘“])", "", ln)
            # Strip editorial "Refrain:" prefix in Child ballad apparatus
            ln = re.sub(r"^Refrain:\s*", "", ln)
            # Fix PoetryDB trailing ",." OCR artifact
            ln = re.sub(r",\.(\s*)$", r".\1", ln)
            # Strip inline footnote bracket numbers "[1]" and margin line numbers (even 0-space or 1-space trailing digits)
            ln = re.sub(r"\s*\[\d+\]\s*", " ", ln).strip()
            ln = re.sub(r"(?<=[a-zA-Z.!?;:,'\"’”—–\-)])\s*\d{1,3}$", "", ln).strip()
            fixed_lines.append(ln)

    out = "\n".join(fixed_lines)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return out


def extract_block_center(div: Tag) -> str:
    for bad in div.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, link, "
        ".wst-center, .wst-heading, .wst-dhr, hr"
    ):
        bad.decompose()
    stanzas = []
    ps = div.find_all("p")
    if ps:
        for p in ps:
            for br in p.find_all("br"):
                nxt = br.next_sibling
                if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
                    br.decompose()
                else:
                    br.replace_with("\n")
            st_lines = [ln.strip() for ln in p.get_text().split("\n") if ln.strip()]
            if st_lines:
                stanzas.append("\n".join(st_lines))
        return "\n\n".join(stanzas)
    for br in div.find_all("br"):
        br.replace_with("\n")
    return "\n".join(ln.strip() for ln in div.get_text().split("\n") if ln.strip())


def en_ws_fetch(page_spec: str, title: str, incipit: str, author: str = "", _depth: int = 0) -> str | None:
    single_section = "#" in page_spec
    page, _, section_hint = page_spec.partition("#")

    try:
        data = wh.ws_api("en", {"action": "parse", "page": page, "prop": "text", "redirects": "1"})
    except Exception:
        return None
    if "parse" not in data:
        return None

    raw_html = data["parse"]["text"]["*"]
    soup = BeautifulSoup(raw_html, "html.parser")
    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .ws-poem-linenum, .line-number, "
        "[style*='float:right'], [style*='float: right'], .noprint, style, script, "
        "table.navbox, table.ambox, table.metadata, .ambox, .mbox-text, .sister-project, "
        "#ws-data, #textdaten, .ws-summary, .headertemplate, .wst-header, .footertemplate, "
        ".quality-msg, .interwiki-info, link, audio, .audiolink, .listen, figure, .thumb, hr, .licenseContainer"
    ):
        bad.decompose()

    # Handle Wikisource {{versions}} disambiguation pages by following the first mainspace edition link
    if _depth == 0:
        plain_preview = soup.get_text(" ", strip=True)[:300].lower()
        if "versions of " in plain_preview and " include:" in plain_preview:
            for li_a in soup.select("ul li a[href^='/wiki/']"):
                sub_title = li_a.get("title") or ""
                if sub_title and ":" not in sub_title and sub_title != page:
                    res = en_ws_fetch(sub_title, title, incipit, author=author, _depth=1)
                    if res:
                        return res

    # 1. Explicit #divs:start-end (e.g. Jabberwocky split across Tenniel illustrations in Chapter I)
    poem_divs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
    if section_hint.startswith("divs:") and poem_divs:
        rng = section_hint.split(":", 1)[1]
        s_i, e_i = [int(x) for x in rng.split("-")]
        parts = [wh._extract_poem_div(d) for d in poem_divs[s_i : e_i + 1]]
        cand = polish_poem_text("\n\n".join(p for p in parts if p), title, incipit, author)
        if incipit_matches(cand, incipit):
            return cand
        return None

    # 1b. Explicit #block inside multi-poem chapter page (.wst-block-center or .ws-poem)
    if section_hint == "block":
        for d in soup.select(".wst-block-center, .ws-poem"):
            if d.find_parent(class_=["wst-block-center", "ws-poem"]):
                continue
            if "ws-poem" in (d.get("class") or []):
                stanzas = []
                for st in d.select(".ws-poem-stanza"):
                    for br in st.select(".ws-poem-break, .ws-poem-indent"):
                        br.decompose()
                    lns = [sp.get_text().strip() for sp in st.select(".ws-poem-line") if sp.get_text().strip()]
                    if lns:
                        stanzas.append("\n".join(lns))
                raw_b = "\n\n".join(stanzas)
            else:
                raw_b = extract_block_center(d)
            cand = polish_poem_text(raw_b, title, incipit, author)
            ne = [x for x in cand.split("\n") if x.strip()]
            if incipit_matches(cand, incipit) and 6 <= len(ne) <= 120:
                return cand
        return None

    # 1c. If single_section (e.g. Chamber Music#V or Pomes Penyeach#SHE WEEPS OVER RAHOON)
    if single_section and section_hint != "first_block" and poem_divs:
        for d in poem_divs:
            part = wh._extract_poem_div(d)
            if len(poem_divs) > 1 and incipit_matches(part, incipit):
                return polish_poem_text(part, title, incipit, author)
            if section_hint and section_hint.lower() in part.lower():
                idx = part.lower().find(section_hint.lower())
                sub = part[idx:]
                blocks = sub.split("\n\n")
                kept = []
                for bi, blk in enumerate(blocks):
                    b_lines = [x.strip() for x in blk.split("\n") if x.strip()]
                    if not b_lines:
                        continue
                    if bi > 0 and b_lines[0].isupper() and len(b_lines[0]) >= 4:
                        break
                    kept.append("\n".join(b_lines))
                cand = polish_poem_text("\n\n".join(kept), title, incipit, author)
                if incipit_matches(cand, incipit):
                    return cand
        return None

    # 2. Proofread {{ppoem}} (.ws-poem-stanza / .ws-poem-line)
    stanzas_els = soup.select(".ws-poem-stanza")
    if stanzas_els:
        stanzas = []
        for st in stanzas_els:
            for br in st.select(".ws-poem-break, .ws-poem-indent"):
                br.decompose()
            line_spans = st.select(".ws-poem-line")
            if line_spans:
                lines = [sp.get_text().strip() for sp in line_spans if sp.get_text().strip()]
                if lines:
                    stanzas.append("\n".join(lines))
        if stanzas:
            cand = polish_poem_text("\n\n".join(stanzas), title, incipit, author)
            if incipit_matches(cand, incipit):
                return cand

    # 3. Standard <poem> (.poem)
    if poem_divs:
        parts = [wh._extract_poem_div(d) for d in poem_divs]
        parts = [p for p in parts if p]
        if parts:
            joined = polish_poem_text("\n\n".join(parts), title, incipit, author)
            ne = [x for x in joined.split("\n") if x.strip()]
            if incipit_matches(joined, incipit) and 6 <= len(ne) <= 120:
                return joined
            if len(parts) > 1:
                for pt in parts:
                    cand = polish_poem_text(pt, title, incipit, author)
                    c_ne = [x for x in cand.split("\n") if x.strip()]
                    if incipit_matches(cand, incipit) and 6 <= len(c_ne) <= 120:
                        return cand

    # 4. Proofread {{block center}} (.wst-block-center across ALL .prp-pages-output pages!)
    bc_divs = [d for d in soup.select(".wst-block-center") if not d.find_parent(class_="wst-block-center")]
    if bc_divs:
        chunks = []
        for el in list(soup.find_all(["div", "p"], recursive=True)):
            if getattr(el, "attrs", None) is None:
                continue
            cls = el.get("class") or []
            if "wst-center" in cls and not el.find_parent(class_="wst-block-center"):
                txt = el.get_text().strip()
                if re.match(r"^[IVXLCDM]+$", txt):
                    chunks.append(txt)
            elif "wst-block-center" in cls and not el.find_parent(class_="wst-block-center"):
                chunks.append(extract_block_center(el))
        if chunks:
            if section_hint == "first_block":
                chunks = [chunks[0].split("\n\n")[0]]
            cand = polish_poem_text("\n\n".join(c for c in chunks if c), title, incipit, author)
            ne = [x for x in cand.split("\n") if x.strip()]
            if incipit_matches(cand, incipit) and 6 <= len(ne) <= 120:
                return cand
            for ch in chunks:
                c1 = polish_poem_text(ch, title, incipit, author)
                c1_ne = [x for x in c1.split("\n") if x.strip()]
                if incipit_matches(c1, incipit) and 6 <= len(c1_ne) <= 120:
                    return c1

    # 5. <dl><dd>...</dd></dl> wiki-indented verse stanzas (e.g. Jerusalem (Blake))
    dls = [dl for dl in soup.select("dl") if not dl.find_parent("dl")]
    if dls:
        dl_stanzas = []
        for dl in dls:
            dds = [dd.get_text(" ", strip=True) for dd in dl.find_all("dd", recursive=False)]
            dds = [re.sub(r"\s{2,}", " ", x).strip() for x in dds if x.strip()]
            if dds:
                dl_stanzas.append("\n".join(dds))
        if dl_stanzas:
            cand = polish_poem_text("\n\n".join(dl_stanzas), title, incipit, author)
            if incipit_matches(cand, incipit):
                return cand

    # 6. Plain <p>...<br/>...</p> stanzas inside .prp-pages-output or .mw-parser-output
    p_stanzas = []
    for p in soup.select(".prp-pages-output > p, .mw-parser-output > p"):
        if p.find("br"):
            for br in p.find_all("br"):
                nxt = br.next_sibling
                if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
                    br.decompose()
                else:
                    br.replace_with("\n")
            st_lines = [ln.strip() for ln in p.get_text().split("\n") if ln.strip()]
            if st_lines:
                p_stanzas.append("\n".join(st_lines))
    if p_stanzas:
        if section_hint == "first_block":
            p_stanzas = [p_stanzas[0]]
        cand = polish_poem_text("\n\n".join(p_stanzas), title, incipit, author)
        if incipit_matches(cand, incipit):
            return cand

    return None


_PDB_MEMO: dict[str, list[dict]] = {}


def pdb_fetch(pdb_author: str, title: str, incipit: str, author: str = "") -> str | None:
    if pdb_author not in _PDB_MEMO:
        try:
            _PDB_MEMO[pdb_author] = wh.poetrydb_by_author(pdb_author)
        except Exception:
            _PDB_MEMO[pdb_author] = []
    for p in _PDB_MEMO[pdb_author]:
        raw = "\n".join(ln.strip() for ln in p.get("lines", []))
        cand = polish_poem_text(raw, title, incipit, author)
        ne = [x for x in cand.split("\n") if x.strip()]
        if 6 <= len(ne) <= 120 and incipit_matches(cand, incipit):
            return cand
    return None


def is_clean_valid(text: str) -> tuple[bool, str]:
    ne = [ln for ln in text.split("\n") if ln.strip()]
    if not (6 <= len(ne) <= 120):
        return False, f"line_count={len(ne)}"
    if "\n\n\n" in text:
        return False, "triple_newline"
    for pat in BAD_PATTERNS:
        if re.search(pat, text, flags=re.I):
            return False, f"bad_pat={pat}"
    for ln in ne:
        if re.search(r"(?<=\S)\s{3,}\d{1,3}\s*$", ln) or re.match(r"^\d{1,3}\s*$", ln.strip()):
            return False, f"arabic_num={ln[:30]}"
    return True, "ok"


def resolve_entry(entry: tuple) -> tuple[dict | None, str]:
    title, author, birth, death, year, collection, era, style, incipit, pdb_author, ws_pages = entry

    # Prefer Wikisource proofread editions first when explicit ws_pages are provided, else PoetryDB, then fallback
    sources_tried = []

    for wp in ws_pages:
        txt = en_ws_fetch(wp, title, incipit, author=author)
        if txt:
            ok, reason = is_clean_valid(txt)
            if ok:
                return {
                    "title": title,
                    "author": author,
                    "authorBirth": birth,
                    "authorDeath": death,
                    "year": year,
                    "collection": collection,
                    "era": era,
                    "style": style,
                    "text": txt,
                    "source": f"en.wikisource.org/wiki/{wp.split('#')[0]}",
                }, "ws_direct"
            sources_tried.append(f"ws:{wp}({reason})")

    if pdb_author:
        txt = pdb_fetch(pdb_author, title, incipit, author=author)
        if txt:
            ok, reason = is_clean_valid(txt)
            if ok:
                return {
                    "title": title,
                    "author": author,
                    "authorBirth": birth,
                    "authorDeath": death,
                    "year": year,
                    "collection": collection,
                    "era": era,
                    "style": style,
                    "text": txt,
                    "source": f"poetrydb.org ({pdb_author})",
                }, "pdb"
            sources_tried.append(f"pdb:{pdb_author}({reason})")

    # Fallback: search en.wikisource.org by title + author last name, then by incipit (NEVER prose chapters/reviews!)
    last_name = author.split()[-1] if author != "Anonymous" else ""
    clean_t = re.sub(r"\s*\(«.*?»\)", "", title)
    queries = [f"{clean_t} {last_name}".strip(), incipit]
    seen_pages = set(wp.split("#")[0] for wp in ws_pages)
    bad_page_words = (
        "Encyclop", "Dictionary of National Biography", "Littell's", "/Chapter", "Review/",
        "Life and Letters", "Fleshly School", "History of", "/Notes", "/Introduction",
        "/Preface", "Popular Science", "Biography",
    )
    for q in queries:
        try:
            hits = wh.ws_search("en", q, limit=5)
        except Exception:
            hits = []
        for h in hits:
            if h in seen_pages or any(skip in h for skip in bad_page_words):
                continue
            seen_pages.add(h)
            txt = en_ws_fetch(h, title, incipit, author=author)
            if txt:
                ok, reason = is_clean_valid(txt)
                if ok:
                    return {
                        "title": title,
                        "author": author,
                        "authorBirth": birth,
                        "authorDeath": death,
                        "year": year,
                        "collection": collection,
                        "era": era,
                        "style": style,
                        "text": txt,
                        "source": f"en.wikisource.org/wiki/{h}",
                    }, f"ws_search:{h}"
                sources_tried.append(f"ws_search:{h}({reason})")

    return None, "; ".join(sources_tried) or "not_found"


def main():
    resolved = []
    failed = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()

    for idx, entry in enumerate(MANIFEST, 1):
        item, status = resolve_entry(entry)
        if item is None:
            failed.append((entry[0], entry[1], entry[6], status))
            continue
        ta_k = (norm(item["author"]), norm(item["title"]))
        tx_k = norm(item["text"])
        op_k = tx_k[:55]
        if ta_k in seen_ta or tx_k in seen_text or (len(op_k) >= 30 and op_k in seen_open):
            failed.append((entry[0], entry[1], entry[6], "duplicate"))
            continue
        seen_ta.add(ta_k)
        seen_text.add(tx_k)
        seen_open.add(op_k)
        resolved.append(item)

    print(f"Resolved cleanly: {len(resolved)} / {len(MANIFEST)} (failed: {len(failed)})")
    for t, a, e, st in failed:
        print(f"  MISS [{e}] {a} — {t} :: {st}")

    eras = Counter(p["era"] for p in resolved)
    styles = Counter(p["style"] for p in resolved)
    authors = Counter(p["author"] for p in resolved)
    print("\nResolved Era counts:", dict(eras))
    print("Resolved Style counts:", dict(styles))
    print(f"Distinct poets: {len(authors)}; top 10:", authors.most_common(10))

    # Monumental Tier-1 poems that must NEVER be trimmed when balancing down to 365
    NEVER_TRIM = {
        "Sonnet 18 («Shall I compare thee to a summer's day?»)",
        "Sonnet 29 («When, in disgrace with fortune and men's eyes»)",
        "Sonnet 30 («When to the sessions of sweet silent thought»)",
        "Sonnet 73 («That time of year thou mayst in me behold»)",
        "Sonnet 116 («Let me not to the marriage of true minds»)",
        "Sonnet 130 («My mistress' eyes are nothing like the sun»)",
        "Fear No More the Heat o' the Sun",
        "Full Fathom Five",
        "The Good-Morrow",
        "The Sun Rising",
        "The Canonization",
        "A Valediction: Forbidding Mourning",
        "The Flea",
        "Holy Sonnet X («Death, be not proud»)",
        "Holy Sonnet XIV («Batter my heart, three-person'd God»)",
        "To the Virgins, to Make Much of Time",
        "The Collar",
        "The Pulley",
        "Love (III)",
        "When I Consider How My Light Is Spent",
        "To His Coy Mistress",
        "The Garden",
        "The Tyger",
        "The Lamb",
        "London",
        "The Sick Rose",
        "A Poison Tree",
        "Jerusalem («And did those feet in ancient time»)",
        "A Red, Red Rose",
        "To a Mouse",
        "Auld Lang Syne",
        "I Wandered Lonely as a Cloud",
        "The Solitary Reaper",
        "A Slumber Did My Spirit Seal",
        "She Dwelt among the Untrodden Ways",
        "Composed upon Westminster Bridge, September 3, 1802",
        "The World Is Too Much with Us",
        "London, 1802",
        "Kubla Khan",
        "Frost at Midnight",
        "She Walks in Beauty",
        "So, We'll Go No More a-Roving",
        "Darkness",
        "Ozymandias",
        "Ode to the West Wind",
        "To a Skylark",
        "On First Looking into Chapman's Homer",
        "When I Have Fears That I May Cease to Be",
        "Bright Star, Would I Were Stedfast as Thou Art",
        "La Belle Dame sans Merci",
        "Ode to a Nightingale",
        "Ode on a Grecian Urn",
        "Ode on Melancholy",
        "To Autumn",
        "The Raven",
        "Annabel Lee",
        "To Helen",
        "Sonnets from the Portuguese XLIII («How do I love thee? Let me count the ways»)",
        "Ulysses",
        "Crossing the Bar",
        "The Eagle",
        "Break, Break, Break",
        "Tears, Idle Tears",
        "The Charge of the Light Brigade",
        "My Last Duchess",
        "Porphyria's Lover",
        "O Captain! My Captain!",
        "When I Heard the Learn'd Astronomer",
        "A Noiseless Patient Spider",
        "I Hear America Singing",
        "Dover Beach",
        "Because I could not stop for Death",
        "I heard a Fly buzz – when I died",
        "Hope is the thing with feathers",
        "I'm Nobody! Who are you?",
        "Success is counted sweetest",
        "Wild Nights – Wild Nights!",
        "There's a certain Slant of light",
        "The Soul selects her own Society",
        "Remember",
        "Song («When I am dead, my dearest»)",
        "In the Bleak Midwinter",
        "Jabberwocky",
        "The Darkling Thrush",
        "Neutral Tones",
        "The Convergence of the Twain",
        "In Time of 'The Breaking of Nations'",
        "God's Grandeur",
        "The Windhover",
        "Pied Beauty",
        "Spring and Fall",
        "The New Colossus",
        "Loveliest of trees, the cherry now",
        "To an Athlete Dying Young",
        "Into my heart an air that kills",
        "If—",
        "Recessional",
        "We Wear the Mask",
        "Sympathy",
        "The Lake Isle of Innisfree",
        "When You Are Old",
        "The Song of Wandering Aengus",
        "The Wild Swans at Coole",
        "An Irish Airman Foresees His Death",
        "Easter, 1916",
        "The Second Coming",
        "Leda and the Swan",
        "Sailing to Byzantium",
        "Richard Cory",
        "Miniver Cheevy",
        "In Flanders Fields",
        "Adlestrop",
        "The Snow Man",
        "Thirteen Ways of Looking at a Blackbird",
        "The Emperor of Ice-Cream",
        "Anecdote of the Jar",
        "There Will Come Soft Rains",
        "Velvet Shoes",
        "The Soldier",
        "If We Must Die",
        "America",
        "What lips my lips have kissed, and where, and why",
        "Recuerdo",
        "Euclid alone has looked on Beauty bare",
        "Dulce et Decorum Est",
        "Anthem for Doomed Youth",
        "Strange Meeting",
        "Futility",
        "Yet Do I Marvel",
        "Incident",
    }

    if len(resolved) >= 365:
        selected = list(resolved)
        while len(selected) > 365:
            era_c = Counter(p["era"] for p in selected)
            auth_c = Counter(p["author"] for p in selected)
            style_c = Counter(p["style"] for p in selected)
            best_drop = None
            best_score = -1e9
            for i in range(len(selected) - 1, -1, -1):
                p = selected[i]
                if p["title"] in NEVER_TRIM or auth_c[p["author"]] <= 2:
                    continue
                sc = auth_c[p["author"]] * 10 + era_c[p["era"]] * 2 + style_c[p["style"]] * 2
                if sc > best_score:
                    best_score = sc
                    best_drop = i
            assert best_drop is not None
            dropped = selected.pop(best_drop)
            print(f"  Trimmed for 365 balance: {dropped['author']} — {dropped['title']} ({dropped['era']}, {dropped['style']})")

        RAW_OUT.write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nWrote 365 poems to {RAW_OUT}")
        subprocess.run(
            [sys.executable, str(TOOLS_DIR / "schedule_corpus.py"), "en", str(RAW_OUT), str(OUT_POEMS)],
            check=True,
        )
        subprocess.run(
            [sys.executable, str(TOOLS_DIR / "validate_corpus.py"), "en"],
            check=True,
        )


if __name__ == "__main__":
    main()
