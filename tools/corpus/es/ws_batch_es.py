#!/usr/bin/env python3
"""Robust batched Spanish Wikisource HTML poem fetcher & parser."""

import html
import json
import re
import sys
import time
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools")
from wikisource_helper import ws_api, clean_poem_text, _extract_poem_div, strip_leading_title


def safe_ws_api(params: dict) -> dict:
    for attempt in range(8):
        try:
            return ws_api("es", params)
        except Exception as e:
            msg = str(e)
            if "429" in msg or "Too Many" in msg or "timed out" in msg or "503" in msg or "502" in msg:
                wait = 5 * (attempt + 1)
                print(f"  [ws backoff {wait}s: {msg[:60]}]", flush=True)
                time.sleep(wait)
            else:
                raise
    raise RuntimeError(f"ws_api failed after retries: {params}")


def resolve_titles(titles: list[str]) -> dict[str, str | None]:
    """Batch-resolve redirects and detect missing pages (50 titles per call)."""
    unique = list(dict.fromkeys(titles))
    mapping: dict[str, str | None] = {}
    for i in range(0, len(unique), 50):
        chunk = unique[i : i + 50]
        data = safe_ws_api({
            "action": "query",
            "titles": "|".join(chunk),
            "redirects": "1",
        })
        q = data.get("query", {})
        norm_map = {n["from"]: n["to"] for n in q.get("normalized", [])}
        redir_map = {r["from"]: r["to"] for r in q.get("redirects", [])}
        existing = set()
        for pg in q.get("pages", {}).values():
            if "missing" not in pg and "invalid" not in pg:
                existing.add(pg["title"])
        for orig in chunk:
            cur = norm_map.get(orig, orig)
            visited = set()
            while cur in redir_map and cur not in visited:
                visited.add(cur)
                cur = redir_map[cur]
            mapping[orig] = cur if cur in existing else None
        time.sleep(0.2)
    return mapping


def _fix_dropcaps(soup: BeautifulSoup) -> None:
    """Fix <span class='wst-largeinitial'>L</span>A luna -> La luna."""
    for sp in soup.select(".wst-largeinitial, .dropinitial, .inicial"):
        init_txt = sp.get_text()
        nxt = sp.next_sibling
        if isinstance(nxt, NavigableString) and init_txt:
            s = str(nxt)
            m = re.match(r"^([A-ZÁÉÍÓÚÜÑ]+)(?=\s|[a-záéíóúüñ,;:.!?])", s)
            if m:
                fixed = m.group(1).lower() + s[m.end() :]
                nxt.replace_with(fixed)


def _clean_extracted_spanish(raw_text: str, title: str, page: str) -> str:
    raw_text = raw_text.replace("\u200b", "").replace("\ufeff", "").replace("\t", " ").replace("´", "’")
    text = clean_poem_text(raw_text)

    # Strip leading øøø / ⁂ dingbats, and cut before any subsequent øøø / ⁂ multi-poem page divider
    raw_lines = text.split("\n")
    while raw_lines and (not raw_lines[0].strip() or re.match(r"^[ø⁂]+$", raw_lines[0].strip())):
        raw_lines.pop(0)
    cut_lines = []
    for ln in raw_lines:
        if re.match(r"^[ø⁂]+$", ln.strip()):
            break
        cut_lines.append(ln)

    # Re-join printer's run-over lines like "[tocan la marcha triunfal!..." onto the previous verse line
    joined_lines: list[str] = []
    for ln in cut_lines:
        s = ln.strip()
        if s.startswith("[") and "]" not in s and len(s) > 2:
            # Find last non-empty line in joined_lines
            while joined_lines and not joined_lines[-1].strip():
                joined_lines.pop()
            if joined_lines:
                joined_lines[-1] = joined_lines[-1].rstrip() + " " + s[1:].lstrip()
                continue
        joined_lines.append(ln)

    # Remove scansion annotations (" 11D", "  11 A"), footnote markers ("[1]", "espuma1"), and stanza numbers
    lines = []
    for ln in joined_lines:
        ln = ln.strip()
        ln = re.sub(r"\s{2,}\d{1,2}\s*[A-Za-z]{1,2}\s*$", "", ln)
        ln = re.sub(r"(?<=[.!?;,:»\"a-záéíóúñ])\s+\d{1,2}\s*[A-DF-Za-df-z]{1,2}\s*$", "", ln)
        ln = re.sub(r"\[\d+\]", "", ln)
        ln = re.sub(r"(?<=[a-záéíóúüñA-ZÁÉÍÓÚÜÑ])\d{1,2}(?=[,.;:!?»\"\)\s]|$)", "", ln)
        ln = re.sub(r"^\d{1,2}\.\s+(?=[A-ZÁÉÍÓÚÜÑ¡¿«\"])", "", ln)
        lines.append(ln)

    # Trim empty edges
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    # Strip repeated title / Roman numeral / bare number / epigraph header lines at top
    def norm(s: str) -> str:
        return re.sub(r"[\W_]+", "", s.lower())

    t_norm = norm(title)
    p_norm = norm(page.split("/")[-1])
    changed = True
    while changed and len(lines) >= 3:
        changed = False
        first = lines[0].strip()
        f_norm = norm(first)
        # Bare Roman numeral or Arabic digit header followed by blank line
        if not lines[1].strip() and (
            re.match(r"^(?:rima\s+|soneto\s+|poema\s+|canción\s+)?[IVXLCDM0-9]+\.?$", first, re.IGNORECASE)
            or (f_norm and (f_norm == t_norm or f_norm == p_norm))
            or (first == first.upper() and len(first) <= 70 and any(c.isalpha() for c in first))
        ):
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
            changed = True

    # Strip San Juan long prose argument header if single long prose line > 95 chars followed by blank line
    if len(lines) >= 4 and not lines[1].strip() and len(lines[0].strip()) > 95:
        lines.pop(0)
        while lines and not lines[0].strip():
            lines.pop(0)

    # Strip trailing standalone year/date/place/navigation/license/author signature line
    while lines:
        last = lines[-1].strip()
        if (
            last in ("FIN", "Fin", "Fin.")
            or re.match(r"^[\(\[<‹]?\d{4}[\)\]>›]?\.?$", last)
            or re.match(
                r"^[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑa-záéíóúñ\s,\.º°0-9de-]{0,38},?\s+(?:1[5-9]\d{2})(?:\s*[-–]\s*1[5-9]\d{2})?\.?$",
                last,
            )
            or re.match(r"^\d{1,2}\s+de\s+[A-Za-záéíóúñ]+\s+de\s+1[5-9]\d{2}\.?$", last)
            or re.match(r"^\([A-ZÁÉÍÓÚÑa-záéíóúñ\s,\.0-9-]{3,45}\d{4}\)\.?$", last)
            or "wikisource" in last.lower()
            or "dominio público" in last.lower()
        ):
            lines.pop()
            while lines and not lines[-1].strip():
                lines.pop()
        else:
            break

    # Strip short foreign epigraph + author attribution at top (e.g. Chateaubriand epigraph on Pombo's De noche)
    if (
        len(lines) >= 6
        and not lines[1].strip()
        and len(lines[2].strip().split()) <= 3
        and not lines[3].strip()
        and lines[2].strip()[0].isupper()
        and not lines[2].strip().endswith((",", ";", ":", "?", "!"))
    ):
        lines = lines[4:]
        while lines and not lines[0].strip():
            lines.pop(0)

    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return strip_leading_title(text, title or page)


def parse_spanish_poem_html(raw_html: str, page: str, title: str = "") -> str | None:
    soup = BeautifulSoup(raw_html, "html.parser")
    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .zeilennummer, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, table.navbox, "
        ".sister-project, #ws-data, #textdaten, .ws-summary, .headertemplate, .footertemplate, "
        "#headertemplate, #footertemplate, .wsbox-main, .quality-msg, .interwiki-info, #conv-idiomas, "
        "table.prettytable, .catlinks"
    ):
        bad.decompose()

    _fix_dropcaps(soup)

    # 1. Spanish Wikisource {{poema}} template (.ws-poema-estrofa)
    estrofas = soup.select(".ws-poema-estrofa")
    if estrofas:
        stanzas = []
        for est in estrofas:
            for br in est.select(".ws-poema-break"):
                br.decompose()
            line_spans = est.select(".ws-poema-line")
            if line_spans:
                lns = [sp.get_text().strip() for sp in line_spans if sp.get_text().strip()]
                if lns:
                    stanzas.append("\n".join(lns))
        if stanzas:
            return _clean_extracted_spanish("\n\n".join(stanzas), title, page)

    # 2. <poem> (.poem) divs
    poem_divs = soup.select(".poem")
    if poem_divs:
        top_divs = [d for d in poem_divs if not d.find_parent(class_="poem")]
        parts = [_extract_poem_div(d) for d in top_divs]
        parts = [p for p in parts if p]
        if parts:
            return _clean_extracted_spanish("\n\n".join(parts), title, page)

    # 3. <div class="verse"> or <pre>
    pre_blocks = soup.select("div.verse pre, pre")
    if pre_blocks:
        parts = [b.get_text() for b in pre_blocks if b.get_text().strip()]
        if parts:
            return _clean_extracted_spanish("\n\n".join(parts), title, page)

    # 4. Plain <p> / <div> with <br/> tags (very common on older es.wikisource pages!)
    for h in soup.select("h1, h2, h3, h4, h5, h6"):
        h.decompose()
    stanzas = []
    p_tags = soup.find_all("p")
    if p_tags and any(p.find("br") for p in p_tags):
        for p in p_tags:
            for br in p.find_all("br"):
                nxt = br.next_sibling
                if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
                    br.decompose()
                else:
                    br.replace_with("\n")
            txt = p.get_text()
            lns = [ln.strip() for ln in txt.split("\n") if ln.strip()]
            if lns:
                stanzas.append("\n".join(lns))
        if stanzas:
            return _clean_extracted_spanish("\n\n".join(stanzas), title, page)

    # Fallback: div with <br/> directly inside
    for div in soup.find_all("div"):
        if div.find("br") and not div.find("div"):
            for br in div.find_all("br"):
                br.replace_with("\n")
            lns = [ln.strip() for ln in div.get_text().split("\n") if ln.strip()]
            if len(lns) >= 6:
                stanzas.append("\n".join(lns))
    if stanzas:
        return _clean_extracted_spanish("\n\n".join(stanzas), title, page)

    return None


def batch_fetch_poems(pages: list[str], batch_size: int = 12) -> dict[str, str | None]:
    """Resolve redirects, then batch-transclude `batch_size` pages per parse API call."""
    resolved_map = resolve_titles(pages)
    valid_targets = list(dict.fromkeys(t for t in resolved_map.values() if t))
    parsed_by_target: dict[str, str | None] = {}

    for i in range(0, len(valid_targets), batch_size):
        chunk = valid_targets[i : i + batch_size]
        blocks = []
        for k, tgt in enumerate(chunk):
            blocks.append(f"__WS_B_START_{k}__\n{{{{:{tgt}}}}}\n__WS_B_END_{k}__")
        wikitext = "\n\n".join(blocks)
        data = safe_ws_api({
            "action": "parse",
            "text": wikitext,
            "contentmodel": "wikitext",
            "prop": "text",
            "disablelimitreport": "1",
        })
        full_html = data.get("parse", {}).get("text", {}).get("*", "")
        for k, tgt in enumerate(chunk):
            m = re.search(rf"__WS_B_START_{k}__(.*?)__WS_B_END_{k}__", full_html, flags=re.DOTALL)
            if not m:
                parsed_by_target[tgt] = None
                continue
            parsed_by_target[tgt] = parse_spanish_poem_html(m.group(1), tgt, tgt)
        time.sleep(0.35)

    return {orig: (parsed_by_target.get(tgt) if tgt else None) for orig, tgt in resolved_map.items()}


if __name__ == "__main__":
    sample = [
        "En tanto que de rosa y azucena",
        "Noche oscura",
        "Vivo sin vivir en mí",
        "Amor constante más allá de la muerte",
        "Redondillas",
        "Soneto CXLV - A su retrato",
        "El burro flautista",
        "Al partir (Gómez de Avellaneda)",
        "Rimas (Bécquer, 1925)/Rima 53",
        "Las campanas (Castro)",
        "Versos sencillos/I",
        "Versos sencillos/XXXIX",
        "Nocturno (Silva)",
        "Sonatina",
        "Lo fatal",
        "En paz",
        "Castilla (Unamuno)",
        "Yo voy soñando caminos",
        "A un olmo seco",
        "Tu me quieres blanca",
        "Los heraldos negros",
        "Romance de la luna, luna",
        "La niña de la lámpara azul",
    ]
    res = batch_fetch_poems(sample, batch_size=12)
    for pg, txt in res.items():
        if txt:
            vlines = [l for l in txt.split("\n") if l.strip()]
            print(f"[OK {len(vlines):3d}L] {pg} -> {vlines[0][:50]} ... {vlines[-1][:45]}")
        else:
            print(f"[MISS   ] {pg}")
