#!/usr/bin/env python3
"""
Strict text-, form-, calendar-, and copyright-level validator for Reader's Poems (v1.1).
Enforces docs/CORPUS_RULES.md across all 6 x 365 public-domain anthologies (en, fr, de, es, pt, ru).
"""

import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from collate_corpus import (
    SourceCacheIndex,
    check_russian_yo_rhymes_and_typography,
    collate_poem_lines,
)

ROOT = Path(__file__).resolve().parent.parent

# Uniform worldwide public-domain cutoffs (docs/CORPUS_RULES.md)
MAX_PUB_YEAR = 1930
MAX_DEATH_YEAR = 1945

ALLOWED_ANONYMOUS = {
    "anonymous", "anonyme", "anonym", "anónimo", "anónimo (romancero viejo)",
    "anónimo (cancionero)", "народная песня",
}

FORBIDDEN_AUTHORS_SUBSTR = [
    # Post-1945 deaths across all 6 languages
    "brecht", "gottfried benn", "hermann hesse", "paul celan", "ingeborg bachmann", "erich kästner",
    "ricarda huch",
    "robert frost", "t. s. eliot", "t.s. eliot", "e. e. cummings", "ezra pound", "w. h. auden",
    "sylvia plath", "dylan thomas", "langston hughes", "william carlos williams", "marianne moore",
    "siegfried sassoon", "walter de la mare", "carl sandburg", "wallace stevens", "edgar lee masters",
    "edna st. vincent millay", "claude mckay", "countee cullen", "hilaire belloc",
    "juan ramón jiménez", "gabriela mistral", "pablo neruda", "octavio paz", "jorge luis borges",
    "rafael alberti", "vicente aleixandre", "luis cernuda", "pedro salinas", "jorge guillén",
    "gerardo diego", "dámaso alonso", "manuel machado", "nicolás guillén",
    "carlos drummond", "cecília meireles", "manuel bandeira", "vinicius de moraes", "sophia de mello",
    "miguel torga", "josé régio", "jorge de sena", "oswald de andrade", "teixeira de pascoaes",
    "jorge de lima", "afrânio peixoto",
    "jacques prévert", "louis aragon", "henri michaux", "francis ponge", "rené char", "saint-john perse",
    "jules supervielle", "jean cocteau", "pierre reverdy", "blaise cendrars", "boris vian",
    "paul éluard", "paul claudel", "léon-paul fargue", "maurice maeterlinck", "ramuz",
    # French WWII Morts pour la France (+30 yr extension)
    "max jacob", "robert desnos", "saint-pol-roux", "benjamin fondane",
    # Russian post-1945 OR posthumously rehabilitated Soviet repressed authors (Art. 1281 GK RF)
    "ахматова", "пастернак", "бродский", "заболоцкий", "тарковский", "твардовский",
    "бунин", "вячеслав иванов", "вяч. иванов",
    "гумилёв", "гумилев", "мандельштам", "клюев", "хармс", "введенский", "корнилов", "нарбут",
    "павел васильев",
]

FORBIDDEN_SOURCES = [
    "poetrydb.org",
    "die_zehnte_muse",
    "zehnte_muse",
    "dichtungen_vom_brettl",
    "wikipedia.org",
    "kommersbuch",
]

BAD_PATTERNS = [
    r"\[\[", r"\]\]", r"\{\{", r"\}\}",
    r"''",
    r"<poem", r"</poem", r"<div", r"<span", r"<br", r"<ref", r"</p>",
    r"&nbsp;", r"&#\d+;", r"https?://",
    r"wikisource", r"викитека", r"gutenberg",
    r"\[\.\.\.\]", r"\[…\]",
    r"\[\d+\]",
    r"\[image",
    r"\(illegible",
    r"=",
    r"&c\.",
    r"u\.\s*s\.\s*w\.",
    r"[\u2500-\u257f]",
    r"—{3,}",
    r"(?<![!?.])\.\.(?!\.)|\.{3,}",  # catches stray ".." and ASCII "..." while allowing Russian "!.." / "?.."
    r"--",            # ASCII double hyphen (must use "—")
    r"_",
]

BAD_CHARS = set("\u00ad\ufeff\u200b\u200c\u200d\u200e\u200f\u2015\u0340\u0341\u2007ſ\ufb00\ufb01\ufb02\ufb03\ufb04\ufb05\ufb06")
RU_OLD_CHARS = set("ѣѢѳѲіІѵѴ")

STANDALONE_PARATEXT_RE = re.compile(
    r"^(?:FIN|ENDE|THE END|FIM|КОНЕЦ|ENVOI\.?|ENVOY\.?|MOTE\.?|GLOSA\.?|VOLTAS?\.?|AMEN\.?|NOTES?\.?)$",
    re.IGNORECASE,
)

# Monumental complete-poem exception explicitly requested by editorial decision (40 coplas = 480 lines)
MONUMENTAL_SUMMIT_ALLOWLIST: dict[tuple[str, str], int] = {
    ("jorgemanrique", "coplasalamuertedesupadre"): 500,
    ("jorgemanrique", "coplasporlamuertedesupadre"): 500,
}

# Explicit whitelist for indispensable world-canon summits between 85 and 140 verse lines.
# Any verse poem > 84 lines MUST appear here (norm_key(author), norm_key(title)) -> max_lines.
LONG_SUMMIT_ALLOWLIST: set[tuple[str, str]] = {
    # French
    ("arthurrimbaud", "lebateauivre"),
    ("victorhugo", "boozendormi"),
    ("victorhugo", "lesdjinns"),
    ("victorhugo", "laconscience"),
    ("alfreddevigny", "lamortduloup"),
    ("alfreddevigny", "lecor"),
    ("alfreddevigny", "moise"),
    ("alphonsedelamartine", "lelac"),
    ("charlesbaudelaire", "lecygne"),
    ("guillaumeapollinaire", "lachansondumalaimé"),
    ("guillaumeapollinaire", "lajolierousse"),
    ("paulvalery", "lecantiquedescolonnes"),
    ("paulvalery", "cantiquedescolonnes"),
    ("paulvalery", "palme"),
    ("marcelinedesbordesvalmore", "reveintermittentdunenuittriste"),
    # English
    ("thomasgray", "elegywritteninacountrychurchyard"),
    ("edgarallanpoe", "theraven"),
    ("percybyssheshelley", "toaskylark"),
    ("percybyssheshelley", "hymntointellectualbeauty"),
    ("samueltaylorcoleridge", "frostatmidnight"),
    ("samueltaylorcoleridge", "kublakhan"),
    ("williamwordsworth", "lineswritteninearlyspring"),
    ("matthewarnold", "doverbeach"),
    ("algernoncharlesswinburne", "thegardenofproserpine"),
    ("dhlawrence", "snake"),
    ("amylowell", "patterns"),
    ("francisthompson", "thehoundofheaven"),
    # German
    ("friedrichschiller", "dieburgschaft"),
    ("friedrichschiller", "dertaucher"),
    ("johannwolfgangvongoethe", "dererlkonig"),
    ("johannwolfgangvongoethe", "derzauberlehrling"),
    ("johannwolfgangvongoethe", "prometheus"),
    ("heinrichheine", "diebeidengranadiere"),
    ("theodorfontane", "diebruckamtay"),
    ("theodorfontane", "johnmaynard"),
    ("annettevondrostehulshoff", "derknabeimmoor"),
    # Spanish
    ("federicogarcialorca", "romancesonambulo"),
    ("rubendario", "sonatina"),
    ("rubendario", "marchatriunfal"),
    ("josemarti", "versossencillosi"),
    ("jorgemanrique", "coplasalamuertedesupadre"),
    ("joseasuncionsilva", "nocturno"),
    ("josemariaheredia", "niagara"),
    ("sorjuanainesdelacruz", "hombresneciosqueacusais"),
    # Portuguese
    ("luisvazdecamoes", "almasminhagentil"),
    ("cesarioverde", "osentimentodumocidental"),
    ("fernandopessoa", "tabacaria"),
    ("alvarodecampos", "tabacaria"),
    ("castroalves", "onavioescraveiro"),
    ("goncalvesdias", "ijucapirama"),
    ("mariodeandrade", "inspiracao"),
    ("mariodeandrade", "odeaoburgues"),
    # Russian
    ("михаилюрьевичлермонтов", "бородино"),
    ("михаиллермонтов", "бородино"),
    ("михаиллермонтов", "мцыри"),
    ("александрсергеевичпушкин", "пророк"),
    ("александрпушкин", "осень"),
    ("александрпушкин", "19октября"),
    ("александрпушкин", "бесы"),
    ("александрпушкин", "песньовещемолеге"),
    ("гавриилдержавин", "бог"),
    ("николайнекрасов", "размышленияупарадногоподъезда"),
    ("николайнекрасов", "железнаядорога"),
    ("александрблок", "незнакомка"),
    ("сергейесенин", "письмоматери"),
    ("сергейесенин", "чёрныйчеловек"),
    ("владимирмаяковский", "облаковштанах"),
    ("владимирмаяковский", "послушайте"),
    ("владимирмаяковский", "скрипкаинемножконервно"),
}

# Allowed caudate / 15-line or single-block sonnets
SPECIAL_SONNET_ALLOWLIST: set[tuple[str, str]] = {
    ("gerardmanleyhopkins", "piedbeauty"),          # curtal sonnet (11 lines)
    ("gerardmanleyhopkins", "peace"),               # curtal sonnet
    ("johnmilton", "onthenewforcersofconscience"),  # caudate sonnet (20 lines)
    ("albertsamain", "keepsake"),                   # 15-line sonnet
    ("percybyssheshelley", "ozymandias"),           # 14-line single-block or split sonnet
}

# Words in Russian that almost always require 'ё' in modern orthography (flagged for manual check unless whitelisted)
RU_MISSING_YO_RE = re.compile(
    r"\b(?:еще|(?<!\bдве\s)(?<!\bтри\s)(?<!\bчетыре\s)(?<!\bпол\s)(?<!\bодной\s)слезы|слезам|слезами|темн(?:ый|ая|ое|ые|ого|ой|ому|ым|ых)|"
    r"черн(?:ый|ая|ое|ые|ого|ой|ому|ым|ых)|желт(?:ый|ая|ое|ые|ого|ой|ому|ым|ых)|"
    r"тяжел(?:ый|ая|ое|ые|ого|ой)|весел(?:ый|ая|ое|ые|ого|ой)|зелен(?:ый|ая|ое|ые|ого|ой)|"
    r"далек(?:ий|ая|ое|ие)|мертв(?:ый|ая|ое|ые)|тепл(?:ый|ая|ое|ые)|"
    r"берез(?:а|ы|е|у|ой)|челн|пчел(?:а|ы)|идет|поет|живет|зовется|льется|смеется|бьется|"
    r"несет|ведет|ждет|плывет|растет|цветет|умрет|ушел|пришел|нашел|орел|костер|ковер|шатер|"
    r"полет|вперед|напролет|озерах|гнездах|сестры)\b",
    re.IGNORECASE,
)

# Rare rhyme-forced 'е' exceptions in classical Russian verse (e.g. "идет" rhyming with "нет"/"свет")
RU_E_RHYME_ALLOWLIST: set[tuple[str, str]] = set()


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFD", s).lower()
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\W_]+", "", s)


def has_mixed_script_word(text: str) -> str | None:
    for tok in re.findall(r"[^\s—–\-.,;:!?«»„“”\"'’()\[\]/]+", text):
        has_lat = any(("A" <= c <= "Z") or ("a" <= c <= "z") or ("\u00c0" <= c <= "\u024f") for c in tok)
        has_cyr = any("\u0400" <= c <= "\u04ff" for c in tok)
        if has_lat and has_cyr:
            return tok
        # Zero mixed with letters
        if "0" in tok and (has_lat or has_cyr):
            return tok
    if re.search(r"(?:^|\s)0\s+[A-Za-zÀ-ÖØ-öø-ÿА-Яа-яЁё]", text):
        return "0 <word>"
    return None


def check_drop_cap_debris(line: str) -> str | None:
    for w in re.findall(r"\b[A-ZÀ-ÖØ-ÞŒА-ЯЁ]{2}[a-zà-öø-ÿœа-яё]+\b", line):
        if w.startswith(("Mc", "Mac")):
            continue
        return w
    return None


def validate_language(lang: str, path: Path | None = None, cache_idx: SourceCacheIndex | None = None) -> list[str]:
    errors: list[str] = []
    if cache_idx is None:
        cache_idx = SourceCacheIndex()
    p = path or (ROOT / "poems" / f"poems_{lang}.json")
    if not p.exists():
        return [f"[{lang}] Missing file: {p}"]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"[{lang}] Invalid JSON: {e}"]

    if not isinstance(data, list) or len(data) != 365:
        return [f"[{lang}] Expected list of 365 poems, got {len(data) if isinstance(data, list) else type(data)}"]

    seen_title_author = set()
    seen_text_hash = set()
    seen_opening = set()
    authors = Counter()
    eras = Counter()
    styles = Counter()

    sonnet_styles = {"sonnet", "sonett", "soneto"}

    for i, item in enumerate(data):
        day = i + 1
        exp_date = date(2026, 1, 1) + timedelta(days=i)
        title = (item.get("title") or "").strip()
        author = (item.get("author") or "").strip()
        prefix = f"[{lang} day {day} ({exp_date.month:02d}-{exp_date.day:02d} | {title or '?'} — {author or '?'})]"

        if item.get("day") != day:
            errors.append(f"{prefix} day={item.get('day')} != {day}")
        if item.get("month") != exp_date.month or item.get("dayOfMonth") != exp_date.day:
            errors.append(f"{prefix} date=({item.get('month')},{item.get('dayOfMonth')}) != ({exp_date.month},{exp_date.day})")

        era = (item.get("era") or "").strip()
        style = (item.get("style") or "").strip()
        text = (item.get("text") or "").strip()
        collection = (item.get("collection") or "").strip()
        source = (item.get("source") or "").strip()
        is_prose = bool(item.get("prose", False))

        if not title or not author or not era or not style or not text:
            errors.append(f"{prefix} empty required string field")
            continue

        # Metadata hygiene
        for field_name, val in (("title", title), ("author", author), ("collection", collection)):
            if val.lower() in ("none", "null", "n/a", "tbd", "?") or "none–none" in val.lower():
                errors.append(f"{prefix} invalid placeholder in {field_name}: '{val}'")
            if val.startswith((",", ":", ";")) or val.endswith(","):
                errors.append(f"{prefix} stray punctuation on {field_name}: '{val}'")

        if not source.startswith("https://"):
            errors.append(f"{prefix} source must start with https:// (got '{source[:50]}')")
        low_src = source.lower()
        for bad_s in FORBIDDEN_SOURCES:
            if bad_s in low_src:
                errors.append(f"{prefix} banned source '{bad_s}' in '{source}'")

        # Copyright & authorship checks
        low_author = author.lower()
        for bad_a in FORBIDDEN_AUTHORS_SUBSTR:
            if bad_a in low_author:
                errors.append(f"{prefix} forbidden/post-1945/copyright-risk author '{author}' (matched '{bad_a}')")

        birth = item.get("authorBirth")
        death = item.get("authorDeath")
        is_anon = low_author in ALLOWED_ANONYMOUS
        if is_anon:
            if birth is not None or death is not None:
                errors.append(f"{prefix} anonymous author must have null birth/death (not {birth}–{death})")
        else:
            if not isinstance(birth, int) or not isinstance(death, int):
                errors.append(f"{prefix} named author '{author}' missing int authorBirth/authorDeath ({birth}–{death})")
            else:
                if death > MAX_DEATH_YEAR:
                    errors.append(f"{prefix} authorDeath={death} exceeds uniform 1945 cutoff")
                if birth >= death or birth < 1050:
                    errors.append(f"{prefix} implausible author lifespan {birth}–{death}")

        year = item.get("year")
        source_year = item.get("sourceYear")
        if year is None:
            # Per CORPUS_RULES.md §1.2: year may be null when unattested on the primary cached source,
            # provided either the author is anonymous OR sourceYear <= 1930 proves pre-1931 PD edition.
            if not is_anon:
                if not isinstance(source_year, int) or source_year > MAX_PUB_YEAR or source_year < 1100:
                    errors.append(
                        f"{prefix} year is null (unattested first print), so sourceYear <= {MAX_PUB_YEAR} is required (got {source_year})"
                    )
        else:
            if not isinstance(year, int) or year > MAX_PUB_YEAR or year < 1100:
                errors.append(f"{prefix} invalid first-publication year={year} (must be <= {MAX_PUB_YEAR})")
            elif isinstance(death, int) and year > death and not item.get("posthumousPre1931"):
                errors.append(
                    f"{prefix} year={year} > authorDeath={death}; verify pre-1931 posthumous edition and set posthumousPre1931=true"
                )
        if source_year is not None and (not isinstance(source_year, int) or source_year > MAX_PUB_YEAR or source_year < 1100):
            errors.append(f"{prefix} invalid sourceYear={source_year} (must be int <= {MAX_PUB_YEAR})")

        # Bad characters & patterns
        bad_ch = [repr(ch) for ch in BAD_CHARS if ch in text or ch in title]
        if bad_ch:
            errors.append(f"{prefix} forbidden character(s) {bad_ch[:4]}")

        for pat in BAD_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE) or re.search(pat, title, flags=re.IGNORECASE):
                errors.append(f"{prefix} contains artifact/uncleaned pattern '{pat}'")

        mixed = has_mixed_script_word(title + "\n" + text)
        if mixed:
            errors.append(f"{prefix} mixed-script or 0-for-O word '{mixed}'")

        # Glued words across sentence punctuation (e.g. "home!Under", "Аттила.Вяч.", "seraLe")
        glued = re.search(r"[a-zà-öø-ÿа-яё][.!?][A-ZÀ-ÖØ-ÞА-ЯЁ]|[a-zà-öø-ÿ]{3}[A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ]{2}", text)
        if glued:
            errors.append(f"{prefix} glued words/sentences '{glued.group(0)}'")

        if "\n\n\n" in text:
            errors.append(f"{prefix} contains triple newline")

        # Truncated ending detector
        stripped_end = text.rstrip(" »”’)\"")
        if stripped_end and stripped_end[-1] in (",", ";", ":"):
            errors.append(f"{prefix} ends on '{stripped_end[-1]}' (likely truncated)")

        raw_lines = text.split("\n")
        non_empty = [ln for ln in raw_lines if ln.strip()]

        for ln in non_empty:
            s_ln = ln.strip()
            if s_ln.startswith(":"):
                errors.append(f"{prefix} leading wiki ':' in '{s_ln[:35]}'")
                break
            if STANDALONE_PARATEXT_RE.match(s_ln):
                errors.append(f"{prefix} standalone paratext line '{s_ln}'")
                break
            if re.match(r"^\d{1,3}\.?\s*$", s_ln) or re.match(r"^\d{1,2}\.\s+\S", s_ln):
                errors.append(f"{prefix} bare or numbered verse '{s_ln[:35]}'")
                break
            if re.search(r"(?<=\S)\s{2,}\d{1,3}\s*$", ln):
                errors.append(f"{prefix} trailing margin line number in '{s_ln[:40]}'")
                break
            if "  " in s_ln.lstrip("\u2003"):
                errors.append(f"{prefix} double space inside line '{s_ln[:45]}'")
                break
            dc = check_drop_cap_debris(s_ln)
            if dc:
                errors.append(f"{prefix} drop-cap OCR debris '{dc}'")
                break

        # Mid-sentence fake stanza break detector (comma + blank line + lowercase continuation)
        if not is_prose and not item.get("allowMidSentenceBreak"):
            m_split = re.search(r",\s*\n\n\s*[a-zà-öø-ÿа-яё]", text)
            if m_split:
                ctx = text[max(0, m_split.start() - 25): min(len(text), m_split.end() + 25)].replace("\n", "\\n")
                errors.append(f"{prefix} probable page-break stanza split in mid-sentence: '{ctx}'")

        # Length & Form checks
        ak_tk = (norm_key(author), norm_key(title))
        stanzas = [st for st in text.split("\n\n") if st.strip()]
        stanza_sizes = [len([l for l in st.split("\n") if l.strip()]) for st in stanzas]

        if is_prose:
            if len(stanzas) < 1 or len(stanzas) > 16 or len(text) < 280 or len(text) > 4800:
                errors.append(f"{prefix} prose poem out of bounds ({len(stanzas)} paras, {len(text)} chars)")
            if style in sonnet_styles:
                errors.append(f"{prefix} prose poem cannot have sonnet style")
        else:
            if ak_tk in MONUMENTAL_SUMMIT_ALLOWLIST:
                max_allowed = MONUMENTAL_SUMMIT_ALLOWLIST[ak_tk]
            elif ak_tk in LONG_SUMMIT_ALLOWLIST or item.get("allowLongSummit"):
                max_allowed = 140
            else:
                max_allowed = 84
            if len(non_empty) < 6 or len(non_empty) > max_allowed:
                errors.append(f"{prefix} verse count {len(non_empty)} outside [6, {max_allowed}]")

            if style in sonnet_styles and ak_tk not in SPECIAL_SONNET_ALLOWLIST and not item.get("allowSpecialSonnet"):
                if len(non_empty) != 14:
                    errors.append(f"{prefix} style='{style}' must have 14 lines (got {len(non_empty)})")
                elif lang == "en":
                    if stanza_sizes not in ([14], [8, 6], [4, 4, 3, 3], [4, 4, 4, 2], [4, 4, 6]):
                        errors.append(f"{prefix} English sonnet has broken stanzas {stanza_sizes}")
                elif lang == "ru":
                    if stanza_sizes not in ([4, 4, 3, 3], [4, 4, 6], [8, 6], [14]):
                        errors.append(f"{prefix} Russian sonnet has broken stanzas {stanza_sizes}")
                else:
                    if stanza_sizes not in ([4, 4, 3, 3], [4, 4, 6], [4, 4, 4, 2], [8, 6]):
                        errors.append(f"{prefix} {lang} sonnet must be split into quatrains/tercets, got {stanza_sizes}")
            elif style not in sonnet_styles and len(non_empty) == 14 and stanza_sizes in ([4, 4, 3, 3], [4, 4, 6]):
                errors.append(f"{prefix} 14-line 4+4+3+3 poem must be tagged sonnet/sonett/soneto (got '{style}')")

        # Language-specific orthography checks
        if lang == "fr":
            if "'" in text or "'" in title:
                errors.append(f"{prefix} straight apostrophe in French text (use typographic ’)")
            if "&" in text:
                errors.append(f"{prefix} archaic '&' in French text")
            if not item.get("medievalEdition"):
                m_arch = re.search(
                    r"\b(?:vn|vne|auec|ie|iamais|iour|tousiours|nouueau|nouuelle|voflre|efpine|déclofe|"
                    r"ung|dictes|aultresfois|mescongneu|cheueus|sauoureus|triftesses|fouffrez|vouj|lte|touft)\b",
                    text,
                    re.IGNORECASE,
                )
                if m_arch:
                    errors.append(f"{prefix} unmodernised/OCR French token '{m_arch.group(0)}'")
            else:
                # Even in exact Middle French editions (Orléans/Villon/Pizan), forbid OCR/undissociated u/v & ſ
                m_ocr = re.search(r"\b(?:vn|vne|auec|ie|iamais|iour|voflre|efpine|triftesses|fouffrez|vouj|lte)\b", text, re.IGNORECASE)
                if m_ocr:
                    errors.append(f"{prefix} diplomatic u/v or OCR token in Middle French edition '{m_ocr.group(0)}'")

        elif lang == "en":
            if re.search(r"\b(?:there|it|that|what|who|he|she|I)\s+[’'](?:s|ve|ll|d|m)\b|[’']T\s+is\b", text):
                errors.append(f"{prefix} spaced contraction in English text")
            # Detect first-line flush-left indentation artefact when >=80% of lines 2..N carry \u2003 indent
            if len(non_empty) >= 6 and not non_empty[0].startswith("\u2003"):
                indented_rest = sum(1 for ln in non_empty[1:] if ln.startswith("\u2003"))
                if indented_rest >= max(4, int(0.8 * (len(non_empty) - 1))) and not item.get("allowFirstLineUnindented"):
                    errors.append(f"{prefix} first line unindented while {indented_rest}/{len(non_empty)-1} remaining lines are indented")

        elif lang == "de":
            m_de = re.search(r"\b(?:vnd|vns|jhr|jhm|kömpt|kompt|Grawen|beym|wettterwolken|zärtllich|duchgrollte)\b", text, re.IGNORECASE)
            if m_de:
                errors.append(f"{prefix} unmodernised/OCR German token '{m_de.group(0)}'")
            m_old_apos = re.search(r"\b(?:in|an|auf|durch|für|über|unter|vor|um|bei)’[smn]\b", text, re.IGNORECASE)
            if m_old_apos:
                errors.append(f"{prefix} pre-1901 German preposition apostrophe '{m_old_apos.group(0)}' (normalise without ’)")

        elif lang == "es":
            if "'" in text or "'" in title:
                errors.append(f"{prefix} straight apostrophe in Spanish text (use typographic ’)")
            m_es = re.search(r"\b(?:á|ó|ú|fué|fuí|vió|dió|tí)\b", text, re.IGNORECASE)
            if m_es:
                errors.append(f"{prefix} pre-1959 Spanish accent '{m_es.group(0)}'")
            if text.count("¿") != text.count("?"):
                errors.append(f"{prefix} unbalanced ¿ ({text.count('¿')}) vs ? ({text.count('?')})")
            if text.count("¡") != text.count("!"):
                errors.append(f"{prefix} unbalanced ¡ ({text.count('¡')}) vs ! ({text.count('!')})")

        elif lang == "pt":
            m_pt = re.search(
                r"\b(?:hum|huma|vella|chimera|phosphoro|cathedral|bocca|scos|cu|immundo|ninguem|trez|gavrochc|llrios)\b",
                text,
                re.IGNORECASE,
            )
            if m_pt:
                errors.append(f"{prefix} unmodernised/OCR Portuguese token '{m_pt.group(0)}'")

        elif lang == "ru":
            letters = [c for c in text if c.isalpha()]
            cyr = [c for c in letters if "\u0400" <= c <= "\u04ff"]
            if not letters or len(cyr) / len(letters) < 0.96:
                errors.append(f"{prefix} Russian poem has non-Cyrillic letters (<96% Cyrillic)")
            if any(c in RU_OLD_CHARS for c in text) or any(c in RU_OLD_CHARS for c in title):
                errors.append(f"{prefix} contains pre-1918 Russian letters (ѣ/ѳ/і/ѵ)")
            if re.search(r"[а-яА-ЯёЁ]ъ(?![а-яА-ЯёЁ])", text):
                errors.append(f"{prefix} contains pre-1918 word-final 'ъ'")
            if "\u0301" in text or "\u0301" in title:
                errors.append(f"{prefix} contains combining stress mark U+0301")
            if '"' in text or '"' in title:
                errors.append(f"{prefix} contains straight ASCII quotes (use «…»)")
            if " - " in text:
                errors.append(f"{prefix} contains ASCII ' - ' (use ' — ')")
            if "!…" in text or "?…" in text:
                errors.append(f"{prefix} uses '!…' or '?…' instead of Russian standard '!..' / '?..'")
            for yo_err in check_russian_yo_rhymes_and_typography(text, unrhymed=bool(item.get("unrhymed"))):
                if "typography" not in yo_err:
                    errors.append(f"{prefix} {yo_err}")
            if ak_tk not in RU_E_RHYME_ALLOWLIST and not item.get("allowClassicalERhyme"):
                m_yo = RU_MISSING_YO_RE.search(text)
                if m_yo:
                    errors.append(f"{prefix} probable missing 'ё' in '{m_yo.group(0)}'")

        # Mechanical source-cache & line-alignment collation check (Suggestion #1 & #2)
        src_raw, src_note = cache_idx.resolve_url(source)
        if src_raw is None:
            errors.append(f"{prefix} uncached or banned source ({src_note}): {source}")
        else:
            col = collate_poem_lines(lang, text, src_raw, is_prose=is_prose)
            if col["unmatched_lines"]:
                sample_ln = col["unmatched_lines"][0]
                errors.append(
                    f"{prefix} {len(col['unmatched_lines'])}/{col['line_count']} lines do not collate with cached source "
                    f"(first mismatch L{sample_ln[0]} '{sample_ln[1][:45]}', score={sample_ln[2]})"
                )
            if col["middle_gap"] >= 4 and not item.get("allowSourceComposite"):
                errors.append(
                    f"{prefix} skipped ~{col['middle_gap']} lines inside cached source (probable silently dropped stanza)"
                )

        # Calendar anchor & seasonal sanity checks
        if item.get("fixedDate"):
            fm, fd = item["fixedDate"]
            if (exp_date.month, exp_date.day) != (fm, fd):
                errors.append(f"{prefix} fixedDate={item['fixedDate']} violated on {exp_date.month:02d}-{exp_date.day:02d}")
        if item.get("allowedMonths"):
            if exp_date.month not in item["allowedMonths"]:
                errors.append(f"{prefix} month {exp_date.month} not in allowedMonths={item['allowedMonths']}")

        low_t = title.lower()
        # Universal Christmas title guard across all 6 languages
        if re.search(r"\b(?:noël|christmas|nativity|weihnacht\w*|navidad|nochebuena|natal|рождеств\w*)\b", low_t):
            if exp_date.month != 12 or not (20 <= exp_date.day <= 26):
                errors.append(f"{prefix} Christmas poem placed outside Dec 20–26")
        if lang in ("fr", "en", "de", "ru"):
            if re.search(r"\b(?:hiver|winter\w*|зим[аеыуо]|зимн\w+|schnee|neige|snow)\b", low_t):
                if exp_date.month not in (12, 1, 2):
                    errors.append(f"{prefix} winter-titled poem placed in month {exp_date.month}")
            if re.search(r"\b(?:printemps|spring|frühling\w*|mailied|avril|april|весн[аеыу]|весенн\w*)\b", low_t) and "spring and fall" not in low_t:
                if exp_date.month not in (3, 4, 5):
                    errors.append(f"{prefix} spring-titled poem placed in month {exp_date.month}")
            if re.search(r"\b(?:automne|autumn|octobre|october|novembre|november|herbst\w*|oktober\w*|september\w*|осен\w*)\b", low_t):
                if exp_date.month not in (9, 10, 11):
                    errors.append(f"{prefix} autumn-titled poem placed in month {exp_date.month}")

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

    if len(authors) < 45:
        errors.append(f"[{lang}] Too few distinct authors: {len(authors)} (need >= 45)")
    max_per_author = 25 if lang == "ru" else 15
    for a, cnt in authors.most_common(5):
        if cnt > max_per_author:
            errors.append(f"[{lang}] Author '{a}' has {cnt} poems (max {max_per_author})")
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
            errors.append(f"[{lang}] Adjacent same author on days {i+1} & {(i+1)%365+1}: {a['author']}")
        if a["era"] == b["era"]:
            same_era_adj += 1
            errors.append(f"[{lang}] Adjacent same era on days {i+1} & {(i+1)%365+1}: {a['era']}")
        if a["style"] == b["style"]:
            same_style_adj += 1
            errors.append(f"[{lang}] Adjacent same style on days {i+1} & {(i+1)%365+1}: {a['style']}")

    if not errors:
        print(
            f"OK [{lang}]: 365 poems, {len(authors)} poets, {len(eras)} eras, {len(styles)} styles | "
            f"adj repeats: author={same_author_adj}, era={same_era_adj}, style={same_style_adj}"
        )
    return errors


def main():
    langs = [a for a in sys.argv[1:] if not a.startswith("-")] or ["en", "fr", "de", "es", "pt", "ru"]
    cache_idx = SourceCacheIndex()
    all_errors = []
    for lg in langs:
        errs = validate_language(lg, cache_idx=cache_idx)
        all_errors.extend(errs)
    if all_errors:
        print(f"\nVALIDATION FAILED ({len(all_errors)} errors):", file=sys.stderr)
        for e in all_errors[:80]:
            print("  -", e, file=sys.stderr)
        if len(all_errors) > 80:
            print(f"  ... and {len(all_errors) - 80} more", file=sys.stderr)
        sys.exit(1)
    print("\nALL REQUESTED LANGUAGES PASSED STRICT VALIDATION 100%!")


if __name__ == "__main__":
    main()
