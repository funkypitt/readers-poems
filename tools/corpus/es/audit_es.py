#!/usr/bin/env python3
"""Spot-check >=30 poems (start, middle, end, shortest, longest, special) + global blemish scan."""

import json
import re
from pathlib import Path

poems = json.loads(Path("/home/freedomfighter/code/readers-poems/poems/poems_es.json").read_text(encoding="utf-8"))


def line_cnt(p: dict) -> int:
    return len([l for l in p["text"].split("\n") if l.strip()])


by_len = sorted(poems, key=line_cnt)

samples = []
samples.extend(("START", p) for p in poems[:5])
samples.extend(("MIDDLE", p) for p in poems[180:185])
samples.extend(("END", p) for p in poems[-5:])
samples.extend(("SHORTEST", p) for p in by_len[:8])
samples.extend(("LONGEST", p) for p in by_len[-8:])
for p in poems:
    if any(k in p["title"] for k in ("Violante", "Noche oscura", "dueñas chicas", "Eya velar", "Ven, muerte", "olmo seco", "Excelsior", "Larra")):
        samples.append(("SPECIAL", p))

for tag, p in samples:
    lc = line_cnt(p)
    day, m, dom = p["day"], p["month"], p["dayOfMonth"]
    print(f"=== [{tag}] Day {day} ({m:02d}-{dom:02d}) | {lc}L | {p['era']} | {p['style']} ===")
    print(f"{p['author']} ({p['authorBirth']}–{p['authorDeath']}) — {p['title']} [{p['year']}, {p['collection']}]")
    lines = p["text"].split("\n")
    if len(lines) <= 22:
        print(p["text"])
    else:
        print("\n".join(lines[:9]))
        print("  ...")
        print("\n".join(lines[-7:]))

print("\n=== GLOBAL BLEMISH SCAN ACROSS ALL 365 POEMS ===")
blemishes = 0
for p in poems:
    txt = p["text"]
    lns = [l for l in txt.split("\n") if l.strip()]
    for ln in lns:
        if (
            re.search(r"[_\{}\[\]]", ln)
            or re.search(r"\d{1,2}\s*[ABab]\s*$", ln)
            or "pág." in ln.lower()
            or "edición" in ln.lower()
            or "traducción" in ln.lower()
            or re.search(r"\s\d{1,3}$", ln)
        ):
            print(f"  [CHECK Day {p['day']}] {p['author']} — {p['title']}: {ln}")
            blemishes += 1
print(f"Total flagged lines across 365 poems: {blemishes}")
