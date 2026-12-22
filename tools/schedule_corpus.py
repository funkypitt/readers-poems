#!/usr/bin/env python3
"""
Two-phase constrained 365-day calendar solver for Reader's Poems (v1.1):
1. Hard-pins fixed-date poems (`fixedDate: [month, day]`) and consecutive literary pairs (`pairedAfter`).
2. Enforces `allowedMonths: [m1, m2, ...]` (derived automatically from season/month keywords for
   northern-hemisphere languages `fr`, `en`, `de`, `ru`, plus explicit `allowedMonths` overrides,
   while keeping `es` and `pt` seasonally neutral except on explicit universal festivities).
3. Optimizes the 365-day ring (including Dec 31 -> Jan 1 wrap-around) so ZERO adjacent days
   share `author`, `era`, or `style`, and same-author occurrences are well-spaced across the year.
"""

import json
import math
import random
import re
import sys
from datetime import date, timedelta
from pathlib import Path

NORTHERN_SEASON_MONTHS = {
    "winter": [12, 1, 2],
    "spring": [3, 4, 5],
    "summer": [6, 7, 8],
    "autumn": [9, 10, 11],
}

# Explicit month-name detectors in titles/opening lines for northern-hemisphere languages
MONTH_DETECTORS = {
    "fr": [
        (r"\bjanvier\b", [1]), (r"\bfévrier\b", [2]), (r"\bmars\b", [3]), (r"\bavril\b", [4]),
        (r"\b(?:mois de )?mai\b", [5]), (r"\bjuin\b", [6]), (r"\bjuillet\b", [7]), (r"\baoût\b", [8]),
        (r"\bseptembre\b", [9]), (r"\boctobre\b", [10]), (r"\bnovembre\b", [11]), (r"\bdécembre\b", [12]),
    ],
    "en": [
        (r"\bjanuary\b", [1]), (r"\bfebruary\b", [2]), (r"\bmarch\b", [3]), (r"\bapril\b", [4]),
        (r"\bmay(?:-day| morning|ing)?\b", [5]), (r"\bjune\b", [6]), (r"\bjuly\b", [7]), (r"\baugust\b", [8]),
        (r"\bseptember\b", [9]), (r"\boctober\b", [10]), (r"\bnovember\b", [11]), (r"\bdecember\b", [12]),
    ],
    "de": [
        (r"\bjanuar\b", [1]), (r"\bfebruar\b", [2]), (r"\bmärz\b", [3]), (r"\bapril\b", [4]),
        (r"\b(?:monat )?mai(?:lied|en)?\b", [5]), (r"\bjuni\b", [6]), (r"\bjuli\b", [7]), (r"\baugust\b", [8]),
        (r"\bseptember\w*\b", [9]), (r"\boktober\w*\b", [10]), (r"\bnovember\w*\b", [11]), (r"\bdezember\w*\b", [12]),
    ],
    "ru": [
        (r"\bянвар\w*\b", [1]), (r"\bфеврал\w*\b", [2]), (r"\bмарт\w*\b", [3]), (r"\bапрел\w*\b", [4]),
        (r"\b(?:в начале )?мая\b|\bмайск\w*\b", [5]), (r"\bиюн\w*\b", [6]), (r"\bиюл\w*\b", [7]), (r"\bавгуст\w*\b", [8]),
        (r"\bсентябр\w*\b", [9]), (r"\bоктябр\w*\b", [10]), (r"\bноябр\w*\b", [11]), (r"\bдекабр\w*\b", [12]),
    ],
}

SEASON_TITLE_DETECTORS = {
    "winter": [
        r"\bwinter\w*\b", r"\bsnow\w*\b", r"\bfrost\b", r"\bicicles?\b",
        r"\bhiver\b", r"\bneiges?\b", r"\bgivre\b", r"\bneiger\b",
        r"\bschnee\w*\b", r"\bwinternacht\b",
        r"\bзим[аеуыо]\b", r"\bзимн\w+\b", r"\bснег\w*\b", r"\bснежин\w*\b", r"\bметел\w*\b", r"\bмороз\w*\b",
    ],
    "spring": [
        r"\bspring\b", r"\bdaffodils?\b", r"\beaster\b",
        r"\bprintemps\b", r"\bpâques\b",
        r"\bfrühling\w*\b", r"\blenz\w*\b", r"\bvorfrühling\b", r"\bostern?\b",
        r"\bвесн[аеуыо]\b", r"\bвесенн\w+\b", r"\bвербочк\w*\b",
    ],
    "summer": [
        r"\bsummer\b", r"\bmidsummer\b",
        r"\bété\b", r"\bmoissons?\b",
        r"\bsommer\w*\b",
        r"\bлет[оау]\b", r"\bлетн\w+\b", r"\bсенокос\b",
    ],
    "autumn": [
        r"\bautumn\b", r"\bharvest\b",
        r"\bautomne\b", r"\bcolchiques\b", r"\bvendanges?\b",
        r"\bherbst\w*\b",
        r"\bосен[ьию]\b", r"\bосенн\w+\b", r"\bлистопад\b",
    ],
}


def md_to_day0(month: int, dom: int) -> int:
    return (date(2026, month, dom) - date(2026, 1, 1)).days


def day0_to_md(day0: int) -> tuple[int, int]:
    d = date(2026, 1, 1) + timedelta(days=day0)
    return d.month, d.day


def infer_allowed_months(poem: dict, lang: str) -> list[int]:
    if poem.get("fixedDate"):
        return [poem["fixedDate"][0]]
    if poem.get("allowedMonths"):
        return list(poem["allowedMonths"])
    if poem.get("season") in NORTHERN_SEASON_MONTHS and lang in ("fr", "en", "de", "ru"):
        return list(NORTHERN_SEASON_MONTHS[poem["season"]])

    title_low = poem.get("title", "").lower()
    if lang in ("fr", "en", "de", "ru"):
        for pat, months in MONTH_DETECTORS.get(lang, []):
            if pat != r"\bmay(?:-day| morning|ing)?\b" or "may " not in title_low or "on may" in title_low or "a-maying" in title_low:
                if re.search(pat, title_low):
                    return list(months)
        hits = []
        for s, pats in SEASON_TITLE_DETECTORS.items():
            if s == "spring" and "spring and fall" in title_low:
                continue
            if any(re.search(p, title_low) for p in pats):
                hits.append(s)
        if len(hits) == 1:
            return list(NORTHERN_SEASON_MONTHS[hits[0]])

    return list(range(1, 13))


def schedule_poems(poems: list[dict], lang: str, seed: int = 20261222) -> list[dict]:
    if len(poems) != 365:
        raise ValueError(f"Expected 365 poems for {lang}, got {len(poems)}")

    rng = random.Random(seed + sum(ord(c) for c in lang))
    pool = [dict(p) for p in poems]

    allowed_days_per_poem: list[set[int]] = []
    day_months = [day0_to_md(d)[0] for d in range(365)]

    for p in pool:
        months = infer_allowed_months(p, lang)
        p["_allowedMonths"] = months
        valid_d = {d for d in range(365) if day_months[d] in months}
        if p.get("allowedDays"):
            valid_d &= set(p["allowedDays"])
        allowed_days_per_poem.append(valid_d)

    # 1. Place hard fixedDate pins (and pairedAfter pins attached to a fixedDate)
    slots: list[int | None] = [None] * 365
    locked: list[bool] = [False] * 365
    placed: set[int] = set()

    title_to_idx = {p["title"]: i for i, p in enumerate(pool)}

    for idx, p in enumerate(pool):
        if p.get("fixedDate"):
            m, dom = p["fixedDate"]
            d0 = md_to_day0(m, dom)
            if slots[d0] is not None:
                other = pool[slots[d0]]
                raise ValueError(
                    f"[{lang}] Duplicate fixedDate {m:02d}-{dom:02d}: '{p['title']}' vs '{other['title']}'"
                )
            slots[d0] = idx
            locked[d0] = True
            placed.add(idx)

    # Handle pairedAfter (e.g. Raleigh right after Marlowe, Odoevsky right after Pushkin)
    for idx, p in enumerate(pool):
        target_title = p.get("pairedAfter")
        if not target_title or idx in placed:
            continue
        lead_idx = title_to_idx.get(target_title)
        if lead_idx is None:
            raise ValueError(f"[{lang}] pairedAfter target '{target_title}' not found for '{p['title']}'")
        if lead_idx in placed:
            lead_day = slots.index(lead_idx)
            follow_day = (lead_day + 1) % 365
            if slots[follow_day] is not None:
                raise ValueError(f"[{lang}] pairedAfter slot {follow_day+1} already occupied!")
            slots[follow_day] = idx
            locked[follow_day] = True
            placed.add(idx)
        else:
            # Place both lead_idx and idx together on an open 2-day window matching both allowed_days
            common_starts = [
                d for d in range(365)
                if slots[d] is None and slots[(d + 1) % 365] is None
                and d in allowed_days_per_poem[lead_idx]
                and ((d + 1) % 365) in allowed_days_per_poem[idx]
            ]
            if not common_starts:
                raise ValueError(f"[{lang}] No valid 2-day window for pair '{target_title}' -> '{p['title']}'")
            chosen_d = rng.choice(common_starts)
            slots[chosen_d] = lead_idx
            slots[(chosen_d + 1) % 365] = idx
            locked[chosen_d] = True
            locked[(chosen_d + 1) % 365] = True
            placed.add(lead_idx)
            placed.add(idx)

    # Verify locked neighbors don't violate adjacency
    for d in range(365):
        nd = (d + 1) % 365
        if slots[d] is not None and slots[nd] is not None:
            pa, pb = pool[slots[d]], pool[slots[nd]]
            if pa["author"] == pb["author"] or pa["era"] == pb["era"] or pa["style"] == pb["style"]:
                raise ValueError(
                    f"[{lang}] Locked days {d+1} ('{pa['title']}') and {nd+1} ('{pb['title']}') "
                    f"share author/era/style: ({pa['author']},{pa['era']},{pa['style']}) vs ({pb['author']},{pb['era']},{pb['style']})"
                )

    # 2. Place remaining poems most-constrained-first (smallest allowed_days set first)
    unplaced = [i for i in range(365) if i not in placed]
    rng.shuffle(unplaced)
    unplaced.sort(key=lambda i: len(allowed_days_per_poem[i]))

    for idx in unplaced:
        candidates = [d for d in allowed_days_per_poem[idx] if slots[d] is None]
        if not candidates:
            raise ValueError(
                f"[{lang}] No open day left in allowedMonths={pool[idx]['_allowedMonths']} for '{pool[idx]['title']}'"
            )
        # Pick candidate minimizing immediate neighbor conflict
        best_d = min(
            candidates,
            key=lambda d: sum(
                (100 if pool[slots[nb]]["author"] == pool[idx]["author"] else 0)
                + (20 if pool[slots[nb]]["era"] == pool[idx]["era"] else 0)
                + (20 if pool[slots[nb]]["style"] == pool[idx]["style"] else 0)
                for nb in ((d - 1) % 365, (d + 1) % 365)
                if slots[nb] is not None
            ) + rng.random(),
        )
        slots[best_d] = idx
        placed.add(idx)

    order: list[int] = [s for s in slots if s is not None]
    assert len(order) == 365

    # 3. Constraint-preserving optimizer (only swaps unlocked positions i, j where both poems allow the new day!)
    unlocked_days = [d for d in range(365) if not locked[d]]

    def adj_conflict(d1: int, d2: int) -> int:
        p1, p2 = pool[order[d1]], pool[order[d2]]
        c = 0
        if p1["author"] == p2["author"]:
            c += 1000
        if p1["era"] == p2["era"]:
            c += 200
        if p1["style"] == p2["style"]:
            c += 200
        return c

    def pos_cost(d: int) -> int:
        prev_d = (d - 1) % 365
        next_d = (d + 1) % 365
        c = adj_conflict(prev_d, d) + adj_conflict(d, next_d)
        a = pool[order[d]]["author"]
        for delta in range(-9, 10):
            if delta != 0 and pool[order[(d + delta) % 365]]["author"] == a:
                c += (10 - abs(delta)) * 5
        # Soft two-day era/style diversity bonus
        for delta in (-2, 2):
            other = pool[order[(d + delta) % 365]]
            if other["era"] == pool[order[d]]["era"]:
                c += 2
            if other["style"] == pool[order[d]]["style"]:
                c += 2
        return c

    def hard_violations() -> int:
        v = 0
        for d in range(365):
            if adj_conflict(d, (d + 1) % 365) > 0:
                v += 1
        return v

    # Simulated annealing + greedy polish
    temp = 25.0
    for step in range(45_000):
        if step % 3000 == 0 and hard_violations() == 0 and step >= 15_000:
            break
        i, j = rng.sample(unlocked_days, 2)
        pi, pj = order[i], order[j]
        if j not in allowed_days_per_poem[pi] or i not in allowed_days_per_poem[pj]:
            continue
        affected = {
            (i - 1) % 365, i, (i + 1) % 365,
            (j - 1) % 365, j, (j + 1) % 365,
        }
        before = sum(pos_cost(d) for d in affected)
        order[i], order[j] = pj, pi
        after = sum(pos_cost(d) for d in affected)
        diff = after - before
        if diff <= 0 or (temp > 0.1 and rng.random() < math.exp(-diff / temp)):
            pass
        else:
            order[i], order[j] = pi, pj
        temp = max(0.05, temp * 0.99985)

    # Deterministic greedy zero-violation pass if any residual violation remains
    if hard_violations() > 0:
        for _ in range(40):
            if hard_violations() == 0:
                break
            for i in unlocked_days:
                if adj_conflict((i - 1) % 365, i) == 0 and adj_conflict(i, (i + 1) % 365) == 0:
                    continue
                pi = order[i]
                for j in unlocked_days:
                    if i == j:
                        continue
                    pj = order[j]
                    if j not in allowed_days_per_poem[pi] or i not in allowed_days_per_poem[pj]:
                        continue
                    affected = {(i - 1) % 365, i, (i + 1) % 365, (j - 1) % 365, j, (j + 1) % 365}
                    before = sum(pos_cost(d) for d in affected)
                    order[i], order[j] = pj, pi
                    after = sum(pos_cost(d) for d in affected)
                    if after < before:
                        break
                    order[i], order[j] = pi, pj

    rem_v = hard_violations()
    if rem_v > 0:
        raise RuntimeError(f"[{lang}] Could not eliminate {rem_v} adjacent author/era/style conflicts; check era/style balance!")

    scheduled = []
    for day0, idx in enumerate(order):
        p = pool[idx]
        month, dom = day0_to_md(day0)
        entry = {
            "id": f"{lang}-{day0 + 1:03d}",
            "day": day0 + 1,
            "month": month,
            "dayOfMonth": dom,
            "title": p["title"].strip(),
            "author": p["author"].strip(),
            "authorBirth": p.get("authorBirth"),
            "authorDeath": p.get("authorDeath"),
            "year": p.get("year"),
            "collection": (p.get("collection") or "").strip(),
            "era": p["era"].strip(),
            "style": p["style"].strip(),
            "text": p["text"].strip("\n"),
            "source": p["source"].strip(),
        }
        if p.get("prose"):
            entry["prose"] = True
        if p.get("sourceYear") is not None:
            entry["sourceYear"] = p["sourceYear"]
        if p.get("posthumousPre1931"):
            entry["posthumousPre1931"] = True
        if p.get("medievalEdition"):
            entry["medievalEdition"] = True
        if p.get("allowClassicalERhyme"):
            entry["allowClassicalERhyme"] = True
        if p.get("allowSourceComposite"):
            entry["allowSourceComposite"] = True
        if p.get("allowMidSentenceBreak"):
            entry["allowMidSentenceBreak"] = True
        if p.get("allowLongSummit"):
            entry["allowLongSummit"] = True
        if p.get("allowSpecialSonnet"):
            entry["allowSpecialSonnet"] = True
        if p.get("fixedDate"):
            entry["fixedDate"] = p["fixedDate"]
        if len(p["_allowedMonths"]) < 12:
            entry["allowedMonths"] = p["_allowedMonths"]
        scheduled.append(entry)
    return scheduled


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: schedule_corpus.py <lang> <raw_json_in> <scheduled_json_out>", file=sys.stderr)
        sys.exit(1)
    lang, in_path, out_path = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    raw = json.loads(in_path.read_text(encoding="utf-8"))
    out = schedule_poems(raw, lang)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Scheduled {len(out)} poems for {lang} -> {out_path}")
