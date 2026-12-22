#!/usr/bin/env python3
"""
Build, normalise, verify, and schedule the 365-poem English (`en`) public-domain anthology (v1.1).

Enforces every philological, orthographic, legal, and calendar rule in:
- `docs/CORPUS_RULES.md`
- `problemes_critiques.md`
- `docs/audit-2026-12-22/review_en.md`
- `tools/validate_corpus.py` & `tools/schedule_corpus.py`
"""

import json
import re
import subprocess
import sys
import urllib.parse
from collections import Counter
from datetime import date
from pathlib import Path

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
CORPUS_DIR = TOOLS_DIR / "corpus" / "en"
RAW_OUT = CORPUS_DIR / "raw_en.json"
OUT_POEMS = Path("/home/freedomfighter/code/readers-poems/poems/poems_en.json")
ASSET_POEMS = Path("/home/freedomfighter/code/readers-poems/app/src/main/assets/poems/poems_en.json")

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(CORPUS_DIR))

import sources_en as se
from manifest_en import MANIFEST

AMERICAN_POETS = {
    "Anne Bradstreet",
    "Philip Freneau",
    "Phillis Wheatley",
    "William Cullen Bryant",
    "Ralph Waldo Emerson",
    "Edgar Allan Poe",
    "Henry Wadsworth Longfellow",
    "John Greenleaf Whittier",
    "Oliver Wendell Holmes",
    "Julia Ward Howe",
    "Herman Melville",
    "Walt Whitman",
    "Emily Dickinson",
    "Emma Lazarus",
    "Edwin Arlington Robinson",
    "Stephen Crane",
    "James Weldon Johnson",
    "Paul Laurence Dunbar",
    "Amy Lowell",
    "Vachel Lindsay",
    "Sara Teasdale",
    "Elinor Wylie",
    "Alan Seeger",
    "Hart Crane",
}

SCOTS_POETS = {
    "Robert Burns",
    "Jean Elliot",
    "Carolina Oliphant, Lady Nairne",
}

# Exact whole-word pre-1700 spelling modernisations (case-preserving; preserves metrical elisions & Scots).
# IMPORTANT: NEVER include any key that is itself a valid modern English noun/verb (no bee/clime/doe/dyes/hew/humane/wee)!
PRE1700_WORD_MAP = {
    "againe": "again", "agayne": "again", "alwaies": "always", "alwayes": "always",
    "angells": "angels", "appeares": "appears", "armes": "arms", "aske": "ask",
    "ayre": "air", "barkes": "barks", "beene": "been", "beginne": "begin",
    "bloud": "blood", "bloudy": "bloody", "blowe": "blow", "breake": "break",
    "burne": "burn", "chast": "chaste", "childe": "child", "clene": "clean",
    "colde": "cold", "conceaving": "conceiving", "cordiall": "cordial",
    "countrey": "country", "crouds": "crowds", "cry’d": "cried",
    "daies": "days", "dayes": "days", "deare": "dear", "dearely": "dearly",
    "debarrs": "debars", "delphick": "Delphic", "deny’d": "denied",
    "desarts": "deserts", "desart": "desert", "despaire": "despair",
    "doest": "dost", "doeth": "doth", "dreame": "dream", "dreadfull": "dreadful",
    "drie": "dry", "easie": "easy", "ecchoing": "echoing", "eevn": "ev’n",
    "enclin’d": "inclin’d", "enemie": "enemy", "enlightned": "enlighten’d",
    "entertayne": "entertain", "e’re": "ere", "errours": "errors", "eies": "eyes",
    "faine": "fain", "falne": "fallen", "feare": "fear", "finde": "find",
    "flie": "fly", "flowry": "flowery", "fornace": "furnace", "freinds": "friends",
    "glasse": "glass", "goe": "go", "greene": "green", "groanes": "groans",
    "grosnes": "grossness", "guiltie": "guilty", "harmes": "harms",
    "harrowd": "harrow’d", "hee": "he", "hed": "head",
    "hemispheares": "hemispheres", "houre": "hour",
    "imbrace": "embrace", "indu’th": "endu’th", "itt": "it", "joyes": "joys",
    "joyn": "join", "kinde": "kind", "knocke": "knock", "lesse": "less",
    "lidds": "lids", "liefe": "life", "lyfe": "life", "lyke": "like",
    "looke": "look", "mee": "me", "meerly": "merely", "merth": "mirth",
    "milde": "mild", "minde": "mind", "mistresse": "mistress",
    "mone": "moan", "mourne": "mourn", "musick": "music", "musicke": "music",
    "neere": "near", "ne’r": "ne’er", "nie": "nigh", "nimph": "nymph",
    "numberlesse": "numberless", "onely": "only", "opress’d": "oppress’d",
    "o’re": "o’er", "ouerspreads": "overspreads", "pallace": "palace",
    "paralel": "parallel", "paynes": "pains", "peacefull": "peaceful",
    "persue": "pursue", "pettie": "petty", "plaine": "plain", "poore": "poor",
    "poyson": "poison", "pitty": "pity", "publique": "public", "raggs": "rags",
    "reliques": "relics", "reply’d": "replied", "restlesnesse": "restlessness",
    "ripenes": "ripeness", "roome": "room", "ruine": "ruin", "runne": "run",
    "satt": "sat", "sayes": "says", "scattred": "scattered", "seaven": "seven",
    "seeke": "seek", "selve": "self", "senceless": "senseless",
    "sepulcher’d": "sepulchred", "shakespear": "Shakespeare", "sharpe": "sharp",
    "shee": "she", "shew": "show", "shewn": "shown", "shewne": "shown",
    "showne": "shown", "shiveringe": "shivering", "sinne": "sin", "sinnes": "sins",
    "slaine": "slain", "slayn": "slain", "sleepe": "sleep", "sodayne": "sudden",
    "som": "some", "soule": "soul", "soules": "souls", "stedfast": "steadfast",
    "stoln": "stol’n", "stroake": "stroke", "subdew": "subdue", "sunne": "sun",
    "suttle": "subtle", "tast": "taste", "theef": "thief", "thinne": "thin",
    "thinke": "think", "tyger": "Tyger", "towne": "town", "trudg": "trudge",
    "turne": "turn", "twentith": "twentieth", "tyrannick": "tyrannic",
    "ungratefull": "ungrateful", "unkindely": "unkindly", "usurpt": "usurp’d",
    "vail’d": "veil’d", "vaine": "vain", "vertue": "virtue", "victorie": "victory",
    "waite": "wait", "warre": "war", "washt": "wash’d", "weake": "weak",
    "welcom": "welcome", "wher": "where", "whoom": "whom",
    "wilde": "wild", "winde": "wind", "witnes": "witness", "wo": "woe",
    "wooe": "woo", "worke": "work", "wyped": "wiped", "ydly": "idly",
    "yeare": "year", "yeer": "year", "yeers": "years", "yett": "yet", "yoak": "yoke",
}

# US-reprint to British spelling fixes for British/Irish/Commonwealth poets
# NEVER include "gray"/"grayish" or "caroling"/"carolings" — British poets (Tennyson, Browning,
# Shelley, Hardy, Henley, Donne) intentionally wrote "gray" and "carolings".
US_TO_UK_WORD_MAP = {
    "center": "centre",
    "centers": "centres",
    "color": "colour",
    "colors": "colours",
    "colored": "coloured",
    "defense": "defence",
    "favor": "favour",
    "favored": "favoured",
    "fervor": "fervour",
    "fervorless": "fervourless",
    "honor": "honor" if False else "honour",
    "honors": "honours",
    "honored": "honoured",
    "self-honored": "self-honoured",
    "labor": "labour",
    "labors": "labours",
    "labored": "laboured",
    "neighbor": "neighbour",
    "neighbors": "neighbours",
    "odor": "odour",
    "odors": "odours",
    "pajamas": "pyjamas",
    "plow": "plough",
    "plowman": "ploughman",
    "plows": "ploughs",
    "plowed": "ploughed",
    "saber": "sabre",
    "sabers": "sabres",
    "saber-stroke": "sabre-stroke",
    "splendor": "splendour",
    "splendors": "splendours",
    "theater": "theatre",
    "vapor": "vapour",
    "vapors": "vapours",
}

# Poems strictly protected against any balance trimming
PROTECTED_TITLES = {
    # All calendar pins & paired poems
    "Ring Out, Wild Bells",
    "A Man’s a Man for a’ That",
    "Abraham Lincoln Walks at Midnight",
    "Sonnets from the Portuguese XLIII (“How do I love thee? Let me count the ways”)",
    "Work Without Hope",
    "The Convergence of the Twain",
    "To the Memory of My Beloved, the Author Mr. William Shakespeare",
    "Corinna’s Going A-Maying",
    "The Passionate Shepherd to His Love",
    "The Nymph’s Reply to the Shepherd",
    "Song: On May Morning",
    "The Rhodora",
    "His Golden Locks Time Hath to Silver Turned",
    "Helen of Kirkconnell",
    "Sonnet 18 (“Shall I compare thee to a summer’s day?”)",
    "Adlestrop",
    "Concord Hymn",
    "Snake",
    "Composed upon Westminster Bridge, September 3, 1802",
    "The Charge of the Light Brigade",
    "The Raven",
    "In Flanders Fields",
    "For the Fallen",
    "The Burning Babe",
    "The Oxen",
    "In the Bleak Midwinter",
    "The Darkling Thrush",
    "Auld Lang Syne",
    # Newly requested & repaired masterpieces
    "Elegy Written in a Country Churchyard",
    "Ode on the Death of a Favourite Cat, Drowned in a Tub of Gold Fishes",
    "Blow, Blow, Thou Winter Wind",
    "Winter (“When icicles hang by the wall”)",
    "Full Fathom Five",
    "Lean Out of the Window",
    "Ozymandias",
    "Kubla Khan",
    "Frost at Midnight",
    "Youth and Age",
    "The Minstrel Boy",
    "The Harp That Once Through Tara’s Halls",
    "Ae Fond Kiss",
    "Scots Wha Hae",
    "The Banks o’ Doon",
    "A Red, Red Rose",
    "To a Mouse",
    "A Description of the Morning",
    "A Description of a City Shower",
    "Our God, Our Help in Ages Past",
    "Piano",
    "A Litany in Time of Plague",
    "They Flee from Me",
    "Forget Not Yet",
    "My Lute, Awake!",
    "Shiloh: A Requiem",
    "The Maldive Shark",
    "The Owl and the Pussy-Cat",
    "News (“News from a foreign country came”)",
    "An Epitaph upon Husband and Wife",
    "O Black and Unknown Bards",
    "Mother Night",
    "London Snow",
    "The Donkey",
    "Leisure",
    "To His Love",
    "Severn Meadows",
    "The Voice",
    "During Wind and Rain",
    "Afterwards",
    "Crossing the Bar",
    "Ulysses",
    "Home-Thoughts, from Abroad",
    "Meeting at Night",
    "My Last Duchess",
    "A Toccata of Galuppi’s",
    "Up-Hill",
    "The Woodspurge",
    "Sudden Light",
    "My Heart Leaps Up",
    "Surprised by Joy",
    "I Wandered Lonely as a Cloud",
    "The Solitary Reaper",
    "Proud Maisie",
    "Renouncement",
    "The Shepherdess",
    "A Thrush Before Dawn",
    "The Song My Paddle Sings",
    "Heat",
    "Clancy of the Overflow",
    "Andy’s Gone with Cattle",
    "Our Casuarina Tree",
    "Patterns",
    "My Grandmother’s Love Letters",
    "Chaplinesque",
    "Jabberwocky",
    "To His Coy Mistress",
    "The Garden",
    "Love (III)",
    "The Pulley",
    "The Collar",
    "Easter Wings",
    "Virtue",
    "The Tyger",
    "London",
    "Holy Thursday (“’Twas on a Holy Thursday, their innocent faces clean”)",
    "Jerusalem (“And did those feet in ancient time”)",
    "Ode to a Nightingale",
    "Ode on a Grecian Urn",
    "Ode on Melancholy",
    "To Autumn",
    "La Belle Dame sans Merci",
    "Bright Star, Would I Were Steadfast as Thou Art",
    "Ode to the West Wind",
    "To a Skylark",
    "England in 1819",
    "Hymn to Intellectual Beauty",
    "Dover Beach",
    "The Garden of Proserpine",
    "The Windhover (To Christ our Lord)",
    "Pied Beauty",
    "Felix Randal",
    "Spring and Fall: to a young child",
    "Dulce et Decorum Est",
    "Anthem for Doomed Youth",
    "Strange Meeting",
    "Disabled",
    "Sailing to Byzantium",
    "The Second Coming",
    "Easter, 1916",
    "The Wild Swans at Coole",
    "The Lake Isle of Innisfree",
    "Reconciliation",
    "A Noiseless Patient Spider",
    "When I Heard the Learn’d Astronomer",
    "O Captain! My Captain!",
    "When I Consider How My Light Is Spent",
    "When I Have Fears That I May Cease to Be",
    "Since There’s No Help, Come Let Us Kiss and Part",
    "Fear No More the Heat o’ the Sun",
    "So, We’ll Go No More a-Roving",
    "Why So Pale and Wan, Fond Lover?",
    "Hope is the thing with feathers",
    "Wild Nights! Wild Nights!",
    "Success is counted sweetest",
    "When You Are Old",
    "Music, When Soft Voices Die",
    "She Dwelt among the Untrodden Ways",
    "There’s a certain Slant of light",
    "Because I could not stop for Death",
    "I’m Nobody! Who are you?",
    "The Soul selects her own Society",
    "The Lamb",
    "The Sick Rose",
    "A Slumber Did My Spirit Seal",
    "A Birthday",
    "Break, Break, Break",
    "Lines Written in Early Spring",
    "John Anderson My Jo",
    "Prospice",
    "Thanatopsis",
    "To a Waterfowl",
    "The Kingdom of God (“In No Strange Land”)",
    "Silent Noon",
    "In the Desert",
    "Is my team ploughing",
    "Sir Patrick Spens",
}


def _apply_case_word(orig: str, repl: str) -> str:
    if orig.isupper() and len(orig) > 1:
        return repl.upper()
    if orig[0].isupper():
        return repl[0].upper() + repl[1:]
    return repl


def _replace_word_map(text: str, wmap: dict[str, str]) -> str:
    if not wmap:
        return text
    pat = re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(wmap, key=len, reverse=True)) + r")\b", re.I)

    def _sub(m: re.Match) -> str:
        w = m.group(0)
        target = wmap[w.lower()]
        return _apply_case_word(w, target)

    return pat.sub(_sub, text)


def _deshout_first_line(line: str, full_text: str = "") -> str:
    """Convert Victorian/Gutenberg small-caps opening words (e.g. 'BRIGHT star', 'I MUST', 'FELIX RANDAL',
    'WHENAS', 'SWeet') into normal capitalised case without touching 'I', 'O', or 'A'."""
    lead = ""
    s = line
    while s.startswith("\u2003"):
        lead += "\u2003"
        s = s[1:]

    # Fix 2-capital drop-caps anywhere on line 1 (e.g. SWeet -> Sweet, PRayer -> Prayer, WHat -> What)
    s = re.sub(r"\b([A-Z])([A-Z])([a-z’']+)\b", lambda m: m.group(1) + m.group(2).lower() + m.group(3), s)

    # Leading quote before shouting word
    q_prefix = ""
    if s and s[0] in "“‘\"'":
        q_prefix = s[0]
        s = s[1:]

    tokens = s.split(" ")
    if not tokens:
        return line

    # Case 1: "I MUST", "O WORLD", "A SNAKE" -> second word is ALL-CAPS
    if tokens[0] in ("I", "O", "A") and len(tokens) >= 2:
        m2 = re.match(r"^([A-Z’']{2,})([,;:!?.—]*)$", tokens[1])
        if m2:
            w2_low = m2.group(1).lower()
            w2_cap = w2_low[0].upper() + w2_low[1:]
            if tokens[0] == "O" and f"O {w2_cap}" in full_text:
                tokens[1] = w2_cap + m2.group(2)
            else:
                tokens[1] = w2_low + m2.group(2)
            return lead + q_prefix + " ".join(tokens)

    # Case 2: First 1 or 2 words are ALL-CAPS (e.g. "FELIX RANDAL", "CHRISTMAS EVE,", "ONCE", "CONDEMN’D")
    # Preserve proper names in title-case if 2 words ("Felix Randal", "Christmas Eve")
    if len(tokens) >= 2:
        m1 = re.match(r"^([A-Z’']{2,})([,;:!?.—]*)$", tokens[0])
        m2 = re.match(r"^([A-Z’']{2,})([,;:!?.—]*)$", tokens[1])
        if m1 and m2 and not m1.group(2):
            t1 = m1.group(1)[0] + m1.group(1)[1:].lower()
            t2 = m2.group(1)[0] + m2.group(1)[1:].lower() + m2.group(2)
            tokens[0], tokens[1] = t1, t2
            return lead + q_prefix + " ".join(tokens)

    m1 = re.match(r"^([A-Z’']{2,})([,;:!?.—]*)$", tokens[0])
    if m1 and m1.group(1) not in ("II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII"):
        w1 = m1.group(1)
        # Keep "'TIS" / "’TIS" -> "’Tis"
        if w1.startswith(("’", "'")) and len(w1) >= 3:
            fixed = w1[0] + w1[1] + w1[2:].lower()
        else:
            fixed = w1[0] + w1[1:].lower()
        tokens[0] = fixed + m1.group(2)
        return lead + q_prefix + " ".join(tokens)

    return lead + q_prefix + s


def _convert_quotes_and_apostrophes(text: str) -> str:
    """Convert straight apostrophes and double quotes to typographic ’ and “…” cleanly."""
    # First collapse prepositional `'t` (`on ’t` -> `on’t`, `in ’t` -> `in’t`) BEFORE `'t is` -> `’tis`
    # so Suckling's `"on ’t is"` becomes `"on’t is"`, NEVER `"on ’tis"`!
    text = re.sub(r"\b(on|in|of|for|to|upon|by|with)\s+['’‘]t\b", r"\1’t", text, flags=re.I)

    # Collapse spaced contractions (`there 's` -> `there's`, `I 've` -> `I've`, `'T is` -> `'Tis`)
    # BEFORE quote classification so `'ve` / `'d` never get misread as opening single quotes `‘ve` / `‘d`
    text = re.sub(
        r"\b(there|it|that|what|who|he|she|we|they|you|I|all|here|where|how|one)\s+['’‘]\s*(s|ve|ll|d|m|re)\b",
        r"\1’\2",
        text,
        flags=re.I,
    )
    text = re.sub(r"(?<![A-Za-z])(['’‘])\s*([Tt])\s+(is|was|were)\b", r"’\2\3", text)

    # Protect known leading elisions so they always get ’ (U+2019), NEVER ‘ (U+2018)
    elisions = (
        "tis", "twas", "twasn", "twere", "twill", "twould", "t",
        "gainst", "mid", "midst", "mong", "mongst", "neath", "round",
        "bout", "semblance", "s",
        "scape", "scaped", "prentice", "em", "un", "cello",
        "cause", "bus", "buses", "tangled", "fore", "strew",
    )
    el_pat = re.compile(r"(?<![A-Za-z])['‘](?=(?:" + "|".join(elisions) + r")\b)", re.I)
    text = el_pat.sub("’", text)

    # Contractions and possessives inside/after words
    text = re.sub(r"(?<=[A-Za-z])'(?=[A-Za-z])", "’", text)
    text = re.sub(r"(?<=[sxzSXZ])'(?!\w)", "’", text)
    # Scots trailing apostrophes: a', o', wi', fu', ha', pu', ca', fa', an', thro', e'er, ne'er
    text = re.sub(r"\b(a|o|wi|fu|ha|pu|ca|fa|an|thro|tae|gi|lo)'(?=\s|[,.;:!?—]|$)", r"\1’", text, flags=re.I)

    # Convert straight double quotes "..." to balanced “...”
    out_chars = []
    open_dq = True
    for i, ch in enumerate(text):
        if ch == "“":
            out_chars.append(ch)
            open_dq = False
        elif ch == "”":
            out_chars.append(ch)
            open_dq = True
        elif ch == '"':
            prev_c = text[i - 1] if i > 0 else " "
            if prev_c in (" ", "\n", "\u2003", "(", "—", "["):
                out_chars.append("“")
                open_dq = False
            elif prev_c.isalnum() or prev_c in ".!?,;:":
                out_chars.append("”")
                open_dq = True
            elif not open_dq:
                out_chars.append("”")
                open_dq = True
            else:
                out_chars.append("“")
                open_dq = False
        elif ch == "'":
            prev_c = text[i - 1] if i > 0 else " "
            if prev_c in (" ", "\n", "\u2003", "(", "—"):
                out_chars.append("‘")
            else:
                out_chars.append("’")
        else:
            out_chars.append(ch)
    text = "".join(out_chars)
    # Re-apply elision guard in case ‘Tis was already in source
    text = el_pat.sub("’", text)
    return text


def _unwrap_gutenberg_lines(text: str) -> str:
    """Rejoin Gutenberg 72-column continuation lines (indented by 2+ em-spaces and starting lowercase,
    or hyphen-broken at line end)."""
    raw_lines = text.split("\n")
    out: list[str] = []
    for ln in raw_lines:
        s = ln.strip()
        if not s:
            out.append("")
            continue
        em_cnt = len(ln) - len(ln.lstrip("\u2003"))
        if out and out[-1] != "":
            prev = out[-1]
            if prev.endswith("-") and s[0].islower():
                out[-1] = prev[:-1] + s
                continue
            if em_cnt >= 2 or (em_cnt >= 1 and s[0].islower()):
                out[-1] = prev.rstrip() + " " + s
                continue
        out.append(s)
    return "\n".join(out)


def _apply_fixes_idempotent(text: str, fixes: list[tuple[str, str]]) -> str:
    """Apply (old_s, new_s) replacements without double-applying when old_s is a substring of new_s."""
    for idx_f, (old_s, new_s) in enumerate(fixes):
        if not old_s or old_s == new_s:
            continue
        if old_s in new_s:
            sentinel = f"\x00FIX_{idx_f}\x00"
            text = text.replace(new_s, sentinel)
            text = text.replace(old_s, new_s)
            text = text.replace(sentinel, new_s)
        else:
            text = text.replace(old_s, new_s)
    return text


def _trim_outer_blank_lines(text: str) -> str:
    """Trim leading and trailing empty lines without stripping leading \\u2003 indentation on line 1."""
    lines = text.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def _strip_common_em_indent(text: str) -> str:
    """Strip any uniform common baseline \\u2003 margin (including outdented-alexandrine block shifts
    where >80% of verse lines carry >=1 \\u2003) while preserving relative stanzaic indentation."""
    lines = text.split("\n")
    em_counts = []
    for ln in lines:
        s = ln.strip()
        if not s or re.match(r"^(?:[IVXLCDM]+|THE EPITAPH|GRAND CHORUS)$", s):
            continue
        em_counts.append(len(ln) - len(ln.lstrip("\u2003")))
    if not em_counts:
        return text
    sorted_ems = sorted(em_counts)
    # 20th-percentile baseline: 0 whenever >=20% of lines are already flush-left (e.g. 0,1,0,1 or 0,1,1,1),
    # and >=1 whenever >80% of lines were shifted right by a block margin, drop-cap, or outdented refrain.
    base_em = sorted_ems[len(sorted_ems) // 5] if len(sorted_ems) >= 6 else sorted_ems[0]
    if base_em == 0:
        return text
    out = []
    for ln in lines:
        s = ln.strip()
        if not s or re.match(r"^(?:[IVXLCDM]+|THE EPITAPH|GRAND CHORUS)$", s):
            out.append(s)
        else:
            cur_em = len(ln) - len(ln.lstrip("\u2003"))
            new_em = max(0, cur_em - base_em)
            out.append(("\u2003" * new_em) + ln.lstrip("\u2003"))
    return "\n".join(out)


def normalise_poem(raw: str, entry: dict) -> str:
    title = entry["title"]
    author = entry["author"]
    year = entry["year"]
    death = entry["authorDeath"]
    style = entry["style"]

    text = raw.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")

    if entry.get("unwrapGutenberg"):
        text = _unwrap_gutenberg_lines(text)

    # Strip Gutenberg italics underscores `_..._` and any residual `_`
    text = re.sub(r"_([^_\n]+)_", r"\1", text)
    text = text.replace("_", "")

    # Strip inline footnote references like `[1]`, `[240:2]`, `[F]`, `*`
    text = re.sub(r"\s*\[\d+(?::\d+)?\]", "", text)
    text = re.sub(r"\s*\[[A-Z]\]", "", text)
    text = text.replace("*", "")

    # Line-by-line paratext & artifact filtering
    lines = text.split("\n")
    cleaned_lines: list[str] = []
    for ln in lines:
        s = ln.strip()
        if not s:
            cleaned_lines.append("")
            continue
        # Drop Gutenberg `[Illustration]`, scene-break dots `.   .   .   .   .`
        if re.match(r"^\[Illustration.*\]$", s, re.I):
            continue
        if re.match(r"^(?:\.\s+){3,}\.?$", s):
            continue
        # Preserve authorial section headings `THE EPITAPH` (Gray) and `GRAND CHORUS` (Dryden)
        if s.upper().rstrip(".") in ("THE EPITAPH", "GRAND CHORUS"):
            cleaned_lines.append("")
            cleaned_lines.append(s.upper().rstrip("."))
            cleaned_lines.append("")
            continue
        if s.upper().rstrip(".") in ("AMEN", "FINIS", "THE END", "ESPAÑOLA"):
            continue
        if s in ("I. The Sailing", "II. The Return", "1886 Edition.", "1568-", "Española.", "(TO QUEEN ELIZABETH)"):
            continue
        # Drop trailing signatures/places/dates/intro blurbs
        if s in ("Ellis.", "Avignon.", "PENTARGAN BAY.", "F. H.") or re.match(r"^By\s+[A-Z][A-Za-z.\s]+$", s):
            continue
        if re.match(r"^(?:(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+)?\d{4}(?:[\-–—]\d{1,4})?\??\.?$", s):
            continue
        if "John Burroughs says:" in s or "unlike \"Casabianca\"" in s or "unlike “Casabianca”" in s:
            continue
        if s.lower() == "what the heart of the young man said to the psalmist":
            continue
        # Drop non-authorial Roman stanza numbers (`I.`, `II.`, `2`, etc.) unless keepSectionNums=True
        if re.match(r"^(?:[IVXLCDM]+\.?|\d{1,2}\.?)$", s):
            if entry.get("keepSectionNums"):
                rom = s.rstrip(".")
                cleaned_lines.append(rom)
            continue
        # Strip hymn stanza numbers like "1. Our God..." or "2 Under the shadow"
        s_clean = re.sub(r"^\d{1,2}\.?\s+(?=[A-Z'\"‘“’\[])", "", s)
        # Strip trailing margin line numbers (e.g. "flow, and that each heart    10" or "commend:10")
        s_clean = re.sub(r"(?<=[a-zA-Z.!?;:,'\"’”—–\-)])\s*\d{1,3}$", "", s_clean).rstrip()
        em_prefix = ln[: len(ln) - len(ln.lstrip("\u2003"))]
        cleaned_lines.append(em_prefix + s_clean)

    # Strip repeated title or "Sonnet LXXV" header line at the very top of extracted poem
    while cleaned_lines and not cleaned_lines[0].strip():
        cleaned_lines.pop(0)
    if len(cleaned_lines) >= 3:
        first_s = cleaned_lines[0].strip()
        first_n = se.norm(first_s)
        title_n = se.norm(re.sub(r"\s*\((?:«.*?»|“.*?”)\)", "", title))
        inc_n = se.norm(entry["incipit"])
        is_generic_num_header = bool(re.match(r"^(?:Sonnet|Song|Ode|Hymn|Poem|Stanzas?)\s+[IVXLCDM\d]+\.?$", first_s, re.I))
        has_blank_after = not cleaned_lines[1].strip()
        next_verse_n = se.norm(cleaned_lines[2]) if (has_blank_after and len(cleaned_lines) >= 3) else ""
        is_echoed_in_next_line = bool(has_blank_after and first_n and title_n and first_n == title_n and first_n in next_verse_n)
        if (
            (has_blank_after and is_generic_num_header)
            or is_echoed_in_next_line
            or (first_n and title_n and first_n == title_n and inc_n[:14] not in first_n and (has_blank_after or first_s.isupper()))
        ):
            cleaned_lines.pop(0)
            while cleaned_lines and not cleaned_lines[0].strip():
                cleaned_lines.pop(0)

    # Strip trailing poet attribution signature line (e.g. "Alfred Tennyson.")
    while cleaned_lines and not cleaned_lines[-1].strip():
        cleaned_lines.pop()
    if cleaned_lines and author != "Anonymous":
        last_n = se.norm(cleaned_lines[-1])
        auth_n = se.norm(author)
        auth_short = se.norm(" ".join([author.split()[0], author.split()[-1]])) if len(author.split()) >= 2 else auth_n
        if last_n in (auth_n, auth_short):
            cleaned_lines.pop()
            while cleaned_lines and not cleaned_lines[-1].strip():
                cleaned_lines.pop()

    # Collapse 3+ newlines and trim outer blank lines (NEVER stripping leading \u2003 on line 1!)
    text = "\n".join(cleaned_lines)
    text = _trim_outer_blank_lines(re.sub(r"\n{3,}", "\n\n", text))

    # If keepSectionNums=True (West Wind I–V, Byzantium I–IV, Convergence I–XI, Breaking of Nations I–III), ensure `I` is present at top
    if entry.get("keepSectionNums"):
        first_ln = text.split("\n", 1)[0].strip()
        if first_ln != "I" and re.search(r"(?m)^II$", text):
            text = "I\n" + text
        # Ensure consistent blank line before II, III, ... and NO blank line between numeral and its stanza
        text = re.sub(r"(?m)^([IVXLCDM]+)\n\n+", r"\1\n", text)
        text = re.sub(r"(?<!\A)\n+([IVXLCDM]+)\n", r"\n\n\1\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

    # Apply poem-specific verified philological fixes BEFORE general typography
    text = _apply_fixes_idempotent(text, entry.get("fixes", []))

    # Dash & ellipsis normalisation
    text = re.sub(r"\.\s*\.\s*\.", "…", text)
    text = re.sub(r"\.{2,}", "…", text)
    text = text.replace("---", "—").replace("--", "—").replace("–", "—")
    # Convert spaced hyphen ` - ` or punctuation-hyphen `,-` / `;-` / `!-` / `?-` / ` -` at EOL to em-dash `—`
    # Preserve enjambed word-split hyphens across line breaks when the next line starts lowercase (e.g. Hopkins `king-\ndom`)
    text = re.sub(r"[ \t]+-[ \t]+", "—", text)
    text = re.sub(r"([,;!?])[ \t]*-[ \t]*", r"\1—", text)
    text = re.sub(r"(?<=[A-Za-z])-[ \t]*(?!\n[ \t\u2003]*[a-z])(?=\n|$)", "—", text)
    text = re.sub(r"^[ \t]*-[ \t]*(?=[A-Z“‘'])", "—", text, flags=re.M)
    # Normalise horizontal spaces around em-dashes ` — ` -> `—` (NEVER across newlines!) and collapse `——`
    text = re.sub(r"[ \t]*—[ \t]*", "—", text)
    text = re.sub(r"—{2,}", "—", text)

    # Restore dropped leading apostrophe on print drop-caps (`Twas ` -> `’Twas `, `Tis ` -> `’Tis `)
    text = re.sub(r"(?<![’'‘A-Za-z])\b(Twas|Tis|Twere|Twill|Twould)\b", r"’\1", text)

    # Quotes and apostrophes
    text = _convert_quotes_and_apostrophes(text)

    # Fix spaced contractions (Dickinson 1890s & Victorian scans: `there ’s` -> `there’s`, `’T is` -> `’Tis`)
    text = re.sub(r"\b(on|in|of|for|to|upon|by|with)\s+’t\b", r"\1’t", text, flags=re.I)
    text = re.sub(
        r"\b(there|it|that|what|who|he|she|we|they|you|I|all|here|where|how|one)\s+’\s*(s|ve|ll|d|m|re)\b",
        r"\1’\2",
        text,
        flags=re.I,
    )
    text = re.sub(r"(?<![A-Za-z])([’'])\s*([Tt])\s+(is|was|were)\b", r"’\2\3", text)

    # Fix spacing before punctuation and collapse internal double spaces
    text = re.sub(r"[ \t]+([;:!?.,])", r"\1", text)
    norm_lines = []
    for i, ln in enumerate(text.split("\n")):
        if not ln.strip():
            norm_lines.append("")
            continue
        em = ln[: len(ln) - len(ln.lstrip("\u2003"))]
        rest = re.sub(r" {2,}", " ", ln.lstrip("\u2003").strip())
        # Fix drop-caps on any line (`SWeet` -> `Sweet`)
        rest = re.sub(
            r"\b([A-Z])([A-Z])([a-z’']+)\b",
            lambda m: m.group(1) + m.group(2).lower() + m.group(3),
            rest,
        )
        norm_lines.append(em + rest)

    # De-shout ALL-CAPS first word on first non-empty verse line (skipping section numeral `I`)
    joined_so_far = "\n".join(norm_lines)
    for idx_l, ln in enumerate(norm_lines):
        if ln.strip() and not re.match(r"^[IVXLCDM]+$", ln.strip()):
            norm_lines[idx_l] = _deshout_first_line(ln, joined_so_far)
            break

    text = "\n".join(norm_lines)

    # Pre-1700 uniform spelling modernisation (excluding Scots!)
    birth = entry["authorBirth"]
    is_pre1700 = (year is not None and year < 1700) or (death is not None and death < 1705) or (birth is not None and birth < 1675)
    if is_pre1700 and author not in SCOTS_POETS:
        text = _replace_word_map(text, PRE1700_WORD_MAP)
        # Comparative "then" -> "than" in clear comparative contexts ("Vaster then empires", "more then")
        text = re.sub(r"\b(more|less|vaster|fairer|sweeter|better|worse|other|rather|higher|lower)\s+then\b", r"\1 than", text, flags=re.I)
        text = re.sub(r"\bit\s+self\b", "itself", text)
        text = re.sub(r"\bthy\s+self\b", "thyself", text)
        text = re.sub(r"\bmy\s+self\b", "myself", text)
        text = re.sub(r"\bhim\s+self\b", "himself", text)
        text = re.sub(r"\bher\s+self\b", "herself", text)

    # Fix archaic possessive "it’s" -> "its" in 18th/19th-c. verse (where not contraction "it is")
    if author in ("Samuel Taylor Coleridge", "William Wordsworth", "Percy Bysshe Shelley"):
        text = re.sub(r"\bit’s\s+(majesty|brother|secret|own|head|place|sweet)\b", r"its \1", text)

    # Enforce British spelling for non-American, non-Scots poets
    if author not in AMERICAN_POETS and author not in SCOTS_POETS:
        text = _replace_word_map(text, US_TO_UK_WORD_MAP)
        text = text.replace("gunnery practise", "gunnery practice")
        text = text.replace("Forever ", "For ever ").replace(" forever", " for ever") if author == "John Keats" else text

    # Re-apply poem-specific fixes idempotently in case typography altered quotes/apostrophes
    text = _apply_fixes_idempotent(text, entry.get("fixes", []))

    # Sonnet uniform formatting: solid flush-left 14-line block (or authorial 8+6 for Hopkins's Windhover),
    # capitalised line starts (never capitalising the lowercase second half of a hyphen-split word like Hopkins's `king-\ndom`)
    ne_lines = [ln for ln in text.split("\n") if ln.strip()]
    # Positions (0-based index among the 14 lines) that the SOURCE precedes with a blank line
    src_breaks: set[int] = set()
    _k = 0
    _prev_blank = False
    for _ln in text.split("\n"):
        if not _ln.strip():
            _prev_blank = True
            continue
        if _prev_blank and _k > 0:
            src_breaks.add(_k)
        _prev_blank = False
        _k += 1
    if style == "sonnet" and len(ne_lines) == 14 and not entry.get("allowSpecialSonnet"):
        cap_lines = []
        for idx_s, ln in enumerate(ne_lines):
            body_l = ln.lstrip("\u2003").strip()
            prev_hyphen_split = idx_s > 0 and ne_lines[idx_s - 1].rstrip().endswith("-")
            if body_l and body_l[0].islower() and not prev_hyphen_split:
                body_l = body_l[0].upper() + body_l[1:]
            cap_lines.append(body_l)
        if author == "Gerard Manley Hopkins":
            text = "\n".join(cap_lines[:8]) + "\n\n" + "\n".join(cap_lines[8:])
        elif entry.get("keepSonnetBreaks"):
            # Keep the stanza breaks exactly where the source prints them (octave/sestet, quatrains/tercets)
            text = "\n".join(("\n" + l if i in src_breaks else l) for i, l in enumerate(cap_lines))
        else:
            text = "\n".join(cap_lines)

    if entry.get("stanzaEvery"):
        k = int(entry["stanzaEvery"])
        ne_all = [ln for ln in text.split("\n") if ln.strip()]
        if len(ne_all) % k == 0 and "\n\n" not in text:
            chunks_k = ["\n".join(ne_all[i : i + k]) for i in range(0, len(ne_all), k)]
            text = "\n\n".join(chunks_k)

    # Visual pattern-poem wing indentation for George Herbert's Easter Wings (2 x 10 lines)
    if entry.get("wingIndent"):
        wing_steps = (0, 2, 4, 6, 8, 8, 6, 4, 2, 0)
        stanzas_w = [st for st in text.split("\n\n") if st.strip()]
        shaped_stanzas = []
        for st in stanzas_w:
            st_lns = [l.strip() for l in st.split("\n") if l.strip()]
            if len(st_lns) == 10:
                shaped_stanzas.append(
                    "\n".join(("\u2003" * wing_steps[idx_w]) + l for idx_w, l in enumerate(st_lns))
                )
            else:
                shaped_stanzas.append("\n".join(st_lns))
        text = "\n\n".join(shaped_stanzas)
    else:
        text = _strip_common_em_indent(text)

    text = re.sub(r"\n{3,}", "\n\n", text)
    return _trim_outer_blank_lines(text)


# Multi-author anthologies / secondary biographies in cache that do NOT print original per-poem collection/year
ANTHOLOGY_PG_SOURCE_YEARS: dict[int, int] = {
    66619: 1900,  # The Oxford Book of English Verse (first ed. 1900; Traherne added in 1907+ pre-1931 impression)
    19221: 1875,  # Palgrave's Golden Treasury
    8820: 1917,   # Clarke, A Treasury of War Poetry (1917)
    11986: 1922,  # J. W. Johnson, The Book of American Negro Poetry (1922)
    26785: 1920,  # Untermeyer, Modern British Poetry (1920)
    58992: 1921,  # Untermeyer, Modern American Poetry (1921)
    55377: 1922,  # Hearn, Pre-Raphaelite and Other Poets (1922)
}

ANTHOLOGY_WS_PREFIX_YEARS: tuple[tuple[str, int], ...] = (
    ("Poems_That_Every_Child_Should_Know/", 1904),
    ("The_Hundred_Best_Poems_", 1904),
    ("Anne_Bradstreet_and_her_time/", 1891),
    ("Twa_weavers/", 1850),
    ("A_treasury_of_war_poetry", 1917),
)

UNSOURCED_WS_ROOT_YEARS: dict[str, int] = {
    "On_Monsieur's_Departure": 1900,
    "Tichborne's_Elegy_(1585)": 1586,
    "The_Nymph's_Reply_to_the_Shepherd": 1900,
    "On_My_First_Sonne": 1900,
    "The_Castaway_(Cowper)": 1803,
    "The_Cross_of_Snow": 1886,
    "The_Latest_Decalogue": 1862,
    "In_the_Bleak_Midwinter": 1904,
    "The_Darkling_Thrush": 1900,
    "The_Song_of_Wandering_Aengus": 1899,
    "He_wishes_for_the_Cloths_of_Heaven": 1899,
    "Non_sum_qualis_eram_bonae_sub_regno_Cynarae": 1896,
    "Leisure_(Davies)": 1911,
}


def _attested_colophon(entry: dict, picked_url: str) -> tuple[int | None, str, int | None]:
    """Enforce CORPUS_RULES.md §1.2: only populate (year, collection) when attested by the cached primary source."""
    year = entry["year"]
    coll = entry["collection"]
    src_year = entry.get("sourceYear")

    if entry["author"] == "Anonymous":
        if picked_url == "https://www.gutenberg.org/ebooks/47692":
            return None, "The English and Scottish Popular Ballads", 1886
        return None, "", 1900

    m_pg = re.match(r"^https://www\.gutenberg\.org/ebooks/(\d+)$", picked_url)
    if m_pg:
        gid = int(m_pg.group(1))
        if gid in ANTHOLOGY_PG_SOURCE_YEARS:
            sy = 1907 if (gid == 66619 and entry["author"] == "Thomas Traherne") else ANTHOLOGY_PG_SOURCE_YEARS[gid]
            return None, "", sy

    if "en.wikisource.org/wiki/" in picked_url:
        ws_path = urllib.parse.unquote(picked_url.split("/wiki/", 1)[1])
        for pref, sy in ANTHOLOGY_WS_PREFIX_YEARS:
            if ws_path.startswith(pref):
                return None, "", sy
        if ws_path in UNSOURCED_WS_ROOT_YEARS:
            return None, "", UNSOURCED_WS_ROOT_YEARS[ws_path]

    return year, coll, src_year


def resolve_manifest() -> tuple[list[dict], list[tuple[str, str, str]]]:
    resolved = []
    failed = []
    seen_ta = set()
    seen_tx = set()

    for entry in MANIFEST:
        title = entry["title"]
        author = entry["author"]
        incipit = entry["incipit"]
        min_l, max_l = entry["lines"]

        picked_text = None
        picked_url = None
        reasons = []

        for spec in entry["sources"]:
            raw, url = se.fetch_from_spec(spec, title, incipit)
            if not raw:
                reasons.append(f"{spec}->empty")
                continue
            cand = normalise_poem(raw, entry)
            ne = [ln for ln in cand.split("\n") if ln.strip()]
            # Verify incipit (allowing Tyger/Tiger, gray/grey, wander'd/wandered)
            n_head = se.norm(cand[:320]).replace("tyger", "tiger").replace("grey", "gray").replace("wanderd", "wandered").replace("travld", "travelled").replace("travelld", "travelled").replace("unravishd", "unravished")
            n_inc = se.norm(incipit).replace("tyger", "tiger").replace("grey", "gray").replace("wanderd", "wandered").replace("travelled", "travelld")
            if n_inc[:14] not in n_head:
                reasons.append(f"{spec}->incipit_mismatch({cand[:45]!r})")
                continue
            if not (min_l <= len(ne) <= max_l):
                reasons.append(f"{spec}->lines={len(ne)} not in [{min_l},{max_l}]")
                continue
            picked_text = cand
            picked_url = url
            picked_spec = spec
            break

        if not picked_text or not picked_url:
            failed.append((author, title, "; ".join(reasons)))
            continue

        # Witnessed emendations (manifest `emend=`): the source reading must really be in the extraction
        # (so a stale or mistyped emendation cannot pass silently) and the emended reading in the result.
        if entry.get("emend"):
            emend_pairs = {(o, n) for (o, n, _w) in entry["emend"]}
            plain_entry = dict(entry)
            plain_entry["fixes"] = [f for f in entry.get("fixes", []) if tuple(f) not in emend_pairs]
            raw_again, _u = se.fetch_from_spec(picked_spec, title, incipit)
            plain_text = normalise_poem(raw_again, plain_entry)
            for old_r, new_r, witness in entry["emend"]:
                if old_r not in plain_text or new_r not in picked_text or not witness.strip():
                    raise RuntimeError(f"Emendation not applicable for {author} — {title}: {old_r!r} -> {new_r!r}")

        ta_k = (se.norm(author), se.norm(title))
        tx_k = se.norm(picked_text)
        if ta_k in seen_ta or tx_k in seen_tx:
            failed.append((author, title, "duplicate"))
            continue
        seen_ta.add(ta_k)
        seen_tx.add(tx_k)

        att_year, att_coll, att_src_year = _attested_colophon(entry, picked_url)

        item = {
            "title": title,
            "author": author,
            "authorBirth": entry["authorBirth"],
            "authorDeath": entry["authorDeath"],
            "year": att_year,
            "collection": att_coll,
            "era": entry["era"],
            "style": entry["style"],
            "text": picked_text,
            "source": picked_url,
        }
        if att_src_year is not None:
            item["sourceYear"] = att_src_year
        if entry.get("wingIndent") or entry.get("allowFirstLineUnindented"):
            item["allowFirstLineUnindented"] = True
        if att_year is not None and entry["authorDeath"] is not None and att_year > entry["authorDeath"]:
            item["posthumousPre1931"] = True
        for opt_k in ("fixedDate", "allowedMonths", "pairedAfter", "allowLongSummit", "allowSpecialSonnet", "calendarWindow"):
            if entry.get(opt_k) is not None:
                item[opt_k] = entry[opt_k]
        resolved.append(item)

    return resolved, failed


def select_365(resolved: list[dict]) -> list[dict]:
    if len(resolved) < 365:
        raise RuntimeError(f"Only resolved {len(resolved)} poems (< 365)!")
    selected = list(resolved)
    while len(selected) > 365:
        auth_c = Counter(p["author"] for p in selected)
        era_c = Counter(p["era"] for p in selected)
        style_c = Counter(p["style"] for p in selected)

        best_idx = None
        best_score = -1e9
        for i in range(len(selected) - 1, -1, -1):
            p = selected[i]
            if p["title"] in PROTECTED_TITLES:
                continue
            if p.get("fixedDate") or p.get("pairedAfter"):
                continue
            # Never trim any poet with <= 3 poems so all 135+ poets stay represented!
            if auth_c[p["author"]] <= 3:
                continue
            score = auth_c[p["author"]] * 18 + era_c[p["era"]] * 2.5 + style_c[p["style"]] * 2.0
            if score > best_score:
                best_score = score
                best_idx = i
        if best_idx is None:
            raise RuntimeError("Cannot trim further without touching protected or <=3-poem authors!")
        dropped = selected.pop(best_idx)
        print(f"  [TRIM] {dropped['author']} — {dropped['title']} ({dropped['era']}, {dropped['style']})")
    return selected


def _day0(month: int, dom: int) -> int:
    return (date(2026, month, dom) - date(2026, 1, 1)).days


def apply_calendar_windows(scheduled: list[dict], selected: list[dict]) -> list[str]:
    """Move each poem that declares `calendarWindow=[[m, d], [m, d]]` into that window by ONE swap with a
    poem already scheduled there. Nothing else moves. The swap must keep every hard rule: fixed dates and
    pairs untouched, both poems inside their allowedMonths, zero adjacent author/era/style repeat, and no
    same author within 9 days. Among valid days the one nearest the middle of the window is taken."""
    raw_by_key = {(p["author"], p["title"]): p for p in selected}
    locked_titles = {p["title"] for p in selected if p.get("fixedDate") or p.get("pairedAfter")}
    locked_titles |= {p["pairedAfter"] for p in selected if p.get("pairedAfter")}
    keep = ("id", "day", "month", "dayOfMonth")
    log: list[str] = []
    n = len(scheduled)

    def conflicts(order: list[dict], i: int) -> bool:
        me = order[i]
        for nb in ((i - 1) % n, (i + 1) % n):
            o = order[nb]
            if o["author"] == me["author"] or o["era"] == me["era"] or o["style"] == me["style"]:
                return True
        for delta in range(-9, 10):
            if delta and order[(i + delta) % n]["author"] == me["author"] and me["author"] != "Anonymous":
                return True
        return False

    for sp in list(scheduled):
        win = raw_by_key.get((sp["author"], sp["title"]), {}).get("calendarWindow")
        if not win:
            continue
        lo, hi = _day0(*win[0]), _day0(*win[1])
        a = next(i for i, x in enumerate(scheduled) if x["title"] == sp["title"] and x["author"] == sp["author"])
        if lo <= a <= hi:
            continue
        centre = (lo + hi) / 2
        best = None
        for c in sorted(range(lo, hi + 1), key=lambda d: (abs(d - centre), d)):
            pa, pb = scheduled[a], scheduled[c]
            if pb["title"] in locked_titles or pa["title"] in locked_titles:
                continue
            if pa.get("allowedMonths") and scheduled[c]["month"] not in pa["allowedMonths"]:
                continue
            if pb.get("allowedMonths") and scheduled[a]["month"] not in pb["allowedMonths"]:
                continue
            trial = list(scheduled)
            trial[a] = {**{k: pa[k] for k in keep}, **{k: v for k, v in pb.items() if k not in keep}}
            trial[c] = {**{k: pb[k] for k in keep}, **{k: v for k, v in pa.items() if k not in keep}}
            if conflicts(trial, a) or conflicts(trial, c):
                continue
            best = (c, trial)
            break
        if best is None:
            raise RuntimeError(f"No valid swap puts '{sp['title']}' inside calendarWindow={win}")
        c, trial = best
        log.append(
            f"calendarWindow: '{scheduled[a]['title']}' {scheduled[a]['month']:02d}-{scheduled[a]['dayOfMonth']:02d} "
            f"<-> '{scheduled[c]['title']}' {scheduled[c]['month']:02d}-{scheduled[c]['dayOfMonth']:02d}"
        )
        scheduled[:] = trial
    return log


def main():
    resolved, failed = resolve_manifest()
    print(f"Resolved: {len(resolved)} / {len(MANIFEST)} | Failed: {len(failed)}")
    for a, t, r in failed:
        print(f"  FAIL: {a} — {t} :: {r}")

    if len(resolved) < 365:
        sys.exit(1)

    selected = select_365(resolved)
    print(f"\nSelected exact {len(selected)} poems!")
    print("Eras:", dict(Counter(p["era"] for p in selected)))
    print("Styles:", dict(Counter(p["style"] for p in selected)))
    authors = Counter(p["author"] for p in selected)
    print(f"Distinct authors: {len(authors)} | Top 12:", authors.most_common(12))

    RAW_OUT.write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        [sys.executable, str(TOOLS_DIR / "schedule_corpus.py"), "en", str(RAW_OUT), str(OUT_POEMS)],
        check=True,
    )
    # Re-attach v1.1.1 metadata fields (`sourceYear`, `allowFirstLineUnindented`) dropped by schedule_corpus.py
    extra_by_key = {(p["author"], p["title"]): p for p in selected}
    scheduled_poems = json.loads(OUT_POEMS.read_text(encoding="utf-8"))
    for sp in scheduled_poems:
        orig = extra_by_key.get((sp["author"], sp["title"]), {})
        if orig.get("sourceYear") is not None:
            sp["sourceYear"] = orig["sourceYear"]
        if orig.get("allowFirstLineUnindented"):
            sp["allowFirstLineUnindented"] = True
    for msg in apply_calendar_windows(scheduled_poems, selected):
        print("  [CAL] " + msg)
    OUT_POEMS.write_text(json.dumps(scheduled_poems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # The app ships a byte-identical copy
    ASSET_POEMS.write_bytes(OUT_POEMS.read_bytes())

    subprocess.run(
        [sys.executable, str(TOOLS_DIR / "collate_corpus.py"), "en"],
        check=True,
    )
    subprocess.run(
        [sys.executable, str(TOOLS_DIR / "validate_corpus.py"), "en"],
        check=True,
    )


if __name__ == "__main__":
    main()
