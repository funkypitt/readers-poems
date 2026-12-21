#!/usr/bin/env python3
"""
Builds raw_ru.json (365 curated public-domain Russian poems in modern post-1918 orthography)
exclusively from verbatim ru.wikisource.org texts via tools/wikisource_helper.py.
"""

import hashlib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[3]
TOOLS_DIR = ROOT / "tools"
CORPUS_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(CORPUS_DIR))

import wikisource_helper as ws
import canon_authors

RU_OLD_CHARS = set("ѣѢѳѲіІѵѴ")

BAD_PATTERNS = [
    r"\[\[", r"\]\]", r"\{\{", r"\}\}",
    r"<poem", r"</poem", r"<div", r"<span", r"<br", r"<ref", r"</p>",
    r"&nbsp;", r"&#\d+;", r"https?://",
    r"wikisource", r"викитека", r"gutenberg",
    r"\[\.\.\.\]", r"\[…\]",
    r"\[\d+\]",
]

PROSE_OR_DRAMA_KEYWORDS = [
    "драма", "комедия", "трагедия", "статья", "письмо ", "письма ",
    "автобиография", "краткое руководство", "российская история",
    "воспоминания", "дневник ", "переписка ", "предисловие",
]

TRANSLATION_CUES = [
    "из гёте", "из гейне", "из байрона", "из шиллера", "из беранже",
    "из шенье", "из горация", "из овидия", "из верлена", "из бодлера",
    "из мюссе", "из мюссэ", "из лонгфелло", "из мицкевича", "из петрарки",
    "из шекспира", "из гюго", "перевод с ", "вольный перевод",
]

GENERIC_TITLES = {
    "к ***", "к***", "к * * *", "***", "* * *",
    "песня", "русская песня", "элегия", "молитва", "романс", "сонет",
    "баллада", "дума", "стансы", "экспромт", "послание", "отрывок",
    "весна", "лето", "осень", "зима", "утро", "вечер", "ночь", "полдень",
    "поэт", "поэту", "муза", "родина", "россия", "друзьям", "к друзьям", "в альбом",
    "разлука", "смерть", "жизнь", "любовь", "море", "степь", "лес",
    "бессонница", "одиночество", "тишина", "сумерки",
}

ARABIC_TO_ROMAN = {
    "1": "I", "2": "II", "3": "III", "4": "IV", "5": "V",
    "6": "VI", "7": "VII", "8": "VIII", "9": "IX", "10": "X",
}

# Verified scholarly composition/first-publication years ONLY used when a Wikisource page
# omits explicit year fields for a known pre-1931 anthology classic.
KNOWN_CANONICAL_YEARS = {
    "Вечернее размышление о Божием величестве при случае великого северного сияния (Ломоносов)": 1743,
    "Утреннее размышление о Божием величестве (Ломоносов)": 1743,
    "Случились вместе два Астронома в пиру (Ломоносов)": 1761,
    "Кузнечик дорогой, коль много ты блажен (Ломоносов)": 1761,
    "Ночною темнотою покрылись небеса (Ломоносов)": 1747,
    "Бог (Державин)": 1784,
    "Памятник (Державин)": 1795,
    "Властителям и судиям (Державин)": 1780,
    "На смерть князя Мещерского (Державин)": 1779,
    "Снигирь (Державин)": 1800,
    "Русские девушки (Державин)": 1799,
    "Приглашение к обеду (Державин)": 1795,
    "Река времён в своём стремленьи (Державин)": 1816,
    "Стонет сизый голубочек (Дмитриев)": 1792,
    "Безглагольность (Бальмонт)": 1900,
    "Будем как Солнце! Забудем о том (Бальмонт)": 1902,
    "Я мечтою ловил уходящие тени (Бальмонт)": 1895,
    "Чёлн томленья (Бальмонт)": 1894,
    "Камыши (Бальмонт)": 1895,
    "Снежинка (Бальмонт)": 1903,
    "Я в этот мир пришёл, чтоб видеть Солнце (Бальмонт)": 1903,
    "Песня (Окно мое высоко над землею — Зинаида Гиппиус)": 1893,
    "Посвящение (Зинаида Гиппиус)": 1894,
    "Любовь — одна (Зинаида Гиппиус)": 1896,
    "Снежные хлопья (Зинаида Гиппиус)": 1897,
    "Бессилие (Зинаида Гиппиус)": 1893,
    "Никогда (Зинаида Гиппиус)": 1893,
    "Отрада (Зинаида Гиппиус)": 1896,
    "Однообразие (Зинаида Гиппиус)": 1895,
    "Крик (Зинаида Гиппиус)": 1898,
    "Дети ночи (Мережковский)": 1894,
    "Парки (Мережковский)": 1895,
    "Одиночество (Мережковский)": 1890,
    "Природа (Мережковский)": 1892,
    "Увертюра (Ананасы в шампанском — Северянин)": 1915,
    "Путём зерна (Ходасевич)": 1917,
    "Перед зеркалом (Ходасевич)": 1924,
    "Баллада (Сижу, освещаемый сверху — Ходасевич)": 1921,
    "А. А. Блоку (Белый)": 1907,
    "Бальмонту (Белый)": 1903,
    "Кочевники красоты (Вяч. Иванов)": 1904,
    "Долина — храм (Вяч. Иванов)": 1903,
    "Виноградник Диониса (Вяч. Иванов)": 1903,
    "Озимь (Вяч. Иванов)": 1903,
    "Весенняя оттепель (Вяч. Иванов)": 1919,
    "На Родине (Вяч. Иванов)": 1903,
}


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\W_]+", "", s)


def _is_url_cached(params: dict) -> bool:
    q = dict(params)
    q["format"] = "json"
    url = f"https://ru.wikisource.org/w/api.php?{urllib.parse.urlencode(q)}"
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return (ws.CACHE_DIR / f"{key}.cache").exists()


def polite_ws_api(params: dict) -> dict:
    cached = _is_url_cached(params)
    if not cached:
        time.sleep(0.85)
    for attempt in range(6):
        try:
            return ws.ws_api("ru", params)
        except Exception as e:
            if "429" in str(e) or "Too Many" in str(e) or "timed out" in str(e).lower():
                wait = 3.5 * (attempt + 1)
                print(f"  [backoff {wait:.1f}s on API: {e}]", flush=True)
                time.sleep(wait)
            else:
                if attempt == 5:
                    raise
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed ws_api after retries: {params}")


def batch_fetch_revisions(titles: list[str]) -> dict[str, str]:
    """Fetch raw wikitext for a list of titles in polite 10-title batches. Returns requested_title -> wikitext."""
    result: dict[str, str] = {}
    uniq = []
    seen = set()
    for t in titles:
        if t and t not in seen:
            seen.add(t)
            uniq.append(t)

    for i in range(0, len(uniq), 10):
        chunk = uniq[i:i + 10]
        data = polite_ws_api({
            "action": "query",
            "titles": "|".join(chunk),
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "redirects": "1",
        })
        q = data.get("query", {})
        norm_map = {n["from"]: n["to"] for n in q.get("normalized", [])}
        redir_map = {r["from"]: r["to"] for r in q.get("redirects", [])}
        page_by_title = {}
        for pg in q.get("pages", {}).values():
            if "revisions" in pg and "title" in pg:
                page_by_title[pg["title"]] = pg["revisions"][0]["slots"]["main"]["*"]

        for req_t in chunk:
            cur = norm_map.get(req_t, req_t)
            visited = set()
            while cur in redir_map and cur not in visited:
                visited.add(cur)
                cur = redir_map[cur]
            if cur in page_by_title:
                result[req_t] = page_by_title[cur]
                result[cur] = page_by_title[cur]
    return result


def parse_otekste(wt: str) -> dict[str, str]:
    """Extract key-value fields from {{Отексте ...}} or {{о тексте ...}}."""
    m = re.search(r"\{\{\s*[Оо]\s*тексте\b|\{\{\s*[Оо]тексте\b", wt)
    if not m:
        return {}
    start = m.start()
    depth = 0
    end = len(wt)
    i = start
    while i < len(wt) - 1:
        two = wt[i:i + 2]
        if two == "{{":
            depth += 1
            i += 2
            continue
        elif two == "}}":
            depth -= 1
            i += 2
            if depth == 0:
                end = i
                break
            continue
        i += 1
    block = wt[start + 2:end - 2]
    # Split top-level pipes
    parts = []
    cur = []
    d_brace = 0
    d_brack = 0
    j = 0
    while j < len(block):
        if block[j:j + 2] == "{{":
            d_brace += 1
            cur.append("{{")
            j += 2
            continue
        if block[j:j + 2] == "}}":
            d_brace = max(0, d_brace - 1)
            cur.append("}}")
            j += 2
            continue
        if block[j:j + 2] == "[[":
            d_brack += 1
            cur.append("[[")
            j += 2
            continue
        if block[j:j + 2] == "]]":
            d_brack = max(0, d_brack - 1)
            cur.append("]]")
            j += 2
            continue
        if block[j] == "|" and d_brace == 0 and d_brack == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(block[j])
        j += 1
    if cur:
        parts.append("".join(cur))

    fields = {}
    for part in parts[1:]:
        if "=" in part:
            k, v = part.split("=", 1)
            k_clean = re.sub(r"\s+", "", k).upper()
            v_clean = re.sub(r"<ref[^>]*>.*?</ref>", "", v, flags=re.DOTALL | re.IGNORECASE)
            v_clean = re.sub(r"<ref[^>]*/\s*>", "", v_clean, flags=re.IGNORECASE)
            v_clean = re.sub(r"<!--.*?-->", "", v_clean, flags=re.DOTALL)
            fields[k_clean] = v_clean.strip()
    return fields


def strip_wikilinks(s: str) -> str:
    s = re.sub(r"\[\[(?:[^\]|]+\|)?([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"'''?", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


def is_translation_page(page_title: str, wt: str, meta: dict[str, str]) -> bool:
    if "(" in page_title and ";" in page_title.split("(")[-1]:
        return True
    for k in ("ПЕРЕВОДЧИК", "ОРИГИНАЛ", "ЯЗЫКОРИГИНАЛА"):
        if meta.get(k, "").strip():
            return True
    if re.search(r"\[\[Категория:\s*Переводы\b", wt, flags=re.IGNORECASE):
        return True
    header_sample = (
        page_title + " " +
        meta.get("НАЗВАНИЕ", "") + " " +
        meta.get("ПОДЗАГОЛОВОК", "") + " " +
        meta.get("ДРУГОЕ", "")
    ).lower()
    for cue in TRANSLATION_CUES:
        if cue in header_sample:
            return True
    return False


def find_modern_subpages(base_page: str, wt: str) -> list[str]:
    """Find modern-orthography subpages linked from an edition-hub or old-orthography page."""
    candidates = []
    for raw_lk in re.findall(r"\[\[([^\]|#\n]+)", wt):
        lk = raw_lk.strip()
        if lk.startswith("/"):
            full = base_page + lk
        elif lk.startswith(base_page + "/"):
            full = lk
        else:
            continue
        if "/ДО" in full or "(ДО)" in full:
            continue
        candidates.append(full)
    # Sort preferring (СО) first, then (ВТ:Ё), then (ВТ), then others
    def rank(x: str) -> tuple[int, str]:
        if "(СО)" in x:
            return (0, x)
        if "(ВТ:Ё)" in x:
            return (1, x)
        if "(ВТ)" in x:
            return (2, x)
        return (3, x)
    seen = set()
    uniq = [c for c in candidates if not (c in seen or seen.add(c))]
    uniq.sort(key=rank)
    return uniq


DATE_FOOTER_RE = re.compile(
    r"^(?:"
    r"[‹<\[\(]?\d{4}(?:\s*[—–-]\s*\d{2,4})?(?:-?[ех]\s*(?:годы|гг\.?)?)?[›>\]\)]?\.?"
    r"|(?:[‹<\[\(]?\d{4}\s+или\s+\d{4}(?:\s*\(\?\))?[›>\]\)]?\.?)"
    r"|(?:[‹<\[\(]?(?:начало|конец|середина|весна|лето|осень|зима)\s+\d{4}(?:-?[ех])?[^.\n]{0,40}[›>\]\)]?\.?)"
    r"|(?:[‹<\[\(]?(?:\d{1,2}\s+)?(?:январ[ья]|феврал[ья]|март[а]?|апрел[ья]|ма[йя]|июн[ья]|июл[ья]|август[а]?|сентябр[ья]|октябр[ья]|ноябр[ья]|декабр[ья])[^\n]{0,40}\d{4}(?:\s*г\.?)?[›>\]\)]?\.?)"
    r"|(?:[А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?,\s*\d{4}\.?)"
    r"|(?:[‹<\[\(]?\d{4},\s*(?:(?:начало|середина|конец)\s+\d{4}|[А-ЯЁ][а-яё\-\s]{2,25})[›>\]\)]?\.?)"
    r"|(?:(?:под\s+текстом|написано\s+в|соч\.)[^\n]{0,50}\d{4}[^\n]{0,20})"
    r")$",
    flags=re.IGNORECASE,
)


def strip_invisible(s: str) -> str:
    return re.sub(r"[\u200e\u200f\u200b\u200c\u200d\ufeff]", "", s)


def clean_extracted_verse(raw_text: str, clean_title: str) -> str:
    text = strip_invisible(html.unescape(raw_text))
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = text.replace("\u202f", " ").replace("\u2009", " ")
    lines = []
    for ln in text.split("\n"):
        ln = strip_invisible(ln)
        # Remove leading wiki indent colons
        ln = re.sub(r"^:+\s*", "", ln)
        # Remove trailing [12] footnote or wide-margin line numbers
        ln = re.sub(r"\s*\[\d+\]\s*$", "", ln)
        ln = re.sub(r"(?<=\S)\s{3,}\d{1,3}\s*$", "", ln)
        ln = re.sub(r"^\s*\d{1,3}\s{3,}(?=\S)", "", ln)
        ln = ln.strip()
        if ln in ARABIC_TO_ROMAN:
            ln = ARABIC_TO_ROMAN[ln]
        lines.append(ln)

    while lines and (not lines[0] or re.match(r"^[\*\s]+$", lines[0]) or re.match(r"^\(В\s+\d{4}-м\s+году\)$", lines[0])):
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()

    # Strip repeated leading title or "I. Ворона и Лисица" header
    if len(lines) >= 3 and not lines[1]:
        first_clean = re.sub(r"^[IVXLCDM]+\.\s*", "", lines[0])
        if norm_key(first_clean) and (
            norm_key(first_clean) == norm_key(clean_title)
            or (len(norm_key(first_clean)) >= 5 and norm_key(first_clean) in norm_key(clean_title))
        ):
            lines = lines[2:]
            while lines and (not lines[0] or re.match(r"^[\*\s]+$", lines[0])):
                lines.pop(0)

    # Strip trailing date/place signature lines (up to 3 lines at bottom)
    for _ in range(3):
        if lines and DATE_FOOTER_RE.match(lines[-1]):
            lines.pop()
            while lines and not lines[-1]:
                lines.pop()

    out = "\n".join(lines)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return out


def extract_template_args(wt: str, tmpl_regex: str) -> list[list[str]]:
    """Extract top-level pipe-separated arguments for matching templates like {{v|...}} or {{poemx|...}}."""
    results = []
    for m in re.finditer(tmpl_regex, wt, flags=re.IGNORECASE):
        start = m.start()
        depth = 0
        end = None
        i = start
        while i < len(wt) - 1:
            two = wt[i:i + 2]
            if two == "{{":
                depth += 1
                i += 2
                continue
            if two == "}}":
                depth -= 1
                i += 2
                if depth == 0:
                    end = i
                    break
                continue
            i += 1
        if not end:
            continue
        inner = wt[m.end():end - 2]
        args = []
        cur = []
        d_brace = 0
        d_brack = 0
        j = 0
        while j < len(inner):
            if inner[j:j + 2] == "{{":
                d_brace += 1
                cur.append("{{")
                j += 2
                continue
            if inner[j:j + 2] == "}}":
                d_brace = max(0, d_brace - 1)
                cur.append("}}")
                j += 2
                continue
            if inner[j:j + 2] == "[[":
                d_brack += 1
                cur.append("[[")
                j += 2
                continue
            if inner[j:j + 2] == "]]":
                d_brack = max(0, d_brack - 1)
                cur.append("]]")
                j += 2
                continue
            if inner[j] == "|" and d_brace == 0 and d_brack == 0:
                args.append("".join(cur))
                cur = []
            else:
                cur.append(inner[j])
            j += 1
        args.append("".join(cur))
        results.append(args)
    return results


def preclean_wikitext_body(body: str) -> str:
    b = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    b = re.sub(r"<ref[^>]*>.*?</ref>", "", b, flags=re.DOTALL | re.IGNORECASE)
    b = re.sub(r"<ref[^>]*/\s*>", "", b, flags=re.IGNORECASE)
    b = re.sub(r"<div[^>]*>\s*\([^<\n]{1,80}\)\.?\s*</div>", "", b, flags=re.IGNORECASE)
    # Remove line-number templates {{nr|5}} / {{nr|5|i=1}} / {{№|10}} / {{line|5}}
    b = re.sub(r"\{\{\s*(?:nr|№|line)\s*\|[^}]*\}\}[ \t]*", "", b, flags=re.IGNORECASE)
    # Replace stanza asterisk templates
    b = re.sub(r"\{\{\s*(?:\*\*\*|3\*|снег|звёздочки|звездочки|asterisks)\s*\}\}", "* * *", b, flags=re.IGNORECASE)
    b = re.sub(r"<br\s*/?>", "\n", b, flags=re.IGNORECASE)
    b = re.sub(r"'''?", "", b)
    return b


def strip_commentary_sections(wt: str) -> str:
    m = re.search(
        r"^==+\s*(?:Примечан|Комментар|Другие\s+редакц|Вариант|Историко|Чернов|См\.\s*также)",
        wt,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    return wt[:m.start()] if m else wt


def extract_verse_from_wikitext(wt: str, clean_title: str) -> str | None:
    """Extract verse directly from wikitext if and only if no unexpanded templates/tags remain."""
    if "<pages" in wt.lower():
        return None
    wt_main = strip_commentary_sections(wt)

    blocks = []
    # 1. <poem ...>...</poem>
    for m in re.finditer(r"<poem(?:\s[^>]*)?>(.*?)</poem>", wt_main, flags=re.DOTALL | re.IGNORECASE):
        blocks.append(preclean_wikitext_body(m.group(1)))

    # 2. {{v|Title|Verse|Date}} or {{f|...}} or {{poemx|Title|Verse|Date}}
    if not blocks:
        for pat in (r"\{\{\s*v\s*\|", r"\{\{\s*f\s*\|", r"\{\{\s*poemx\s*\|", r"\{\{\s*poem\s*\|", r"\{\{\s*стихи\s*\|"):
            t_calls = extract_template_args(wt_main, pat)
            for args in t_calls:
                best_arg = None
                for a in args:
                    a_stripped = re.sub(r"^\s*\d+\s*=", "", a)
                    if a_stripped.count("\n") >= 4:
                        best_arg = a_stripped
                        break
                if best_arg:
                    blocks.append(preclean_wikitext_body(best_arg))
            if blocks:
                break

    if not blocks:
        return None

    joined = "\n\n".join(b.strip() for b in blocks if b.strip())
    if any(tok in joined for tok in ("{{", "}}", "[[", "]]", "<", ">")):
        return None

    return clean_extracted_verse(joined, clean_title)


def extract_verse_via_html_parse(page: str, clean_title: str) -> str | None:
    """Fallback to MediaWiki action=parse HTML extraction with commentary sections and line numbers decomposed."""
    try:
        data = polite_ws_api({
            "action": "parse",
            "page": page,
            "prop": "text",
            "redirects": "1",
        })
    except Exception:
        return None
    raw_html = data.get("parse", {}).get("text", {}).get("*", "")
    if not raw_html:
        return None

    soup = BeautifulSoup(raw_html, "html.parser")
    # Truncate everything from any commentary/notes/variants heading onward
    for hdr in soup.find_all(["h2", "h3"]):
        htxt = hdr.get_text(" ", strip=True)
        if re.search(r"\b(?:Примечан|Комментар|Другие\s+редакц|Вариант|См\.\s*также)", htxt, flags=re.IGNORECASE):
            # Remove all following siblings in the parser output container
            container = hdr.parent if hdr.parent and "mw-heading" in (hdr.parent.get("class") or []) else hdr
            nxt = container.next_sibling
            while nxt is not None:
                to_del = nxt
                nxt = nxt.next_sibling
                if isinstance(to_del, Tag):
                    to_del.decompose()
            container.decompose()
            break

    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .zeilennummer, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .linenumright, .linenumleft, [class*='linenum'], .ws-line-number, "
        ".noprint, style, script, .footnote, table.navbox, .sister-project, #ws-data, #textdaten, "
        ".ws-summary, .headertemplate, .footertemplate, .quality-msg, .interwiki-info"
    ):
        bad.decompose()

    poem_divs = soup.select(".poem")
    if not poem_divs:
        return None
    top_divs = [d for d in poem_divs if not d.find_parent(class_="poem")]
    parts = []
    for div in top_divs:
        for p_tag in div.find_all("p"):
            p_tag.unwrap()
        for br in div.find_all("br"):
            nxt = br.next_sibling
            if isinstance(nxt, NavigableString) and str(nxt).startswith("\n"):
                br.decompose()
            else:
                br.replace_with("\n")
        parts.append(div.get_text())
    joined = "\n\n".join(p.strip() for p in parts if p.strip())
    if not joined:
        return None
    return clean_extracted_verse(joined, clean_title)


def extract_year(page_title: str, base_title: str, wt: str, meta: dict[str, str], birth: int, death: int) -> int | None:
    """Extract verified composition or pre-1931 publication year (must be <= 1930). Return None if post-1930."""
    min_y = birth + 12
    # 1. Check explicit creation date & poem-year categories FIRST: if > 1930, immediately disqualify!
    creation_years = []
    for src in (
        meta.get("ДАТАСОЗДАНИЯ", ""),
        " ".join(re.findall(r"\[\[Категория:\s*Поэзия\s+(\d{4})\s+года", wt)),
    ):
        for ym in re.findall(r"\b(1[789]\d{2}|20\d{2})\b", src):
            y = int(ym)
            if y >= min_y:
                creation_years.append(y)

    if any(y > 1930 for y in creation_years):
        return None

    valid_creation = [y for y in creation_years if min_y <= y <= min(1930, death + 1)]
    if valid_creation:
        return min(valid_creation)

    # 2. Check poem footer templates {{poem-off|1843}}, {{v|...|...|<1851>}}, {{poem|...|...|1832}}
    footer_Matches = []
    for m in re.findall(r"\{\{\s*poem-off\s*\|\s*[^}]*?(1[789]\d{2})", wt, flags=re.IGNORECASE):
        footer_Matches.append(int(m))
    for m in re.findall(r"\|\s*[‹<\[\(]?(1[789]\d{2})[›>\]\)]?\s*\}\}", wt):
        footer_Matches.append(int(m))
    valid_footer = [y for y in footer_Matches if min_y <= y <= min(1930, death + 1)]
    if any(y > 1930 and y <= death for y in footer_Matches):
        return None
    if valid_footer:
        return min(valid_footer)

    # 3. Check publication date in {{Отексте}} (only first/original publication, not modern 1955 ПСС source!)
    pub_raw = meta.get("ДАТАПУБЛИКАЦИИ", "")
    pub_years = [int(y) for y in re.findall(r"\b(1[789]\d{2})\b", pub_raw)]
    if pub_years:
        earliest_pub = min(pub_years)
        if death > 1930 and earliest_pub > 1930:
            return None
        if min_y <= earliest_pub <= 1930:
            return earliest_pub

    # 4. Known canonical masterpiece table
    for key in (page_title, base_title):
        if key in KNOWN_CANONICAL_YEARS:
            return KNOWN_CANONICAL_YEARS[key]

    # 5. Subpage edition year like /Urbi et orbi, 1903 (ВТ:Ё) or /1914 (ВТ:Ё)
    sub_years = [int(y) for y in re.findall(r"/(?:[^/\n]*?)(1[789]\d{2})\s*\((?:ВТ|СО)", page_title)]
    valid_sub = [y for y in sub_years if min_y <= y <= 1930]
    if valid_sub:
        return min(valid_sub)

    # 6. Check СОДЕРЖАНИЕ range e.g. "Стихотворения Пушкина 1826—1836"
    sod = meta.get("СОДЕРЖАНИЕ", "")
    sod_years = [int(y) for y in re.findall(r"\b(1[789]\d{2})\b", sod)]
    valid_sod = [y for y in sod_years if min_y <= y <= 1930]
    if valid_sod and max(valid_sod) <= 1930 and death <= 1930:
        return max(valid_sod)

    # 7. ONLY if the poet died <= 1930 (so every word they ever wrote is guaranteed <= 1930):
    if death <= 1930:
        return death
    return None


def build_clean_title(base_page: str, meta: dict[str, str], text: str, author_tags: list[str]) -> tuple[str, str]:
    """Produce a clean literary title and optional cycle prefix with zero Wikisource clutter."""
    base_no_sub = strip_invisible(base_page.split("/")[0]).strip()

    incipit_from_page = None
    m_inc = re.search(r"^(.*?)\s*\(([^()]+?)\s*[—–-]\s*[^()]+\)\s*$", base_no_sub)
    if m_inc:
        main_part = m_inc.group(1).strip()
        cand_inc = m_inc.group(2).strip()
        if not re.match(r"^\d", cand_inc) and cand_inc.lower() not in ("отрывок", "книга", "драма"):
            incipit_from_page = cand_inc
    else:
        main_part = re.sub(r"\s*\([^()]+\)\s*$", "", base_no_sub).strip()

    nazv = strip_invisible(strip_wikilinks(meta.get("НАЗВАНИЕ", ""))).strip()
    nazv = re.sub(r"\s+", " ", nazv).strip()
    if nazv.startswith('"') and nazv.endswith('"') and '"' not in nazv[1:-1]:
        nazv = nazv[1:-1].strip()

    # If НАЗВАНИЕ has a cycle prefix separated by " / " (e.g. "Родина / Коршун", "Басни / Квартет")
    cycle_from_title = ""
    if " / " in nazv:
        segs = [s.strip() for s in nazv.split(" / ") if s.strip()]
        if len(segs) >= 2:
            cycle_from_title = re.sub(r"\s*\(\d{4}\s*[—–-]\s*\d{4}\)\s*$", "", segs[0]).strip()
            nazv = segs[-1]

    # If НАЗВАНИЕ has a collection/cycle prefix before «Incipit» (e.g. "Вечерние огни. Вып. 4. IV. «Одним толчком...»" or "Снега«Печальная берёза…»")
    m_cyc_q = re.match(r"^([^«»]+?)\s*«([^»]+)»\.?$", nazv)
    if m_cyc_q:
        prefix_part = m_cyc_q.group(1).strip().rstrip(".")
        quoted_part = m_cyc_q.group(2).strip()
        if any(w in prefix_part.lower() for w in ("вып", "вечерние огни", "снега", "мелодии", "элегии")):
            cycle_from_title = cycle_from_title or prefix_part.split(".")[0].strip()
            nazv = quoted_part
        elif prefix_part.lower() in GENERIC_TITLES or prefix_part.lower() == "на заре":
            nazv = f"{prefix_part} («{quoted_part}»)"
        else:
            nazv = prefix_part

    # If НАЗВАНИЕ is just a cycle title ending in "." while base page has the actual poem title (e.g. "Песни с декорацией." for "Колокольчики (Анненский)")
    if nazv.endswith(".") and main_part and norm_key(nazv) != norm_key(main_part) and len(main_part) < 35:
        cycle_from_title = cycle_from_title or nazv.rstrip(".")
        nazv = main_part

    # Strip leading Roman numeral like "II. «Я иду дорогой скорбной...»"
    nazv = re.sub(r"^[IVXLCDM]+\.\s*", "", nazv).strip()

    for tg in author_tags:
        nazv = re.sub(rf"\s*\({re.escape(tg)}\)\s*$", "", nazv, flags=re.IGNORECASE).strip()

    # Strip trailing parenthetical first-line note inside НАЗВАНИЕ when main title is already distinctive
    m_paren = re.match(r"^([^()]{6,}?)\s*\(([^()]{10,})\)$", nazv)
    if m_paren and m_paren.group(1).strip().lower() not in GENERIC_TITLES:
        nazv = m_paren.group(1).strip()

    first_line = next((ln.strip() for ln in text.split("\n") if ln.strip() and ln.strip() not in ARABIC_TO_ROMAN.values()), "")
    first_line_clean = re.sub(r"[,;:\-—–]+$", "", first_line).strip()
    if first_line_clean and first_line_clean[-1] not in ".!?…»":
        first_line_incipit = f"«{first_line_clean}…»"
    elif first_line_clean:
        first_line_incipit = f"«{first_line_clean}»"
    else:
        first_line_incipit = ""

    if "К *** Керн" in base_no_sub:
        return "К *** («Я помню чудное мгновенье…»)", cycle_from_title

    title = nazv if nazv and nazv not in ("***", "* * *", "?", "—") else main_part
    if not title or title in ("***", "* * *"):
        title = first_line_incipit.strip("«»") or main_part

    if title.startswith("«") and title.endswith("»") and "«" not in title[1:-1]:
        title = title[1:-1].strip()
    if title.startswith('"') and title.endswith('"') and '"' not in title[1:-1]:
        title = title[1:-1].strip()

    # Strip ". Восточное сказание" subtitle if present so title stays crisp
    title = re.sub(r"\.\s*Восточное сказание$", "", title)

    if title.lower().rstrip(".") in GENERIC_TITLES or title.startswith("К ***"):
        title = title.rstrip(".")
        inc = incipit_from_page
        if inc:
            inc_clean = re.sub(r"[,;:\-—–.]+$", "", inc.strip("«»")).strip()
            if inc_clean and inc_clean[-1] not in "!?…":
                title = f"{title} («{inc_clean}…»)"
            else:
                title = f"{title} («{inc_clean}»)"
        elif first_line_incipit and norm_key(title) != norm_key(first_line_clean):
            title = f"{title} ({first_line_incipit})"

    # Ensure any parenthetical incipit (Without «») gets «» and no trailing period after ')'
    title = re.sub(r"\)\.$", ")", title)
    m_unq = re.match(r"^([^(]+?)\s*\(([^«»()]+…)\)$", title)
    if m_unq:
        title = f"{m_unq.group(1).strip()} («{m_unq.group(2).strip()}»)"

    title = re.sub(r"\s+", " ", title).strip()
    return title, cycle_from_title


def extract_collection(meta: dict[str, str]) -> str:
    for k in ("ИЗСБОРНИКА", "ИЗЦИКЛА"):
        val = strip_wikilinks(meta.get(k, "")).strip()
        if val and len(val) <= 80 and "/ДО" not in val:
            return val
    return ""


def classify_style(title: str, text: str, author: str, era: str, wt: str) -> str:
    """
    Classify poem into one of 6 balanced canonical Russian poetic styles:
    - ballad_fable
    - ode_civic
    - song_modern
    - love_lyric
    - nature_lyric
    - elegy_philosophy
    """
    tl = title.lower()
    tx = text.lower()
    wt_l = wt.lower()

    # 1. Explicit fables & ballads
    if author in ("Иван Крылов", "Иван Дмитриев") and "голубочек" not in tl and "когда б я прежде" not in tl:
        return "ballad_fable"
    if any(c in wt_l for c in ("[[категория:басни", "[[категория:баллады")):
        return "ballad_fable"
    if any(w in tl for w in (
        "баллада", "бородино", "песнь о вещем олеге", "три пальмы", "анчар", "бесы",
        "утопленник", "курган", "василий шибанов", "смерть ермака", "иван сусанин",
        "песнь о собаке", "контрабандисты", "птицелов", "орфей и", "конь блед",
        "ассаргадон", "сумасшедший", "затворница", "емшан", "леший", "русалка",
        "городская сказка", "пленный грек", "прощание королевы", "раиса", "незнакомка",
        "в ресторане", "на железной дороге", "вчерашний день", "чёртовы качели",
        "недотыкомка", "астронома", "пловец", "конь", "пироскаф", "вакханка",
    )):
        return "ballad_fable"

    # 2. Explicit odes, civic, prophetic & poetic-vocation / satirical verse
    if any(c in wt_l for c in ("[[категория:оды", "[[категория:сатира")):
        return "ode_civic"
    if author in ("Кондратий Рылеев", "Вильгельм Кюхельбекер"):
        return "ode_civic"
    if any(w in tl for w in (
        "пророк", "памятник", "властителям и судиям", "к чедаеву", "к чаадаеву",
        "во глубине сибирских руд", "смерть поэта", "гражданин", "к временщику",
        "парадного подъезда", "внимая ужасам войны", "памяти добролюбова",
        "школьник", "забытая деревня", "сеятелям", "фабрика", "несжатая полоса",
        "грядущие гунны", "каменщик", "скифы", "гражданская война", "святая русь",
        "панмонголизм", "ex oriente lux", "нате", "прозаседавшиеся", "о дряни",
        "критику", "обстановочка", "после казни", "против течения", "двух станов",
        "кинжал", "струн вещих", "участь русских поэтов", "генералам двенадцатого",
        "к статуе петра", "снигирь", "юному поэту", "сонет к форме", "поэт", "муза",
        "музе", "рифма", "пушкину", "родина", "россия", "русь", "на поле куликовом",
        "коршун", "умом россию", "москва", "москве", "петербург", "вперёд",
        "тщетно, художник", "моим стихам", "дом поэта",
    )):
        return "ode_civic"

    # 3. Explicit songs, romances & musical/futurist/modernist song-forms
    if author in ("Алексей Кольцов", "Денис Давыдов", "Игорь Северянин", "Велимир Хлебников", "Аполлон Григорьев"):
        if "лес" not in tl:
            return "song_modern"
    if any(c in wt_l for c in ("[[категория:романсы", "[[категория:песни")):
        return "song_modern"
    if any(w in tl for w in (
        "песня", "песнь", "романс", "колыбельная", "цыганк", "тройка", "колокольчик",
        "шарманка", "смычок и струны", "canzone", "andante", "notturno", "ноктюрн",
        "увертюра", "вальс", "запевка", "дубинушка", "рябина", "шаганэ", "музыка",
        "клён ты мой", "не пой, красавица", "стонет сизый голубочек", "а вы могли бы",
        "скрипка и немножко", "хорошее отношение к лошадям", "послушайте!",
        "будем как солнце", "шёпот, робкое дыханье", "на заре ты её не буди",
    )):
        return "song_modern"

    # 4. Lexical scoring among love_lyric, nature_lyric, elegy_philosophy
    love_hits = len(re.findall(
        r"\b(?:любов\w*|люблю|любил\w*|любим\w*|мил(?:ая|ый|ой)|поцелу\w*|страст\w*|ревн\w*|"
        r"ласк\w*|нежн\w*|красавиц\w*|свидан\w*|разлук\w*|измен\w*|уста\b|очи\b|влюблён\w*|влюблен\w*|"
        r"сердц\w*|друг\s+прелестн\w*|больной\s+не\s+мной)\b",
        tx,
    ))
    pronoun_you = len(re.findall(r"\b(?:ты|тебя|тебе|тобой|тобою|твой|твоя|твоё|твои|вы|вас|вам|вами)\b", tx))
    if pronoun_you >= 2 and love_hits >= 1:
        love_hits += 3
    if any(w in tl for w in ("любов", "любил", "люблю", "к ***", "к. б.", "признание", "поцелуй", "разлука", "женщине", "лиличка", "нежность", "бала")):
        love_hits += 4

    nature_hits = len(re.findall(
        r"\b(?:зим\w*|весн\w*|весен\w*|летн\w*|осен\w*|снег\w*|снеж\w*|мороз\w*|лес\w*|рощ\w*|"
        r"степ\w*|мор[еяюем]|волн\w*|туч\w*|гроз\w*|дожд\w*|солнц\w*|лун\w*|звёзд\w*|звезд\w*|"
        r"ветр\w*|ветер\w*|сад\w*|цвет\w*|птиц\w*|ласточ\w*|солов\w*|берёз\w*|берез\w*|"
        r"рек[аиеуой]|пол[еяюем]|зар[яеюи]|неб[оауе]|облак\w*|лист\w*|трав\w*)\b",
        tx,
    ))
    if any(w in tl for w in (
        "зим", "весн", "весен", "летн", "осен", "снег", "снеж", "лес", "степ", "мор",
        "туч", "гроз", "дожд", "берёз", "ласточ", "солов", "бабочк", "мотылёк",
        "одуванчик", "сирень", "розы", "астрам", "полынь", "коктебель",
        "водопад", "землетряс", "сенокос", "август", "сентябрь", "июль", "камыши",
    )):
        nature_hits += 2

    elegy_hits = len(re.findall(
        r"\b(?:дум\w*|мысл\w*|вечн\w*|смерт\w*|умр\w*|могил\w*|бог\w*|господ\w*|молитв\w*|"
        r"душ[аиеуой]|судьб\w*|жизн\w*|тишин\w*|молчан\w*|молчи\b|сон\b|сны\b|память|прошл\w*|"
        r"тоск\w*|одинок\w*|печал\w*|скорб\w*|бездн\w*|время|времен\w*|истин\w*)\b",
        tx,
    ))
    if any(w in tl for w in (
        "элегия", "дума", "размышление", "бог", "смерт", "кладбищ", "уныние",
        "разуверение", "silentium", "невыразимое", "бессонница", "одиночество",
        "завещание", "утешение", "творчество", "путём зерна", "перед зеркалом",
        "ночь, улица, фонарь", "слово", "молитва",
    )):
        elegy_hits += 4

    if love_hits >= nature_hits and love_hits >= elegy_hits and love_hits >= 2:
        return "love_lyric"
    if nature_hits > elegy_hits and nature_hits >= 3:
        return "nature_lyric"
    return "elegy_philosophy"


def is_valid_poem_text(title: str, text: str) -> tuple[bool, str]:
    if not title or not text:
        return False, "empty"
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) < 6 or len(lines) > 120:
        return False, f"lines={len(lines)}"
    if "\n\n\n" in text:
        return False, "triple_newline"
    for pat in BAD_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE) or re.search(pat, title, flags=re.IGNORECASE):
            return False, f"bad_pattern:{pat}"
    for ln in lines:
        if re.search(r"(?<=\S)\s{3,}\d{1,3}\s*$", ln) or re.match(r"^\d{1,3}\s*$", ln.strip()):
            return False, f"bare_line_num:{ln[:30]}"
    letters = [c for c in text if c.isalpha()]
    cyr = [c for c in letters if "\u0400" <= c <= "\u04ff"]
    if not letters or len(cyr) / len(letters) < 0.80:
        return False, "low_cyrillic"
    if any(c in RU_OLD_CHARS for c in text) or any(c in RU_OLD_CHARS for c in title):
        return False, "old_chars"
    if re.search(r"[а-яА-ЯёЁ]ъ(?![а-яА-ЯёЁ])", text) or re.search(r"[а-яА-ЯёЁ]ъ(?![а-яА-ЯёЁ])", title):
        return False, "word_final_hard_sign"
    return True, "ok"


def resolve_candidate_titles(poet: dict, all_catalog_titles: list[str]) -> list[str]:
    """Match ONLY hand-curated priority entries from canon_authors.POETS against catalog + direct titles."""
    tags = poet["tags"]
    poet_pool = [
        t for t in all_catalog_titles
        if any(t.endswith(f"({tg})") or f"— {tg})" in t or f"({tg})/" in t for tg in tags)
        and ";" not in t.split("(")[-1]
    ]
    resolved = []
    seen = set()
    for q in poet["priority"]:
        ql = q.lower()
        hits = [t for t in poet_pool if ql in t.lower() and t not in seen]
        if hits:
            # Prefer base page or (СО)/(ВТ:Ё) exact match; if exact base title matches, do NOT pull unrelated substring matches
            hits.sort(key=lambda x: (
                0 if x.lower() == ql else (1 if x.lower().startswith(ql) else 2),
                0 if "(СО)" in x else (1 if "/" not in x else 2),
                len(x),
            ))
            if hits[0].lower() == ql:
                exact_family = [h for h in hits if h.lower() == ql or h.lower().startswith(ql + "/")]
                for h in exact_family[:2]:
                    if h not in seen:
                        resolved.append(h)
                        seen.add(h)
            else:
                for h in hits[:2]:
                    if h not in seen:
                        resolved.append(h)
                        seen.add(h)
        elif "(" in q and q.endswith(")") and q not in seen:
            # Try exact Wikisource page title directly even if not in partial category cache
            resolved.append(q)
            seen.add(q)
    return resolved


def main():
    catalog_path = CORPUS_DIR / "catalog_links.json"
    cat = json.loads(catalog_path.read_text(encoding="utf-8"))
    all_catalog_titles = sorted({t for lst in cat.values() for t in lst if ";" not in t.split("(")[-1]})

    # 1. Resolve all curated candidate titles across all 63 poets
    poet_candidates: list[tuple[dict, list[str]]] = []
    all_needed_pages: list[str] = []
    for poet in canon_authors.POETS:
        cands = resolve_candidate_titles(poet, all_catalog_titles)
        poet_candidates.append((poet, cands))
        all_needed_pages.extend(cands)

    print(f"Batch-fetching revisions for {len(all_needed_pages)} curated candidate pages across {len(canon_authors.POETS)} poets...", flush=True)
    wt_cache = batch_fetch_revisions(all_needed_pages)
    print(f"Fetched {len(wt_cache)} revision entries.", flush=True)

    # 2. Discover any modern (СО)/(ВТ) subpages needed for edition-hub pages
    subpages_to_fetch = []
    for page in all_needed_pages:
        wt = wt_cache.get(page, "")
        if not wt:
            continue
        if "[[Категория:Списки редакций]]" in wt or ("<poem" not in wt.lower() and "{{v|" not in wt.lower() and "{{poem" not in wt.lower()):
            subs = find_modern_subpages(page.split("/")[0], wt)
            subpages_to_fetch.extend(subs[:2])
    if subpages_to_fetch:
        print(f"Batch-fetching {len(subpages_to_fetch)} modern edition subpages...", flush=True)
        wt_cache.update(batch_fetch_revisions(subpages_to_fetch))

    selected_poems: list[dict] = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()
    shortfalls = []

    for poet, cands in poet_candidates:
        author = poet["author"]
        birth = poet["birth"]
        death = poet["death"]
        era = poet["era"]
        target = poet["target"]
        tags = poet["tags"]

        poet_selected = []
        reject_reasons = []

        for base_cand in cands:
            if len(poet_selected) >= target + 3:
                # Keep up to +3 reserve per poet ONLY if same-era reserve needed later
                break

            low_cand = base_cand.lower()
            if any(pk in low_cand for pk in PROSE_OR_DRAMA_KEYWORDS):
                reject_reasons.append((base_cand, "prose_kw"))
                continue

            wt = wt_cache.get(base_cand, "")
            if not wt:
                reject_reasons.append((base_cand, "missing_page"))
                continue

            meta = parse_otekste(wt)
            # Author sanity check if АВТОР field is non-empty
            meta_author = strip_wikilinks(meta.get("АВТОР", ""))
            if meta_author:
                surname_tokens = [tg.split()[-1].lower().rstrip(".") for tg in tags]
                if not any(st in meta_author.lower() for st in surname_tokens):
                    reject_reasons.append((base_cand, f"author_mismatch:{meta_author}"))
                    continue

            if is_translation_page(base_cand, wt, meta):
                reject_reasons.append((base_cand, "translation"))
                continue

            # Try base_cand or its modern subpages
            pages_to_try = [base_cand]
            subs = find_modern_subpages(base_cand.split("/")[0], wt)
            for s in subs:
                if s not in pages_to_try:
                    pages_to_try.append(s)

            accepted_entry = None
            last_reason = "no_extract"
            for try_page in pages_to_try[:3]:
                if try_page not in wt_cache:
                    wt_cache.update(batch_fetch_revisions([try_page]))
                try_wt = wt_cache.get(try_page, "")
                if not try_wt:
                    continue
                try_meta = parse_otekste(try_wt)
                merged_meta = dict(meta)
                for k, v in try_meta.items():
                    if v:
                        merged_meta[k] = v

                if is_translation_page(try_page, try_wt, merged_meta):
                    last_reason = "translation"
                    continue

                year = extract_year(try_page, base_cand, try_wt + "\n" + wt, merged_meta, birth, death)
                if year is None or year > 1930:
                    last_reason = f"year={year}"
                    continue

                rough_title = strip_wikilinks(merged_meta.get("НАЗВАНИЕ", "")) or base_cand.split("/")[0].split("(")[0].strip()
                verse = extract_verse_from_wikitext(try_wt, rough_title)
                if not verse:
                    verse = extract_verse_via_html_parse(try_page, rough_title)
                if not verse:
                    last_reason = "empty_verse"
                    continue

                clean_t, cyc_prefix = build_clean_title(base_cand, merged_meta, verse, tags)
                verse = clean_extracted_verse(verse, clean_t)
                ok, reason = is_valid_poem_text(clean_t, verse)
                if not ok:
                    last_reason = reason
                    continue

                ta_k = (norm_key(author), norm_key(clean_t))
                tx_k = norm_key(verse)
                op_k = tx_k[:55]
                if ta_k in seen_ta or tx_k in seen_text or (len(op_k) >= 30 and op_k in seen_open):
                    last_reason = "duplicate"
                    continue

                style = classify_style(clean_t, verse, author, era, try_wt + "\n" + wt)
                collection = extract_collection(merged_meta) or cyc_prefix
                src_url = f"https://ru.wikisource.org/wiki/{urllib.parse.quote(try_page.replace(' ', '_'))}"

                accepted_entry = {
                    "title": clean_t,
                    "author": author,
                    "authorBirth": birth,
                    "authorDeath": death,
                    "year": year,
                    "collection": collection,
                    "era": era,
                    "style": style,
                    "text": verse,
                    "source": src_url,
                }
                break

            if accepted_entry:
                poet_selected.append(accepted_entry)
                seen_ta.add((norm_key(author), norm_key(accepted_entry["title"])))
                seen_text.add(norm_key(accepted_entry["text"]))
                op_k = norm_key(accepted_entry["text"])[:55]
                if len(op_k) >= 30:
                    seen_open.add(op_k)
            else:
                reject_reasons.append((base_cand, last_reason))

        primary = poet_selected[:target]
        reserves = poet_selected[target:]
        poet["_reserves"] = reserves
        selected_poems.extend(primary)

        status = "OK" if len(primary) == target else "SHORT"
        print(f"  [{status:5s}] {author:32s} ({era:26s}): got {len(primary):2d}/{target:2d} (+{len(reserves)} reserve)")
        if len(primary) < target:
            shortfalls.append((author, era, target - len(primary), reject_reasons))

    # 3. If total < 365 due to a few shortfalls, fill ONLY from curated reserves of poets in the SAME era (keeping max <= 14)!
    author_counts = Counter(p["author"] for p in selected_poems)
    if len(selected_poems) < 365:
        print(f"\nFilling {365 - len(selected_poems)} slots from curated reserves (zero uncurated filler)...")
        for _, sh_era, missing_n, _ in shortfalls:
            filled = 0
            for poet in canon_authors.POETS:
                if filled >= missing_n or len(selected_poems) >= 365:
                    break
                if poet["era"] != sh_era:
                    continue
                while poet.get("_reserves") and author_counts[poet["author"]] < 14 and filled < missing_n and len(selected_poems) < 365:
                    r_entry = poet["_reserves"].pop(0)
                    selected_poems.append(r_entry)
                    author_counts[poet["author"]] += 1
                    filled += 1
                    print(f"    + Reserve added: {r_entry['author']} — {r_entry['title']} ({sh_era})")

        # Any remaining gap across any era from curated reserves (still keeping author <= 14)
        while len(selected_poems) < 365:
            added_any = False
            for poet in canon_authors.POETS:
                if len(selected_poems) >= 365:
                    break
                if poet.get("_reserves") and author_counts[poet["author"]] < 14:
                    r_entry = poet["_reserves"].pop(0)
                    selected_poems.append(r_entry)
                    author_counts[poet["author"]] += 1
                    added_any = True
                    print(f"    + Cross-era reserve added: {r_entry['author']} — {r_entry['title']} ({r_entry['era']})")
            if not added_any:
                break

    if shortfalls:
        print("\nShortfall diagnostics:")
        for a, e, diff, rejs in shortfalls:
            print(f"  - {a} ({e}) short by {diff}: {rejs}")

    print(f"\nTotal selected poems: {len(selected_poems)}")
    era_c = Counter(p["era"] for p in selected_poems)
    style_c = Counter(p["style"] for p in selected_poems)
    auth_c = Counter(p["author"] for p in selected_poems)
    print("Distinct authors:", len(auth_c), "| Top 8:", auth_c.most_common(8))
    print("Eras:", dict(era_c))
    print("Styles:", dict(style_c))

    out_raw = CORPUS_DIR / "raw_ru.json"
    out_raw.write_text(json.dumps(selected_poems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_raw}")


if __name__ == "__main__":
    main()
