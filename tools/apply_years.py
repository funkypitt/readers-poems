#!/usr/bin/env python3
"""
Years shown under the poems, taken from a named reference page kept in the repository.

Why a separate step: the primary source of many poems is an anthology or an old page that prints the text
without its date, so the chains leave `year` empty. The date of a well-known poem is nevertheless a
bibliographic fact that a reference page states. This step fills `year` (and `collection` when given) from
`tools/corpus/<lang>/years.json`, AFTER the chain and the scheduler have run, so the calendar never moves.

Each entry of years.json:
    {
      "author": "Andrew Marvell",            # exactly as in poems_<lang>.json
      "title": "To His Coy Mistress",        # exactly as in poems_<lang>.json, or "*" with "collection"
      "collection": "",                      # optional; with title "*" it selects every poem of that recueil
      "setCollection": "",                   # optional: recueil to show when the poem has none
      "year": 1681,
      "kind": "published",                   # "published" (first publication) or "written" (composition)
      "circa": false,                        # optional: true when the reference gives a range, "c.", "?" or
                                             # "not later than"; the app then shows "c. 1881" (set as yearCirca)
      "evidenceFile": "witnesses/years/marvell_coy_mistress.txt",   # relative to tools/corpus/<lang>/
      "evidenceUrl": "https://en.wikipedia.org/wiki/To_His_Coy_Mistress",
      "evidenceQuote": "published posthumously in 1681"             # verbatim in evidenceFile, contains the year
    }

Nothing is typed from memory: an entry is refused unless its evidence file exists, contains the quote
(spaces normalised) and the quote contains the year. A poem that already has a year is left alone.

    python3 tools/apply_years.py fr            # writes poems/ and app/src/main/assets/poems/
    python3 tools/apply_years.py all --check   # exit 1 if an entry is invalid or not applied
    python3 tools/apply_years.py fr --dry-run  # report only
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "fr", "de", "es", "pt", "ru")
MAX_YEAR = 1930


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ").replace("\u202f", " ")).strip()


def load_entries(lang: str) -> tuple[list[dict], list[str]]:
    base = ROOT / "tools" / "corpus" / lang
    path = base / "years.json"
    if not path.exists():
        return [], []
    entries = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    cache: dict[str, str] = {}
    good: list[dict] = []
    for i, e in enumerate(entries):
        tag = f"{lang} years.json[{i}] {e.get('author')} / {e.get('title')}"
        year = e.get("year")
        if not isinstance(year, int) or not (1100 <= year <= MAX_YEAR):
            errors.append(f"{tag}: year {year!r} must be an integer from 1100 to {MAX_YEAR}")
            continue
        if e.get("kind") not in ("published", "written"):
            errors.append(f"{tag}: kind must be 'published' or 'written'")
            continue
        if e.get("title") == "*" and not e.get("collection"):
            errors.append(f"{tag}: title '*' needs a collection")
            continue
        quote = norm(e.get("evidenceQuote") or "")
        if str(year) not in quote:
            errors.append(f"{tag}: the quote does not contain {year}")
            continue
        if not (e.get("evidenceUrl") or "").startswith("http"):
            errors.append(f"{tag}: evidenceUrl missing")
            continue
        rel = e.get("evidenceFile") or ""
        f = base / rel
        if not rel or not f.is_file():
            errors.append(f"{tag}: evidence file missing ({rel})")
            continue
        if rel not in cache:
            cache[rel] = norm(f.read_text(encoding="utf-8", errors="replace"))
        if quote not in cache[rel]:
            errors.append(f"{tag}: the quote is not in {rel}")
            continue
        good.append(e)
    return good, errors


def apply(lang: str, write: bool) -> tuple[int, int, list[str]]:
    entries, errors = load_entries(lang)
    targets = [ROOT / "poems" / f"poems_{lang}.json", ROOT / "app" / "src" / "main" / "assets" / "poems" / f"poems_{lang}.json"]
    poems = json.loads(targets[0].read_text(encoding="utf-8"))
    used = [0] * len(entries)
    changed = 0
    for p in poems:
        for i, e in enumerate(entries):
            if p["author"] != e["author"]:
                continue
            if e["title"] == "*":
                if (p.get("collection") or "") != e["collection"]:
                    continue
            elif p["title"] != e["title"]:
                continue
            used[i] += 1
            year = e["year"]
            birth, death = p.get("authorBirth"), p.get("authorDeath")
            if isinstance(birth, int) and year < birth + 8:
                errors.append(f"{lang} {p['id']} {p['author']} / {p['title']}: {year} is before the author could write (born {birth})")
                break
            if e["kind"] == "written" and isinstance(death, int) and year > death:
                errors.append(f"{lang} {p['id']} {p['author']} / {p['title']}: written in {year}, after the author's death ({death})")
                break
            if p.get("year") not in (None, 0, year):
                break  # the chain already proved a year: keep it
            before = (p.get("year"), p.get("collection"), p.get("posthumousPre1931"), p.get("yearCirca"))
            p["year"] = year
            if e.get("circa"):
                p["yearCirca"] = True
            else:
                p.pop("yearCirca", None)
            if e.get("setCollection") and not p.get("collection"):
                p["collection"] = e["setCollection"]
            if isinstance(death, int) and year > death:
                p["posthumousPre1931"] = True
            if before != (p.get("year"), p.get("collection"), p.get("posthumousPre1931"), p.get("yearCirca")):
                changed += 1
            break
    for i, e in enumerate(entries):
        if not used[i]:
            errors.append(f"{lang} years.json: no poem matches {e['author']} / {e['title']} / {e.get('collection', '')}")
    if write and not errors:
        text = json.dumps(poems, ensure_ascii=False, indent=2) + "\n"
        for t in targets:
            t.write_text(text, encoding="utf-8")
    missing = sum(1 for p in poems if not p.get("year"))
    return changed, missing, errors


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check, dry = "--check" in sys.argv, "--dry-run" in sys.argv
    langs = LANGS if not args or args[0] == "all" else (args[0],)
    bad = False
    for lang in langs:
        changed, missing, errors = apply(lang, write=not (check or dry))
        for e in errors:
            print("ERROR", e)
        print(f"{lang}: {changed} poem(s) {'to change' if (check or dry) else 'changed'}, {missing} still without a year")
        if errors or (check and changed):
            bad = True
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
