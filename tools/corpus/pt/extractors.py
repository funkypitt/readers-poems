#!/usr/bin/env python3
"""Verbatim text extractors and cleaners for pt.wikisource.org and Project Gutenberg."""

import html
import re
import sys
from pathlib import Path

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(TOOLS_DIR / "corpus" / "pt"))

import wikisource_helper as ws
import pt_ws


def clean_wikitext_block(block: str) -> str:
    """Clean multiline MediaWiki templates (like {{âncora|id|text}} and {{d|epigraph}}) before line-by-line cleaning."""
    block = re.sub(r"<!--.*?-->", "", block, flags=re.DOTALL)
    block = re.sub(r"<ref[^>]*>.*?</ref>", "", block, flags=re.DOTALL | re.IGNORECASE)
    block = re.sub(r"<ref[^/>]*/\s*>", "", block, flags=re.IGNORECASE)
    for _ in range(4):
        block = re.sub(
            r"\{\{(?:âncora|ancora)\|[^|{}]+\|([^{}]*)\}\}",
            r"\1",
            block,
            flags=re.DOTALL | re.IGNORECASE,
        )
        block = re.sub(
            r"\{\{(?:c|sc|sb|versaleta|direita|esquerda|menor|maior)\|([^{}|]*)\}\}",
            r"\1",
            block,
            flags=re.DOTALL | re.IGNORECASE,
        )
        # Strip multiline {{d|...}} epigraph blocks (e.g. Musset/Shakespeare epigraphs on Castro Alves / Gonçalves Dias)
        block = re.sub(
            r"\{\{d\|[^{}]*\}\}",
            "",
            block,
            flags=re.DOTALL | re.IGNORECASE,
        )
    return block


def clean_wikitext_inline(line: str) -> str:
    """Clean MediaWiki inline markup from a verse line without altering poem wording."""
    line = re.sub(r"<!--.*?-->", "", line)
    line = re.sub(r"<ref[^>]*>.*?</ref>", "", line, flags=re.DOTALL | re.IGNORECASE)
    line = re.sub(r"<ref[^/>]*/\s*>", "", line, flags=re.IGNORECASE)
    line = re.sub(r"</?(?:small|big|center|span|font|i|b|u|s|em|strong)(?:\s[^>]*)?>", "", line, flags=re.IGNORECASE)
    # Replace piped links [[target|label]] -> label, plain links [[label]] -> label
    line = re.sub(r"\[\[(?:[^|\]]+\|)?([^\]]+)\]\]", r"\1", line)
    # Inline templates like {{esp|...}} or {{c|...}} or {{sc|...}} or {{versaleta|...}}
    for _ in range(3):
        line = re.sub(r"\{\{(?:c|sc|versaleta|direita|esquerda|menor|maior)\|([^{}|]*)\}\}", r"\1", line, flags=re.IGNORECASE)
        line = re.sub(r"\{\{esp(?:\|[^{}]*)?\}\}", " ", line, flags=re.IGNORECASE)
        line = re.sub(r"\{\{travessão\}\}", "—", line, flags=re.IGNORECASE)
    # Strip remaining stray templates if any
    line = re.sub(r"\{\{[^{}]*\}\}", "", line)
    # Strip bold/italic apostrophes (''' or '')
    line = re.sub(r"'{2,3}", "", line)
    line = html.unescape(line)
    line = line.replace("\u00a0", " ").replace("\u2060", "")
    # Remove margin verse numbers
    line = re.sub(r"\s+\[\d+\]\s*$", "", line)
    line = re.sub(r"(?<=\S)\s{3,}\d{1,3}\s*$", "", line)
    return line.rstrip()


def _strip_heading_only(text: str, title: str) -> str:
    """
    Strip a repeated title heading on line 1 ONLY when line 1 is genuinely a standalone title heading
    (e.g. 'Soneto', 'NATAL', 'A QUEDA'), NEVER when title contains a parenthesized incipit '(«…»)'
    matching line 1 or when line 1 is the opening verse of the poem.
    """
    if not title or not text.strip():
        return text
    lines = text.split("\n")
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx >= len(lines):
        return text
    first = lines[idx].strip()

    def _norm(s: str) -> str:
        import unicodedata
        s = unicodedata.normalize("NFD", s).lower()
        s = "".join(c for c in s if unicodedata.category(c) != "Mn")
        return re.sub(r"[^a-z0-9]+", "", s)

    # 1. If title has a parenthesized incipit («...») and line 1 matches the incipit, NEVER strip line 1!
    m_inc = re.search(r"\(«([^»]+)»\)", title)
    if m_inc:
        inc_n = _norm(m_inc.group(1))
        first_n = _norm(first)
        if inc_n and (first_n == inc_n or first_n.startswith(inc_n[:18])):
            return text

    # 2. Only compare against the base title BEFORE any parenthesized («incipit»)
    base_title = title.split("(«")[0].strip()
    base_n = _norm(base_title)
    first_n = _norm(first)
    if not base_n or first_n != base_n:
        return text

    # 3. Guard untitled poems whose title IS the opening verse line:
    #    Only strip if line 1 is ALL-CAPS or a short heading (<= 4 words without verse-ending punctuation)
    #    followed by a blank line.
    has_blank_after = idx + 1 < len(lines) and not lines[idx + 1].strip()
    is_all_caps = any(c.isalpha() for c in first) and first == first.upper()
    if is_all_caps or (has_blank_after and len(base_title.split()) <= 4 and not first.endswith((".", ",", ";", ":", "!", "?", "…"))):
        rest = lines[idx + 1 :]
        while rest and not rest[0].strip():
            rest.pop(0)
        return "\n".join(rest)
    return text


def postclean_verse_block(text: str, title: str = "") -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Remove long-s ligatures if any slipped in
    text = text.replace("ſ", "s").replace("ﬅ", "st")
    lines = [ln.rstrip() for ln in text.split("\n")]

    # Strip leading empty lines and leading bare Roman/Arabic numbering or repeated title
    while lines and not lines[0].strip():
        lines.pop(0)
    while len(lines) >= 2 and re.match(
        r"^(?:\d{1,3}\.?|[IVXLCDM]{1,7}\.?|Soneto\s+[IVXLCDM\d]+\.?|Lira\s+[IVXLCDM\d]+\.?)$",
        lines[0].strip(),
        flags=re.IGNORECASE,
    ):
        lines.pop(0)
        while lines and not lines[0].strip():
            lines.pop(0)

    # Strip trailing empty lines, standalone date/place footers (e.g. "Porto, 1886.", "1914", "Lisboa, 12-6-1914")
    while lines and not lines[-1].strip():
        lines.pop()
    for _ in range(2):
        if lines and re.match(
            r"^(?:[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\w\s\-áéíóúâêôãõç]+[,—–\-]+\s*)?[‹<\[\(]?(?:\d{1,2}[\-/\.][\dA-Za-zç\.]+[\-/\.]\s*)?1[5-9]\d{2}[›>\]\)]?\.?$",
            lines[-1].strip(),
        ):
            lines.pop()
            while lines and not lines[-1].strip():
                lines.pop()

    # Strip leading epigraph if explicitly marked with ":Victor Hugo" or trailing author credit line
    cleaned = []
    for ln in lines:
        s = ln.strip()
        # Skip bare Arabic number lines (validate_corpus rejects bare Arabic digits!)
        if re.match(r"^\d{1,3}\.?$", s):
            continue
        cleaned.append(s if not ln.startswith("\u2003") else ln)

    res = ws.clean_poem_text("\n".join(cleaned))
    if title:
        res = _strip_heading_only(res, title)
    return res.strip()


def extract_from_wikitext_or_html(
    page: str,
    wt: str | None,
    title: str = "",
    section: str | None = None,
    expected_author_substr: str | None = None,
) -> str | None:
    """Extract verbatim poem text from pt.wikisource page (fast wikitext first, ProofreadPage HTML fallback)."""
    if wt:
        # Safety check: if {{navegar|...|autor=...}} names a completely different author (like a parody), reject!
        if expected_author_substr:
            m_aut = re.search(r"\|\s*autor\s*=\s*([^\n|}]+)", wt, flags=re.IGNORECASE)
            if m_aut:
                aut_val = m_aut.group(1).strip().lower()
                # Only check if autor field is non-empty and not a template
                if aut_val and "{{" not in aut_val:
                    exp_tokens = [tok.lower() for tok in expected_author_substr.split("|")]
                    if not any(tok in aut_val for tok in exp_tokens):
                        return None

        # Safety check: if post-1930 composition date is explicitly noted in wikitext, reject!
        m_post1930 = re.search(r"(?:escrito|datado|publicado)\s+em\s+[^\n|}]*\b(193[1-9]|19[4-9]\d)\b", wt, flags=re.IGNORECASE)
        if m_post1930:
            return None

        # Case A: multi-section page like Via Láctea (==XIII==)
        if section:
            pat = rf"==\s*{re.escape(section)}\s*==\s*(.*?)(?=\n==\s*[^=]|\Z)"
            m_sec = re.search(pat, wt, flags=re.DOTALL)
            if m_sec:
                sec_body = clean_wikitext_block(m_sec.group(1))
                # Strip categories/templates at bottom
                sec_body = re.sub(r"\[\[Categoria:[^\]]+\]\]", "", sec_body)
                m_pm = re.search(r"<poem[^>]*>(.*?)</poem>", sec_body, flags=re.DOTALL | re.IGNORECASE)
                if m_pm:
                    raw_lines = [clean_wikitext_inline(l) for l in m_pm.group(1).split("\n")]
                    return postclean_verse_block("\n".join(raw_lines), title or page)
                # Blank-line separated lines (like Via Láctea)
                paras = [clean_wikitext_inline(p).strip() for p in sec_body.strip().split("\n\n")]
                paras = [p for p in paras if p and not p.startswith("{{")]
                if len(paras) == 14:
                    stanzas = [
                        "\n".join(paras[0:4]),
                        "\n".join(paras[4:8]),
                        "\n".join(paras[8:11]),
                        "\n".join(paras[11:14]),
                    ]
                    return postclean_verse_block("\n\n".join(stanzas), title or page)
                return postclean_verse_block("\n".join(paras), title or page)

        # Case B: direct <poem>...</poem> in wikitext (when not ProofreadPage <pages .../>)
        if "<pages" not in wt.lower():
            wt_clean = clean_wikitext_block(wt)
            poem_blocks = re.findall(r"<poem[^>]*>(.*?)</poem>", wt_clean, flags=re.DOTALL | re.IGNORECASE)
            if poem_blocks:
                parts = []
                for blk in poem_blocks:
                    raw_lines = [clean_wikitext_inline(l) for l in blk.split("\n")]
                    # Remove leading epigraph attribution line like ":Victor Hugo"
                    while raw_lines and not raw_lines[0].strip():
                        raw_lines.pop(0)
                    if len(raw_lines) >= 4 and raw_lines[1].strip().startswith(":"):
                        # 1-line epigraph + ":Author"
                        raw_lines = raw_lines[2:]
                    elif len(raw_lines) >= 5 and raw_lines[2].strip().startswith(":"):
                        # 2-line epigraph + ":Author" (like Bilac's Profissão de Fé)
                        raw_lines = raw_lines[3:]
                    parts.append("\n".join(raw_lines).strip())
                return postclean_verse_block("\n\n".join(p for p in parts if p), title or page)

            # Case C: colon-indented verse lines (e.g. Álvaro de Campos pages on pt.wikisource)
            colon_lines = []
            in_colon = False
            for ln in wt.split("\n"):
                s = ln.strip()
                if s.startswith(":"):
                    in_colon = True
                    colon_lines.append(clean_wikitext_inline(s.lstrip(":")))
                elif in_colon and not s:
                    colon_lines.append("")
                elif in_colon and (s.startswith("[[Categoria:") or s.startswith("{{")):
                    break
            if sum(1 for x in colon_lines if x.strip()) >= 6:
                return postclean_verse_block("\n".join(colon_lines), title or page)

    # Case D: ProofreadPage <pages .../> transclusion -> render via polite HTML parse
    parsed = pt_ws.parse_poem_html(page, title or page)
    if parsed:
        return postclean_verse_block(parsed, title or page)
    return None


def extract_gutenberg_slice(
    gid: str,
    start_anchor: str,
    end_anchor: str,
    title: str = "",
    skip_header_lines: int = 0,
) -> str | None:
    """Extract a verbatim poem from a cached Project Gutenberg Portuguese plain-text volume."""
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    full = pt_ws.cached_get(url).replace("\r\n", "\n").replace("\r", "\n")
    full = re.sub(r"[ \t]+\n", "\n", full)
    i = full.find(start_anchor)
    if i == -1:
        return None
    j = full.find(end_anchor, i + len(start_anchor))
    if j == -1:
        return None
    chunk = full[i + len(start_anchor) : j]
    lines = chunk.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if skip_header_lines > 0:
        lines = lines[skip_header_lines:]
        while lines and not lines[0].strip():
            lines.pop(0)

    cleaned_lines = []
    for ln in lines:
        # Clean Gutenberg plain-text emphasis markers (_italic_, *bold*, =Heading=, ^a)
        ln = re.sub(r"_([^_\n]+)_", r"\1", ln)
        ln = re.sub(r"\*([^*\n]+)\*", r"\1", ln)
        ln = ln.replace("_", "")
        ln = re.sub(r"\^\{?([a-zA-Zºª])\}?", r"\1", ln)
        ln = re.sub(r"\s*\[\d+\]\s*", "", ln)
        # Convert Gutenberg "--" em-dash convention to proper em-dash "—"
        ln = re.sub(r"\s*--\s*", " — ", ln)
        ln = re.sub(r"  +", " ", ln.strip())
        # Skip illustration tags or horizontal asterisks
        if re.match(r"^(?:\[Illustration.*\]|\*\s*\*\s*\*.*)$", ln, flags=re.IGNORECASE):
            continue
        cleaned_lines.append(ln)

    res = "\n".join(cleaned_lines)
    res = re.sub(r"\n{3,}", "\n\n", res)
    return postclean_verse_block(res, title)


def extract_cached_ocr_slice(
    url: str,
    start_anchor: str,
    end_anchor: str,
    ocr_repairs: list[tuple[str, str]] | None = None,
    drop_line_patterns: list[str] | None = None,
    more_segments: list[tuple[str, str]] | None = None,
    line_subs: list[tuple[str, str]] | None = None,
    join_elisions: bool = False,
) -> str | None:
    """Cut one poem out of a cached plain-text volume (Archive.org DjVu OCR) between two anchors.

    Nothing is typed: the verse lines are the bytes of the cached file. The only departures are
    - the declared `ocr_repairs` (exact OCR string -> printed reading, checked on the page image or evident
      from the OCR itself; each pair must match exactly once, so a repair can neither fail silently nor spread),
    - the dropped running heads and page numbers (`drop_line_patterns`, full-line regexes),
    - `line_subs` (regex, replacement) for marginal verse numbers,
    - `join_elisions`: the space the printer sets after an elision apostrophe (voss’ amigo) is closed up.
    `more_segments` continues the poem after a page break (footnotes and running heads lie in between).
    Blank lines of a DjVu text are layout noise: the caller regroups the stanzas.
    """
    full = pt_ws.cached_get(url).replace("\r\n", "\n").replace("\r", "\n")
    chunk = ""
    pos = 0
    for s_anc, e_anc in [(start_anchor, end_anchor)] + list(more_segments or []):
        i = full.find(s_anc, pos)
        if i == -1:
            return None
        j = full.find(e_anc, i + len(s_anc))
        if j == -1:
            return None
        chunk += full[i + len(s_anc) : j] + "\n"
        pos = j
    for old, new in ocr_repairs or []:
        if chunk.count(old) != 1:
            raise ValueError(f"OCR repair {old!r} matches {chunk.count(old)} times in slice of {url}")
        chunk = chunk.replace(old, new)
    lines = []
    for ln in chunk.split("\n"):
        s = re.sub(r"\s+", " ", ln).strip()
        for pat, rep in line_subs or []:
            s = re.sub(pat, rep, s).strip()
        if not s:
            continue
        if any(re.fullmatch(pat, s) for pat in (drop_line_patterns or [])):
            continue
        s = re.sub(r"\s+([;:!?,.])", r"\1", s)
        if join_elisions:
            s = re.sub(r"(?<=\w)(['’])\s+(?=\w)", r"\1", s)
        lines.append(s)
    return "\n".join(lines)
