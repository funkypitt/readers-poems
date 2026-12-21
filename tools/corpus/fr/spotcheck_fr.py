#!/usr/bin/env python3
"""Comprehensive 35-poem full text spot-check + 365-entry metadata/boundary audit for poems_fr.json."""
import json
from pathlib import Path

POEMS_PATH = Path("/home/freedomfighter/code/readers-poems/poems/poems_fr.json")
data = json.loads(POEMS_PATH.read_text(encoding="utf-8"))

# 1. Check all 365 metadata, dates, titles, first/last lines
print("=== CHECKING ALL 365 TITLES, DATES, AND OPENING/CLOSING VERSES ===")
bad_meta = []
for p in data:
    b, d, y = p["authorBirth"], p["authorDeath"], p["year"]
    if not (isinstance(b, int) and isinstance(d, int) and isinstance(y, int)):
        bad_meta.append((p["day"], "non-int dates", p["author"], p["title"]))
    elif b >= d or d - b < 18 or d - b > 105:
        bad_meta.append((p["day"], f"lifespan {b}-{d}", p["author"], p["title"]))
    elif y < b + 14:
        bad_meta.append((p["day"], f"year {y} too early for birth {b}", p["author"], p["title"]))
print(f"Metadata anomalies: {len(bad_meta)}")
for x in bad_meta:
    print(" ", x)

# 2. Sample 35 full poems: days 1..5, 91..95, 181..185, 271..275, 361..365, 5 shortest, 5 longest
by_len = sorted(data, key=lambda p: sum(1 for ln in p["text"].split("\n") if ln.strip()))
shortest_5 = by_len[:5]
longest_5 = by_len[-5:]

sample_days = list(range(1, 6)) + list(range(91, 96)) + list(range(181, 186)) + list(range(271, 276)) + list(range(361, 366))
sampled = [data[d - 1] for d in sample_days]
seen_ids = {p["id"] for p in sampled}
for p in shortest_5 + longest_5:
    if p["id"] not in seen_ids:
        sampled.append(p)
        seen_ids.add(p["id"])

print(f"\n=== FULL SPOT-CHECK OF {len(sampled)} SAMPLED POEMS ===")
for idx, p in enumerate(sampled, 1):
    n_lines = sum(1 for ln in p["text"].split("\n") if ln.strip())
    print(f"\n--- [{idx:2d}/{len(sampled)}] {p['id']} ({p['month']:02d}-{p['dayOfMonth']:02d}) | {p['author']} ({p['authorBirth']}–{p['authorDeath']}) | « {p['title']} » ({p['collection']}, {p['year']}) | {p['era']} / {p['style']} | {n_lines} lines ---")
    if n_lines <= 36:
        print(p["text"])
    else:
        all_lns = p["text"].split("\n")
        print("\n".join(all_lns[:14]))
        print(f"   [... {len(all_lns) - 24} middle lines ...]")
        print("\n".join(all_lns[-10:]))
