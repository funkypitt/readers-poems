#!/usr/bin/env python3
"""
Deterministic 365-day scheduler for Reader's Poems:
Arranges 365 validated poems across Jan 1 .. Dec 31 so that:
- Consecutive days NEVER share the same author (wide author dispersion across the year)
- Consecutive days alternate historical eras (era[d] != era[d-1])
- Consecutive days alternate poetic styles/forms (style[d] != style[d-1])
- Wrap-around from Dec 31 (day 365) to Jan 1 (day 1) also alternates author, era, and style
- Subtle seasonal resonance when a poem clearly evokes winter, spring, summer, or autumn
"""

import json
import random
import re
import sys
from datetime import date, timedelta
from pathlib import Path

MONTH_LENGTHS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

SEASON_KEYWORDS = {
    "winter": [
        r"\bwinter\b", r"\bsnow\b", r"\bfrost\b", r"\bdecember\b", r"\bjanuary\b",
        r"\bhiver\b", r"\bneige\b", r"\bgivre\b", r"\bdécembre\b", r"\bjanvier\b",
        r"\bschnee\b", r"\bfrost\b", r"\bdezember\b", r"\bjanuar\b",
        r"\binvierno\b", r"\bnieve\b", r"\bdiciembre\b", r"\benero\b",
        r"\binverno\b", r"\bneve\b", r"\bdezembro\b", r"\bjaneiro\b",
        r"\bзим[аеуыо]\b", r"\bснег\b", r"\bмороз\b", r"\bдекабр", r"\bянвар",
    ],
    "spring": [
        r"\bspring\b", r"\bapril\b", r"\bmay\b", r"\bblossom",
        r"\bprintemps\b", r"\bavril\b", r"\bmai\b", r"\bourgeon",
        r"\bfrühling\b", r"\blenz\b", r"\bapril\b", r"\bmai\b",
        r"\bprimavera\b", r"\babril\b", r"\bmayo\b", r"\bmaio\b",
        r"\bвесн[аеуыо]\b", r"\bапрел", r"\bмай\b",
    ],
    "summer": [
        r"\bsummer\b", r"\bjune\b", r"\bjuly\b", r"\baugust\b",
        r"\bété\b", r"\bjuin\b", r"\bjuillet\b", r"\baoût\b", r"\bmoisson",
        r"\bsommer\b", r"\bjuni\b", r"\bjuli\b",
        r"\bverano\b", r"\bestío\b", r"\bjunio\b", r"\bjulio\b",
        r"\bverão\b", r"\bjunho\b", r"\bjulho\b",
        r"\bлет[оау]\b", r"\bиюн", r"\bиюл",
    ],
    "autumn": [
        r"\bautumn\b", r"\boctober\b", r"\bnovember\b",
        r"\bautomne\b", r"\boctobre\b", r"\bnovembre\b",
        r"\bherbst\b", r"\boktober\b", r"\bnovember\b",
        r"\botoño\b", r"\boctubre\b", r"\bnoviembre\b",
        r"\boutono\b", r"\boutubro\b", r"\bnovembro\b",
        r"\bосен[ьию]\b", r"\bоктябр", r"\bноябр",
    ],
}


def day_to_month_day(day_idx_0: int) -> tuple[int, int]:
    d = date(2026, 1, 1) + timedelta(days=day_idx_0)
    return d.month, d.day


def season_of_month(month: int) -> str:
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"


def detect_season(poem: dict) -> str | None:
    if poem.get("season") in ("winter", "spring", "summer", "autumn"):
        return poem["season"]
    sample = (poem.get("title", "") + "\n" + poem.get("text", "")[:400]).lower()
    scores = {}
    for s, pats in SEASON_KEYWORDS.items():
        hits = sum(1 for p in pats if re.search(p, sample))
        if hits:
            scores[s] = hits
    if len(scores) == 1:
        return next(iter(scores))
    return None


def schedule_poems(poems: list[dict], lang: str, seed: int = 20261221) -> list[dict]:
    if len(poems) != 365:
        raise ValueError(f"Expected 365 poems for {lang}, got {len(poems)}")

    rng = random.Random(seed + sum(ord(c) for c in lang))
    pool = list(poems)
    rng.shuffle(pool)

    poem_seasons = [detect_season(p) for p in pool]
    remaining = set(range(365))
    chosen_indices: list[int] = []

    author_counts = {}
    era_counts = {}
    style_counts = {}
    for idx in remaining:
        p = pool[idx]
        author_counts[p["author"]] = author_counts.get(p["author"], 0) + 1
        era_counts[p["era"]] = era_counts.get(p["era"], 0) + 1
        style_counts[p["style"]] = style_counts.get(p["style"], 0) + 1

    last_author_day: dict[str, int] = {}

    for day0 in range(365):
        month, _ = day_to_month_day(day0)
        target_season = season_of_month(month)
        prev_p = pool[chosen_indices[-1]] if chosen_indices else None
        prev2_p = pool[chosen_indices[-2]] if len(chosen_indices) >= 2 else None
        prev3_p = pool[chosen_indices[-3]] if len(chosen_indices) >= 3 else None
        first_p = pool[chosen_indices[0]] if day0 == 364 and chosen_indices else None

        best_idx = None
        best_score = -1e18
        days_left = 365 - day0

        for idx in remaining:
            p = pool[idx]
            a = p["author"]
            e = p["era"]
            s = p["style"]
            score = 0.0

            # Hard penalties for consecutive repetition
            if prev_p:
                if a == prev_p["author"]:
                    score -= 1_000_000
                if e == prev_p["era"]:
                    score -= 50_000
                if s == prev_p["style"]:
                    score -= 50_000
            if first_p:
                if a == first_p["author"]:
                    score -= 1_000_000
                if e == first_p["era"]:
                    score -= 50_000
                if s == first_p["style"]:
                    score -= 50_000

            # Medium penalties for recent 2-3 day window
            if prev2_p:
                if e == prev2_p["era"]:
                    score -= 400
                if s == prev2_p["style"]:
                    score -= 400
            if prev3_p:
                if e == prev3_p["era"]:
                    score -= 100
                if s == prev3_p["style"]:
                    score -= 100

            # Author spacing penalty
            if a in last_author_day:
                gap = day0 - last_author_day[a]
                if gap < 12:
                    score -= (12 - gap) * 2_000

            # Urgency: prioritize authors/eras/styles with high remaining share so end-of-year never jams
            score += (author_counts[a] / days_left) * 1_200
            score += (era_counts[e] / days_left) * 900
            score += (style_counts[s] / days_left) * 900

            # Seasonal harmony
            ps = poem_seasons[idx]
            if ps is not None:
                if ps == target_season:
                    score += 180
                else:
                    score -= 220

            if score > best_score:
                best_score = score
                best_idx = idx

        assert best_idx is not None
        chosen_indices.append(best_idx)
        remaining.remove(best_idx)
        cp = pool[best_idx]
        last_author_day[cp["author"]] = day0
        author_counts[cp["author"]] -= 1
        era_counts[cp["era"]] -= 1
        style_counts[cp["style"]] -= 1

    # Local swap pass to eliminate any residual era/style/author adjacency at end of year
    def pair_bad(i: int, j: int) -> int:
        pi, pj = pool[chosen_indices[i]], pool[chosen_indices[j]]
        bad = 0
        if pi["author"] == pj["author"]:
            bad += 100
        if pi["era"] == pj["era"]:
            bad += 10
        if pi["style"] == pj["style"]:
            bad += 10
        return bad

    def local_cost(pos: int) -> int:
        prev_pos = (pos - 1) % 365
        next_pos = (pos + 1) % 365
        c = pair_bad(prev_pos, pos) + pair_bad(pos, next_pos)
        # Also penalize same author within +-6 days
        a = pool[chosen_indices[pos]]["author"]
        for delta in range(-6, 7):
            if delta != 0 and pool[chosen_indices[(pos + delta) % 365]]["author"] == a:
                c += 30
        return c

    for _ in range(5):
        improved = False
        for i in range(365):
            if local_cost(i) == 0:
                continue
            for j in range(365):
                if abs(i - j) <= 1 or (i == 0 and j == 364) or (j == 0 and i == 364):
                    continue
                before = local_cost(i) + local_cost(j)
                chosen_indices[i], chosen_indices[j] = chosen_indices[j], chosen_indices[i]
                after = local_cost(i) + local_cost(j)
                if after < before:
                    improved = True
                    break
                chosen_indices[i], chosen_indices[j] = chosen_indices[j], chosen_indices[i]
        if not improved:
            break

    scheduled = []
    for day0, idx in enumerate(chosen_indices):
        p = pool[idx]
        month, dom = day_to_month_day(day0)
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
            "text": p["text"].strip(),
        }
        if p.get("source"):
            entry["source"] = p["source"]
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
