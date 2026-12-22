#!/usr/bin/env python3
"""
Proofread source extractors and uniform philological normaliser for the English (`en`) anthology.
Uses ONLY `wikisource_helper._cached_get` for all network/cache I/O (`poetrydb.org` is 100% banned).
"""

import re
import sys
import unicodedata
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import wikisource_helper as wh

_PG_CACHE: dict[int, str] = {}
_OBEV_INDEX: dict[int, str] | None = None
_PALGRAVE_INDEX: dict[int, str] | None = None
_SHAK1041_INDEX: dict[str, str] | None = None
_BLAKE1934_INDEX: dict[tuple[str, str], str] | None = None
_DICKINSON_LIST: list[str] | None = None


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("æ", "ae").replace("œ", "oe")
    return re.sub(r"[\W_]+", "", s)


def get_pg_text(gid: int) -> str:
    if gid not in _PG_CACHE:
        url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
        raw = wh._cached_get(url)
        _PG_CACHE[gid] = raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return _PG_CACHE[gid]


def _is_heading_or_marker(s: str) -> bool:
    if not s:
        return True
    if re.match(r"^[IVXLCDM]+\.?$", s) or re.match(r"^\[Illustration.*\]$", s, re.I):
        return True
    s_clean = s.strip("_* \t")
    letters = re.sub(r"[^A-Za-zÀ-ÖØ-öø-ÿ]", "", s_clean)
    if len(letters) >= 3 and letters.isupper():
        return True
    return False


def _preserve_block_indentation(lines: list[str]) -> str:
    """Normalise base left margin to 0 spaces and convert extra 2+ space indents to em-spaces (\\u2003)."""
    # Compute base indentation from non-empty verse lines (excluding centered/column-0 ALL-CAPS headings)
    indents = []
    expanded = [ln.replace("\t", "    ").replace("\u00a0", " ") for ln in lines]
    for ln in expanded:
        s = ln.strip()
        if _is_heading_or_marker(s):
            continue
        lead = len(ln) - len(ln.lstrip(" "))
        indents.append(lead)
    if not indents:
        return "\n".join(ln.strip() for ln in expanded).strip("\n\r ")
    # Base margin is the minimum common indent across verse lines
    min_ind = min(indents)
    out = []
    for ln in expanded:
        r = ln.rstrip()
        s = r.strip()
        if not s:
            out.append("")
            continue
        if _is_heading_or_marker(s):
            out.append(s)
            continue
        # If line already starts with \u2003 (from HTML extractor), keep it
        if r.lstrip(" ").startswith("\u2003"):
            s_em = r.lstrip(" ")
            em_cnt = len(s_em) - len(s_em.lstrip("\u2003"))
            out.append(("\u2003" * min(4, em_cnt)) + s_em.lstrip("\u2003").strip())
            continue
        lead = max(0, (len(r) - len(r.lstrip(" "))) - min_ind)
        extra = min(4, lead // 2) if lead >= 2 else 0
        out.append(("\u2003" * extra) + s)
    return "\n".join(out)


def _load_obev() -> dict[int, str]:
    global _OBEV_INDEX
    if _OBEV_INDEX is not None:
        return _OBEV_INDEX
    txt = get_pg_text(66619)
    start = txt.find("\n_1._")
    end = txt.find("*** END OF THE PROJECT GUTENBERG")
    body = txt[start:end]
    matches = list(re.finditer(r"(?m)^_(\d+)\._\s*([^\n]+(?:\n\s*_[^\n]+)*)\n", body))
    idx: dict[int, str] = {}
    for i, m in enumerate(matches):
        num = int(m.group(1))
        seg_start = m.end()
        seg_end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[seg_start:seg_end]
        lines = [ln for ln in chunk.split("\n") if not ("]" in ln and "[" not in ln)]
        # Strip leading blank lines and date header like "c. 1500" or "1593"
        while lines and not lines[0].strip():
            lines.pop(0)
        if lines and re.match(r"^(?:c\.\s*)?\d{4}(?:[–-]\d+)?\??$", lines[0].strip()):
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
        # Strip trailing next-author blocks (ALL-CAPS name + birth-death date), section headings, and OBEV gloss lines
        while True:
            while lines and not lines[-1].strip():
                lines.pop()
            if not lines:
                break
            last = lines[-1].strip()
            if (
                re.match(
                    r"^(?:[?c.d\s]*\d{4}\??(?:\s*[-–—]\s*[?c.d\s]*\d{2,4}\??)?|\d{1,2}(?:st|nd|rd|th)\s+Cent\.|ANONYMOUS)$",
                    last,
                )
            ):
                lines.pop()
                while lines and not lines[-1].strip():
                    lines.pop()
                if lines and lines[-1].strip().isupper() and len(lines[-1].strip()) >= 3:
                    lines.pop()
                continue
            # Trailing sub-collection italic header for next numbered lyric (e.g. `_Fairy Land_`)
            if re.match(r"^_[A-Z][^_]+_$", last) and len(lines) >= 3 and not lines[-2].strip():
                lines.pop()
                continue
            break
        idx[num] = _preserve_block_indentation(lines)
    _OBEV_INDEX = idx
    return idx


def _load_palgrave() -> dict[int, str]:
    global _PALGRAVE_INDEX
    if _PALGRAVE_INDEX is not None:
        return _PALGRAVE_INDEX
    txt = get_pg_text(19221)
    start = txt.find("     1. SPRING.")
    end = txt.find("\nSUMMARY OF BOOK")
    if end < start:
        end = txt.find("*** END OF THE PROJECT GUTENBERG")
    body = txt[start:end]
    matches = list(re.finditer(r"(?m)^     (\d+)\.\s+([^\n]+)\n", body))
    idx: dict[int, str] = {}
    for i, m in enumerate(matches):
        num = int(m.group(1))
        seg_start = m.end()
        seg_end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        seg_text = re.sub(r"\[Published [^\]]+\]", "", body[seg_start:seg_end], flags=re.S)
        lines = seg_text.split("\n")
        while lines and not lines[0].strip():
            lines.pop(0)
        while True:
            while lines and not lines[-1].strip():
                lines.pop()
            if not lines:
                break
            last = lines[-1].strip()
            if re.match(r"^BOOK\s+(?:FIRST|SECOND|THIRD|FOURTH)\.?$", last):
                lines.pop()
                continue
            # Trailing author signature in ALL CAPS like "W. SHAKESPEARE." or "ANON." or "T. GRAY."
            if last.isupper() and len(last) <= 35 and not last.endswith(("!", "?")):
                lines.pop()
                continue
            break
        idx[num] = _preserve_block_indentation(lines)
    _PALGRAVE_INDEX = idx
    return idx


def _load_shak1041() -> dict[str, str]:
    global _SHAK1041_INDEX
    if _SHAK1041_INDEX is not None:
        return _SHAK1041_INDEX
    txt = get_pg_text(1041)
    start = txt.find("\nI\n")
    end = txt.find("*** END OF THE PROJECT GUTENBERG")
    body = txt[start:end]
    matches = list(re.finditer(r"(?m)^([IVXLCDM]+)\s*$", body))
    idx: dict[str, str] = {}
    for i, m in enumerate(matches):
        rom = m.group(1)
        seg_start = m.end()
        seg_end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        lines = [ln for ln in body[seg_start:seg_end].split("\n") if ln.strip()]
        idx[rom] = _preserve_block_indentation(lines)
    _SHAK1041_INDEX = idx
    return idx


def _load_blake1934() -> dict[tuple[str, str], str]:
    global _BLAKE1934_INDEX
    if _BLAKE1934_INDEX is not None:
        return _BLAKE1934_INDEX
    txt = get_pg_text(1934)
    start = txt.rfind("\nSONGS OF INNOCENCE\n")
    end = txt.find("*** END OF THE PROJECT GUTENBERG")
    body = txt[start:end]
    sec_exp = body.rfind("\nSONGS OF EXPERIENCE\n")
    idx: dict[tuple[str, str], str] = {}
    for sec_name, chunk in [("INNOCENCE", body[:sec_exp]), ("EXPERIENCE", body[sec_exp:])]:
        chunk = re.sub(r"^\s*SONGS OF (?:INNOCENCE|EXPERIENCE)\s*", "", chunk)
        blocks = re.split(r"\n{4,}", chunk.strip())
        for blk in blocks:
            b = blk.strip("\n")
            if not b.strip():
                continue
            m_head = re.match(r"^([A-Z][A-Z ’'\-!?.,]+)\n{2,3}(.+)$", b, flags=re.S)
            if m_head:
                t_raw, p_raw = m_head.group(1).strip(), m_head.group(2).strip("\n")
                stanzas = [
                    _preserve_block_indentation(st.split("\n"))
                    for st in re.split(r"\n{2,}", p_raw)
                    if st.strip()
                ]
                idx[(sec_name, norm(t_raw))] = "\n\n".join(stanzas)
    _BLAKE1934_INDEX = idx
    return idx


def _load_dickinson12242() -> list[str]:
    global _DICKINSON_LIST
    if _DICKINSON_LIST is not None:
        return _DICKINSON_LIST
    txt = get_pg_text(12242)
    start = txt.find("I. LIFE.")
    end = txt.find("*** END OF THE PROJECT GUTENBERG")
    body = txt[start:end]
    matches = list(re.finditer(r"(?m)^[IVXLCDM]+\.\s*$", body))
    poems = []
    for i, m in enumerate(matches):
        seg_start = m.end()
        seg_end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        seg_text = re.sub(r"\[Published [^\]]+\]", "", body[seg_start:seg_end], flags=re.S)
        lines = seg_text.split("\n")
        while lines and not lines[0].strip():
            lines.pop(0)
        # Skip optional ALL-CAPS editorial title line (e.g. "THE CHARIOT.")
        if lines and lines[0].strip().isupper() and len(lines) >= 3 and not lines[1].strip():
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
        # Trim trailing series/section headers or skip inline editorial notes
        cleaned = []
        for ln in lines:
            s = ln.strip()
            if s.startswith(("[Published ", "Published in ")):
                continue
            if (
                re.match(r"^(?:POEMS|SECOND SERIES|THIRD SERIES|PREFACE|[IVX]+\.\s+[A-Z\s&]+\.?)$", s)
                or s.startswith("Edited by")
            ):
                break
            cleaned.append(ln)
        while cleaned and not cleaned[-1].strip():
            cleaned.pop()
        if cleaned:
            poems.append(_preserve_block_indentation(cleaned))
    _DICKINSON_LIST = poems
    return poems


def extract_pg_slice(gid: int, start_sub: str, end_sub: str, occurrence: int = 0) -> str | None:
    """Slice a complete poem from Project Gutenberg `#gid` starting at the line matching `start_sub`
    and ending at the first subsequent line matching `end_sub` (normalized alphanumeric match,
    automatically skipping TOC entries where `end_sub` does not follow within 220 lines)."""
    txt = get_pg_text(gid)
    lines = txt.split("\n")
    s_norm = norm(start_sub)
    exact_end = end_sub.startswith("=")
    e_norm = norm(end_sub[1:] if exact_end else end_sub)
    norm_lines = [norm(ln) for ln in lines]
    hits = [i for i, nl in enumerate(norm_lines) if s_norm and s_norm in nl]
    if not hits:
        return None

    candidate_ranges: list[tuple[int, int]] = []
    for s_idx in hits:
        for j in range(s_idx + 1, min(len(lines), s_idx + 240)):
            matched = (norm_lines[j] == e_norm) if exact_end else (e_norm in norm_lines[j])
            if matched:
                candidate_ranges.append((s_idx, j - 1 if exact_end else j))
                break
    if not candidate_ranges:
        return None

    s_idx, e_idx = candidate_ranges[occurrence - 1] if (occurrence >= 1 and occurrence <= len(candidate_ranges)) else candidate_ranges[0]
    sliced = lines[s_idx : e_idx + 1]
    cleaned = []
    for ln in sliced:
        s = ln.strip()
        if re.match(r"^\[(?:p\.?\s*)?\d+\]$", s) or re.match(r"^Page\s+\d+$", s, re.I):
            continue
        ln_c = re.sub(r"(?<=\S)\s{3,}\[?\d{1,3}\]?\s*$", "", ln)
        cleaned.append(ln_c)
    raw = _preserve_block_indentation(cleaned)
    raw = re.sub(r"\n{3,}", "\n\n", raw)
    return raw


def _trim_pre_incipit_epigraph(text: str, incipit: str) -> str:
    """If an anthology page places an editorial quote/epigraph paragraph before the poem's opening line,
    drop leading paragraph(s) that precede the paragraph matching `incipit`."""
    inc_n = norm(incipit)[:16]
    if not inc_n:
        return text
    blocks = [b for b in text.split("\n\n") if b.strip()]
    if len(blocks) >= 2 and inc_n not in norm(blocks[0][:300]):
        for idx_b in range(1, len(blocks)):
            if inc_n in norm(blocks[idx_b][:300]):
                return "\n\n".join(blocks[idx_b:])
    return text


def extract_ws_page(page_spec: str, title: str, incipit: str, _depth: int = 0) -> tuple[str | None, str]:
    """Extract verse from an `en.wikisource.org` page via cached parse API, returning `(text, canonical_title)`."""
    page, _, hint = page_spec.partition("#")
    try:
        data = wh.ws_api("en", {"action": "parse", "page": page, "prop": "text", "redirects": "1"})
    except Exception:
        return None, ""
    if "parse" not in data:
        return None, ""
    canonical_title = data["parse"].get("title") or page
    raw_html = data["parse"]["text"]["*"]
    soup = BeautifulSoup(raw_html, "html.parser")
    hdr_preview = " ".join(h.get_text(" ", strip=True) for h in soup.select(".wst-header, #headerContainer")).lower()
    is_hdr_disambig = ("versions of " in hdr_preview) or ("works entitled " in hdr_preview)
    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .ws-poem-linenum, .line-number, "
        "[style*='float:right'], [style*='float: right'], .noprint, style, script, "
        "table.navbox, table.ambox, table.metadata, .ambox, .mbox-text, .sister-project, "
        "#ws-data, #textdaten, .ws-summary, .headertemplate, .wst-header, .footertemplate, "
        ".quality-msg, .interwiki-info, link, audio, .audiolink, .listen, figure, .thumb, hr, .licenseContainer"
    ):
        bad.decompose()

    if _depth < 2:
        plain_preview = soup.get_text(" ", strip=True)[:280].lower()
        if (
            is_hdr_disambig
            or ("versions of " in plain_preview and " include:" in plain_preview)
            or "may refer to:" in plain_preview
        ):
            for li_a in soup.select("ul li a[href^='/wiki/']"):
                sub_title = li_a.get("title") or ""
                if sub_title and ":" not in sub_title and sub_title != page and "draft" not in sub_title.lower() and "maud" not in sub_title.lower():
                    res_txt, res_title = extract_ws_page(sub_title, title, incipit, _depth=_depth + 1)
                    if res_txt:
                        return res_txt, res_title

    poem_divs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
    if hint.startswith("divs:") and poem_divs:
        s_i, e_i = [int(x) for x in hint.split(":", 1)[1].split("-")]
        parts = [wh._extract_poem_div(d) for d in poem_divs[s_i : e_i + 1]]
        joined_h = _trim_pre_incipit_epigraph("\n\n".join(p for p in parts if p), incipit)
        return (joined_h, canonical_title) if joined_h else (None, "")

    if hint == "block":
        for d in soup.select(".wst-block-center, .ws-poem"):
            if d.find_parent(class_=["wst-block-center", "ws-poem"]):
                continue
            cand = _trim_pre_incipit_epigraph(_extract_ws_block(d), incipit)
            if norm(incipit)[:18] in norm(cand[:400]):
                return cand, canonical_title

    stanzas_els = soup.select(".ws-poem-stanza")
    if stanzas_els:
        stanzas = []
        for st in stanzas_els:
            for br in st.select(".ws-poem-break, .ws-poem-indent"):
                br.decompose()
            line_spans = st.select(".ws-poem-line")
            if line_spans:
                lines = []
                for sp in line_spans:
                    txt_l = sp.get_text().rstrip()
                    if txt_l.strip():
                        m_ind = re.search(r"(?:margin-left|padding-left|text-indent)\s*:\s*([0-9.]+)\s*em", (sp.get("style") or "").lower())
                        em = ("\u2003" * min(4, max(1, round(float(m_ind.group(1)) / 1.5)))) if (m_ind and float(m_ind.group(1)) >= 0.8) else ""
                        lines.append(em + txt_l.strip())
                if lines:
                    stanzas.append("\n".join(lines))
        if stanzas:
            cand = _trim_pre_incipit_epigraph("\n\n".join(stanzas), incipit)
            if norm(incipit)[:16] in norm(cand[:500]):
                return cand, canonical_title

    if poem_divs:
        parts = [wh._extract_poem_div(d) for d in poem_divs]
        parts = [p for p in parts if p]
        if len(parts) > 1:
            for pt in parts:
                if norm(incipit)[:18] in norm(pt[:400]) and len([x for x in pt.splitlines() if x.strip()]) >= 6:
                    # Only return single part if joined has unrelated extra blocks before incipit
                    if norm(incipit)[:18] not in norm(parts[0][:400]):
                        return pt, canonical_title
        if parts:
            joined = _trim_pre_incipit_epigraph("\n\n".join(parts), incipit)
            if norm(incipit)[:16] in norm(joined[:600]):
                return joined, canonical_title

    bc_divs = [d for d in soup.select(".wst-block-center") if not d.find_parent(class_="wst-block-center")]
    if bc_divs:
        chunks = [_extract_ws_block(d) for d in bc_divs]
        joined = _trim_pre_incipit_epigraph("\n\n".join(c for c in chunks if c), incipit)
        if norm(incipit)[:16] in norm(joined[:600]):
            return joined, canonical_title
        for ch in chunks:
            ch_t = _trim_pre_incipit_epigraph(ch, incipit)
            if norm(incipit)[:16] in norm(ch_t[:400]):
                return ch_t, canonical_title

    dls = [dl for dl in soup.select("dl") if not dl.find_parent("dl")]
    if dls:
        dl_stanzas = []
        for dl in dls:
            dds = [re.sub(r"\s{2,}", " ", dd.get_text(" ", strip=True)).strip() for dd in dl.find_all("dd", recursive=False)]
            dds = [x for x in dds if x]
            if dds:
                dl_stanzas.append("\n".join(dds))
        if dl_stanzas:
            joined = _trim_pre_incipit_epigraph("\n\n".join(dl_stanzas), incipit)
            if norm(incipit)[:16] in norm(joined[:500]):
                return joined, canonical_title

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
        joined = _trim_pre_incipit_epigraph("\n\n".join(p_stanzas), incipit)
        if norm(incipit)[:16] in norm(joined[:600]):
            return joined, canonical_title

    return None, ""


def _extract_ws_block(div: Tag) -> str:
    for bad in div.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, link, "
        ".wst-center, .wst-heading, .wst-dhr, hr"
    ):
        bad.decompose()
    ps = div.find_all("p")
    if ps:
        stanzas = []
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


def fetch_from_spec(spec: str, title: str, incipit: str) -> tuple[str | None, str]:
    """Resolve a source spec into `(raw_text, https_source_url)`."""
    if spec.startswith("obev:"):
        num = int(spec.split(":", 1)[1])
        txt = _load_obev().get(num)
        if txt and "* * *" not in txt and "*   *" not in txt:
            return txt, "https://www.gutenberg.org/ebooks/66619"
        return None, ""

    if spec.startswith("palgrave:"):
        num = int(spec.split(":", 1)[1])
        txt = _load_palgrave().get(num)
        if txt and "* * *" not in txt:
            return txt, "https://www.gutenberg.org/ebooks/19221"
        return None, ""

    if spec.startswith("shak1041:"):
        rom = spec.split(":", 1)[1]
        txt = _load_shak1041().get(rom)
        return (txt, "https://www.gutenberg.org/ebooks/1041") if txt else (None, "")

    if spec.startswith("blake1934:"):
        _, sec, btitle = spec.split(":", 2)
        txt = _load_blake1934().get((sec.upper(), norm(btitle)))
        return (txt, "https://www.gutenberg.org/ebooks/1934") if txt else (None, "")

    if spec.startswith("dickinson12242:"):
        inc = norm(spec.split(":", 1)[1])
        for p in _load_dickinson12242():
            if inc in norm(p[:250]):
                return p, "https://www.gutenberg.org/ebooks/12242"
        return None, ""

    if spec.startswith("pg:"):
        parts = spec.split(":", 4)
        gid = int(parts[1])
        start_sub = parts[2]
        end_sub = parts[3]
        occ = int(parts[4]) if len(parts) >= 5 else 1
        txt = extract_pg_slice(gid, start_sub, end_sub, occ)
        return (txt, f"https://www.gutenberg.org/ebooks/{gid}") if txt else (None, "")

    if spec.startswith("ws:"):
        page_spec = spec.split(":", 1)[1]
        txt, canonical_title = extract_ws_page(page_spec, title, incipit)
        if not txt or not canonical_title:
            return None, ""
        page_only = canonical_title.replace(" ", "_")
        url = "https://en.wikisource.org/wiki/" + urllib.parse.quote(page_only, safe="/:_(),'-")
        return txt, url

    raise ValueError(f"Unknown source spec: {spec}")
