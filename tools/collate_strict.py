#!/usr/bin/env python3
"""
Strict word and boundary report for Reader's Poems. Report only: it never fails a build.

For every poem it aligns each verse line with its cached source and lists:
- WORD     a word of the poem that differs from the source by more than spelling
           (accents, doubled letters and the regular historical spellings folded by collate_corpus);
- EXTRA    a poem line with no counterpart in the source;
- MISSING  source lines skipped between two matched poem lines;
- BEFORE   verse lines stand in the source above the first poem line, before any title or number;
- AFTER    verse lines stand in the source below the last poem line, before any title or number.

Every finding needs a human reading: deliberate, documented emendations and modernised spellings show
up here too, short unpunctuated verse lines are taken for titles, and in a book the next poem
may be taken for a continuation when it has no title. `--selftest` plants defects
(one replaced word, last stanza removed, last line removed) and prints how many the report catches.

Usage: collate_strict.py [--selftest] [lang ...]
"""

from __future__ import annotations

import difflib
import json
import random
import re
import sys
from pathlib import Path

from collate_corpus import ROOT, SourceCacheIndex, extract_plain_lines_from_source, fold_for_alignment

SKIP_LINE = re.compile(r"^(?:[IVXLCDM]+\.?|\d+\.|\*\s*\*\s*\*|…+|THE EPITAPH\.?|GRAND CHORUS\.?)$", re.I)
WORD = re.compile(r"[^\W\d_]+(?:[’'\-][^\W\d_]+)*", re.UNICODE)


def words(line: str, lang: str) -> list[tuple[str, str]]:
    """(raw word, folded word) pairs; apostrophes and hyphens split so elisions compare cleanly."""
    out = []
    for w in WORD.findall(line):
        for part in re.split(r"[’'\-]", w):
            f = fold_for_alignment(part, lang)
            if f:
                out.append((part, f))
    return out


def same_word(a: str, b: str) -> bool:
    if a == b:
        return True
    if min(len(a), len(b)) <= 3:
        return False
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.84


def line_word_diffs(p_line: str, s_line: str, lang: str) -> list[str]:
    pw, sw = words(p_line, lang), words(s_line, lang)
    pf, sf = [f for _, f in pw], [f for _, f in sw]
    if "".join(pf) == "".join(sf):
        return []
    diffs = []
    sm = difflib.SequenceMatcher(None, pf, sf, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        a, b = pw[i1:i2], sw[j1:j2]
        if "".join(f for _, f in a) == "".join(f for _, f in b):
            continue
        if len(a) == len(b) and all(same_word(x[1], y[1]) for x, y in zip(a, b)):
            continue
        diffs.append(f"« {' '.join(r for r, _ in a) or '∅'} » / source « {' '.join(r for r, _ in b) or '∅'} »")
    return diffs


HEADING_END = re.compile(r"[,;:.!?…—–»”\"')]$")


def _is_heading(line: str) -> bool:
    """A title, number or section mark between two poems: where the neighbouring verse stops."""
    if SKIP_LINE.match(line) or re.match(r"^[\W\d_]+$", line):
        return True
    letters = [c for c in line if c.isalpha()]
    if letters and all(c.isupper() for c in letters):
        return True
    return len(WORD.findall(line)) <= 7 and not HEADING_END.search(line)


def _run(s_lines: list[str], sf: list[str], rng: range) -> list[str]:
    """Verse lines met from a poem boundary outwards, up to the first heading (blank lines skipped)."""
    out = []
    for k in rng:
        if not s_lines[k]:
            continue
        if _is_heading(s_lines[k]) or len(sf[k]) <= 6:
            break
        out.append(s_lines[k])
    return out


def collate_strict(lang: str, poem_text: str, source_raw: str) -> list[str]:
    p_lines = [ln.strip() for ln in poem_text.split("\n") if ln.strip() and not SKIP_LINE.match(ln.strip())]
    s_lines = extract_plain_lines_from_source(source_raw, keep_blank=True)
    if not p_lines or not s_lines:
        return ["EXTRA  poem or source empty"]
    pf = [fold_for_alignment(x, lang) for x in p_lines]
    sf = [fold_for_alignment(x, lang) if x else "" for x in s_lines]

    # Anchor: the source offset on which most poem lines agree, then a monotone alignment near it.
    pos: dict[str, list[int]] = {}
    for j, f in enumerate(sf):
        if len(f) >= 7:
            pos.setdefault(f, []).append(j)
    votes: dict[int, int] = {}
    for i, f in enumerate(pf):
        for j in pos.get(f, ()):
            b = (j - i) // 30
            for k in (b - 1, b, b + 1):
                votes[k] = votes.get(k, 0) + (2 if k == b else 1)
    start = max(0, max(votes, key=votes.get) * 30 - 40) if votes else 0
    end = min(len(sf), start + len(pf) * 3 + 160)

    findings: list[str] = []
    matched: list[int] = []
    cursor = start
    for i, (pl, f) in enumerate(zip(p_lines, pf), start=1):
        if len(f) <= 2:
            continue
        best, best_j = 0.0, -1
        for j in range(cursor, min(end, cursor + 60)):
            if not sf[j]:
                continue
            if sf[j] == f:
                best, best_j = 1.0, j
                break
            r = difflib.SequenceMatcher(None, f, sf[j]).ratio()
            if r > best + (0.08 if best_j >= 0 else 0):
                best, best_j = r, j
        if best < 0.6 or best_j < 0:
            findings.append(f"EXTRA  l.{i} « {pl} » (aucun vers proche dans la source)")
            continue
        if best < 1.0:
            for d in line_word_diffs(pl, s_lines[best_j], lang):
                findings.append(f"WORD   l.{i} {d}")
        if matched:
            skipped = [s_lines[k] for k in range(matched[-1] + 1, best_j) if sf[k] and len(sf[k]) > 6]
            if skipped:
                findings.append(f"MISSING après l.{i - 1}: {len(skipped)} vers de la source, dont « {skipped[0]} »")
        matched.append(best_j)
        cursor = best_j + 1

    if matched:
        first, last = matched[0], matched[-1]
        above = _run(s_lines, sf, range(first - 1, max(-1, first - 9), -1))
        below = _run(s_lines, sf, range(last + 1, min(len(s_lines), last + 9)))
        if above:
            findings.append(f"BEFORE {len(above)} vers de la source au-dessus du premier, dont « {above[0]} »")
        if below:
            findings.append(f"AFTER  {len(below)} vers de la source après le dernier, dont « {below[0]} »")
    return findings


def load(lang: str) -> list[dict]:
    return json.loads((ROOT / "poems" / f"poems_{lang}.json").read_text(encoding="utf-8"))


def report(langs: list[str]) -> None:
    idx = SourceCacheIndex()
    for lg in langs:
        total = flagged = 0
        for p in sorted(load(lg), key=lambda p: p["day"]):
            if p.get("prose"):
                continue
            raw, _ = idx.resolve_url(p["source"])
            total += 1
            fs = collate_strict(lg, p["text"], raw) if raw else ["EXTRA  source absente du cache"]
            if fs:
                flagged += 1
                print(f"[{lg} j{p['day']}] {p['author']} — {p['title']}")
                for f in fs[:12]:
                    print("   ", f)
                if len(fs) > 12:
                    print(f"    … {len(fs) - 12} autres")
        print(f"=== {lg.upper()}: {flagged} poèmes à relire sur {total} (hors proses) ===\n")


def selftest(langs: list[str]) -> None:
    idx = SourceCacheIndex()
    rng = random.Random(7)
    for lg in langs:
        res = {"mot remplacé": [0, 0], "dernière strophe ôtée": [0, 0], "dernier vers ôté": [0, 0]}
        for p in load(lg):
            if p.get("prose"):
                continue
            raw, _ = idx.resolve_url(p["source"])
            if not raw:
                continue
            base = set(collate_strict(lg, p["text"], raw))
            lines = p["text"].split("\n")
            cand = [k for k, ln in enumerate(lines) if len(WORD.findall(ln)) >= 4]
            if cand:
                k = rng.choice(cand)
                ws = [m for m in WORD.finditer(lines[k]) if len(m.group()) >= 5]
                if ws:
                    m = rng.choice(ws)
                    mut = lines[:]
                    mut[k] = lines[k][: m.start()] + m.group()[::-1] + lines[k][m.end():]
                    res["mot remplacé"][1] += 1
                    res["mot remplacé"][0] += bool(set(collate_strict(lg, "\n".join(mut), raw)) - base)
            stanzas = p["text"].split("\n\n")
            if len(stanzas) >= 3:
                res["dernière strophe ôtée"][1] += 1
                res["dernière strophe ôtée"][0] += bool(set(collate_strict(lg, "\n\n".join(stanzas[:-1]), raw)) - base)
            body = [ln for ln in lines if ln.strip()]
            if len(body) >= 6:
                cut = p["text"].rstrip()
                cut = cut[: cut.rfind("\n")]
                res["dernier vers ôté"][1] += 1
                res["dernier vers ôté"][0] += bool(set(collate_strict(lg, cut, raw)) - base)
        print(f"{lg}: " + " | ".join(f"{k}: {a}/{b} détectés" for k, (a, b) in res.items()))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")] or ["en", "fr", "de", "es", "pt", "ru"]
    (selftest if "--selftest" in sys.argv else report)(args)
