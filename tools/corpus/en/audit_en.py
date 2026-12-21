#!/usr/bin/env python3
"""Deep scholarly and structural audit of poems_en.json."""

import json
import re
from collections import Counter
from pathlib import Path

POEMS_PATH = Path("/home/freedomfighter/code/readers-poems/poems/poems_en.json")
data = json.loads(POEMS_PATH.read_text(encoding="utf-8"))

authors = Counter(p["author"] for p in data)
dates_by_author = {p["author"]: (p["authorBirth"], p["authorDeath"]) for p in data}

print(f"Total poems: {len(data)} | Distinct authors: {len(authors)}")
for a, c in authors.most_common():
    b, d = dates_by_author[a]
    print(f"  {c:2d}  {a} ({b}–{d})")

print("\nEras:", dict(Counter(p["era"] for p in data)))
print("Styles:", dict(Counter(p["style"] for p in data)))

by_len = sorted(data, key=lambda p: len([x for x in p["text"].splitlines() if x.strip()]))

print("\n=== SHORTEST 15 POEMS ===")
for p in by_len[:15]:
    ne = [x for x in p["text"].splitlines() if x.strip()]
    print(f"[{len(ne):3d} lines] Day {p['day']:3d} | {p['author']} — {p['title']} | {p['source']}")
    print(f"    1st : {ne[0][:80]}")
    print(f"    last: {ne[-1][:80]}")

print("\n=== LONGEST 15 POEMS ===")
for p in by_len[-15:]:
    ne = [x for x in p["text"].splitlines() if x.strip()]
    print(f"[{len(ne):3d} lines] Day {p['day']:3d} | {p['author']} — {p['title']} | {p['source']}")
    print(f"    1st : {ne[0][:80]}")
    print(f"    last: {ne[-1][:80]}")

# Suspect detector across ALL 365 poems:
# Check for ALL-CAPS lines (possible extra poem title in middle!), editorial notes, "Note:", "End of", page numbers, weird chars
print("\n=== SUSPECT LINE SCAN ACROSS ALL 365 POEMS ===")
suspects = 0
for p in data:
    lines = p["text"].splitlines()
    for li, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        # ALL CAPS line > 5 chars that isn't Roman numeral or "O LORD" etc.
        if len(s) >= 6 and s.isupper() and not re.match(r"^[IVXLCDM\.]+$", s):
            print(f"  [ALLCAPS] Day {p['day']} ({p['author']} — {p['title']}) L{li+1}: {s[:75]}")
            suspects += 1
        if any(w in s.lower() for w in ("transcribed", "copyright", "edition", "footnote", "note:", "chapter ", "act ", "scene ", "page ")):
            print(f"  [KEYWORD] Day {p['day']} ({p['author']} — {p['title']}) L{li+1}: {s[:75]}")
            suspects += 1
        if len(s) > 105:
            print(f"  [LONGLINE len={len(s)}] Day {p['day']} ({p['author']} — {p['title']}) L{li+1}: {s[:90]}...")
            suspects += 1
print(f"Total suspect lines flagged: {suspects}")

print("\n=== HEAD / TAIL / SOURCE AUDIT ACROSS ALL 365 POEMS ===")
for p in data:
    ne = [x.strip() for x in p["text"].splitlines() if x.strip()]
    first, last = ne[0], ne[-1]
    src = p.get("source", "")
    alast = p["author"].split()[-1].lower()
    if any(bad_s in src for bad_s in ("Review", "Biography", "Encyclop", "Chapter", "Volume", "Issue", "Notes", "Preface", "Introduction")):
        print(f"  [SRC?] Day {p['day']:3d} [{len(ne):3d}L] {p['author']} — {p['title']} | {src}")
    if re.search(r"\d", last) or (alast != "anonymous" and alast in last.lower()) or last.startswith(("—", "--", "(")):
        print(f"  [TAIL] Day {p['day']:3d} | {p['author']} — {p['title']} => {last!r}")
    if re.match(r"^(?:poem|sonnet|song|ode|chapter|book)\b", first, re.I) and len(first) < 35:
        print(f"  [HEAD] Day {p['day']:3d} | {p['author']} — {p['title']} => {first!r}")

