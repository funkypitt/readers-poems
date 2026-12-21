#!/usr/bin/env python3
"""Polite, batched pt.wikisource.org & Gutenberg fetcher for the Portuguese corpus."""

import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
sys.path.insert(0, str(TOOLS_DIR))
import wikisource_helper as ws

PT_DIR = TOOLS_DIR / "corpus" / "pt"
CACHE_DIR = PT_DIR / ".cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

UA = ws.UA
_LAST_NET_TIME = 0.0
MIN_INTERVAL = 0.65  # Polite spacing between uncached network calls


def cached_get(url: str, retries: int = 6) -> str:
    global _LAST_NET_TIME
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    # Check shared cache first, then local cache
    shared_path = ws.CACHE_DIR / f"{key}.cache"
    if shared_path.exists():
        return shared_path.read_text(encoding="utf-8")
    local_path = CACHE_DIR / f"{key}.cache"
    if local_path.exists():
        return local_path.read_text(encoding="utf-8")

    last_err = None
    for attempt in range(retries):
        elapsed = time.time() - _LAST_NET_TIME
        if elapsed < MIN_INTERVAL:
            time.sleep(MIN_INTERVAL - elapsed)
        try:
            _LAST_NET_TIME = time.time()
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read()
                # Try utf-8, fallback latin-1 if Gutenberg older file
                try:
                    body = raw.decode("utf-8")
                except UnicodeDecodeError:
                    body = raw.decode("latin-1", errors="replace")
            tmp = CACHE_DIR / f"{key}.{os.getpid()}.tmp"
            tmp.write_text(body, encoding="utf-8")
            tmp.replace(local_path)
            return body
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429:
                retry_after = e.headers.get("Retry-After")
                wait = float(retry_after) if (retry_after and retry_after.isdigit()) else (2.5 * (attempt + 1))
                time.sleep(min(wait, 20.0))
            else:
                time.sleep(1.2 * (attempt + 1))
        except Exception as e:
            last_err = e
            time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"GET failed for {url}: {last_err}")


def api(params: dict) -> dict:
    q = dict(params)
    q["format"] = "json"
    url = f"https://pt.wikisource.org/w/api.php?{urllib.parse.urlencode(q)}"
    return json.loads(cached_get(url))


def list_category(category: str, limit: int = 5000) -> list[dict]:
    items: list[dict] = []
    cmcontinue = None
    while len(items) < limit:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": category,
            "cmlimit": "500",
        }
        if cmcontinue:
            params["cmcontinue"] = cmcontinue
        data = api(params)
        for m in data.get("query", {}).get("categorymembers", []):
            items.append(m)
            if len(items) >= limit:
                break
        cmcontinue = data.get("continue", {}).get("cmcontinue")
        if not cmcontinue:
            break
    return items


def batch_wikitext(titles: list[str]) -> dict[str, str]:
    """Fetch raw wikitext for up to 50 titles per single MediaWiki API call (following redirects)."""
    result: dict[str, str] = {}
    # Deduplicate while preserving order
    uniq = list(dict.fromkeys(titles))
    for i in range(0, len(uniq), 45):
        chunk = uniq[i : i + 45]
        data = api({
            "action": "query",
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "redirects": "1",
            "titles": "|".join(chunk),
        })
        q = data.get("query", {})
        # Build redirect/normalized map back to requested title
        norm_map = {n["from"]: n["to"] for n in q.get("normalized", [])}
        redir_map = {r["from"]: r["to"] for r in q.get("redirects", [])}
        page_by_title = {}
        for p in q.get("pages", {}).values():
            if "missing" in p:
                continue
            revs = p.get("revisions", [])
            if not revs:
                continue
            slots = revs[0].get("slots", {})
            content = slots.get("main", {}).get("*") or revs[0].get("*") or ""
            page_by_title[p["title"]] = content
        for req_t in chunk:
            cur = norm_map.get(req_t, req_t)
            visited = set()
            while cur in redir_map and cur not in visited:
                visited.add(cur)
                cur = redir_map[cur]
            if cur in page_by_title:
                result[req_t] = page_by_title[cur]
    return result


def parse_poem_html(page: str, title: str = "") -> str | None:
    """Polite wrapper around HTML parse extraction (equivalent to ws_poem with 429 backoff)."""
    try:
        data = api({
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
    soup = BeautifulSoup(raw_html, "html.parser")
    for bad in soup.select(
        ".ws-noexport, .pagenum, .ws-pagenum, .PageNumber, .pr1pn, .numeroverso, "
        ".reference, sup.reference, sup, .mw-editsection, .linenum, .ws-line-number, "
        ".noprint, style, script, link, table.navbox, .sister-project, #ws-data, "
        "#textdaten, .ws-summary, .headertemplate, .footertemplate, .quality-msg, .interwiki-info"
    ):
        bad.decompose()

    # Clean stanza number + wst-gap prefix like "1.<span class='wst-gap'></span>O sol..."
    for gap in soup.select("span.wst-gap"):
        prev = gap.previous_sibling
        if isinstance(prev, NavigableString) and re.match(r"^\s*\d{1,2}\.\s*$", str(prev)):
            prev.replace_with("")
            gap.decompose()
        else:
            gap.replace_with(" ")

    poem_divs = soup.select(".poem")
    if poem_divs:
        top_divs = [d for d in poem_divs if not d.find_parent(class_="poem")]
        parts = [ws._extract_poem_div(d) for d in top_divs]
        parts = [p for p in parts if p]
        if parts:
            res = ws.clean_poem_text("\n\n".join(parts))
            # Strip leading bare number / "Soneto XX." headers inside ProofreadPage poem blocks
            lines = res.split("\n")
            while len(lines) >= 2 and re.match(
                r"^(?:\d{1,3}\.?|[IVXLCDM]{1,7}\.?|Soneto\s+[IVXLCDM\d]+\.?)$",
                lines[0].strip(),
                flags=re.IGNORECASE,
            ):
                lines.pop(0)
                while lines and not lines[0].strip():
                    lines.pop(0)
            res = "\n".join(lines).strip()
            return ws.strip_leading_title(res, title or page)
    return None
