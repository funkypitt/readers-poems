#!/usr/bin/env python3
"""
Fetch one public-domain witness and store it in the project cache layout
(tools/corpus/pt/.cache/<sha256(url)>.cache), the same naming that
tools/wikisource_helper._cached_get and tools/collate_corpus.SourceCacheIndex resolve.

One request per call, generic User-Agent, a pause before every network read,
no retry on HTTP 429. Every fetched URL is logged in witnesses/FETCHED.tsv.

Usage: fetch_witness.py URL [URL ...]
"""
import hashlib
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

PT_DIR = Path(__file__).resolve().parent
CACHE_DIR = PT_DIR / ".cache"
LOG = PT_DIR / "witnesses" / "FETCHED.tsv"
UA = "Mozilla/5.0 (X11; Linux x86_64) text-collation-script/1.0"
PAUSE = 4.0


def cache_path(url: str) -> Path:
    return CACHE_DIR / f"{hashlib.sha256(url.encode('utf-8')).hexdigest()}.cache"


def fetch(url: str) -> Path | None:
    path = cache_path(url)
    if path.exists():
        print(f"cached  {path.name}  {url}")
        return path
    time.sleep(PAUSE)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}  {url}")
        return None
    except Exception as e:  # network down, timeout
        print(f"ERROR {e}  {url}")
        return None
    if body.lstrip().startswith('{"error"'):
        print(f"API error, not cached: {body[:160]}  {url}")
        return None
    path.write_text(body, encoding="utf-8")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(f"{time.strftime('%Y-%m-%d')}\t{path.name}\t{len(body)}\t{url}\n")
    print(f"fetched {path.name}  {len(body)} chars  {url}")
    return path


if __name__ == "__main__":
    for u in sys.argv[1:]:
        fetch(u)
