#!/usr/bin/env python3
"""Dump 30+ full poems across start, middle, end, shortest, longest, and special entries for visual spot-check."""

import json
from pathlib import Path

data = json.loads(Path("/home/freedomfighter/code/readers-poems/poems/poems_en.json").read_text(encoding="utf-8"))
by_len = sorted(data, key=lambda p: len([x for x in p["text"].splitlines() if x.strip()]))

special_titles = {
    "Elegy Written in a Country Churchyard", "The Owl and the Pussy-Cat", "Jabberwocky",
    "Sailing to Byzantium", "Lean Out of the Window", "London Snow", "Snake", "Piano",
    "Jerusalem (“And did those feet in ancient time”)", "The Charge of the Light Brigade",
    "Our Casuarina Tree", "In the Bleak Midwinter", "Ring Out, Wild Bells", "Auld Lang Syne",
    "Easter Wings", "Because I could not stop for Death",
}

sample = []
seen = set()


def add(p, tag):
    if p["id"] not in seen:
        seen.add(p["id"])
        sample.append((tag, p))


for p in data[:5]:
    add(p, "START")
for p in data[179:184]:
    add(p, "MID")
for p in data[360:365]:
    add(p, "END")
for p in by_len[:4]:
    add(p, "SHORTEST")
for p in by_len[-4:]:
    add(p, "LONGEST")
for p in data:
    if p["title"] in special_titles:
        add(p, "SPECIAL")

lines_out = [f"Inspecting {len(sample)} full poems:\n"]
for tag, p in sample:
    lc = len([x for x in p["text"].splitlines() if x.strip()])
    lines_out.append("=" * 78)
    lines_out.append(f"[{tag}] {p['id']} (Day {p['day']}: {p['month']}/{p['dayOfMonth']}) | {lc} lines")
    lines_out.append(f"TITLE : {p['title']}")
    lifespan = f" ({p['authorBirth']}–{p['authorDeath']})" if (p["authorBirth"] and p["authorDeath"]) else ""
    yr_str = str(p["year"]) if p["year"] is not None else f"unattested (source {p.get('sourceYear', 'pre-1931')})"
    coll_str = p["collection"] or "—"
    lines_out.append(f"AUTHOR: {p['author']}{lifespan} | YEAR: {yr_str} | COLL: {coll_str}")
    lines_out.append(f"ERA   : {p['era']} | STYLE: {p['style']} | SRC: {p.get('source')}")
    lines_out.append("-" * 78)
    lines_out.append(p["text"])
    lines_out.append("")

out_path = Path("/home/freedomfighter/code/readers-poems/tools/corpus/en/spotcheck_30.txt")
out_path.write_text("\n".join(lines_out), encoding="utf-8")
print(f"Wrote {len(sample)} poems ({len(lines_out)} lines) to {out_path}")
