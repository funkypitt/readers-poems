#!/usr/bin/env python3
"""Polite rate-limited wrapper around wikisource_helper for fr.wikisource.org."""
import hashlib
import sys
import time
import urllib.parse
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOOLS_DIR))
import wikisource_helper as wh

LAST_NET_CALL = 0.0
MIN_INTERVAL = 0.9  # polite spacing between uncached network calls


def _is_cached(url: str) -> bool:
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return (wh.CACHE_DIR / f"{key}.cache").exists()


def _pace_url(url: str):
    global LAST_NET_CALL
    if not _is_cached(url):
        now = time.time()
        wait = MIN_INTERVAL - (now - LAST_NET_CALL)
        if wait > 0:
            time.sleep(wait)
        LAST_NET_CALL = time.time()


def fr_api(params: dict, max_retries: int = 6) -> dict:
    q = dict(params)
    q["format"] = "json"
    url = f"https://fr.wikisource.org/w/api.php?{urllib.parse.urlencode(q)}"
    for attempt in range(max_retries):
        _pace_url(url)
        try:
            return wh.ws_api("fr", params)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            sleep_s = 3.0 * (attempt + 1)
            print(f"  [retry {attempt+1}/{max_retries} after {sleep_s:.0f}s: {e}]", file=sys.stderr)
            time.sleep(sleep_s)
    raise RuntimeError("unreachable")


def fr_links(page: str) -> list[str]:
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
        data = fr_api(params)
        for p in data.get("query", {}).get("pages", {}).values():
            for lk in p.get("links", []):
                titles.append(lk["title"])
        plcontinue = data.get("continue", {}).get("plcontinue")
        if not plcontinue:
            break
    return titles


def fr_search(query: str, limit: int = 8) -> list[str]:
    data = fr_api({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": "0",
        "srlimit": str(limit),
    })
    return [item["title"] for item in data.get("query", {}).get("search", [])]


def fr_poem(page: str, title: str = "") -> str | None:
    q = {"action": "parse", "page": page, "prop": "text", "redirects": "1", "format": "json"}
    url = f"https://fr.wikisource.org/w/api.php?{urllib.parse.urlencode(q)}"
    for attempt in range(6):
        _pace_url(url)
        res = wh.ws_poem("fr", page, title=title)
        if res is not None or _is_cached(url):
            return res
        sleep_s = 3.0 * (attempt + 1)
        print(f"  [retry ws_poem('{page}') {attempt+1}/6 after {sleep_s:.0f}s]", file=sys.stderr)
        time.sleep(sleep_s)
    return wh.ws_poem("fr", page, title=title)
