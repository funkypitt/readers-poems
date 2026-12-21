#!/usr/bin/env python3
"""
Strict validator for Reader's Poems 6 x 365 public-domain poetry corpus.
Checks count, calendar dates, worldwide public-domain status (2026), text cleanliness,
orthography (including modern Russian orthography), uniqueness, author breadth,
and day-to-day era/style/author alternation.
"""

import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_AUTHORS_SUBSTR = [
    # Post-1955 deaths or special copyright extensions
    "brecht", "gottfried benn", "hermann hesse", "paul celan", "ingeborg bachmann", "erich kästner",
    "robert frost", "t. s. eliot", "t.s. eliot", "e. e. cummings", "ezra pound", "w. h. auden",
    "sylvia plath", "dylan thomas", "langston hughes", "william carlos williams", "marianne moore",
    "siegfried sassoon", "walter de la mare", "carl sandburg",
    "juan ramón jiménez", "gabriela mistral", "pablo neruda", "octavio paz", "jorge luis borges",
    "rafael alberti", "vicente aleixandre", "luis cernuda", "pedro salinas", "jorge guillén",
    "gerardo diego", "dámaso alonso", "manuel machado", "nicolás guillén",
    "carlos drummond", "cecília meireles", "manuel bandeira", "vinicius de moraes", "sophia de mello",
    "miguel torga", "josé régio", "jorge de sena",
    "jacques prévert", "louis aragon", "henri michaux", "francis ponge", "rené char", "saint-john perse",
    "jules supervielle", "jean cocteau", "pierre reverdy", "blaise cendrars", "boris vian",
    # French WWII Morts pour la France (+30 yr extension)
    "max jacob", "robert desnos", "saint-pol-roux", "benjamin fondane",
    # Russian post-1955 OR posthumously rehabilitated Soviet repressed authors (Art. 1281 GK RF)
    "ахматова", "пастернак", "бродский", "заболоцкий", "тарковский", "твардовский",
    "гумилёв", "гумилев", "мандельштам", "клюев", "хармс", "введенский", "корнилов", "нарбут",
    "павел васильев",
]

BAD_PATTERNS = [
    r"\[\[", r"\]\]", r"\{\{", r"\}\}",
    r"<poem", r"</poem", r"<div", r"<span", r"<br", r"<ref", r"</p>",
    r"&nbsp;", r"&#\d+;", r"https?://",
    r"wikisource", r"викитека", r"gutenberg",
    r"\[\.\.\.\]", r"\[…\]",
    r"\[\d+\]",
]

RU_OLD_CHARS = set("ѣѢѳѲіІѵѴ")


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\W_]+", "", s)


def validate_language(lang: str, path: Path | None = None) -> list[str]:
    errors: list[str] = []
    p = path or (ROOT / "poems" / f"poems_{lang}.json")
    if not p.exists():
        return [f"[{lang}] Missing file: {p}"]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"[{lang}] Invalid JSON: {e}"]

    if not isinstance(data, list) or len(data) != 365:
        return [f"[{lang}] Expected list of 365 poems, got {len(data) if isinstance(data, list) else type(data)}"]

    max_death = 1945 if lang == "es" else 1955
    seen_title_author = set()
    seen_text_hash = set()
    seen_opening = set()
    authors = Counter()
    eras = Counter()
    styles = Counter()

    for i, item in enumerate(data):
        day = i + 1
        exp_date = date(2026, 1, 1) + timedelta(days=i)
        prefix = f"[{lang} day {day} ({item.get('title', '?')} — {item.get('author', '?')})]"

        if item.get("day") != day:
            errors.append(f"{prefix} day={item.get('day')} != {day}")
        if item.get("month") != exp_date.month or item.get("dayOfMonth") != exp_date.day:
            errors.append(f"{prefix} date=({item.get('month')},{item.get('dayOfMonth')}) != ({exp_date.month},{exp_date.day})")

        title = (item.get("title") or "").strip()
        author = (item.get("author") or "").strip()
        era = (item.get("era") or "").strip()
        style = (item.get("style") or "").strip()
        text = (item.get("text") or "").strip()

        if not title or not author or not era or not style or not text:
            errors.append(f"{prefix} empty required string field")
            continue

        low_author = author.lower()
        for bad_a in FORBIDDEN_AUTHORS_SUBSTR:
            if bad_a in low_author:
                errors.append(f"{prefix} forbidden/copyright-risk author '{author}' (matched '{bad_a}')")

        death = item.get("authorDeath")
        if death is not None:
            if not isinstance(death, int) or death > max_death:
                errors.append(f"{prefix} authorDeath={death} exceeds public-domain cutoff {max_death}")
        else:
            # Only anonymous/medieval allowed null death year
            if not any(w in low_author for w in ("anon", "anón", "anôn", "неизвест", "народн", "romancero", "cantiga", "ballad")):
                errors.append(f"{prefix} missing authorDeath for non-anonymous author '{author}'")

        year = item.get("year")
        if not isinstance(year, int) or year > 1930 or year < 800:
            errors.append(f"{prefix} invalid or post-1930 year={year} (must be int <= 1930 for US+worldwide PD)")

        lines = [ln for ln in text.split("\n") if ln.strip()]
        if len(lines) < 6 or len(lines) > 120:
            errors.append(f"{prefix} verse line count {len(lines)} outside [6, 120]")

        if "\n\n\n" in text:
            errors.append(f"{prefix} contains triple newline")

        for pat in BAD_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE) or re.search(pat, title, flags=re.IGNORECASE):
                errors.append(f"{prefix} contains markup/artifact pattern '{pat}'")

        # Check margin line numbers
        for ln in lines:
            if re.search(r"(?<=\S)\s{3,}\d{1,3}\s*$", ln) or re.match(r"^\d{1,3}\s*$", ln.strip()):
                # Allow short Roman numerals I, II, III, IV as section headers, reject bare Arabic digits
                errors.append(f"{prefix} bare or margin Arabic line number in '{ln[:40]}'")
                break

        if lang == "ru":
            letters = [c for c in text if c.isalpha()]
            cyr = [c for c in letters if "\u0400" <= c <= "\u04ff"]
            if not letters or len(cyr) / len(letters) < 0.80:
                errors.append(f"{prefix} Russian poem has <80% Cyrillic letters")
            if any(c in RU_OLD_CHARS for c in text) or any(c in RU_OLD_CHARS for c in title):
                errors.append(f"{prefix} contains pre-1918 Russian letters (ѣ/ѳ/і/ѵ)")
            if re.search(r"[а-яА-ЯёЁ]ъ(?![а-яА-ЯёЁ])", text):
                errors.append(f"{prefix} contains pre-1918 word-final 'ъ'")

        ta_key = (norm_key(author), norm_key(title))
        if ta_key in seen_title_author:
            errors.append(f"{prefix} duplicate (author, title)")
        seen_title_author.add(ta_key)

        t_key = norm_key(text)
        if t_key in seen_text_hash:
            errors.append(f"{prefix} duplicate poem full text")
        seen_text_hash.add(t_key)

        open_key = t_key[:55]
        if len(open_key) >= 30 and open_key in seen_opening:
            errors.append(f"{prefix} duplicate poem opening lines")
        seen_opening.add(open_key)

        authors[author] += 1
        eras[era] += 1
        styles[style] += 1

    if len(authors) < 30:
        errors.append(f"[{lang}] Too few distinct authors: {len(authors)} (need >= 30)")
    for a, cnt in authors.most_common(5):
        if cnt > 15:
            errors.append(f"[{lang}] Author '{a}' has {cnt} poems (max 15)")
    if len(eras) < 5:
        errors.append(f"[{lang}] Too few distinct eras: {len(eras)} ({dict(eras)}) — need >= 5")
    if len(styles) < 5:
        errors.append(f"[{lang}] Too few distinct styles: {len(styles)} ({dict(styles)}) — need >= 5")

    same_author_adj = 0
    same_era_adj = 0
    same_style_adj = 0
    for i in range(365):
        a, b = data[i], data[(i + 1) % 365]
        if a["author"] == b["author"]:
            same_author_adj += 1
        if a["era"] == b["era"]:
            same_era_adj += 1
        if a["style"] == b["style"]:
            same_style_adj += 1

    if same_author_adj > 0:
        errors.append(f"[{lang}] {same_author_adj} adjacent days share the same author (must be 0)")
    if same_era_adj > 5:
        errors.append(f"[{lang}] {same_era_adj} adjacent days share the same era (must be <= 5)")
    if same_style_adj > 5:
        errors.append(f"[{lang}] {same_style_adj} adjacent days share the same style (must be <= 5)")

    if not errors:
        print(
            f"OK [{lang}]: 365 poems, {len(authors)} poets, {len(eras)} eras, {len(styles)} styles | "
            f"adj repeats: author={same_author_adj}, era={same_era_adj}, style={same_style_adj}"
        )
    return errors


def main():
    langs = sys.argv[1:] or ["en", "fr", "de", "es", "pt", "ru"]
    all_errors = []
    for lg in langs:
        errs = validate_language(lg)
        all_errors.extend(errs)
    if all_errors:
        print(f"\nVALIDATION FAILED ({len(all_errors)} errors):", file=sys.stderr)
        for e in all_errors[:60]:
            print("  -", e, file=sys.stderr)
        if len(all_errors) > 60:
            print(f"  ... and {len(all_errors) - 60} more", file=sys.stderr)
        sys.exit(1)
    print("\nALL REQUESTED LANGUAGES PASSED 100%!")


if __name__ == "__main__":
    main()
