#!/usr/bin/env python3
"""Shared Wikisource, PoetryDB, and Project Gutenberg helper with per-file disk caching."""

import hashlib
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

CACHE_DIR = Path(__file__).resolve().parent / ".cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

UA = "ReadersPoemsCorpusBuilder/1.0 (https://gallaz.ch; public-domain anthology)"


def _cached_get(url: str, retries: int = 3) -> str:
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    path = CACHE_DIR / f"{key}.cache"
    if path.exists():
        return path.read_text(encoding="utf-8")
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as resp:
                body = resp.read().decode("utf-8", errors="replace")
            tmp = CACHE_DIR / f"{key}.{os.getpid()}.tmp"
            tmp.write_text(body, encoding="utf-8")
            tmp.replace(path)
            return body
        except Exception as e:
            last_err = e
            time.sleep(0.6 * (attempt + 1))
    raise RuntimeError(f"GET failed for {url}: {last_err}")


def ws_api(lang: str, params: dict) -> dict:
    q = dict(params)
    q["format"] = "json"
    url = f"https://{lang}.wikisource.org/w/api.php?{urllib.parse.urlencode(q)}"
    return json.loads(_cached_get(url))


def ws_search(lang: str, query: str, limit: int = 10) -> list[str]:
    data = ws_api(lang, {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": "0",
        "srlimit": str(limit),
    })
    return [item["title"] for item in data.get("query", {}).get("search", [])]


def ws_links(lang: str, page: str) -> list[str]:
    titles: list[str] = []
    plcontinue = None
    while True:
        params = {
            "action": "query",
            "titles": page,
            "prop": "links",
            "plnamespace": "0",
            "pllimit": "max",
            "redirects": "1",
        }
        if plcontinue:
            params["plcontinue"] = plcontinue
        data = ws_api(lang, params)
        pages = data.get("query", {}).get("pages", {})
        for p in pages.values():
            for lk in p.get("links", []):
                titles.append(lk["title"])
        plcontinue = data.get("continue", {}).get("plcontinue")
        if not plcontinue:
            break
    return titles


def ws_category(lang: str, category: str, limit: int = 500) -> list[str]:
    titles: list[str] = []
    cmcontinue = None
    while len(titles) < limit:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": category,
            "cmnamespace": "0",
            "cmlimit": "max",
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
        data = ws_api(lang, params)
        for item in data.get("query", {}).get("categorymembers", []):
            titles.append(item["title"])
            if len(titles) >= limit:
                break
        cmcontinue = data.get("continue", {}).get("cmcontinue")
        if not cmcontinue:
            break
    return titles


def clean_poem_text(raw: str) -> str:
    text = html.unescape(raw)
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    # Remove trailing line numbers commonly printed on margins (e.g. "   5", "  10", " [12]")
    cleaned_lines = []
    for line in text.split("\n"):
        line = re.sub(r"\s+\[\d+\]\s*$", "", line)
        line = re.sub(r"(?<=\S)\s{3,}\d{1,3}\s*$", "", line)
        line = re.sub(r"^\s*\d{1,3}\s{3,}(?=\S)", "", line)
        line = line.rstrip()
        cleaned_lines.append(line)
    text = "\n".join(cleaned_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_poem_div(div: Tag) -> str:
    for bad in div.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .zeilennummer, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, .footnote"
    ):
        bad.decompose()
    # Unwrap <p> tags (never iterate find_all("p"), because block-level line-number divs close <p> and leave every 5th line outside <p>!)
    for p in div.find_all("p"):
        p.unwrap()
    # MediaWiki's <div class="poem"> puts "\n" right after each <br />; remove <br> if followed by \n, else replace with \n
    for br in div.find_all("br"):
        nxt = br.next_sibling
        if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
            br.decompose()
        else:
            br.replace_with("\n")
    t = div.get_text()
    lines = [ln.rstrip() for ln in t.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    # Strip trailing standalone year/date footer line like "1829" or "<1829>"
    if lines and re.match(r"^[‹<\[\(]?\d{4}[›>\]\)]?\.?$", lines[-1].strip()):
        lines.pop()
        while lines and not lines[-1].strip():
            lines.pop()
    normalized = [ln.lstrip() if not ln.startswith("\u2003") else ln for ln in lines]
    return clean_poem_text("\n".join(normalized))


def strip_leading_title(text: str, title: str) -> str:
    """Remove a repeated title header line at the very top of an extracted poem block."""
    lines = text.split("\n")
    if len(lines) >= 3 and not lines[1].strip():
        first = re.sub(r"[\W_]+", "", lines[0].lower())
        t_norm = re.sub(r"[\W_]+", "", title.lower())
        if first and t_norm and (first == t_norm or (len(first) >= 5 and first in t_norm)):
            rest = lines[2:]
            while rest and not rest[0].strip():
                rest.pop(0)
            return "\n".join(rest)
    return text


def ws_poem(lang: str, page: str, title: str = "") -> str | None:
    """Fetch rendered HTML for a Wikisource page and extract clean verse text."""
    try:
        data = ws_api(lang, {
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
    # Pre-strip block-level line-number divs (e.g. de.wikisource zeilennummer) so they don't inject fake stanza breaks
    raw_html = re.sub(
        r"</p>\s*<div[^>]*ws-noexport[^>]*>\s*<span[^>]*zeilennummer[^>]*>.*?</span>\s*</div>\s*<p>",
        "",
        raw_html,
        flags=re.DOTALL,
    )
    raw_html = re.sub(
        r"(?:</p>\s*)?<div[^>]*ws-noexport[^>]*>\s*<span[^>]*zeilennummer[^>]*>.*?</span>\s*</div>\s*(?:<p>)?",
        "",
        raw_html,
        flags=re.DOTALL,
    )
    soup = BeautifulSoup(raw_html, "html.parser")
    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, table.navbox, "
        ".sister-project, #ws-data, #textdaten, .ws-summary, .headertemplate, .footertemplate, "
        ".quality-msg, .interwiki-info"
    ):
        bad.decompose()

    # Spanish Wikisource {{poema}} template (.ws-poema-estrofa / .ws-poema-line)
    estrofas = soup.select(".ws-poema-estrofa")
    if estrofas:
        stanzas = []
        for est in estrofas:
            for br in est.select(".ws-poema-break"):
                br.decompose()
            line_spans = est.select(".ws-poema-line")
            if line_spans:
                lines = [sp.get_text().strip() for sp in line_spans if sp.get_text().strip()]
                if lines:
                    stanzas.append("\n".join(lines))
        if stanzas:
            res = clean_poem_text("\n\n".join(stanzas))
            return strip_leading_title(res, title or page)

    poem_divs = soup.select(".poem")
    if poem_divs:
        # Avoid nested .poem duplication: keep only top-level .poem elements
        top_divs = [d for d in poem_divs if not d.find_parent(class_="poem")]
        parts = [_extract_poem_div(d) for d in top_divs]
        parts = [p for p in parts if p]
        if parts:
            res = clean_poem_text("\n\n".join(parts))
            return strip_leading_title(res, title or page)
    return None


def poetrydb_authors() -> list[str]:
    data = json.loads(_cached_get("https://poetrydb.org/author"))
    return data.get("authors", [])


def poetrydb_by_author(author: str) -> list[dict]:
    url = f"https://poetrydb.org/author/{urllib.parse.quote(author)}"
    data = json.loads(_cached_get(url))
    if isinstance(data, list):
        return data
    return []


# Pre-1918 Russian orthography conversion helper ( ONLY for occasional edge words; prefer modern pages! )
RU_OLD_CHARS = set("ѣѢѳѲіІѵѴ")


def has_old_russian_orthography(text: str) -> bool:
    if any(ch in RU_OLD_CHARS for ch in text):
        return True
    # Word-final hard sign ъ (abolished in 1918)
    if re.search(r"[а-яА-ЯёЁ]ъ(?![а-яА-ЯёЁ])", text):
        return True
    return False
