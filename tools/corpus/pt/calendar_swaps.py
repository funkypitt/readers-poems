#!/usr/bin/env python3
"""
Declared day swaps applied to the Portuguese calendar AFTER tools/schedule_corpus.py.

Why a separate step: the shared scheduler draws the whole year from one seed, so narrowing one poem's
`allowedMonths` moves about 356 poems out of 365. A swap moves exactly two. Each swap exchanges the
poems of two days (the slot keeps its id, day, month, dayOfMonth) and is refused if it would put two
neighbours with the same author, era or style side by side, or break a fixedDate / allowedMonths.

Chain for Portuguese:
    python3 tools/corpus/pt/build_pool.py
    python3 tools/corpus/pt/select_365_pt.py
    python3 tools/schedule_corpus.py pt tools/corpus/pt/raw_pt.json poems/poems_pt.json
    python3 tools/corpus/pt/calendar_swaps.py          # writes poems/ and app/src/main/assets/poems/
    python3 tools/corpus/pt/calendar_swaps.py --check  # exit 1 if a swap is not applied

Running it twice changes nothing. If the scheduler's draw changes (poems added or removed), the declared
days no longer match and the script stops: the swaps must then be chosen again.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGETS = [ROOT / "poems" / "poems_pt.json", ROOT / "app" / "src" / "main" / "assets" / "poems" / "poems_pt.json"]
SLOT_KEYS = ("id", "day", "month", "dayOfMonth")

# (title A, day drawn by the scheduler, title B, day drawn by the scheduler, reason)
SWAPS = [
    (
        "Cantiga («Uns esperam a quaresma»)", 112,
        "O Guardador de Rebanhos, V («Há metafísica bastante em não pensar em nada»)", 75,
        "Lent poem drawn on 22 April, after Easter in almost every year; 16 March always falls in Lent",
    ),
    (
        "Paisagens de Inverno, II («Passou o outono já»)", 211,
        "Estátua", 10,
        "winter poem of a Portuguese poet drawn on 30 July; 10 January is winter (same author, season-neutral partner)",
    ),
]


def content(p: dict) -> dict:
    return {k: v for k, v in p.items() if k not in SLOT_KEYS}


def put(slot: dict, body: dict) -> dict:
    return {**{k: slot[k] for k in SLOT_KEYS}, **body}


def neighbours_ok(poems: list[dict], i: int) -> bool:
    n = len(poems)
    return all(poems[i][k] != poems[j][k] for j in ((i - 1) % n, (i + 1) % n) for k in ("author", "era", "style"))


def placement_ok(p: dict) -> bool:
    if p.get("fixedDate") and list(p["fixedDate"]) != [p["month"], p["dayOfMonth"]]:
        return False
    return not p.get("allowedMonths") or p["month"] in p["allowedMonths"]


def apply(poems: list[dict]) -> tuple[list[dict], int]:
    done = 0
    for title_a, day_a, title_b, day_b, _reason in SWAPS:
        a, b = poems[day_a - 1], poems[day_b - 1]
        if a["title"] == title_b and b["title"] == title_a:
            continue  # already applied
        if a["title"] != title_a or b["title"] != title_b:
            raise SystemExit(
                f"calendar_swaps: day {day_a} holds «{a['title']}» and day {day_b} «{b['title']}»; "
                f"expected «{title_a}» and «{title_b}». The draw changed: choose the swaps again."
            )
        poems[day_a - 1], poems[day_b - 1] = put(a, content(b)), put(b, content(a))
        for d in (day_a, day_b):
            if not neighbours_ok(poems, d - 1) or not placement_ok(poems[d - 1]):
                raise SystemExit(f"calendar_swaps: swap {day_a} <-> {day_b} breaks adjacency or a date rule at day {d}")
        done += 1
    return poems, done


def main() -> int:
    check = "--check" in sys.argv[1:]
    poems = json.loads(TARGETS[0].read_text(encoding="utf-8"))
    poems, done = apply(poems)
    if check:
        same = TARGETS[0].read_bytes() == TARGETS[1].read_bytes()
        print(f"calendar_swaps --check: {len(SWAPS) - done}/{len(SWAPS)} applied, files identical: {same}")
        return 0 if done == 0 and same else 1
    text = json.dumps(poems, ensure_ascii=False, indent=2) + "\n"
    for t in TARGETS:
        t.write_text(text, encoding="utf-8")
    print(f"calendar_swaps: {done} swap(s) applied, {len(SWAPS) - done} already in place -> {TARGETS[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
