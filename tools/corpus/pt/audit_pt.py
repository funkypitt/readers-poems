#!/usr/bin/env python3
"""Deep human-style spot-checker and structural auditor for poems_pt.json."""

import json
import re
from collections import Counter
from pathlib import Path

POEMS_PATH = Path("/home/freedomfighter/code/readers-poems/poems/poems_pt.json")


def main():
    data = json.loads(POEMS_PATH.read_text(encoding="utf-8"))

    print(f"=== ALL DISTINCT POETS ({len(Counter(p['author'] for p in data))}) ===")
    for a, c in Counter(p["author"] for p in data).most_common():
        b = next(p["authorBirth"] for p in data if p["author"] == a)
        d = next(p["authorDeath"] for p in data if p["author"] == a)
        print(f"  {a:36s} ({b}–{d}): {c:2d}")

    # Automated anomaly scan across ALL 365 poems
    print("\n=== AUTOMATED ANOMALY SCAN ACROSS ALL 365 POEMS ===")
    anoms = 0
    for p in data:
        txt = p["text"]
        lns = [l for l in txt.split("\n") if l.strip()]
        # Check for prose-like super long lines (> 125 chars), suspicious headers, footnotes, dates
        max_ll = max(len(l) for l in lns)
        if max_ll > 125:
            print(f"  [LONG LINE {max_ll}c] Day {p['day']} {p['author']} — {p['title']}: {[l for l in lns if len(l) > 125][0][:110]}")
            anoms += 1
        # Check for internal uppercase title headings suggesting multi-poem dump
        caps_headers = [l for l in lns[1:] if len(l.strip()) >= 5 and l.strip().isupper() and not re.match(r"^[IVXLCDM]+\.?$", l.strip())]
        if caps_headers:
            print(f"  [ALLCAPS LINE] Day {p['day']} {p['author']} — {p['title']}: {caps_headers[:3]}")
            anoms += 1
        # Check for leftover editorial markers
        for pat in [r"\bPag\.", r"\bPág\.", r"\bNota\b", r"\bNotas\b", r"\bFIM\b", r"LAUS DEO", r"Mote\b", r"Voltas\b", r"Glosa\b"]:
            if re.search(pat, txt):
                print(f"  [MARKER '{pat}'] Day {p['day']} {p['author']} — {p['title']}")
                anoms += 1
    print(f"Total flagged items for manual review: {anoms}")

    by_len = sorted(data, key=lambda p: len([l for l in p["text"].split("\n") if l.strip()]))

    print("\n=== 8 SHORTEST POEMS ===")
    for p in by_len[:8]:
        nl = len([l for l in p["text"].split("\n") if l.strip()])
        print(f"\n--- Day {p['day']} ({nl} lines) | {p['title']} — {p['author']} ({p['year']}, {p['era']}, {p['style']}) ---")
        print(p["text"])

    print("\n=== 8 LONGEST POEMS (first 6 & last 6 lines) ===")
    for p in by_len[-8:]:
        lns = p["text"].split("\n")
        nl = len([l for l in lns if l.strip()])
        print(f"\n--- Day {p['day']} ({nl} lines) | {p['title']} — {p['author']} ({p['year']}, {p['era']}, {p['style']}) ---")
        print("\n".join(lns[:6]))
        print("  [...]")
        print("\n".join(lns[-6:]))

    print("\n=== 15 CALENDAR SAMPLE POEMS (START, MIDDLE, END) ===")
    sample_days = [1, 2, 3, 4, 5, 90, 120, 180, 181, 182, 240, 300, 363, 364, 365]
    for d in sample_days:
        p = data[d - 1]
        lns = p["text"].split("\n")
        nl = len([l for l in lns if l.strip()])
        print(f"\n--- Day {p['day']} ({p['month']:02d}-{p['dayOfMonth']:02d}, {nl} lines) | {p['title']} — {p['author']} ({p['year']}) [{p['era']} / {p['style']}] ---")
        if len(lns) <= 22:
            print(p["text"])
        else:
            print("\n".join(lns[:10]))
            print("  [...]")
            print("\n".join(lns[-6:]))


if __name__ == "__main__":
    main()
