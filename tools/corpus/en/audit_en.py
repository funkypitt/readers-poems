#!/usr/bin/env python3
"""
Comprehensive philological, orthographic, structural, and calendar audit of `poems/poems_en.json` (v1.1).
Verifies every single defect reported in `problemes_critiques.md` and `docs/audit-2026-12-22/review_en.md`.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

POEMS_PATH = Path("/home/freedomfighter/code/readers-poems/poems/poems_en.json")
SOURCES_MD_PATH = Path("/home/freedomfighter/code/readers-poems/tools/corpus/en/SOURCES.md")

AMERICAN_POETS = {
    "Anne Bradstreet", "Philip Freneau", "Phillis Wheatley", "William Cullen Bryant",
    "Ralph Waldo Emerson", "Edgar Allan Poe", "Henry Wadsworth Longfellow",
    "John Greenleaf Whittier", "Oliver Wendell Holmes", "Julia Ward Howe",
    "Herman Melville", "Walt Whitman", "Emily Dickinson", "Emma Lazarus",
    "Edwin Arlington Robinson", "Stephen Crane", "James Weldon Johnson",
    "Paul Laurence Dunbar", "Amy Lowell", "Vachel Lindsay", "Sara Teasdale",
    "Elinor Wylie", "Alan Seeger", "Hart Crane",
}

WOMEN_POETS = {
    "Queen Elizabeth I", "Anne Bradstreet", "Katherine Philips", "Aphra Behn",
    "Anne Finch, Countess of Winchilsea", "Jean Elliot", "Charlotte Smith",
    "Phillis Wheatley", "Carolina Oliphant, Lady Nairne", "Felicia Dorothea Hemans",
    "Elizabeth Barrett Browning", "Emily Brontë", "Julia Ward Howe",
    "Emily Dickinson", "Christina Rossetti", "Alice Meynell", "Emma Lazarus",
    "Toru Dutt", "E. Pauline Johnson", "Charlotte Mew", "Amy Lowell",
    "Sara Teasdale", "Elinor Wylie",
}

IRISH_POETS = {
    "Jonathan Swift", "Oliver Goldsmith", "Thomas Moore", "Charles Wolfe",
    "Oscar Wilde", "W. B. Yeats", "James Joyce",
}

SCOTTISH_POETS = {
    "Jean Elliot", "John Logan", "Carolina Oliphant, Lady Nairne", "Robert Burns",
    "Sir Walter Scott", "Thomas Campbell", "Robert Louis Stevenson",
}

COMMONWEALTH_POETS = {
    "John McCrae": "Canada",
    "E. Pauline Johnson": "Canada",
    "Archibald Lampman": "Canada",
    "A. B. “Banjo” Paterson": "Australia",
    "Henry Lawson": "Australia",
    "Toru Dutt": "India",
}

OLD_SPELLING_WATCH = re.compile(
    r"\b(?:sinne|sinnes|warre|sleepe|poyson|dreadfull|ungratefull|peacefull|restlesnesse|"
    r"glasse|guiltie|dayes|daies|barkes|alwaies|crouds|fornace|sodayne|shiveringe|"
    r"groanes|yoak|milde|waite|raggs|harmes|unkindely|mistresse|imbrace|armes|ydly|"
    r"senceless|wyped|agayne|lyfe|clene|falne|runne|whoom|wtih|stuggers|neghgent|"
    r"contantly|recompetence|climeb|hte)\b",
    re.I,
)

US_SPELLING_IN_UK_WATCH = re.compile(
    r"\b(?:honor|honors|honored|self-honored|labor|labors|labored|fervor|fervorless|"
    r"pajamas|center|centers|splendor|neighbor|neighbors|defense)\b",
    re.I,
)


def main() -> int:
    data = json.loads(POEMS_PATH.read_text(encoding="utf-8"))
    issues: list[str] = []

    authors = Counter(p["author"] for p in data)
    eras = Counter(p["era"] for p in data)
    styles = Counter(p["style"] for p in data)
    by_title = {p["title"]: p for p in data}

    print(f"=== ENGLISH ANTHOLOGY AUDIT: {len(data)} POEMS, {len(authors)} POETS ===")
    print("Eras  :", dict(eras))
    print("Styles:", dict(styles))

    women_poems = [p for p in data if p["author"] in WOMEN_POETS]
    us_poems = [p for p in data if p["author"] in AMERICAN_POETS]
    ie_poems = [p for p in data if p["author"] in IRISH_POETS]
    sc_poems = [p for p in data if p["author"] in SCOTTISH_POETS]
    cw_poems = [p for p in data if p["author"] in COMMONWEALTH_POETS]
    print(
        f"Geography & Gender: Women={len(women_poems)} poems ({len({p['author'] for p in women_poems})} poets) | "
        f"US={len(us_poems)} | Ireland={len(ie_poems)} | Scotland={len(sc_poems)} (+ ballads) | "
        f"Commonwealth (Canada/Australia/India)={len(cw_poems)}"
    )

    for p in data:
        tag = f"Day {p['day']:3d} ({p['month']:02d}-{p['dayOfMonth']:02d}) {p['author']} — {p['title']}"
        txt = p["text"]
        src = p["source"]
        ne = [ln for ln in txt.split("\n") if ln.strip()]

        if "poetrydb" in src.lower() or not src.startswith("https://") or " " in src:
            issues.append(f"[SRC] {tag}: bad source URL '{src}'")

        # Straight quotes, guillemets, or inverted leading elisions check
        if "«" in p["title"] or "»" in p["title"]:
            issues.append(f"[TYPO] {tag}: French guillemets remain in English title")
        if "'" in txt or '"' in txt:
            issues.append(f"[TYPO] {tag}: straight ASCII quote/apostrophe remains in text")
        if re.search(r"‘(?:tis|twas|twere|twill|twould|mid|midst|neath|round|gainst|bout|semblance|mong)\b", txt, re.I):
            issues.append(f"[TYPO] {tag}: opening single quote ‘ used instead of apostrophe ’ on elision")

        # Old spelling check (excluding Scots)
        if p["author"] not in ("Robert Burns", "Jean Elliot", "Carolina Oliphant, Lady Nairne"):
            m_old = OLD_SPELLING_WATCH.search(txt)
            if m_old:
                issues.append(f"[ORTH-OLD] {tag}: archaic/garbled token '{m_old.group(0)}'")

        # US spelling in UK/Irish/Commonwealth poets
        if p["author"] not in AMERICAN_POETS:
            m_us = US_SPELLING_IN_UK_WATCH.search(txt)
            if m_us:
                issues.append(f"[ORTH-US] {tag}: American spelling '{m_us.group(0)}' in non-US poet")

        # Shouting ALL-CAPS first word check
        first_verse = next((ln.strip() for ln in ne if not re.match(r"^[IVXLCDM]+$", ln.strip())), "")
        first_tok = re.sub(r"^[“‘]+", "", first_verse).split(" ")[0]
        first_letters = re.sub(r"[^A-Za-z]", "", first_tok)
        if len(first_letters) >= 2 and first_letters.isupper():
            issues.append(f"[ALLCAPS-1ST] {tag}: first word in capitals '{first_tok}'")

        # Stray Roman stanza numbers without I
        rom_lines = [ln.strip().rstrip(".") for ln in ne if re.match(r"^[IVXLCDM]+\.?$", ln.strip())]
        if rom_lines and rom_lines[0] != "I":
            issues.append(f"[ROMAN-NO-I] {tag}: Roman section numerals {rom_lines} lack 'I'")

        # Suspicious fused block check on stanzaic lyrics/ballads (>24 lines with 0 stanza breaks)
        stanzas = [st for st in txt.split("\n\n") if st.strip()]
        if (
            p["style"] in ("lyric_stanza", "ballad_narrative")
            and len(ne) >= 24
            and len(stanzas) == 1
            and p["title"] not in ("Porphyria’s Lover",)
        ):
            issues.append(f"[FUSED?] {tag}: {len(ne)} lines in 1 single block for {p['style']}")

    # Targeted regression checks on key repaired poems
    must_contain = [
        ("Elegy Written in a Country Churchyard", "The bosom of his Father and his God"),
        ("Ode on the Death of a Favourite Cat, Drowned in a Tub of Gold Fishes", "Nor all that glisters, gold"),
        ("Blow, Blow, Thou Winter Wind", "This life is most jolly"),
        ("Blow, Blow, Thou Winter Wind", "Thou art not so unkind"),
        ("Lean Out of the Window", "Goldenhair"),
        ("Ozymandias", "Nothing beside remains"),
        ("The Charge of the Light Brigade", "six hundred"),
        ("The Charge of the Light Brigade", "blunder"),
        ("Kubla Khan", "sank in tumult"),
        ("Frost at Midnight", "Quietly shining to the quiet Moon"),
        ("The Minstrel Boy", "girded on"),
        ("A Description of the Morning", "Betty"),
        ("A Description of a City Shower", "tumbling down the flood"),
        ("Snake", "water-trough"),
        ("Snake", "pyjamas"),
        ("Jabberwocky", "gimble in the wabe"),
        ("The Chambered Nautilus", "mansions, O my soul"),
        ("London", "I wander through"),
        ("Jerusalem (“And did those feet in ancient time”)", "these dark Satanic Mills"),
        ("Sudden Light", "swallow’s soar"),
        ("England in 1819", "untilled"),
        ("I Wandered Lonely as a Cloud", "sparkling waves"),
        ("Felix Randal", "farrier, O "),
        ("The Owl and the Pussy-Cat", "They danced by the light of the moon."),
        ("When I Consider How My Light Is Spent", "They also serve who only stand and wait"),
        ("Shiloh: A Requiem", "All is hushed at Shiloh"),
        ("The Maldive Shark", "Gorgonian head"),
        ("A Litany in Time of Plague", "Brightness falls from the air"),
        ("London Snow", "for the charm they have broken"),
        ("The Donkey", "palms before my feet"),
        ("Leisure", "stand and stare"),
        ("For the Fallen", "they remain"),
        ("To His Love", "Cotswold"),
        ("Piano", "flood of remembrance"),
        ("Our Casuarina Tree", "Oblivion’s curse"),
        ("The Song My Paddle Sings", "paddle sings"),
        ("Heat", "furnace of this hour"),
        ("Clancy of the Overflow", "vision splendid"),
        ("Andy’s Gone with Cattle", "battle now"),
        ("O Black and Unknown Bards", "bards of long ago"),
    ]
    for t_key, phrase in must_contain:
        if t_key not in by_title:
            issues.append(f"[MISSING-REQUIRED] '{t_key}' is missing from final 365!")
        elif phrase.lower() not in by_title[t_key]["text"].lower():
            issues.append(f"[REGRESSION] '{t_key}' missing expected canonical phrase '{phrase}'")

    if "Kubla Khan" in by_title and "then all the charm" in by_title["Kubla Khan"]["text"].lower():
        issues.append("[REGRESSION] 'Kubla Khan' still contains 'The Picture' preface lines!")

    # Verify exact parity between Project Gutenberg IDs in poems_en.json and SOURCES.md
    actual_gids = {
        int(m.group(1))
        for p in data
        for m in [re.match(r"^https://www\.gutenberg\.org/ebooks/(\d+)$", p["source"])]
        if m
    }
    cited_gids = {int(x) for x in re.findall(r"`#(\d+)`", SOURCES_MD_PATH.read_text(encoding="utf-8"))}
    missing_gids = sorted(actual_gids - cited_gids)
    phantom_gids = sorted(cited_gids - actual_gids)
    if missing_gids or phantom_gids:
        issues.append(f"[SOURCES-MD] Gutenberg ID mismatch: missing={missing_gids}, phantom={phantom_gids}")

    print("\n=== FIXED-DATE & PAIRED CALENDAR HIGHLIGHTS ===")
    for p in data:
        if p.get("fixedDate") or (p["day"] > 1 and data[p["day"] - 2]["title"] == "The Passionate Shepherd to His Love") or p["title"] == "The Passionate Shepherd to His Love":
            print(f"  Day {p['day']:3d} ({p['month']:02d}-{p['dayOfMonth']:02d}): {p['author']} — {p['title']} [{p['era']} | {p['style']}]")

    print(f"\n=== AUDIT ISSUES FOUND: {len(issues)} ===")
    for iss in issues:
        print("  !", iss)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
