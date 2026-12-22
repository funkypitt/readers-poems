#!/usr/bin/env python3
"""
Builds raw_ru.json (365 curated public-domain Russian poems in modern post-1918 orthography
with lexically verified 'ё', clean stanza structure, preserved heterometric indentation,
verified first-publication years <= 1930, per-poem historical eras, truthful poetic styles,
and full-text seasonal + fixed-date calendar anchors) from ru.wikisource.org via wikisource_helper.py.
"""

import datetime
import html
import json
import re
import sys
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

# Unrhymed poems: the scheduled JSON gets `"unrhymed": true`, which makes the shared ё check skip its
# line-end rhyme pairing (it took «даёт / нет» for a rhyme in «Зелёный Шум»). tools/schedule_corpus.py
# does not carry this field, so it is attached afterwards:
#   python3 tools/corpus/ru/build_ru.py
#   python3 tools/schedule_corpus.py ru tools/corpus/ru/raw_ru.json poems/poems_ru.json
#   python3 tools/corpus/ru/build_ru.py --finalize poems/poems_ru.json
UNRHYMED_POEMS = {("Николай Некрасов", "зеленыишум")}


def finalize_scheduled(path: str) -> None:
    """Attach `unrhymed` to the scheduled calendar file (idempotent)."""
    import json as _json
    keys = {(a, norm_key(t)) for a, t in UNRHYMED_POEMS}
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    poems = _json.loads(raw)
    hit = set()
    for p in poems:
        k = (p["author"], norm_key(p["title"]))
        if k in keys:
            p["unrhymed"] = True
            hit.add(k)
    if hit != keys:
        raise SystemExit(f"finalize: unrhymed poem(s) not found in {path}: {sorted(keys - hit)}")
    # same serialisation as the file had (detected from its first bytes)
    indent = 2 if raw.startswith("[\n  {") else (1 if raw.startswith("[\n {") else None)
    out = _json.dumps(poems, ensure_ascii=False, indent=indent)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(out + ("\n" if raw.endswith("\n") else ""))
    print(f"finalize: unrhymed set on {len(hit)} poem(s) in {path}")

TRANSLATION_CUES = [
    "из гёте", "из гейне", "из байрона", "из шиллера", "из беранже",
    "из шенье", "из горация", "из овидия", "из верлена", "из бодлера",
    "из мюссе", "из мюссэ", "из лонгфелло", "из мицкевича", "из петрарки",
    "из шекспира", "из гюго", "перевод с ", "вольный перевод",
    "переложение стихотворения", "перевод романса", "новогреческая песня",
    "кантата с итальянск", "кантата съ итальянск",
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

# Cached bibliographic & first-publication extraction (CORPUS_RULES.md §1.1 & §1.2):
# ZERO unverified memory guesses! Every displayed `year` and `collection` is extracted strictly
# from the cached ru.wikisource.org wikitext (or cached parent book TOC / author bibliography).

BOOK_TEMPLATE_ATTESTATIONS: dict[str, tuple[int | None, int, str]] = {
    "только любовь (книга — бальмонт)": (1903, 1903, "Только любовь"),
    "будем как солнце (книга — бальмонт)": (1903, 1903, "Будем как Солнце"),
    "в безбрежности (книга — бальмонт)": (1895, 1895, "В безбрежности"),
    "под северным небом (книга — бальмонт)": (1894, 1894, "Под северным небом"),
    "горящие здания (книга — бальмонт)": (1900, 1900, "Горящие здания"),
    "tertia vigilia (брюсов)": (1900, 1900, "Tertia Vigilia"),
    "urbi et orbi (брюсов)": (1903, 1903, "Urbi et Orbi"),
    "псс в. я. брюсова (1913—1914)": (None, 1913, ""),
}

KNOWN_VENUE_NAMES = [
    "Северные цветы на 1823 год", "Северные цветы на 1825 год", "Северные цветы на 1826 год",
    "Северные цветы на 1827 год", "Северные цветы на 1828 год", "Северные цветы на 1829 год",
    "Северные цветы на 1830 год", "Северные цветы на 1831 год", "Северные цветы на 1832 год",
    "Северные цветы", "Полярная звезда на 1823 год", "Полярная звезда на 1824 год",
    "Полярная звезда на 1825 год", "Полярная звезда", "Московский вестник", "Московский телеграф",
    "Московский наблюдатель", "Московский журнал", "Сын отечества", "Вестник Европы",
    "Литературная газета", "Библиотека для чтения", "Отечественные записки", "Современник",
    "Москвитянин", "Русская беседа", "Русский вестник", "Русское слово", "Русская мысль",
    "Русское обозрение", "Русская старина", "Северный вестник", "Драматический вестник",
    "Санкт-Петербургский вестник", "Друг просвещения", "Собеседник любителей российского слова",
    "Трудолюбивая пчела", "Новости литературы", "Денница", "Галатея", "Молва", "Сириус",
    "Литературные прибавления к «Русскому инвалиду»", "Воронежская беседа", "Подснежник",
    "Слово", "Новь", "Весы", "Вопросы жизни", "Золотое руно", "Аполлон", "Перевал",
    "Белый камень", "Новый журнал для всех", "Биржевые ведомости", "Красная новь",
    "Бакинский рабочий", "Красная вечерняя газета", "Новая жизнь", "Газета футуристов",
    "Искусство коммуны", "Известия ВЦИК", "Известия ЦИК", "Известия", "Бов",
    "Первый журнал русских футуристов", "Театр в карикатурах", "Рыкающий Парнас",
    "Требник троих", "Пощёчина общественному вкусу", "Садок Судей", "Мирок",
    "Детское чтение", "Воскресный досуг", "Заря", "День", "Русь", "Муза",
]


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFD", s).lower()
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\W_]+", "", s)


def load_local_caches() -> tuple[dict[str, str], dict[str, str]]:
    """Index all cached Russian revisions and HTML parses in tools/.cache/ in <0.3s."""
    revs: dict[str, str] = {}
    parses: dict[str, str] = {}
    for f in ws.CACHE_DIR.glob("*.cache"):
        try:
            data = json.loads(f.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        if "query" in data:
            q = data["query"]
            pg_map = {}
            for pg in q.get("pages", {}).values():
                t = pg.get("title", "")
                if "revisions" in pg and pg["revisions"] and t:
                    rv0 = pg["revisions"][0]
                    wt = rv0["slots"]["main"]["*"] if "slots" in rv0 else rv0.get("*", "")
                    if wt:
                        revs[t] = wt
                        pg_map[t] = wt
            for r in q.get("redirects", []):
                if r.get("to") in pg_map:
                    revs[r["from"]] = pg_map[r["to"]]
            for n in q.get("normalized", []):
                if n.get("to") in revs:
                    revs[n["from"]] = revs[n["to"]]
        elif "parse" in data:
            t = data["parse"].get("title", "")
            ht = data["parse"].get("text", {}).get("*", "")
            if t and ht:
                parses[t] = ht
    return revs, parses


def batch_fetch_missing_revisions(titles: list[str], wt_cache: dict[str, str]) -> None:
    missing = []
    seen = set()
    for t in titles:
        if t and not t.startswith("OMNIBUS:") and t not in wt_cache and t not in seen:
            seen.add(t)
            missing.append(t)
    for i in range(0, len(missing), 40):
        chunk = missing[i:i + 40]
        data = ws.ws_api("ru", {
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
                wt_cache[req_t] = page_by_title[cur]
                wt_cache[cur] = page_by_title[cur]


def parse_otekste(wt: str) -> dict[str, str]:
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
        if two == "}}":
            depth -= 1
            i += 2
            if depth == 0:
                end = i
                break
            continue
        i += 1
    block = wt[start + 2:end - 2]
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
    s = re.sub(r"\{\{\s*lang\s*\|[^|}]+\|([^{}]*)\}\}", r"\1", s, flags=re.IGNORECASE)
    s = re.sub(r"\{\{([А-Яа-яЁёA-Za-z0-9\s\-]+)\}\}", r"\1", s)
    s = re.sub(r"\[\[(?:[^\]|]+\|)?([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"'''?", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


NATURALIZED_ORIGINALS_ALLOWLIST = {
    "Я памятник себе воздвиг нерукотворный (Пушкин)",
    "Памятник (Державин)",
    "Лебедь (Державин)",
    "Властителям и судиям (Державин)",
    "Юнкер Шмидт (Прутков)",
    "Осень (Прутков)",
}


def is_translation_page(page_title: str, wt: str, meta: dict[str, str]) -> bool:
    base0 = page_title.split("/")[0]
    if page_title in NATURALIZED_ORIGINALS_ALLOWLIST or base0 in NATURALIZED_ORIGINALS_ALLOWLIST:
        return False
    if "(" in page_title and ";" in page_title.split("(")[-1]:
        return True
    for k in ("ПЕРЕВОДЧИК", "ОРИГИНАЛ", "ЯЗЫКОРИГИНАЛА", "НАЗВАНИЕОРИГИНАЛА"):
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


def extract_omnibus_poem(spec: str, wt_cache: dict[str, str]) -> tuple[str, str, str] | None:
    """Extract a specific poem from a cached Wikisource omnibus collection page."""
    _, rest = spec.split("OMNIBUS:", 1)
    page_name, target_title = rest.split("#", 1)
    if page_name not in wt_cache:
        batch_fetch_missing_revisions([page_name], wt_cache)
    wt = wt_cache.get(page_name, "")
    if not wt:
        return None
    src_url = f"https://ru.wikisource.org/wiki/{urllib.parse.quote(page_name.replace(' ', '_'))}"

    if page_name == "Вариации (Тургенев)":
        m = re.search(r"==\s*III\s*==.*?\{\{poemx\|[^|]*\|(.*?)\|ноябрь\s+1843", wt, flags=re.DOTALL)
        if m:
            body = re.sub(r"<ref[^>]*>.*?</ref>", "", m.group(1), flags=re.DOTALL)
            body = re.sub(r"^\s*:+''\(В дороге\)''\s*", "", body.strip())
            return target_title, body.strip(), src_url

    elif page_name == "Избранные стихотворения (Григорьев)":
        if target_title == "Комета":
            m = re.search(r"Комета\s*\n+\s*(Когда средь сонма звезд.*?Цель очищения и цель самосознанья\.)", wt, flags=re.DOTALL)
            if m:
                return "Комета", m.group(1).strip(), src_url
        elif target_title.startswith("Вы рождены меня терзать"):
            m = re.search(r"(Вы рождены меня терзать\s*-.*?Не скажут вам,\s*мне не сказать\.)", wt, flags=re.DOTALL)
            if m:
                return "Вы рождены меня терзать…", m.group(1).strip(), src_url

    elif page_name == "Избранные стихотворения (Жадовская)":
        m = re.search(r"(Я\s+все\s+еще\s+его,\s+безумная,\s+люблю!.*?Когда\s+я\s+за\s+него\s+создателя\s+молю\.)", wt, flags=re.DOTALL | re.IGNORECASE)
        if m:
            lns = [ln.strip() for ln in m.group(1).split("\n") if ln.strip()]
            if len(lns) == 8:
                body = "\n".join(lns[:4]) + "\n\n" + "\n".join(lns[4:])
            else:
                body = "\n".join(lns)
            return "Я всё ещё его, безумная, люблю!..", body, src_url

    elif page_name == "Полное собрание стихотворений (Плещеев)":
        ms = list(re.finditer(r"(Вперед!\s*без страха и сомненья.*?Что б рок вдали нам ни сулил!)", wt, flags=re.DOTALL))
        if ms:
            return "Вперёд! без страха и сомненья…", ms[0].group(1).strip(), src_url

    elif page_name == "Полное собрание стихотворений (Надсон)":
        # Extract «Друг мой, брат мой, усталый, страдающий брат…» between «Я не тому молюсь» and «Поэзия (За много лет назад...)»
        m = re.search(r"(Друг мой,\s*брат мой,\s*усталый,\s*страдающий брат.*?И над миром землею вздохнет!|Друг мой,\s*брат мой,\s*усталый.*?настанет пора!)", wt[10000:400000], flags=re.DOTALL | re.IGNORECASE)
        if not m:
            # Find any verse block starting with Друг мой, брат мой
            idx = wt.find("Друг мой, брат мой", 10000)
            if idx != -1 and idx < 400000:
                end_m = re.search(r"\n\s*<\d{4}>|\n\s*\d{4}\b|\n\n\n", wt[idx:idx + 1500])
                raw_b = wt[idx:idx + (end_m.start() if end_m else 900)]
                return "Друг мой, брат мой, усталый, страдающий брат…", raw_b.strip(), src_url
        else:
            return "Друг мой, брат мой, усталый, страдающий брат…", m.group(1).strip(), src_url
    return None


def extract_template_args(wt: str, tmpl_regex: str) -> list[list[str]]:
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


def strip_nested_templates_by_name(text: str, names_re: str) -> str:
    """Completely remove balanced {{right|...}}, {{эпиграф...|...}}, {{epigraph...|...}}, {{посвящение|...}} blocks."""
    out = []
    i = 0
    pat = re.compile(r"^\{\{\s*(?:" + names_re + r")\b", re.IGNORECASE)
    while i < len(text):
        if text[i:i + 2] == "{{" and pat.match(text[i:]):
            depth = 0
            j = i
            while j < len(text) - 1:
                if text[j:j + 2] == "{{":
                    depth += 1
                    j += 2
                elif text[j:j + 2] == "}}":
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            i = j
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def preclean_wikitext_body(body: str) -> str:
    b = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    b = re.sub(r"<ref[^>]*>.*?</ref>", "", b, flags=re.DOTALL | re.IGNORECASE)
    b = re.sub(r"<ref[^>]*/\s*>", "", b, flags=re.IGNORECASE)
    # Remove epigraphs, dedications, right-aligned headers, and inline poem-section/poem-title headers inside <poem>
    b = strip_nested_templates_by_name(
        b,
        r"right|эпиграф\d*|epigraph\d*|посвящение|dedication|sub|подзаголовок|poem-section|poem-title",
    )
    # Unwrap {{comment|visible|tooltip}} and {{fsp}}
    b = re.sub(r"\{\{\s*comment\s*\|([^|{}]*)\|[^{}]*\}\}", r"\1", b, flags=re.IGNORECASE)
    b = re.sub(r"\{\{\s*fsp\s*\}\}", " ", b, flags=re.IGNORECASE)
    b = re.sub(r"<div[^>]*align\s*=\s*['\"]?right['\"]?[^>]*>.*?</div>", "", b, flags=re.DOTALL | re.IGNORECASE)
    b = re.sub(r"<div[^>]*>\s*\([^<\n]{1,80}\)\.?\s*</div>", "", b, flags=re.IGNORECASE)
    # Convert centered horizontal rule <div style="text-align: center;">─────</div> into stanza break
    b = re.sub(r"<div[^>]*>\s*[\-—–―_─━═\*·•.\s]{3,}\s*</div>", "\n\n", b, flags=re.IGNORECASE)
    # Convert heterometric {{indent|N}} / {{indent|N|TEXT}} / {{отступ|N}} / {{pad|Nem}} into \u2003 (+ TEXT if 2-arg!)
    def _repl_indent(m: re.Match) -> str:
        raw_args = (m.group(1) or "").split("|", 1)
        first = raw_args[0].strip()
        second = raw_args[1] if len(raw_args) > 1 else ""
        m_num = re.search(r"([0-9.]+)", first)
        n = 1
        if m_num:
            val = float(m_num.group(1))
            n = min(3, max(1, round(val / 3.0))) if val >= 3 else 1
        return ("\u2003" * n) + second
    b = re.sub(r"\{\{\s*(?:indent|отступ|pad|in5)\s*(?:\|([^{}]*))?\}\}", _repl_indent, b, flags=re.IGNORECASE)
    # Remove line-number templates
    b = re.sub(r"\{\{\s*(?:nr|№|line|строка)\s*\|[^}]*\}\}[ \t]*", "", b, flags=re.IGNORECASE)
    # Replace horizontal rule templates / <hr> with blank line (for fable moral dividers)
    b = re.sub(r"\{\{\s*(?:hr|rule|линейка|---)\s*(?:\|[^}]*)?\}\}|<hr\s*/?>", "\n\n", b, flags=re.IGNORECASE)
    # Replace stanza asterisk templates
    b = re.sub(r"\{\{\s*(?:\*\*\*|3\*|снег|звёздочки|звездочки|asterisks)\s*(?:\|[^}]*)?\}\}", "", b, flags=re.IGNORECASE)
    # Unwrap simple formatting templates {{разрядка|...}}, {{sc|...}}, {{lang|...|...}}
    b = re.sub(r"\{\{\s*(?:разрядка|курсив|sc|smallcaps|spaced)\s*\|([^{}]*)\}\}", r"\1", b, flags=re.IGNORECASE)
    # Unwrap wikilinks [[Target|Label]] -> Label, [[Target]] -> Target
    b = re.sub(r"\[\[(?:[^\]|]+\|)?([^\]]+)\]\]", r"\1", b)
    b = re.sub(r"<br\s*/?>", "\n", b, flags=re.IGNORECASE)
    b = re.sub(r"</?(?:span|center|small|big|i|b|em|strong|pre)(?:\s[^>]*)?>", "", b, flags=re.IGNORECASE)
    b = re.sub(r"'''?", "", b)
    return b


def strip_commentary_sections(wt: str) -> str:
    m = re.search(
        r"^==+\s*(?:Примечан|Комментар|Другие\s+редакц|Вариант|Историко|Чернов|См\.\s*также|Источники|Литература)",
        wt,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    return wt[:m.start()] if m else wt


def extract_verse_from_wikitext(wt: str) -> str | None:
    if "<pages" in wt.lower():
        return None
    wt_main = strip_commentary_sections(wt)
    # Strip {{Отексте ...}} and top-level epigraph/dedication templates BEFORE scanning <poem> blocks!
    wt_main = strip_nested_templates_by_name(wt_main, r"[Оо]\s*тексте|[Оо]тексте|эпиграф\d*|epigraph\d*|посвящение|right")

    raw_blocks = []
    for m in re.finditer(r"<poem(?:\s[^>]*)?>(.*?)</poem>", wt_main, flags=re.DOTALL | re.IGNORECASE):
        cleaned_b = preclean_wikitext_body(m.group(1)).strip("\n")
        if cleaned_b.strip():
            raw_blocks.append(cleaned_b)

    blocks = []
    if len(raw_blocks) > 1:
        # Check for multi-edition duplicate <poem> blocks on a single page (e.g. Pushkin Памятник ПСС vs СС 1959—1962)
        def _strip_ed_hdr(b: str) -> str:
            lns = [l for l in b.split("\n") if not re.match(r"^\s*(?:СС|ПСС)\s+\d{4}[—–-]\d{4}.*:\s*$", l.strip())]
            return "\n".join(lns).strip("\n")

        def _first_cyr_verse(b: str) -> str:
            for l in b.split("\n"):
                s = l.strip()
                if s and re.search(r"[А-Яа-яЁё]{3,}", s) and not re.match(r"^(?:СС|ПСС)\s+\d{4}", s):
                    return norm_key(s)[:28]
            return ""

        sigs = [_first_cyr_verse(b) for b in raw_blocks]
        if len(raw_blocks) == 2 and sigs[0] and sigs[0] == sigs[1]:
            # Two editions of the same poem on one page: prefer the second (modern СС 1959—1962) block
            blocks = [_strip_ed_hdr(raw_blocks[1])]
        else:
            # Drop short leading epigraph <poem> block if followed by main poem block (e.g. Derzhavin epigraph)
            start_idx = 0
            b0_lns = [l.strip() for l in raw_blocks[0].split("\n") if l.strip()]
            if 1 <= len(b0_lns) <= 3 and re.match(r"^[А-ЯЁ][а-яё]+\.$", b0_lns[-1]):
                start_idx = 1
            blocks = [_strip_ed_hdr(b) for b in raw_blocks[start_idx:]]
    else:
        blocks = raw_blocks

    if not blocks:
        for pat in (
            r"\{\{\s*v\s*\|",
            r"\{\{\s*f\d*\s*\|",
            r"\{\{\s*poemx\d*\s*\|",
            r"\{\{\s*poem\s*\|",
            r"\{\{\s*стихи\s*\|",
        ):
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
        # 3. MediaWiki colon-indented verse lines (e.g. Городская сказка (Саша Чёрный))
        colon_lines = re.findall(r"(?m)^(?::+[ \t]*\S.*|[ \t]*)$", wt_main)
        if sum(1 for cl in colon_lines if cl.strip().startswith(":")) >= 6:
            # Slice from first colon verse line to last colon verse line
            wt_lns = wt_main.split("\n")
            c_idxs = [idx for idx, l in enumerate(wt_lns) if re.match(r"^:+[ \t]*\S", l) and "[[" not in l]
            if len(c_idxs) >= 6:
                raw_col = "\n".join(wt_lns[c_idxs[0]:c_idxs[-1] + 1])
                blocks.append(preclean_wikitext_body(raw_col))

    if not blocks:
        return None
    joined = "\n\n".join(b.strip("\n") for b in blocks if b.strip())
    if any(tok in joined for tok in ("{{", "}}", "[[", "]]", "<poem", "<div", "<table")):
        return None
    return joined


def extract_verse_via_html(page: str, html_cache: dict[str, str]) -> str | None:
    raw_html = html_cache.get(page, "")
    if not raw_html:
        try:
            data = ws.ws_api("ru", {
                "action": "parse",
                "page": page,
                "prop": "text",
                "redirects": "1",
            })
            raw_html = data.get("parse", {}).get("text", {}).get("*", "")
            if raw_html:
                html_cache[page] = raw_html
        except Exception:
            return None
    if not raw_html:
        return None

    soup = BeautifulSoup(raw_html, "html.parser")
    for hdr in soup.find_all(["h2", "h3"]):
        htxt = hdr.get_text(" ", strip=True)
        if re.search(r"\b(?:Примечан|Комментар|Другие\s+редакц|Вариант|См\.\s*также)", htxt, flags=re.IGNORECASE):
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
        ".ws-summary, .headertemplate, .footertemplate, .quality-msg, .interwiki-info, .epigraph"
    ):
        bad.decompose()
    # Remove right-aligned epigraph/dedication divs or tables
    for el in list(soup.find_all(["div", "table", "p"])):
        al = (el.get("align") or "").lower()
        st = (el.get("style") or "").lower().replace(" ", "")
        if al == "right" or "text-align:right" in st or "float:right" in st:
            el.decompose()

    poem_divs = soup.select(".poem")
    if not poem_divs:
        return None
    top_divs = [d for d in poem_divs if not d.find_parent(class_="poem")]
    parts = [ws._extract_poem_div(d) for d in top_divs]
    parts = [p for p in parts if p]
    return "\n\n".join(parts) if parts else None


# =============================================================================
# PHILOLOGICAL CLEANING, ORTHOGRAPHY, STANZA & 'Ё' NORMALIZATION
# =============================================================================

DATE_FOOTER_RE = re.compile(
    r"^(?:"
    r"[‹<\[\(]?\s*\d{4}(?:\s*[—–-]\s*\d{2,4})?(?:\s*г(?:ода|\.)?|-?[ех]\s*(?:годы|гг\.?)?)?\s*[›>\]\)]?\.?"
    r"|(?:[‹<\[\(]?\s*\d{4}\s+или\s+\d{4}(?:\s*\(\?\))?\s*[›>\]\)]?\.?)"
    r"|(?:[‹<\[\(]?\s*(?:начало|конец|середина|весна|лето|осень|зима)\s+\d{4}[^\n]{0,45}[›>\]\)]?\.?)"
    r"|(?:[‹<\[\(]?\s*(?:\d{1,2}(?:\s*[—–-]\s*\d{1,2})?\s+)?(?:январ[ьяюе]|феврал[ьяюе]|март[аеу]?|апрел[ьяюе]|ма[йяюе]|июн[ьяюе]|июл[ьяюе]|август[аеу]?|сентябр[ьяюе]|октябр[ьяюе]|ноябр[ьяюе]|декабр[ьяюе])[^\n]{0,45}\d{4}(?:\s*г(?:ода|\.)?)?\s*[›>\]\)]?\.?)"
    r"|(?:[А-ЯЁ][а-яё\-]+(?:\s+[А-ЯЁ][а-яё\-]+)?,\s*\d{4}(?:\s*г\.?)?\.?)"
    r"|(?:[‹<\[\(]?\s*\d{4},\s*[^\n]{2,35}[›>\]\)]?\.?)"
    r"|(?:(?:опубл\.|впервые|печ\.|под\s+текстом|написано)[^\n]{0,55}\d{4}[^\n]{0,20})"
    r"|(?:(?:Читинский\s+острог|Вологодский\s+поезд|Красное\s+Село|Павловск|Стрельна|Москва|Петербург|Санкт-Петербург|Петроград|Париж|Берлин|Прага|Воронеж|Коктебель|Царское\s+Село|Михайловское|Болдино|Тифлис|Кавказ|Ялта)\.?)"
    r")$",
    flags=re.IGNORECASE,
)

DEDICATION_OR_SUBTITLE_LINE_RE = re.compile(
    r"^(?:"
    r"\((?:Сонет|Дума|Элегия|Баллада|Песня|Романс|Отрывок|В\s+дороге|Матросам|Подражание\s+[^)]+|После\s+1\s+марта|\d{4})\)\.?"
    r"|Поэма-миньонет\.?"
    r"|Вместо\s+письма\.?"
    r"|Басни\.\s*Книга\s+[а-яё]+\.?"
    r"|[IVXLCDM]+\.\s+[А-ЯЁ][^\n]{2,40}"
    r"|(?:Посвящается|Посвящено)\s+[^\n]{2,50}"
    r"|(?:Князю|Княгине|Графу|Графине|Барону)\s+[А-ЯЁ][^\n]{2,40}\.?"
    r"|[А-ЯЁ]\.(?:\s*[А-ЯЁ]\.)?\s*[А-ЯЁ][а-яё]+(?:овой|евой|иной|ому|ему|у|ой|ю|ус)\."
    r"|[А-ЯЁ]\.\s*[А-ЯЁ]\.\s*[А-ЯЁ][а-яё]+(?:овой|евой|иной|ому|ему|у|ой|ю)\.?"
    r"|(?:Марии\s+Павловне\s+Ивановой|Вячеславу\s+Иванову)\.?"
    r"|\([А-ЯЁ]\.\s*[А-ЯЁ]\.\s*[А-ЯЁ][а-яё]+\)\.?"
    r")$"
)

HORIZONTAL_RULE_RE = re.compile(r"^[\s\-—–―_─━═\*·•.]{4,}$")

LATIN_TO_CYR_LOOKALIKE = str.maketrans({
    "A": "А", "B": "В", "C": "С", "E": "Е", "H": "Н", "K": "К", "M": "М",
    "O": "О", "P": "Р", "T": "Т", "X": "Х",
    "a": "а", "c": "с", "e": "е", "o": "о", "p": "р", "x": "х", "y": "у",
    "ë": "ё", "Ë": "Ё", "ó": "о", "Ó": "О", "á": "а", "é": "е", "ý": "у",
})


def fix_mixed_script_tokens(text: str) -> str:
    """Fix OCR Latin letters inside Cyrillic words & isolated single-letter Latin O/A/T/B/C/K/y before Cyrillic."""
    def _fix_word(m: re.Match) -> str:
        w = m.group(0)
        has_cyr = any("\u0400" <= c <= "\u04ff" for c in w)
        has_lat = any(("A" <= c <= "Z") or ("a" <= c <= "z") or ("\u00c0" <= c <= "\u024f") for c in w)
        if has_cyr and has_lat:
            return w.translate(LATIN_TO_CYR_LOOKALIKE)
        return w

    text = re.sub(r"[A-Za-z\u00c0-\u024f\u0400-\u04ff]+", _fix_word, text)
    # Fix isolated single Latin letter lookalike (e.g. "O, не грусти", "B поле", "C небес") followed by Cyrillic
    text = re.sub(
        r"\b([ABCEHKMOPTXaceopxy])(?=\s*,?\s+[А-Яа-яЁё])",
        lambda m: m.group(1).translate(LATIN_TO_CYR_LOOKALIKE),
        text,
    )
    return text


def normalize_quotes_and_dashes(text: str) -> str:
    """Normalize straight/German quotes to Russian «…» (with „…“ inside nested quotes), em-dashes, and ellipses."""
    # Remove Moshkov ASCII stress marks inside words: Чт"о -> Что, ха"ос -> хаос, годил"ось -> годилось, судн"о -> судно
    text = re.sub(r"([А-Яа-яЁё])\"([аеёиоуыэюя])", r"\1\2", text)
    # Remove soft hyphens, BOMs, zero-width chars, combining stress/tone marks U+0300..U+0301 & U+0340..U+0341
    text = text.replace("полу\u00ad-детских", "полудетских").replace("полу-\u00adдетских", "полудетских")
    text = re.sub(r"\s+\u00ad([бжль])\b", r" \1", text)
    text = re.sub(r"[\u00ad\ufeff\u200b\u200c\u200d\u200e\u200f\u0300\u0301\u0340\u0341]", "", text)
    text = text.replace("\u00a0", " ").replace("\u202f", " ").replace("\u2009", " ").replace("\u2007", " ")

    # Normalize horizontal bar U+2015 and en-dash U+2013 to em-dash U+2014
    text = text.replace("\u2015", "—").replace("–", "—")
    text = text.replace("--", "—")
    text = re.sub(r"—-+|-+—|—{2,}", "—", text)

    # Normalize ASCII hyphens used as dashes (strictly horizontal whitespace [ \t] so \n is NEVER swallowed!)
    text = re.sub(r"(?m)^(\u2003*)-\s*(?=[А-ЯЁ«\"„])", r"\1— ", text)
    text = re.sub(r"[ \t]+-[ \t]+", " — ", text)
    text = re.sub(r"([,;:.!?»\"”…])[ \t]*-(?=[ \t]|\n|$)", r"\1 —", text)
    text = re.sub(r"[ \t]+-(?=$|\n)", " —", text)
    # Fix glued em-dashes like "лихой,—" -> "лихой, —", "может».—" -> "может». —", "—«" -> "— «"
    text = re.sub(r"([,;:!?.»”])—", r"\1 —", text)
    text = re.sub(r"—([«А-Яа-яЁё])", r"— \1", text)
    # Fix accidental double commas
    text = re.sub(r",{2,}", ",", text)

    # Convert straight ASCII quotes "..." to «...» via state machine
    if '"' in text:
        out = []
        in_q = False
        for idx, ch in enumerate(text):
            if ch == '"':
                prev_c = text[idx - 1] if idx > 0 else " "
                next_c = text[idx + 1] if idx + 1 < len(text) else " "
                if not in_q and (prev_c in " \n\t\u2003—([" or idx == 0):
                    out.append("«")
                    in_q = True
                elif in_q and (next_c in " \n\t.,;:!?—)]" or idx + 1 == len(text)):
                    out.append("»")
                    in_q = False
                elif not in_q:
                    out.append("«")
                    in_q = True
                else:
                    out.append("»")
                    in_q = False
            else:
                out.append(ch)
        text = "".join(out)

    # Convert top-level German quotes „...“ (or “...”) to «...» when not nested inside «...»
    if ("„" in text or "“" in text or "”" in text) and "«" not in text:
        text = text.replace("„", "«").replace("“", "»").replace("”", "»")
    else:
        # Handle mixed guillemets/quotes (e.g. Krylov Слон и Моська or Lermontov Бородино):
        # ensure outer level is «...» and any nested inner level is „...“
        chars = list(text)
        depth = 0
        out = []
        for i, ch in enumerate(chars):
            if ch in ("«", "„"):
                if depth == 0:
                    out.append("«")
                else:
                    out.append("„")
                depth += 1
            elif ch in ("»", "“", "”"):
                depth = max(0, depth - 1)
                if depth == 0:
                    out.append("»")
                else:
                    out.append("“")
            else:
                out.append(ch)
        # If an outer quote was opened and never closed at very end (e.g. Krylov Слон и Моська), close clean inner/outer
        text = "".join(out)

    # Normalize ellipses using standard Russian literary typography (`!..` and `?..`, single Unicode `…` elsewhere).
    text = re.sub(r"\.{2,}", "…", text)
    text = re.sub(r"…{2,}", "…", text)
    text = text.replace("….", "…")
    text = re.sub(r"(?<=[А-Яа-яЁё?!])[ \t]+…", "…", text)
    text = re.sub(r"([?!])[ \t]+\.\.(?!\.)", r"\1..", text)
    text = text.replace("!…", "!..").replace("?…", "?..")
    text = re.sub(r"…(?=[А-ЯЁA-Z])", "… ", text)

    # Collapse multiple internal spaces (preserving leading \u2003!)
    cleaned_lines = []
    for ln in text.split("\n"):
        m_ind = re.match(r"^(\u2003*)(.*)$", ln)
        ind, body = m_ind.group(1), m_ind.group(2).strip()
        body = re.sub(r" {2,}", " ", body)
        cleaned_lines.append((ind + body) if body else "")
    return "\n".join(cleaned_lines)


# Unambiguous Russian words whose modern post-1918 spelling ALWAYS uses 'ё' (case-preserving!)
UNAMBIGUOUS_YO_MAP: dict[str, str] = {
    "еще": "ещё",
    "ушел": "ушёл", "пришел": "пришёл", "нашел": "нашёл", "пошел": "пошёл",
    "вошел": "вошёл", "сошел": "сошёл", "прошел": "прошёл", "взошел": "взошёл",
    "отошел": "отошёл", "обошел": "обошёл", "дошел": "дошёл", "перешел": "перешёл",
    "вышел": "вышел",  # keep 'е'!
    "шел": "шёл",
    "орел": "орёл", "костер": "костёр", "ковер": "ковёр", "шатер": "шатёр",
    "полет": "полёт", "вперед": "вперёд", "напролет": "напролёт",
    "озерах": "озёрах", "гнездах": "гнёздах",
    "челн": "чёлн", "челноке": "челноке",
    "ягненок": "ягнёнок", "ягненка": "ягнёнка", "ягненку": "ягнёнку",
    "ребенок": "ребёнок", "ребенка": "ребёнка", "ребенком": "ребёнком", "ребенку": "ребёнку",
    "жеребенок": "жеребёнок", "котенок": "котёнок",
    "козел": "козёл",
    "черт": "чёрт", "чертовы": "чёртовы", "чертов": "чёртов",
    "мотылек": "мотылёк", "василек": "василёк", "огонек": "огонёк", "ручеек": "ручеёк",
    "соловьем": "соловьём", "ручьем": "ручьём", "огнем": "огнём", "днем": "днём", "конем": "конём",
    "путем": "путём", "дождем": "дождём", "ключом": "ключом", "мечом": "мечом",
    "копьем": "копьём", "житьем": "житьём", "бытием": "бытиём", "сном": "сном",
    "ее": "её", "ея": "её", "нее": "неё",
    "мое": "моё", "твое": "твоё", "свое": "своё",
    "моем": "моём", "твоем": "твоём", "своем": "своём",
    "вдвоем": "вдвоём", "втроем": "втроём",
    "о чем": "о чём", "ни о чем": "ни о чём", "в чем": "в чём", "на чем": "на чём", "при чем": "при чём",
    "почем": "почём", "нипочем": "нипочём",
    "береза": "берёза", "березы": "берёзы", "березе": "берёзе", "березу": "берёзу", "березой": "берёзой",
    "березка": "берёзка", "березки": "берёзки", "березку": "берёзку", "березкой": "берёзкой",
    "черемуха": "черёмуха", "черемухи": "черёмухи", "черемухой": "черёмухой",
    "пчелы": "пчёлы", "пчелка": "пчёлка",
    "желудей": "жёлудей", "желуди": "жёлуди", "жолуди": "жёлуди",
    "шепот": "шёпот", "шепотом": "шёпотом", "шелк": "шёлк", "шелковый": "шёлковый",
    "желтый": "жёлтый", "желтая": "жёлтая", "желтое": "жёлтое", "желтые": "жёлтые",
    "желтого": "жёлтого", "желтой": "жёлтой", "желтому": "жёлтому", "желтым": "жёлтым", "желтых": "жёлтых", "желтою": "жёлтою",
    "черный": "чёрный", "черная": "чёрная", "черное": "чёрное", "черные": "чёрные",
    "черного": "чёрного", "черной": "чёрной", "черному": "чёрному", "черным": "чёрным", "черных": "чёрных",
    "черном": "чёрном", "черную": "чёрную", "черною": "чёрною",
    "темный": "тёмный", "темная": "тёмная", "темное": "тёмное", "темные": "тёмные",
    "темного": "тёмного", "темной": "тёмной", "темному": "тёмному", "темным": "тёмным", "темных": "тёмных",
    "темном": "тёмном", "темную": "тёмную", "темною": "тёмною",
    "тяжелый": "тяжёлый", "тяжелая": "тяжёлая", "тяжелое": "тяжёлое", "тяжелые": "тяжёлые",
    "тяжелого": "тяжёлого", "тяжелой": "тяжёлой", "тяжелым": "тяжёлым", "тяжелых": "тяжёлых", "тяжелую": "тяжёлую",
    "веселый": "весёлый", "веселая": "весёлая", "веселое": "весёлое", "веселые": "весёлые",
    "веселого": "весёлого", "веселой": "весёлой", "веселым": "весёлым", "веселых": "весёлых", "веселую": "весёлую",
    "зеленый": "зелёный", "зеленая": "зелёная", "зеленое": "зелёное", "зеленые": "зелёные",
    "зеленого": "зелёного", "зеленой": "зелёной", "зеленым": "зелёным", "зеленых": "зелёных", "зеленую": "зелёную",
    "далекий": "далёкий", "далекая": "далёкая", "далекое": "далёкое", "далекие": "далёкие",
    "далекого": "далёкого", "далекой": "далёкой", "далеким": "далёким", "далеких": "далёких", "далекую": "далёкую",
    "мертвый": "мёртвый", "мертвая": "мёртвая", "мертвое": "мёртвое", "мертвые": "мёртвые",
    "мертвого": "мёртвого", "мертвой": "мёртвой", "мертвым": "мёртвым", "мертвых": "мёртвых", "мертвую": "мёртвую",
    "теплый": "тёплый", "теплая": "тёплая", "теплое": "тёплое", "теплые": "тёплые",
    "теплого": "тёплого", "теплой": "тёплой", "теплым": "тёплым", "теплых": "тёплых", "теплую": "тёплую",
    "легкий": "лёгкий", "легкая": "лёгкая", "легкое": "лёгкое", "легкие": "лёгкие",
    "легкого": "лёгкого", "легкой": "лёгкой", "легким": "лёгким", "легких": "лёгких", "легкую": "лёгкую",
    "легко": "легко",  # keep 'е'!
    "пестрый": "пёстрый", "пестрая": "пёстрая", "пестрою": "пёстрою", "пестрые": "пёстрые", "пестрых": "пёстрых",
    "звезд": "звёзд", "звезды": "звёзды", "звездами": "звёздами", "звездах": "звёздах",
    "звездный": "звёздный", "звездная": "звёздная", "звездное": "звёздное", "звездной": "звёздной", "звездном": "звёздном", "звездные": "звёздные", "звездными": "звёздными",
    "слез": "слёз", "слезный": "слёзный",
    "грезы": "грёзы", "грез": "грёз",
    "идет": "идёт", "поет": "поёт", "живет": "живёт", "зовется": "зовётся", "льется": "льётся",
    "смеется": "смеётся", "бьется": "бьётся", "несет": "несёт", "несется": "несётся",
    "ведет": "ведёт", "ждет": "ждёт", "плывет": "плывёт", "растет": "растёт", "цветет": "цветёт",
    "умрет": "умрёт", "умрешь": "умрёшь", "живешь": "живёшь", "идешь": "идёшь", "поешь": "поёшь",
    "зовет": "зовёт", "зовешь": "зовёшь", "берет": "берёт", "дает": "даёт", "раздается": "раздаётся",
    "встает": "встаёт", "устает": "устаёт", "перестает": "перестаёт",
    "пойдет": "пойдёт", "пойдешь": "пойдёшь", "найдет": "найдёт", "найдешь": "найдёшь",
    "придет": "придёт", "придешь": "придёшь", "уйдет": "уйдёт", "уйдешь": "уйдёшь",
    "взойдет": "взойдёт", "пройдет": "пройдёт", "сойдет": "сойдёт", "нейдет": "нейдёт",
    "наведет": "наведёт", "поведет": "поведёт", "упадет": "упадёт", "падет": "падёт",
    "течет": "течёт", "влечет": "влечёт", "печет": "печёт", "сечет": "сечёт",
    "блеснет": "блеснёт", "уснет": "уснёт", "уснешь": "уснёшь", "проснется": "проснётся",
    "вздохнет": "вздохнёт", "дохнет": "дохнёт", "мелькнет": "мелькнёт", "тряхнет": "тряхнёт",
    "вернется": "вернётся", "коснется": "коснётся", "очнется": "очнётся",
    "льет": "льёт", "пьет": "пьёт", "бьет": "бьёт", "шьет": "шьёт", "вьет": "вьёт", "вьется": "вьётся",
    "клюет": "клюёт", "кует": "куёт", "сосет": "сосёт", "гнется": "гнётся", "трется": "трётся", "мнет": "мнёт",
    "клянется": "клянётся", "пропадешь": "пропадёшь", "снесешь": "снесёшь", "снесем": "снесём",
    "пойдем": "пойдём", "умрем": "умрём", "живем": "живём", "поем": "поём", "пьем": "пьём", "льем": "льём",
    "поведем": "поведём", "унесем": "унесём", "прильнем": "прильнём", "привернем": "привернём",
    "стереть": "стереть", "стертых": "стёртых", "распростертый": "распростёртый",
    "зажженные": "зажжённые", "зажженный": "зажжённый", "окружен": "окружён", "окруженный": "окружённый",
    "погружен": "погружён", "заглушен": "заглушён", "осужден": "осуждён", "поражен": "поражён",
    "влюблен": "влюблён", "влюбленный": "влюблённый", "плененные": "пленённые", "утомленный": "утомлённый",
    "определенный": "определённый", "напоенный": "напоённый", "упоенный": "упоённый", "упоенной": "упоённой",
    "рожден": "рождён", "соглашон": "соглашён", "принужденностью": "принуждённостью",
    "утес": "утёс", "клен": "клён", "кленом": "клёном", "кленов": "клёнов", "лен": "лён", "лед": "лёд", "мед": "мёд",
    "близехонько": "близёхонько",
    "трех": "трёх", "четырех": "четырёх", "времен": "времён", "пестрыми": "пёстрыми",
    "берез": "берёз", "березовый": "берёзовый", "березовые": "берёзовые", "березовым": "берёзовым",
    "блестки": "блёстки", "блесткам": "блёсткам", "гнездышком": "гнёздышком", "сережки": "серёжки",
    "веселом": "весёлом", "далек": "далёк", "далекому": "далёкому", "желт": "жёлт", "желтыми": "жёлтыми",
    "зеленом": "зелёном", "зеленою": "зелёною", "легкими": "лёгкими", "легкости": "лёгкости", "легкою": "лёгкою",
    "полете": "полёте", "полетом": "полётом", "слезным": "слёзным", "тяжелом": "тяжёлом",
    "ученые": "учёные", "ученый": "учёный", "все-таки": "всё-таки",
    "берется": "берётся", "бьешь": "бьёшь", "взовьется": "взовьётся", "войдешь": "войдёшь", "встаешь": "встаёшь",
    "вьем": "вьём", "даешь": "даёшь", "дождется": "дождётся", "дойдет": "дойдёт", "ждем": "ждём", "жжет": "жжёт",
    "живьем": "живьём", "забьется": "забьётся", "зажжем": "зажжём", "зайдет": "зайдёт", "запоет": "запоёт",
    "заснем": "заснём", "зовем": "зовём", "идем": "идём", "назовет": "назовёт", "назовешь": "назовёшь",
    "нальется": "нальётся", "начнешь": "начнёшь", "отдает": "отдаёт", "отзовется": "отзовётся",
    "переживет": "переживёт", "перенесет": "перенесёт", "плывешь": "плывёшь", "плюет": "плюёт",
    "повернет": "повернёт", "подвернется": "подвернётся", "ползет": "ползёт", "пошлет": "пошлёт",
    "предаешь": "предаёшь", "придется": "придётся", "пробьем": "пробьём", "проживем": "проживём",
    "пройдем": "пройдём", "промелькнет": "промелькнёт", "пронесется": "пронесётся", "пропоешь": "пропоёшь",
    "пьешь": "пьёшь", "разольем": "разольём", "разольется": "разольётся", "распахнет": "распахнёт",
    "сберется": "сберётся", "свезет": "свезёт", "сгребет": "сгребёт", "скуем": "скуём", "снует": "снуёт",
    "собьет": "собьёт", "сойдем": "сойдём", "спасет": "спасёт", "шлет": "шлёт", "упьемся": "упьёмся",
    "прядет": "прядёт", "падем": "падём", "сольемся": "сольёмся", "уйдем": "уйдём",
    "взъяренный": "взъярённый", "влюбленное": "влюблённое", "влюбленную": "влюблённую", "влюбленные": "влюблённые",
    "возвращенных": "возвращённых", "возженных": "возжённых", "воспаленная": "воспалённая", "воспаленные": "воспалённые",
    "восхищенными": "восхищёнными", "вспаленной": "вспалённой", "изреченная": "изречённая", "искаженный": "искажённый",
    "напряженная": "напряжённая", "ненареченному": "ненаречённому", "неутоленных": "неутолённых",
    "обольщенный": "обольщённый", "оживленным": "оживлённым", "озаренный": "озарённый", "опьяненные": "опьянённые",
    "осветленный": "осветлённый", "освещенные": "освещённые", "освещенных": "освещённых",
    "оскорбленных": "оскорблённых", "оснеженном": "оснежённом", "отдаленной": "отдалённой", "отдаленный": "отдалённый",
    "отягченные": "отягчённые", "перенесенный": "перенесённый", "погребенных": "погребённых",
    "позлащенное": "позлащённое", "позлащенных": "позлащённых", "полоненною": "полонённою",
    "пораженный": "поражённый", "потаенное": "потаённое", "превознесенный": "превознесённый",
    "просвещенный": "просвещённый", "разъяренный": "разъярённый", "раскаленной": "раскалённой",
    "раскаленный": "раскалённый", "спаленная": "спалённая", "спаленной": "спалённой",
    "угнетенную": "угнетённую", "удивленный": "удивлённый", "удрученный": "удручённый",
    "уединенной": "уединённой", "уединенный": "уединённый", "изнуренные": "изнурённые",
    "обращен": "обращён", "отражен": "отражён", "прельщен": "прельщён",
    "сражен": "сражён", "темен": "тёмен", "углублен": "углублён", "утомлен": "утомлён", "удручен": "удручён",
    "бережем": "бережём", "сбережем": "сбережём", "сомкнет": "сомкнёт",
    # Complete Phase-2 verse-by-verse verified 'ё' lexicon additions
    "принес": "принёс", "перенес": "перенёс", "вознесся": "вознёсся",
    "зашел": "зашёл", "подошел": "подошёл", "происшел": "происшёл", "прочел": "прочёл",
    "лег": "лёг", "залег": "залёг", "прилег": "прилёг", "лежа": "лёжа",
    "тверд": "твёрд", "твердый": "твёрдый", "тверже": "твёрже", "обрек": "обрёк", "студеный": "студёный", "студеных": "студёных",
    "мудреных": "мудрёных", "заклепанный": "заклёпанный", "нагружен": "нагружён", "простерших": "простёрших",
    "невеселая": "невесёлая", "невеселой": "невесёлой", "новоселы": "новосёлы",
    "полумертвые": "полумёртвые", "незамерзшей": "незамёрзшей", "мерзлый": "мёрзлый", "мерзнет": "мёрзнет",
    "несчетны": "несчётны", "безотчетно": "безотчётно", "беззвездного": "беззвёздного", "беззвездную": "беззвёздную",
    "мимолетное": "мимолётное", "мимолетной": "мимолётной", "мимолетною": "мимолётною", "мимолетным": "мимолётным",
    "недалекой": "недалёкой", "проселочным": "просёлочным", "проселочной": "просёлочной", "пролетной": "пролётной",
    "перелетов": "перелётов", "водомет": "водомёт", "намек": "намёк",
    "утеса": "утёса", "утесами": "утёсами", "версты": "вёрсты",
    "стеклам": "стёклам", "стеклами": "стёклами", "стеклах": "стёклах", "колесами": "колёсами",
    "землей": "землёй", "землею": "землёю", "зарей": "зарёй", "броней": "бронёй",
    "шестернею": "шестернёю", "решеткою": "решёткою",
    "медом": "мёдом", "гнетом": "гнётом", "царем": "царём", "фонарем": "фонарём", "сентябрем": "сентябрём",
    "питье": "питьё", "зверье": "зверьё", "пчел": "пчёл", "трем": "трём", "черны": "чёрны",
    "перушки": "пёрушки", "огонечки": "огонёчки", "денек": "денёк", "куманек": "куманёк", "зернышку": "зёрнышку",
    "теткой": "тёткой", "щеткой": "щёткой", "щечкам": "щёчкам", "известке": "извёстке", "желто": "жёлто",
    "щелкает": "щёлкает", "ерзает": "ёрзает", "издергалась": "издёргалась", "причесывая": "причёсывая",
    "рвет": "рвёт", "рвешь": "рвёшь", "рвется": "рвётся", "рвешься": "рвёшься",
    "вьешься": "вьёшься", "льешься": "льёшься", "бьешься": "бьёшься", "несешься": "несёшься",
    "предаешься": "предаёшься", "улыбнешься": "улыбнёшься",
    "лжем": "лжём", "прет": "прёт", "мятется": "мятётся",
    "поймет": "поймёт", "обоймет": "обоймёт", "прижмет": "прижмёт", "сожмется": "сожмётся",
    "возьмет": "возьмёт", "возьмешь": "возьмёшь", "возьмем": "возьмём",
    "пропадет": "пропадёт", "упадем": "упадём", "падете": "падёте", "умрете": "умрёте", "умремте": "умрёмте",
    "беремся": "берёмся", "смеемся": "смеёмся",
    "встрепенется": "встрепенётся", "всколыхнется": "всколыхнётся", "перетрется": "перетрётся",
    "в нем": "в нём", "о нем": "о нём", "на нем": "на нём", "по нем": "по нём", "при нем": "при нём",
    "во всем": "во всём", "на всем": "на всём", "о всем": "о всём",
    "без счету": "без счёту", "от черта": "от чёрта", "на чаек": "на чаёк",
    "тучные зерна": "тучные зёрна", "под колеса": "под колёса",
    # after the 2026-12-22 audit (review3_ru): missing 'ё' the cached sources print as 'е'. Each entry only swaps е -> ё
    # (asserted below); none of these words has a stress variant without 'ё'.
    "произнес": "произнёс", "совлек": "совлёк", "ревет": "ревёт", "орет": "орёт",
    "черствый": "чёрствый", "бредешь": "бредёшь", "черемуху": "черёмуху", "запоешь": "запоёшь",
    "веселыми": "весёлыми", "занесся": "занёсся", "плененной": "пленённой",
    "щек": "щёк", "разлетом": "разлётом", "смеешься": "смеёшься",
}

# A 'ё' restoration may only turn 'е' into 'ё'. It must never add, drop or change another letter
# (v1.1.1 printed "увлажнённые" for the source's "увлаженные": a different word that broke the metre).
# The only spelling modernisations allowed here are listed explicitly.
_YO_SPELLING_MODERNISATIONS = {"ея": "её", "жолуди": "жёлуди", "соглашон": "соглашён"}
for _k, _v in UNAMBIGUOUS_YO_MAP.items():
    if _v.replace("ё", "е") != _k and _YO_SPELLING_MODERNISATIONS.get(_k) != _v:
        raise AssertionError(f"UNAMBIGUOUS_YO_MAP changes letters other than е->ё: {_k!r} -> {_v!r}")

# Words whose 'ё' depends on stress (си́лен / силён, про́йдет / пройдёт, воро́нье / вороньё, зве́зды / звёзды...)
# are NOT in the table above when the corpus shows both stresses; the metre decides, poem by poem,
# in apply_specific_poem_repairs().


def apply_case_like(src: str, dst: str) -> str:
    if src.isupper():
        return dst.upper()
    if src[0].isupper():
        return dst[0].upper() + dst[1:]
    return dst


def restore_russian_yo(text: str) -> str:
    """Restore 'ё' consistently across Russian text with grammatical awareness (всё vs все, etc.)."""
    # Multi-word phrases first ("о чем", "в нем", "во всем", "от черта", "под колеса", etc.)
    for phrase in (
        "ни о чем", "о чем", "в чем", "на чем", "при чем",
        "в нем", "о нем", "на нем", "по нем", "при нем",
        "во всем", "на всем", "о всем",
        "без счету", "от черта", "на чаек", "тучные зерна", "под колеса",
    ):
        repl = UNAMBIGUOUS_YO_MAP[phrase]
        text = re.sub(
            rf"\b{phrase}\b",
            lambda m, r=repl: apply_case_like(m.group(0), r),
            text,
            flags=re.IGNORECASE,
        )

    # Guarded plural 'слезы' -> 'слёзы' (NEVER after две / три / четыре / пол / ни одной where genitive singular слезы́ is required!)
    text = re.sub(
        r"(?<!\bдве\s)(?<!\bтри\s)(?<!\bчетыре\s)(?<!\bпол\s)(?<!\bодной\s)\b(слезы)\b",
        lambda m: apply_case_like(m.group(1), "слёзы"),
        text,
        flags=re.IGNORECASE,
    )

    # Single-word lexicon replacements
    def _word_sub(m: re.Match) -> str:
        w = m.group(0)
        low = w.lower()
        if low in UNAMBIGUOUS_YO_MAP:
            return apply_case_like(w, UNAMBIGUOUS_YO_MAP[low])
        return w

    text = re.sub(r"[А-Яа-яЁё]+", _word_sub, text)

    # Contextual 'все' -> 'всё' ONLY where grammatically adverbial ("still / ever / keeps") or neuter singular ("everything")
    text = re.sub(r"\b(все)-таки\b", lambda m: apply_case_like(m.group(1), "всё") + "-таки", text, flags=re.IGNORECASE)
    vse_to_vsyo_patterns = [
        (r"\b(все)\s+(так\s+же|тот\s+же|та\s+же|те\s+же|то\s+же|равно|ещё|еще|нет\s+ходу|не\s+впрок|к\s+худу|нипочём|кажется|хоть\s+брось|выше|ясней|очень\s+просто|очень\s+мило|ж\s+она)\b", "всё"),
        (r"\b(все)\s+(тоскует|живёт|поёт|идёт|ждёт|глядит|болит|шумит|горит|молчит|спит|снится|кружится|тянется|льётся|смеётся|бьётся|кипит|блестит|вращается|засуетилось|нудит|вторит|понял|держалось|пройдёт|будет\s+так|будет\s+жить|буду\s+я\s+идти|исчезаете\s+вы|ей\s+казалось)\b", "всё"),
        (r"\b(все)\s+(оживится|обновится|поругано|кончено|прошло|миновало|забыто|тихо|глухо|пусто|темно|бело|мрачно|ясно|живо|мгновенно|необъятное|земное|былое|видимое\s+нами|в\s+движенье|в\s+пределах\s+естества|опалили)\b", "всё"),
        (r"\b(все)\s+(его\s+одело|кругом\s+укрыто|кругом\s+молчит|ваша\s+музыка|пышное\s+и\s+роковое)\b", "всё"),
        (r"\b(все),\s+(?:что(?!\s+бранью\s+днесь\s+пылают)|в\s+чём|пред\s+чем|кружась)\b", "всё"),
        (r"\bво\s+(все)\s+воронье\s+горло\b", "всё"),
        (r"\b(все)\s+(реже|сокрушает\s+твой\s+гнев)\b", "всё"),
        (r"\bгде\s+(все)\s+это\?", "всё"),
        (r"\bпусто\s+(все)\b", "всё"),
        (r"\bповторится\s+(все),\s+как\s+встарь", "всё"),
        (r"\bКто\s+(все)\s+Собою\s+наполняет", "всё"),
        (r"\bСоздавый\s+(все)\s+единым\s+словом", "всё"),
        (r"\bза\s+(все)\s+отвечу\b", "всё"),
    ]
    for pat, target in vse_to_vsyo_patterns:
        def _repl_vse(m: re.Match) -> str:
            full = m.group(0)
            s1, e1 = m.span(1)
            s0 = m.start(0)
            rel_s, rel_e = s1 - s0, e1 - s0
            rep = apply_case_like(m.group(1), target)
            return full[:rel_s] + rep + full[rel_e:]
        text = re.sub(pat, _repl_vse, text, flags=re.IGNORECASE)

    # Guard classical metrical end-stress on звезда́ми / звезда́м / лего́к
    text = re.sub(
        r"\b(последними|новыми|блещешь)\s+(звёздами)\b",
        lambda m: m.group(1) + " " + apply_case_like(m.group(2), "звездами"),
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"\b(звёздам)(\s+числа\s+нет)\b",
        lambda m: apply_case_like(m.group(1), "звездам") + m.group(2),
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"\b(так\s+же\s+ль\s+)(лёгок)(\s+его\s+бег)\b",
        lambda m: m.group(1) + apply_case_like(m.group(2), "легок") + m.group(3),
        text,
        flags=re.IGNORECASE,
    )

    # Automatic stanza-window rhyme guard: revert line-final `ё` to classical `е` whenever it rhymes with `е`
    text = revert_rhyme_clashing_yo(text)
    return text


def _ru_rhyme_tail_from_vowel(w: str, idx: int) -> str:
    coda = w[idx + 1:]
    coda = coda.replace("нн", "н").replace("мм", "м").replace("лл", "л").replace("сс", "с")
    coda = re.sub(r"зд$", "ст", coda)
    coda = re.sub(r"д$", "т", coda)
    coda = re.sub(r"з$", "с", coda)
    coda = re.sub(r"г$", "к", coda)
    coda = re.sub(r"б$", "п", coda)
    coda = re.sub(r"в$", "ф", coda)
    coda = re.sub(r"(?:ый|ий|ой)$", "Ы", coda)
    coda = re.sub(r"(?:ою|ею)$", "Ю", coda)
    coda = re.sub(r"(?:ом|ем|ым|им)$", "М", coda)
    coda = re.sub(r"(?:ой|ей)$", "Й", coda)
    coda = re.sub(r"[аяоеыиу]$", "V", coda)
    return coda


def _revert_last_yo_in_line(line: str) -> str:
    m_all = list(re.finditer(r"[А-Яа-яЁё]+", line))
    if not m_all:
        return line
    last_m = m_all[-1]
    word = last_m.group(0)
    pos_low = word.rfind("ё")
    pos_up = word.rfind("Ё")
    pos = max(pos_low, pos_up)
    if pos < 0:
        return line
    repl_ch = "Е" if word[pos] == "Ё" else "е"
    new_word = word[:pos] + repl_ch + word[pos + 1:]
    return line[:last_m.start()] + new_word + line[last_m.end():]


def revert_rhyme_clashing_yo(text: str) -> str:
    """
    Inspect line-end rhyme partners within each stanza window [i-3, i+4]
    (merging adjacent short tercet/couplet stanzas <= 3 lines so Petrarchan sonnet
    tercets `ABA BCB` like Bryusov's *Женщине* `звёздной / железный` see across the tercet break!).
    If a line-end word containing `ё` has NO `ё`/`о` rhyme partner in the window and
    clashes with an `е` rhyme partner (exact coda or classical approximate `-ённый/-енно`,
    `-ёй/-оей`, `-ёрны/-емны`, `-ёздной/-езный`), restore classical `е` in that word.
    """
    raw_blocks = text.split("\n\n")
    # Group adjacent <=3-line stanzas together for rhyme-window inspection while preserving "\n\n" boundaries
    all_lines = text.split("\n")
    stanza_spans: list[tuple[int, int, int]] = []  # (start_line, end_line_excl, non_empty_count)
    cur_start = 0
    for idx, ln in enumerate(all_lines):
        if not ln.strip():
            if idx > cur_start:
                cnt = sum(1 for x in all_lines[cur_start:idx] if x.strip())
                stanza_spans.append((cur_start, idx, cnt))
            cur_start = idx + 1
    if cur_start < len(all_lines):
        cnt = sum(1 for x in all_lines[cur_start:] if x.strip())
        if cnt > 0:
            stanza_spans.append((cur_start, len(all_lines), cnt))

    merged_groups: list[tuple[int, int]] = []
    prev_raw_cnt = 999
    for s_lo, s_hi, s_cnt in stanza_spans:
        if merged_groups and s_cnt <= 3 and prev_raw_cnt <= 3:
            merged_groups[-1] = (merged_groups[-1][0], s_hi)
        else:
            merged_groups.append((s_lo, s_hi))
        prev_raw_cnt = s_cnt

    to_revert_global: set[int] = set()
    for g_lo, g_hi in merged_groups:
        non_empty_idxs = [idx for idx in range(g_lo, g_hi) if all_lines[idx].strip()]
        end_words = []
        for idx in non_empty_idxs:
            ws_in_ln = re.findall(r"[А-Яа-яЁё]+", all_lines[idx])
            end_words.append(ws_in_ln[-1].lower() if ws_in_ln else "")

        for i, w in enumerate(end_words):
            if "ё" not in w:
                continue
            yo_pos = w.rfind("ё")
            yo_coda = _ru_rhyme_tail_from_vowel(w, yo_pos)
            if not yo_coda:
                continue
            yo_vowels_after = len(re.findall(r"[аеёиоуыэюя]", w[yo_pos + 1:]))
            win_lo = max(0, i - 3)
            win_hi = min(len(end_words), i + 4)

            has_yo_or_o_partner = False
            for k in range(win_lo, win_hi):
                if k == i:
                    continue
                wk = end_words[k]
                if not wk or wk == w:
                    continue
                for m_ok in re.finditer(r"[ёо]", wk):
                    ok_pos = m_ok.start()
                    if len(re.findall(r"[аеёиоуыэюя]", wk[ok_pos + 1:])) != yo_vowels_after:
                        continue
                    if _ru_rhyme_tail_from_vowel(wk, ok_pos) == yo_coda:
                        has_yo_or_o_partner = True
                        break
                if has_yo_or_o_partner:
                    break
            if has_yo_or_o_partner:
                continue

            raw_yo_tail = w[yo_pos:]
            clashes_with_e = False
            for j in range(win_lo, win_hi):
                if j == i:
                    continue
                w2 = end_words[j]
                if not w2 or "ё" in w2 or w2 == w:
                    continue
                if raw_yo_tail in ("ённый", "ённой") and w2.endswith(("енно", "енна", "енны")):
                    clashes_with_e = True
                    break
                if raw_yo_tail == "ёй" and re.search(r"(?:моей|твоей|своей)$", w2):
                    clashes_with_e = True
                    break
                if raw_yo_tail == "ёрны" and w2.endswith("емны"):
                    clashes_with_e = True
                    break
                if raw_yo_tail in ("ёздной", "ёздный") and re.search(r"езн(?:ый|ой|ая|ые)|ездн(?:ах|ой|ы)$", w2):
                    clashes_with_e = True
                    break

                w2_total_vowels = len(re.findall(r"[аеёиоуыэюя]", w2))
                for m in re.finditer(r"е", w2):
                    e_pos = m.start()
                    e_vowels_after = len(re.findall(r"[аеёиоуыэюя]", w2[e_pos + 1:]))
                    if e_vowels_after != yo_vowels_after:
                        continue
                    e_coda = _ru_rhyme_tail_from_vowel(w2, e_pos)
                    if e_coda != yo_coda:
                        continue
                    raw_e_tail = w2[e_pos:]
                    if raw_e_tail in ("ет", "ей", "ем", "ешь") and e_pos > 0 and w2[e_pos - 1] in "аеёиоуыэюя":
                        continue
                    if (
                        w2_total_vowels >= 2
                        and raw_yo_tail in ("ёт", "ёшь", "ём")
                        and re.search(r"(?:нет|мет|дем|чешь|щешь|щет|жет|шет|чет|пет|шет|дет)$", w2)
                        and w2 not in (
                            "квартет", "секрет", "ответ", "привет", "рассвет", "завет", "совет",
                            "поэт", "предмет", "сюжет", "сонет", "букет", "портрет", "билет", "куплет",
                        )
                    ):
                        continue
                    if (
                        len(yo_coda) >= 2
                        or (raw_yo_tail in ("ёт", "ёй", "ём") and raw_e_tail in ("ет", "ей", "ем"))
                    ):
                        clashes_with_e = True
                        break
                if clashes_with_e:
                    break
            if clashes_with_e:
                to_revert_global.add(non_empty_idxs[i])

    for idx in to_revert_global:
        all_lines[idx] = _revert_last_yo_in_line(all_lines[idx])
    return "\n".join(all_lines)


def regroup_flat_lines(text: str, size: int) -> str:
    """Split a run-together poem into equal stanzas of `size` lines when line count is an exact multiple."""
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) >= size * 2 and len(lines) % size == 0:
        chunks = ["\n".join(lines[i:i + size]) for i in range(0, len(lines), size)]
        return "\n\n".join(chunks)
    return text


def apply_specific_poem_repairs(page_key: str, title: str, author: str, text: str) -> tuple[str, str]:
    """
    Exact philological repairs for every specific poem flagged in docs/audit-2026-12-22/review_ru.md.
    Returns (clean_title, clean_text).
    """
    tk = norm_key(title)

    # 1. Pushkin title & text fixes
    if author == "Александр Пушкин":
        if "чедаев" in tk or "чаадаев" in tk:
            title = "К Чаадаеву"
        elif "узник" in tk:
            text = text.replace("Давай, улетим!", "Давай улетим!")
            # Amphibrach «Вскорм-лён-ный в не-во-ле о-рёл мо-ло-дой»: the stress falls on the 2nd syllable.
            text = text.replace("Вскормленный в неволе", "Вскормлённый в неволе")
        elif "19октября1827" in norm_key(page_key):
            title = "19 октября 1827 («Бог помочь вам, друзья мои…»)"
        elif "осеньотрывок" in norm_key(page_key) or tk.startswith("осень"):
            title = "Осень"
            # Strip 2-line Derzhavin epigraph if present
            lns = text.split("\n")
            for idx, ln in enumerate(lns):
                if "Октябрь уж наступил" in ln:
                    text = "\n".join(lns[idx:]).strip()
                    break
        elif norm_key("япамятниксебевоздвиг") in tk:
            lns = text.split("\n")
            for idx, ln in enumerate(lns):
                if "Я памятник себе воздвиг" in ln:
                    text = "\n".join(lns[idx:]).strip()
                    break
            # Restore missing 2-em indent on the 5th short line matching the first 4 stanzas
            text = re.sub(r"(?m)^\s*И не оспоривай глупца\.$", "\u2003\u2003И не оспоривай глупца.", text)
        elif "чтовмени" in tk or "чтовимени" in tk:
            title = "Что в имени тебе моём?"
        elif tk.startswith("поэту"):
            title = "Поэту («Поэт! не дорожи любовию народной…»)"

    # 2. Lomonosov: modernise Вечернее размышление & Случились вместе два Астронома
    elif author == "Михаил Ломоносов":
        if "вечернееразмышление" in tk:
            rep_pairs = [
                # «Лице» is the author's form on the cached page: kept (v1.1.1 printed «Лицо» from memory).
                ("чорна тень", "чёрна тень"),
                ("гдеж,", "где ж,"), ("гдеж ", "где ж "),
                ("солнцель", "солнце ль"), ("льдистыль", "льдисты ль"),
                ("лучь", "луч"), ("тучь", "туч"),
                ("раждал", "рождал"), ("верьхи", "верхи"),
                ("Скажитеж", "Скажите ж"),
            ]
            for old_s, new_s in rep_pairs:
                text = text.replace(old_s, new_s)
            # Word-boundary anchored so 'зефир' is NEVER corrupted into 'зэфир'!
            text = re.sub(r"\bефир\b", "эфир", text)
            text = re.sub(r"\bЕфир\b", "Эфир", text)
        elif "астронома" in tk:
            title = "Случились вместе два Астронома в пиру…"
            text = text.replace("разсуждаешь", "рассуждаешь")

    # 3. Zhukovsky: Невыразимое typo
    elif author == "Василий Жуковский":
        if "невыразимое" in tk:
            text = text.replace("безмолствует исскуство", "безмолвствует искусство")
            text = text.replace("безмолствует", "безмолвствует").replace("исскуство", "искусство")

    # 4. Batyushkov: Мой гений (16-line astrophic block!), Пробуждение, Разлука & Выздоровление
    elif author == "Константин Батюшков":
        if norm_key("мойгений") in tk:
            title = "Мой гений"
            text = text.replace("печальной сон", "печальный сон")
            text = "\n".join(ln for ln in text.split("\n") if ln.strip())
        elif "пробуждение" in tk:
            text = regroup_flat_lines(text, 4)
        elif "разлука" in tk:
            # Plural 'Все' modifying 'блаженства' (NOT neuter singular 'Всё')
            text = text.replace("Всё — неба на земле", "Все — неба на земле")
        elif "выздоровление" in tk:
            text = text.replace("поцалуев", "поцелуев")
            text = text.replace("о, жизнь души моей\n", "о жизнь души моей!\n")
            text = re.sub(r"она твой дар благой\n", "она твой дар благой,\n", text)

    # 5. Krylov fables: modern post-1918 orthography & punctuation
    elif author == "Иван Крылов":
        text = text.replace("до-сыта, до-отвала", "досыта, до отвала")
        text = text.replace("на-волос", "на волос").replace("на-руку", "на руку")
        text = text.replace("во время не умеешь", "вовремя не умеешь")
        text = text.replace("ни кто", "никто").replace("мой милой", "мой милый")
        text = text.replace("поешь, ты громко, важно!", "поёшь ты громко, важно!")
        text = text.replace("поёшь, ты громко, важно!", "поёшь ты громко, важно!")
        text = text.replace("увидя образ свой.", "увидя образ свой,")
        text = text.replace("читают.\nА он украдкою", "читают,\nА он украдкою")
        if norm_key("слонимоська") in tk:
            text = text.replace(
                "«Соседка, перестань срамиться»,\nЕй шавка говорит: «тебе ль с Слоном возиться?",
                "«Соседка, перестань срамиться, —\nЕй шавка говорит, — тебе ль с Слоном возиться?",
            )
            text = re.sub(
                r"«Эх, эх!»\s*ей Моська отвечает:\n(\u2003*)«Вот то-то",
                r"«Эх, эх! — ей Моська отвечает, —\n\1Вот то-то",
                text,
            )
            # Ensure outer guillemet closes cleanly after nested „...“ at very end of Слон и Моська
            text = re.sub(r"Что лает на Слона![“»”\"]*$", "Что лает на Слона!“»", text)
        elif norm_key("квартет") in tk:
            text = re.sub(r"\bОсел\b", "Осёл", text)
        elif norm_key("свиньяподдубом") in tk:
            text = text.replace("Невежда также в ослепленье", "Невежда так же в ослепленье")
            text = re.sub(
                r"«Ведь это дереву вредит»,\n(\u2003*)Ей с Дубу Ворон говорит:\n(\u2003*)«Коль корни",
                r"«Ведь это дереву вредит, —\n\1Ей с Дубу Ворон говорит, —\n\2Коль корни",
                text,
            )
            text = re.sub(
                r"«Пусть сохнет»,\s*говорит Свинья:\n(\u2003*)«Ничуть",
                r"«Пусть сохнет, — говорит Свинья, —\n\1Ничуть",
                text,
            )
            text = re.sub(
                r"«Неблагодарная!»\s*примолвил Дуб ей тут:\n(\u2003*)«Когда бы",
                r"«Неблагодарная! — примолвил Дуб ей тут, —\n\1Когда бы",
                text,
            )
        elif norm_key("зеркалоиобезьяна") in tk:
            text = text.replace(
                "«Смотри-ка», говорит: «кум милый мой!",
                "«Смотри-ка, — говорит, — кум милый мой!",
            )
            text = text.replace("А, ведь, признайся, есть", "А ведь, признайся, есть")
            text = re.sub(
                r"Не лучше ль на себя, кума, оборотиться\?»\n(\u2003*)Ей Мишка отвечал\.",
                r"Не лучше ль на себя, кума, оборотиться?» —\n\1Ей Мишка отвечал.",
                text,
            )
        elif norm_key("волкиягненок") in tk:
            lns = text.split("\n")
            if lns and norm_key(lns[0]) == norm_key("Волк и Ягнёнок"):
                text = "\n".join(lns[1:]).lstrip("\n")

    # 6. Lermontov: Смерть Поэта (strip 6-line Rotrou epigraph), Выхожу один я на дорогу (strip I..V, modern punctuation)
    elif author == "Михаил Лермонтов":
        if "смертьпоэта" in tk:
            title = "Смерть Поэта"
            lines = text.split("\n")
            # Strip 6-line Rotrou epigraph («Отмщенья, государь, отмщенья! ...») before «Погиб поэт! — невольник чести —»
            for idx, ln in enumerate(lines):
                if "Погиб поэт" in ln:
                    text = "\n".join(lines[idx:]).strip()
                    break
        elif "выхожуодинянадорогу" in tk:
            # Remove standalone Roman numerals I..V and restore canonical punctuation
            lines = [ln for ln in text.split("\n") if not re.match(r"^\s*[IVX]+\.?\s*$", ln)]
            text = "\n".join(lines)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            text = text.replace("Чтоб дыша вздымалась тихо грудь", "Чтоб, дыша, вздымалась тихо грудь")
            text = text.replace("Надо мной чтоб вечно зеленея", "Надо мной чтоб, вечно зеленея,")
            text = text.replace("заснуть! —", "заснуть!")
        elif "узник" in tk:
            text = text.replace("Только слышно: — за дверями", "Только слышно — за дверями")
        elif "кинжал" in tk:
            # Canonical single 16-line block without arbitrary octave break
            text = "\n".join(ln for ln in text.split("\n") if ln.strip())

    # 7. Tyutchev: Последняя любовь spurious blank line & Фонтан ('мятёт' rhyming with 'водомёт')
    elif author == "Фёдор Тютчев":
        if "последняялюбовь" in tk:
            text = re.sub(r"О ты,\s*последняя любовь!\s*\n\n\s*Ты и блаженство", "О ты, последняя любовь!\nТы и блаженство", text)
        elif "фонтан" in tk:
            text = text.replace("тебя мятет?", "тебя мятёт?")

    # 8. Baratynsky: Рифма, Водопад, Разуверение
    elif author == "Евгений Баратынский":
        if "рифма" in tk:
            text = text.replace("на греческой амвон", "на греческий амвон")
        elif "водопад" in tk:
            text = text.replace("соглашон", "соглашён")
        elif "разуверение" in tk:
            text = regroup_flat_lines(text, 4)

    # 9. Ryleev: Гражданин (4 quatrains, не найдёт)
    elif author == "Кондратий Рылеев":
        if norm_key("Я ль буду в роковое время") in norm_key(page_key):
            # 20-line text taken whole from the cached page «Я ль буду в роковое время (Рылеев)»; the page
            # «Гражданин (Рылеев)» (Полярная звезда, 1856) lacks the quatrain «Пусть с хладною душой…» and
            # only supplies the traditional title. No word is altered by hand.
            title = "Гражданин («Я ль буду в роковое время…»)"
            text = regroup_flat_lines(text, 4)

    # 10. Venevitinov: Завещание
    elif author == "Дмитрий Веневитинов":
        if "завещание" in tk:
            text = text.replace("не снимали; —", "не снимали;")
            text = text.replace("Теперь могу тебя обнять\n", "Теперь могу тебя обнять,\n")
            text = text.replace("Теперь могу тебя лобзать.\n", "Теперь могу тебя лобзать,\n")

    # 11. Glinka: Песнь узника
    elif author == "Фёдор Глинка":
        if "песньузника" in tk:
            text = text.replace("край любезны\n", "край любезный!\n")
            text = re.sub(r"край любезны$", "край любезный!", text)
            text = re.sub(r"Не жди меня,?\s*отец с невестой,?", "Не жди меня, отец с невестой,", text)
            # «край любезны» / «О русской царь!» on the cached poem page; witness for both corrections:
            # cached ru.wikisource «Стихотворения (Глинка)» (az.lib.ru text): «край любезный!», «О русский царь!».
            text = text.replace("О русской царь!", "О русский царь!")
            # Metrical stress 'при́-дет' (dactylic clausula)
            text = text.replace("Откуда ж придёт избавленье,", "Откуда ж придет избавленье,")

    # 12. Odoevsky: Струн вещих пламенные звуки, Сон поэта, Бал
    elif author == "Александр Одоевский":
        if "струнвещих" in tk:
            title = "Струн вещих пламенные звуки…"
            text = re.sub(r"<[^>]+>", "", text).strip()
        elif "сонпоэта" in tk:
            text = text.replace("певец народный.\nНо — не поёт", "певец народный,\nНо — не поёт")
            text = text.replace("певец народный.\nНо — не поет", "певец народный,\nНо — не поёт")
        elif "бал" == tk:
            text = text.replace("станов красота — С костей", "станов красота —\nС костей")

    # 13. Rostopchina: Надевая албанский костюм (use norm_key so й -> и matches!)
    elif author == "Евдокия Ростопчина":
        if norm_key("албанскийкостюм") in tk:
            # «счастья» on the cached poem page leaves the line one syllable short; witness for «счастия»:
            # cached ru.wikisource «Стихотворения (Ростопчина)» (az.lib.ru text): «Нашла бы счастия прямого».
            text = text.replace("Нашла бы счастья прямого", "Нашла бы счастия прямого")

    # 14. Pavlova: Ты, уцелевший в сердце нищем (strip French Musset epigraph), Поэт (3 quatrains), Мотылёк
    elif author == "Каролина Павлова":
        if norm_key("уцелевшийвсердце") in tk:
            lines = text.split("\n")
            for idx, ln in enumerate(lines):
                if "Ты, уцелевший" in ln:
                    text = "\n".join(lines[idx:]).strip()
                    break
            text = text.replace("ремесло! —", "ремесло!").replace("любовь! —", "любовь!")
            text = "\n".join(ln.lstrip("\u2003 ") for ln in text.split("\n"))
        elif tk.startswith("поэт"):
            text = regroup_flat_lines(text, 4)
        elif norm_key("мотылек") in tk:
            title = "Мотылёк"
            text = text.replace("с высока", "свысока").replace("земли. —", "земли.")

    # 15. Fet: Одним толчком согнать ладью живую (restore final '!')
    elif author == "Афанасий Фет":
        if "однимтолчком" in tk:
            if text.endswith("венец"):
                text = text + "!"

    # 16. Nekrasov: Размышления у парадного подъезда, Несжатая полоса, Памяти Добролюбова, Перед дождём
    elif author == "Николай Некрасов":
        if "парадногоподъезда" in tk:
            text = re.sub(r"(Но счастливые глухи к добру…)\n\n", r"\1\n", text)
            text = re.sub(r"(Неисходное горе в сердцах\.)\n\n", r"\1\n", text)
        elif "несжатаяполоса" in tk:
            text = text.replace("осенную", "осеннюю")
            text = text.replace("сеял\nЧтобы", "сеял,\nЧтобы")
            text = re.sub(r"(шёл полосою…)[»”\"]+$", r"\1", text)
            text = re.sub(r"(шел полосою…)[»”\"]+$", r"\1", text)
        elif norm_key("памятидобролюбова") in tk:
            # Canonical astrophic 28-line block (remove spurious 4-line mechanical blank lines)
            text = "\n".join(ln for ln in text.split("\n") if ln.strip())
        elif norm_key("переддождем") in tk:
            text = text.replace("И струей сухой", "И струёй сухой")
        elif norm_key("зеленыйшум") in tk:
            # Unrhymed verse: «дает» has no «е» rhyme partner; the automatic rhyme guard wrongly paired it with «нет».
            text = text.replace("Покоя не дает:", "Покоя не даёт:")

    # 17. Maikov: Сенокос, Осень, Емшан, Ласточки
    elif author == "Аполлон Майков":
        if "сенокос" in tk:
            text = text.replace("На-воз вилами", "На воз вилами")
        elif tk.startswith("осень"):
            text = text.replace("Долго на листьях, лежит", "Долго на листьях лежит")
            text = text.replace("С холоду щеки горят", "С холоду щёки горят")
        elif "емшан" in tk:
            text = text.replace("Всёсокрушающий", "Всесокрушающий")
            text = text.replace("Всё глядят", "Все глядят")
            text = text.replace("чуть осёл туман", "чуть осел туман")
        elif "ласточки" in tk:
            text = text.replace("Взгляну ль по привычке под крышу\n", "Взгляну ль по привычке под крышу —\n")

    # 18. Polonsky: stanza restorations & Вечерний звон repeated title & Колокольчик canonical (4,4,4,5,5,4,5,5)
    elif author == "Яков Полонский":
        if norm_key("зимнийпуть") in tk:
            text = text.replace("дремучих лесов. —", "дремучих лесов.")
            text = regroup_flat_lines(text, 5)
        elif "песняцыганки" in tk:
            text = text.replace("Узел,стянутый", "Узел, стянутый")
            text = regroup_flat_lines(text, 4)
        elif "затворница" in tk:
            text = regroup_flat_lines(text, 4)
        elif norm_key("вечернийзвон") in tk:
            lines = [ln for ln in text.split("\n") if ln.strip().upper() != "ВЕЧЕРНИЙ ЗВОН"]
            text = "\n".join(lines).strip()
        elif "колокольчик" in tk:
            lines = [ln for ln in text.split("\n") if ln.strip()]
            if len(lines) == 36:
                st = []
                idx = 0
                for sz in (4, 4, 4, 5, 5, 4, 5, 5):
                    st.append("\n".join(lines[idx:idx + sz]))
                    idx += sz
                text = "\n\n".join(st)

    # 19. Nikitin: stanza restorations
    elif author == "Иван Никитин":
        if "вырытазаступом" in tk:
            text = regroup_flat_lines(text, 6)
        elif "медленнодвижется" in tk:
            text = regroup_flat_lines(text, 8)
        elif tk.startswith("утро"):
            text = regroup_flat_lines(text, 4)
        elif "полностепьмоя" in tk:
            text = regroup_flat_lines(text, 4)

    # 20. Derzhavin: Бог, Мещерский, Снигирь, Ласточка & Лебедь
    elif author == "Гавриил Державин":
        if tk == "бог":
            # «есь» (2nd person, three times) is the author's form on the cached page: kept as printed.
            text = text.replace("Моё бессмертно бытие;", "Моё бессмертно бытиё;")
            text = text.replace("Мое бессмертно бытие;", "Моё бессмертно бытиё;")
        elif "мещерского" in tk:
            text = re.sub(r"Не знаем(?=\n|$)", "Не знаем.", text)
            # Misprint of the cached page («премены»); witness: cached ru.wikisource «Стихотворения (Державин)»
            # (az.lib.ru text) prints «Вы все пременны здесь и ложны:».
            text = text.replace("Вы все премены здесь и ложны", "Вы все пременны здесь и ложны")
        elif tk == "памятник":
            # Iambic hexameter «Слух про́й-дет о-бо мне́»: classical stress, no 'ё'.
            text = text.replace("Слух пройдёт обо мне", "Слух пройдет обо мне")
        elif "снигирь" in tk:
            text = text.replace("Тысячи воинств, стен и затворов;", "Тысячи воинств, стен и затворов")
        elif "ласточка" in tk:
            # Amphibrachic trimeter 'Но то́ль-ко лишь при́-дет ве-сна́'
            text = text.replace("Но только лишь придёт весна", "Но только лишь придет весна")
        elif "лебедь" in tk:
            text = text.replace("От Белых до Каспийских, вод", "От Белых до Каспийских вод,")
            text = text.replace("И всё, что бранью днесь пылают,", "И все, что бранью днесь пылают,")

    # 21. Nadson: Не вини меня, Поэт, Наше поколенье юности не знает
    elif author == "Семён Надсон":
        if "невинименя" in tk:
            text = text.replace("нежностыо", "нежностью")
        elif tk.startswith("поэт"):
            text = text.replace("серебряной струей;", "серебряной струёй;")
            lines = [ln.lstrip("\u2003 ") for ln in text.split("\n") if ln.strip()]
            if len(lines) == 24:
                text = "\n".join(lines[:12]) + "\n\n" + "\n".join(lines[12:])
        elif "нашепоколенье" in tk:
            text = text.replace("Загоритесь взоры, развернитесь крылья,", "Загоритесь, взоры, развернитесь, крылья,")
            text = regroup_flat_lines(text, 4)

    # 22. Fofanov: Звёзды ясные, звёзды прекрасные (4 quatrains)
    elif author == "Константин Фофанов":
        title = "Звёзды ясные, звёзды прекрасные…"
        text = regroup_flat_lines(text, 4)

    # 23. Solovyov: В тумане утреннем, У царицы моей & Ночь на Рождество
    elif author == "Владимир Соловьёв":
        if "ночьнарождество" in tk:
            text = text.replace("Пусть все поругано", "Пусть всё поругано")
            text = text.replace("и всё его дела", "и все его дела")
        elif "втуманеутреннем" in tk:
            text = re.sub(
                r"как ещё далеко,\n(\u2003*)Далеко всё",
                r"как ещё далёко,\n\1Далёко всё",
                text,
            )
            text = re.sub(
                r"как еще далеко,\n(\u2003*)Далеко все",
                r"как ещё далёко,\n\1Далёко всё",
                text,
            )
        elif norm_key("уцарицымоей") in tk:
            text = text.replace("Она видит: далеко, в полночном краю", "Она видит: далёко, в полночном краю")

    # 24. Sologub: Я — бог таинственного мира (strip line numbers 1..4, restore 2 quatrains!) & Чёртовы качели
    elif author == "Фёдор Сологуб":
        if "богтаинственногомира" in tk:
            raw_lns = [re.sub(r"^\s*\d+\.\s*", "", ln).strip() for ln in text.split("\n") if ln.strip()]
            if len(raw_lns) == 8:
                text = "\n".join(raw_lns[:4]) + "\n\n" + "\n".join(raw_lns[4:])
        elif norm_key("чертовыкачели") in tk:
            text = text.replace("Качайся, чёрт с тобой! —", "Качайся, чёрт с тобой!")
            text = text.replace("Качайся, черт с тобой! —", "Качайся, чёрт с тобой!")

    # 25. Gippius: Любовь — одна (preserve leading \u2003 indent while restoring commas!)
    elif author == "Зинаида Гиппиус":
        if "любовьодна" in tk:
            text = re.sub(
                r"Однообразно и пустынно\n(\u2003*)Однообразием сильна\n",
                r"Однообразно и пустынно,\n\1Однообразием сильна,\n",
                text,
            )

    # 26. Bryusov: Каменщик, Грядущие гунны (strip glued epigraph), Кинжал (strip Lermontov epigraph)
    elif author == "Валерий Брюсов":
        if "каменщик" in tk:
            title = "Каменщик"
            text = text.replace("каменшик", "каменщик")
            text = text.replace("— Эй не мешай нам, мы заняты делом\nСтроим мы, строим тюрьму.", "— Эй, не мешай нам, мы заняты делом,\nСтроим мы, строим тюрьму.")
            text = text.replace("Может быть сын мой", "Может быть, сын мой")
            text = text.replace("вспомнит пожалуй", "вспомнит, пожалуй,")
            text = text.replace("Эй берегись!", "Эй, берегись!")
        elif "грядущиегунны" in tk:
            lines = [ln for ln in text.split("\n") if "Топчи их рай" not in ln and "Вяч. Иванов" not in ln]
            text = "\n".join(lines).strip()
            text = text.replace("Унесём зажжённые светы,\nВ катакомбы", "Унесём зажжённые светы\nВ катакомбы")
            text = text.replace("Унесем зажженные светы,\nВ катакомбы", "Унесём зажжённые светы\nВ катакомбы")
        elif "кинжал" in tk:
            lines = text.split("\n")
            for idx, ln in enumerate(lines):
                if "Из ножен вырван он" in ln:
                    text = "\n".join(lines[idx:]).strip()
                    break
            text = text.replace("ни дерзости ни сил", "ни дерзости, ни сил")

    # 27. Blok: На поле Куликовом, 1, Пушкинскому Дому (10 quatrains), Россия («первые любви»), Фабрика («в жолтых окнах»)
    elif author == "Александр Блок":
        if "наполекуликовом" in norm_key(page_key):
            title = "Река раскинулась. Течёт, грустит лениво… (На поле Куликовом, 1)"
        elif norm_key("пушкинскомудому") in tk:
            text = regroup_flat_lines(text, 4)
        elif tk.startswith("россия"):
            text = text.replace("первыя любви", "первые любви")
        elif "фабрика" in tk:
            text = text.replace("в жёлтых окнах", "в жолтых окнах").replace("в желтых окнах", "в жолтых окнах")
        elif tk == norm_key("К Музе"):
            # Rhyme «врагами / со звезда́ми»: end stress, no 'ё'.
            text = text.replace("твердь со звёздами", "твердь со звездами")

    # 28. Bely: Родина
    elif author == "Андрей Белый":
        if "родина" in tk:
            text = text.replace("угроз: —", "угроз —")

    # 29. Sasha Chorny: Пробуждение весны (5 six-line stanzas, punctuation) & Критику («Поэт — мужчина.»)
    elif author == "Саша Чёрный":
        if "пробуждениевесны" in tk:
            text = text.replace("Весенний брак, гражданский брак\n", "Весенний брак! Гражданский брак!\n")
            text = re.sub(r"подрал на лестницу,?\s*как встарь,?", "подрал на лестницу, как встарь,", text)
            text = regroup_flat_lines(text, 6)
        elif "критику" in tk:
            text = text.replace("Поэт-мужчина.", "Поэт — мужчина.")

    # 30. Khodasevich: Перед зеркалом (strip Italian Dante epigraph), Музыка, Баллада
    elif author == "Владислав Ходасевич":
        if "передзеркалом" in tk:
            # The cached page carries the epigraph «Nel mezzo del cammin di nostra vita.», which the last
            # stanza answers. It is left out: the poem format has no epigraph field and validate_corpus.py
            # rejects a Russian poem with a Latin-script line. To be restored when the format allows it.
            lines = [ln for ln in text.split("\n") if "Nel mezzo" not in ln and "Данте" not in ln]
            text = "\n".join(lines).strip()
        elif "баллада" in tk:
            text = text.replace("и стол. и кровать.", "и стол, и кровать.")
        elif "музыка" in tk:
            text = text.replace("сосед».\n— «А, здравствуйте!»»", "сосед.\n— «А, здравствуйте!»")

    # 31. Tsvetaeva: Книги в красном переплёте (quatrains), Стихи к Блоку (Одно-единственное), cycle titles
    elif author == "Марина Цветаева":
        if norm_key("книгивкрасномпереплете") in tk:
            text = regroup_flat_lines(text, 4)
        elif "стихикблоку" in norm_key(page_key):
            title = "Имя твоё — птица в руке… (Стихи к Блоку, 1)"
            text = text.replace("Одно единственное движенье губ", "Одно-единственное движенье губ")
        elif "стихиомоскве" in norm_key(page_key):
            title = "Красною кистью… (Стихи о Москве, 9)"
        elif "бессонницацветаева3" in norm_key(page_key):
            title = "В огромном городе моём — ночь… (Бессонница, 3)"
        elif "бессонницацветаева10" in norm_key(page_key):
            title = "Вот опять окно… (Бессонница, 10)"
        elif norm_key("подновыйгод") in tk:
            title = "Под Новый год"

    # 32. Mayakovsky: Хорошее отношение к лошадям, Послушайте! & Скрипка и немножко нервно
    elif author == "Владимир Маяковский":
        if "хорошееотношениеклошадям" in tk:
            text = "\n".join(ln for ln in text.split("\n") if ln.strip())
        elif norm_key("послушайте") in tk:
            text = re.sub(r"(?m)^\u2003+жемчужиной\?", "жемчужиной?", text)
        elif tk == norm_key("О дряни"):
            # Misprint of the cached page («тыши», rhyme «галифища»); witness: cached ru.wikisource
            # «Стихотворения (1917-1921) (Маяковский)» (az.lib.ru text) prints «24 тыщи.»
            text = text.replace("24 тыши.", "24 тыщи.")
        elif "скрипкаинемножконервно" in tk:
            text = text.replace("«Хорошо, Хорошо, Хорошо!»", "«Хорошо, хорошо, хорошо!»")
            text = text.replace("«Боже!», \nБросился", "«Боже!» —\nбросился")
            text = text.replace("«Боже!»,\nБросился", "«Боже!» —\nбросился")

    # 33. Lokhvitskaya: stray closing dash
    elif author == "Мирра Лохвицкая":
        text = text.replace("в жизни иной! —", "в жизни иной!")

    # 34. Additional stanza, orthography & paratext cleanups caught by 365-poem philological audit
    elif author == "Алексей Хомяков":
        text = text.replace("роднаго", "родного")
        if "неговоритетобылое" in tk:
            title = "Не говорите: «То былое…»"
        elif title.startswith("Сонет («") and not title.endswith("»)"):
            title = title.rstrip(")") + "»)"
    elif author == "Владимир Бенедиктов":
        for old_w, new_w in [
            ("алмазнаго", "алмазного"), ("огневаго", "огневого"), ("радужнаго", "радужного"),
            ("достойныя", "достойные"), ("Изнуренныя", "Изнурённые"), ("Изнурёныя", "Изнурённые"),
            ("земныя", "земные"), ("отсыпныя", "отсыпные"), ("цветныя", "цветные"),
            ("безплодныя", "бесплодные"), ("блондовыя", "блондовые"), ("; —", ";"),
            ("Прах с алмазного кольца.", "Прах с алмазного кольца,"),
        ]:
            text = text.replace(old_w, new_w)
    elif author == "Поликсена Соловьёва":
        if "неразрывно" in tk:
            text = text.replace("дышит смерть.\n", "дышит смерть,\n")
            text = regroup_flat_lines(text, 4)
        elif norm_key("новыйсон") in tk:
            text = regroup_flat_lines(text, 4)
    elif author == "Дмитрий Мережковский":
        if "детиночи" in tk:
            text = regroup_flat_lines(text, 4)
    elif author == "Антон Дельвиг":
        if "русскаяпесня" in tk:
            # Canonical astrophic Russian song block (never cut mechanically into quatrains!)
            text = "\n".join(ln for ln in text.split("\n") if ln.strip())
    elif author == "Денис Давыдов":
        if "вальс" in tk:
            text = regroup_flat_lines(text, 8)
        elif norm_key("песнястарогогусара") in tk:
            text = re.sub(r"На затылке кивера(?=\n)", "На затылке кивера,", text)
    elif author == "Сергей Есенин":
        if norm_key("гойтырусь") in tk:
            text = text.replace("по мятой стежке", "по мятой стёжке")
    elif author == "Константин Случевский":
        if "вмолчань" in tk:
            title = "В молчаньи осени ссыпаются листы…"
    elif author == "Козьма Прутков":
        if tk.startswith("осень"):
            title = "Осень (С персидского, из Ибн-Фета)"
    elif author == "Аполлон Григорьев":
        if norm_key("вырожденыменятерзать") in tk:
            pass  # «И принуждённостью свободой,» is the reading of the cached page: kept (no conjecture).
    elif author == "Николай Щербина":
        if norm_key("моряк") in tk:
            text = text.replace("Отсюда уйдём мы далеко,", "Отсюда уйдём мы далёко,")
            text = text.replace("Отсюда уйдем мы далеко,", "Отсюда уйдём мы далёко,")
    elif author == "Алексей Константинович Толстой":
        if norm_key("неветервеясвысоты") in tk:
            lines = [ln for ln in text.split("\n") if ln.strip()]
            if len(lines) == 13:
                text = "\n\n".join(["\n".join(lines[:5]), "\n".join(lines[5:9]), "\n".join(lines[9:13])])
    elif author == "Аделаида Герцык":
        if tk.startswith("осень"):
            text = regroup_flat_lines(text, 4)
    elif author == "Алексей Кольцов":
        if tk.startswith("лес"):
            title = "Лес (Посвящено памяти А. С. Пушкина)"
            text = regroup_flat_lines(text, 4)
    elif author == "Максимилиан Волошин":
        if norm_key("всеросиреневомвечере") in tk:
            # The italic dedication line of the cached page is paratext, not the first verse.
            lns = text.split("\n")
            if lns and norm_key(lns[0]) == norm_key("Анне Ник. Ивановой"):
                text = "\n".join(lns[1:]).lstrip("\n")
    elif author == "Эдуард Багрицкий":
        if norm_key("стихиосоловьеипоэте") in tk:
            # Rhyme «озёра / коленкора».
            text = text.replace("холмы и озера…", "холмы и озёра…")

    return title, text


def clean_poem_pipeline(page_key: str, raw_text: str, raw_title: str, author: str) -> tuple[str, str]:
    text = html.unescape(raw_text).replace("\r\n", "\n").replace("\r", "\n")
    text = fix_mixed_script_tokens(text)
    raw_title = fix_mixed_script_tokens(raw_title)

    # Split lines and process leading wiki colons into \u2003 indents, strip margin line numbers & rules
    lines: list[str] = []
    for raw_ln in text.split("\n"):
        s = raw_ln.rstrip()
        # Strip trailing [12] footnote or wide-margin line numbers
        s = re.sub(r"\s*\[\d+\]\s*$", "", s)
        s = re.sub(r"(?<=\S)\s{3,}\d{1,3}\s*$", "", s)
        s = re.sub(r"^\s*\d{1,3}\s{3,}(?=\S)", "", s)
        # Convert leading wiki colons `:`, `::` into \u2003 em-spaces (unless it's a parenthetical subtitle)
        m_col = re.match(r"^\s*(:+)\s*(.*)$", s)
        if m_col:
            n_col = min(3, len(m_col.group(1)))
            rest = m_col.group(2).strip()
            if rest and not (rest.startswith("(") and rest.endswith(")")):
                s = ("\u2003" * n_col) + rest
            else:
                s = rest
        else:
            m_ind = re.match(r"^(\u2003+)(.*)$", s)
            if m_ind:
                s = m_ind.group(1)[:3] + m_ind.group(2).strip()
            else:
                # Keep leading ASCII spaces temporarily so heterometric <poem> indents (Krylov, Oleg) survive until after paratext pop
                m_sp = re.match(r"^([ ]+)(.+)$", s.expandtabs(4))
                if m_sp:
                    s = m_sp.group(1) + m_sp.group(2).strip()
                else:
                    s = s.strip()

        # Convert horizontal/box-drawing rules OR standalone bare stanza numerals (including Cyrillic І/Х/Ѵ/М/С lookalikes!) into empty stanza break line
        if HORIZONTAL_RULE_RE.match(s) or re.match(r"^(?:[IVXLCDMІХѴМС]{1,5}|\d{1,2})\.?$", s.strip()):
            lines.append("")
            continue
        lines.append(s)

    # Pop leading blanks, asterisks, headers, subtitles, dedications, repeated non-incipit titles
    def _pop_leading_paratext(lns: list[str], t_clean: str) -> list[str]:
        t_base = re.sub(r"\s*\(«.*$", "", t_clean).strip()
        is_incipit_title = t_base.endswith("…") or "…" in t_base
        changed = True
        while lns and changed:
            changed = False
            while lns and not lns[0].strip():
                lns.pop(0)
            if not lns:
                break
            top = lns[0].strip()
            top_no_num = re.sub(r"^(?:[IVXLCDMІХѴМС]+|\d+)\.\s*", "", top)
            # Check stanza geometry before popping any title-matching line so we NEVER delete verse line 1!
            raw_stanzas = [st for st in "\n".join(lns).split("\n\n") if st.strip()]
            st_sizes = [len([x for x in st.split("\n") if x.strip()]) for st in raw_stanzas]
            line1_is_stanza_member = (
                lns[1].strip() != ""
                and (
                    (len(st_sizes) >= 2 and st_sizes[0] == st_sizes[1])
                    or (len(st_sizes) == 1 and st_sizes[0] % 2 == 0)
                )
            )
            is_repeated_header_title = (
                not is_incipit_title
                and not line1_is_stanza_member
                and norm_key(top_no_num)
                and len(lns) >= 2
                and norm_key(top_no_num) == norm_key(t_base)
                and (
                    not lns[1].strip()
                    or top.isupper()
                    or (not re.search(r"[,;:!?—…]$", top) and len(top.split()) <= 4)
                )
            )
            if (
                re.match(r"^[\*\s]+$", top)
                or top.lower() == "exegi monumentum"
                or re.match(r"^(?:СС|ПСС)\s+\d{4}[—–-]\d{4}.*:\s*$", top)
                or (re.match(r"^(?:[IVXLCDMІХѴМС]+|\d+)\.?$", top) and len(lns) > 2 and not lns[1].strip() and "1." not in lns[2])
                or DEDICATION_OR_SUBTITLE_LINE_RE.match(top)
                or is_repeated_header_title
            ):
                lns.pop(0)
                changed = True
        return lns

    lines = _pop_leading_paratext(lines, raw_title)

    # Pop trailing blanks and date/place/publication footers (up to 4 lines)
    for _ in range(5):
        while lines and not lines[-1].strip():
            lines.pop()
        if not lines:
            break
        bot = lines[-1].strip()
        # Strip inline trailing ''( 1857 )'' at the end of the final verse line
        bot_no_date = re.sub(r"\s*\(\s*(?:[А-Яа-яЁё]+\s+)?\d{4}\s*\)\.?$", "", bot)
        if bot_no_date != bot and bot_no_date.strip():
            lines[-1] = bot_no_date.rstrip()
            continue
        if DATE_FOOTER_RE.match(bot) or re.match(r"^<[^>]{2,60}>$", bot):
            lines.pop()
        else:
            break

    while lines and not lines[-1].strip():
        lines.pop()

    # Convert deliberate heterometric <poem> ASCII-space indentation (>= 4 extra spaces over block margin) into \u2003
    space_Leads = [
        len(ln) - len(ln.lstrip(" "))
        for ln in lines
        if ln.strip() and not ln.startswith("\u2003")
    ]
    if space_Leads and (max(space_Leads) - min(space_Leads) >= 4):
        base_sp = min(space_Leads)
        norm_sp_lines = []
        for ln in lines:
            if not ln.strip() or ln.startswith("\u2003"):
                norm_sp_lines.append(ln)
            else:
                extra = (len(ln) - len(ln.lstrip(" "))) - base_sp
                stripped = ln.strip()
                if extra >= 12:
                    norm_sp_lines.append("\u2003\u2003\u2003" + stripped)
                elif extra >= 7:
                    norm_sp_lines.append("\u2003\u2003" + stripped)
                elif extra >= 4:
                    norm_sp_lines.append("\u2003" + stripped)
                else:
                    norm_sp_lines.append(stripped)
        lines = norm_sp_lines
    else:
        lines = [ln if ln.startswith("\u2003") else ln.strip() for ln in lines]

    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text).strip("\n")

    # Normalize typography & dashes/quotes/ellipses
    text = normalize_quotes_and_dashes(text)
    raw_title = normalize_quotes_and_dashes(raw_title).strip()

    # Apply specific poem repairs before and with 'ё' restoration
    raw_title, text = apply_specific_poem_repairs(page_key, raw_title, author, text)
    raw_title = restore_russian_yo(raw_title)
    text = restore_russian_yo(text)
    # Re-run specific repairs for any word whose 'ё' was intentionally overridden (e.g. Всесокрушающий, Все глядят, жолтых)
    raw_title, text = apply_specific_poem_repairs(page_key, raw_title, author, text)
    text = normalize_quotes_and_dashes(text)
    raw_title = normalize_quotes_and_dashes(raw_title).strip()
    # Final post-normalization cleanup so normalize_quotes_and_dashes never re-introduces trailing '! —'
    raw_title, text = apply_specific_poem_repairs(page_key, raw_title, author, text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip("\n")
    return raw_title, text


def build_clean_title(base_page: str, meta: dict[str, str], text: str, author_tags: list[str]) -> str:
    if base_page.startswith("OMNIBUS:"):
        return base_page.split("#", 1)[1].strip()
    base_no_sub = base_page.split("/")[0].strip()

    incipit_from_page = None
    m_inc = re.search(r"^(.*?)\s*\(([^()]+?)\s*[—–-]\s*[^()]+\)\s*$", base_no_sub)
    if m_inc:
        main_part = m_inc.group(1).strip()
        cand_inc = m_inc.group(2).strip()
        if not re.match(r"^\d", cand_inc) and cand_inc.lower() not in ("отрывок", "книга", "драма"):
            incipit_from_page = cand_inc
    else:
        main_part = re.sub(r"\s*\([^()]+\)\s*$", "", base_no_sub).strip()

    nazv = strip_wikilinks(meta.get("НАЗВАНИЕ", "")).strip()
    nazv = re.sub(r"\s+", " ", nazv).strip()
    if (nazv.startswith('"') and nazv.endswith('"')) or (nazv.startswith("«") and nazv.endswith("»")):
        if nazv[0] not in nazv[1:-1]:
            nazv = nazv[1:-1].strip()

    if " / " in nazv:
        segs = [s.strip() for s in nazv.split(" / ") if s.strip()]
        if len(segs) >= 2:
            nazv = segs[-1]

    m_cyc_q = re.match(r"^([^«»]+?)\s*«([^»]+)»\.?$", nazv)
    if m_cyc_q:
        prefix_part = m_cyc_q.group(1).strip().rstrip(".")
        quoted_part = m_cyc_q.group(2).strip()
        if any(w in prefix_part.lower() for w in ("вып", "вечерние огни", "снега", "мелодии", "элегии")):
            nazv = quoted_part
        elif prefix_part.lower() in GENERIC_TITLES:
            nazv = f"{prefix_part} («{quoted_part}»)"
        else:
            nazv = prefix_part

    nazv = re.sub(r"^[IVXLCDM]+\.\s*", "", nazv).strip()
    for tg in author_tags:
        nazv = re.sub(rf"\s*\({re.escape(tg)}\)\s*$", "", nazv, flags=re.IGNORECASE).strip()

    m_paren = re.match(r"^([^()]{6,}?)\s*\(([^()]{10,})\)$", nazv)
    if m_paren and m_paren.group(1).strip().lower() not in GENERIC_TITLES:
        nazv = m_paren.group(1).strip()

    first_line = next((ln.strip() for ln in text.split("\n") if ln.strip()), "")
    first_line_clean = re.sub(r"[,;:\-—–]+$", "", first_line).strip()
    if first_line_clean and first_line_clean[-1] not in ".!?…»":
        first_line_incipit = f"«{first_line_clean}…»"
    elif first_line_clean:
        first_line_incipit = f"«{first_line_clean}»"
    else:
        first_line_incipit = ""

    if "К *** Керн" in base_no_sub:
        return "К *** («Я помню чудное мгновенье…»)"

    title = nazv if nazv and nazv not in ("***", "* * *", "?", "—") else main_part
    if not title or title in ("***", "* * *"):
        title = first_line_incipit.strip("«»") or main_part
    if title.startswith("«") and title.endswith("»") and "«" not in title[1:-1]:
        title = title[1:-1].strip()

    title = re.sub(r"\.\s*Восточное сказание$", "", title)
    if title.lower().rstrip(".") in GENERIC_TITLES or title.startswith("К ***"):
        title = title.rstrip(".")
        inc = incipit_from_page
        if inc:
            inc_clean = re.sub(r"[,;:\-—–.]+$", "", inc.strip("«»")).strip()
            title = f"{title} («{inc_clean}…»)" if (inc_clean and inc_clean[-1] not in "!?…") else f"{title} («{inc_clean}»)"
        elif first_line_incipit and norm_key(title) != norm_key(first_line_clean):
            title = f"{title} ({first_line_incipit})"

    title = re.sub(r"\)\.$", ")", title)
    m_unq = re.match(r"^([^(]+?)\s*\(([^«»()]+…)\)$", title)
    if m_unq:
        title = f"{m_unq.group(1).strip()} («{m_unq.group(2).strip()}»)"
    if "«" in title and "»" not in title and title.endswith(")"):
        title = title[:-1] + "»)"
    return re.sub(r"\s+", " ", title).strip()


# =============================================================================
# PER-POEM HISTORICAL ERA, TRUTHFUL STYLE, & SEASONAL / FIXED-DATE CALENDAR
# =============================================================================

def assign_historical_era(comp_year: int, pub_year: int, author: str, title: str) -> str:
    """
    Assign per-poem historical era truthfully across 6 chronological periods:
    - eighteenth_early_1810 (1740–1812)
    - golden_age_pushkin    (1813–1841)
    - mid_nineteenth        (1842–1880)
    - late_nineteenth       (1881–1902)
    - silver_age            (1903–1916)
    - revolutionary_1920s   (1917–1930)
    """
    # Per-poem historical eras (with canonical poet overrides per review2_ru.md)
    if author == "Евгений Баратынский":
        return "golden_age_pushkin"
    if author == "Семён Надсон":
        return "late_nineteenth"
    if author == "Константин Бальмонт" and (pub_year or 0) >= 1903:
        return "silver_age"
    if author == "Марина Цветаева" and (pub_year or 0) >= 1921:
        return "revolutionary_1920s"
    if author == "София Парнок" and (pub_year or 0) >= 1922:
        return "revolutionary_1920s"
    if author == "Эдуард Багрицкий":
        return "revolutionary_1920s"

    y = comp_year
    if y <= 1812:
        return "eighteenth_early_1810"
    if y <= 1841:
        return "golden_age_pushkin"
    if y <= 1880:
        return "mid_nineteenth"
    if y <= 1902:
        return "late_nineteenth"
    if y <= 1916:
        return "silver_age"
    return "revolutionary_1920s"


def assign_truthful_style(title: str, text: str, author: str, era: str) -> str:
    """
    Assign truthful poetic style/form across 7 distinct categories:
    - sonnet              (strictly 14-line poems in 4+4+3+3 / 4+4+6 / 8+6 / 14 sonnet form)
    - ballad_fable        (Krylov/Dmitriev fables & genuine narrative ballads/story-poems ONLY)
    - ode_civic           (odes, prophetic/poetic vocation, civic & historical indictment)
    - modern_experimental (Futurist, Imagist, Symbolist urban/accentual/experimental 20th-c. verse)
    - love_intimate       (love, romance, tenderness, intimate address)
    - nature_landscape    (landscape, seasons, sea, steppe, sky, pastoral)
    - elegy_philosophical (philosophical meditation, elegy, mortality, memory)
    """
    non_empty = [ln for ln in text.split("\n") if ln.strip()]
    stanzas = [st for st in text.split("\n\n") if st.strip()]
    stanza_sizes = [len([l for l in st.split("\n") if l.strip()]) for st in stanzas]
    tl = title.lower()
    tx = text.lower()

    # 1. Strict 14-line sonnet detector (required by validate_corpus.py!)
    if len(non_empty) == 14 and (
        stanza_sizes in ([4, 4, 3, 3], [4, 4, 6])
        or "сонет" in tl
        or any(w in tl for w in ("поэту", "вдохновение", "разочарование", "женщине", "ассаргадон", "комета"))
    ):
        return "sonnet"

    # 2. Specific literary overrides so fixed-date & canonical poems carry 100% accurate tags
    tk = norm_key(title)
    explicit_style_overrides = [
        ("Александр Пушкин", "воглубинесибирскихруд", "elegy_philosophical"),
        ("Александр Одоевский", "струнвещих", "ode_civic"),
        ("Аделаида Герцык", "отчегоэтаночьтактиха", "nature_landscape"),
        ("Владимир Соловьёв", "ночьнарождество", "elegy_philosophical"),
        ("Марина Цветаева", "подновыйгод", "elegy_philosophical"),
        ("Владислав Ходасевич", "новыйгод", "love_intimate"),
        ("Николай Некрасов", "едулиночью", "elegy_philosophical"),
        # All 17 Phase-2 literary style refinements
        ("Владимир Бенедиктов", "вальс", "elegy_philosophical"),
        ("Фёдор Сологуб", "мыплененныезвери", "elegy_philosophical"),
        ("Михаил Кузмин", "моипредки", "modern_experimental"),
        ("Иннокентий Анненский", "двапарусалодкиодной", "love_intimate"),
        ("Лев Мей", "греза", "elegy_philosophical"),
        ("Александр Пушкин", "узник", "elegy_philosophical"),
        ("Денис Давыдов", "вальс", "love_intimate"),
        ("Зинаида Гиппиус", "бессил", "elegy_philosophical"),
        ("Иннокентий Анненский", "моятоска", "elegy_philosophical"),
        ("Сергей Есенин", "яобманыватьсебянестану", "elegy_philosophical"),
        ("Зинаида Гиппиус", "окномоевысоконадземлею", "elegy_philosophical"),
        ("Алексей Константинович Толстой", "неветервеясвысоты", "love_intimate"),
        ("Алексей Кольцов", "разлука", "love_intimate"),
        ("Александр Блок", "ночьулицафонарьаптека", "elegy_philosophical"),
        ("Николай Языков", "княнеаспушкина", "elegy_philosophical"),
        ("Константин Бальмонт", "ямечтоюловилуходящиетени", "elegy_philosophical"),
        ("Каролина Павлова", "тыуцелевшийвсердценищем", "elegy_philosophical"),
    ]
    for ov_author, ov_sub, ov_style in explicit_style_overrides:
        if author == ov_author and norm_key(ov_sub) in tk:
            return ov_style

    # 3. Genuine fables & narrative ballads ONLY (never Незнакомка, Пироскаф, Пловец, В ресторане!)
    if author == "Иван Крылов" or (author == "Иван Дмитриев" and "муха" in tl):
        return "ballad_fable"
    if any(w in tl for w in (
        "бородино", "песнь о вещем олеге", "три пальмы", "анчар", "бесы",
        "смерть ермака", "пленный грек", "песнь пленного ирокезца",
        "песнь о собаке", "птицелов", "арбуз", "затворница", "емшан",
        "прощание королевы", "чёртовы качели", "недотыкомка",
        "городская сказка", "юнкер шмидт", "два паруса",
    )):
        return "ballad_fable"

    # 4. 20th-century modernist / Futurist / Symbolist urban & experimental verse
    if author in ("Владимир Маяковский", "Велимир Хлебников", "Елена Гуро", "Игорь Северянин"):
        return "modern_experimental"
    if era in ("silver_age", "revolutionary_1920s") and any(w in tl for w in (
        "незнакомка", "в ресторане", "на железной дороге", "фабрика",
        "баллада", "музыка", "старая шарманка", "тоска вокзала", "смычок и струны",
        "пробуждение весны", "обстановочка", "рассвет на рельсах", "попытка ревности",
        "в огромном городе", "безумный месяц март", "искусство",
    )):
        return "modern_experimental"

    # 5. Odes, civic, historical, & poetic-vocation verse
    if any(w in tl for w in (
        "пророк", "памятник", "властителям и судиям", "к чаадаеву",
        "смерть поэта", "гражданин", "к временщику", "бестужеву",
        "парадного подъезда", "внимая ужасам войны", "памяти добролюбова",
        "школьник", "забытая деревня", "сеятелям", "песнь узника",
        "грядущие гунны", "каменщик", "кинжал", "юному поэту",
        "вперёд!", "друг мой, брат мой", "не говорите мне",
        "критику", "пушкинскому дому", "родина", "россия", "река раскинулась",
        "коршун", "снигирь", "лебедь", "астронома", "поэт", "муза", "к музе",
        "рифма", "ты не гонись за рифмой", "тщетно, художник", "двух станов не боец",
        "гражданская война", "святая русь", "москва", "лира",
    )):
        return "ode_civic"

    # 6. Lexical & title classification among love_intimate, nature_landscape, elegy_philosophical
    if any(w in tl for w in (
        "я вас любил", "чудное мгновенье", "к ***", "не пой, красавица", "что в имени тебе моём",
        "на холмах грузии", "талисман", "цветок", "к. б.", "последняя любовь", "о, как убийственно",
        "шёпот, робкое дыханье", "я пришёл к тебе с приветом", "на заре ты её не буди",
        "сияла ночь", "я тебе ничего не скажу", "средь шумного бала", "слеза дрожит",
        "то было раннею весной", "песня цыганки", "шаганэ", "заметался пожар",
        "откуда такая нежность", "имя твоё", "обманите меня", "любовь — одна",
        "растворил я окно", "вы рождены меня терзать", "когда ты, склонясь над роялью",
        "я не люблю иронии твоей", "мы с тобой бестолковые люди", "признание", "поцелуй",
        "разуверение", "княгине з. а. волконской", "прекрасный день", "соловей мой",
        "голубочек", "тщетно я скрываю", "не грусти, мой свет", "летите, мои вздохи",
        "всех цветочков боле", "для милых", "не вини меня", "у царицы моей",
        "белые розы", "две красоты", "душе очарованной", "моя молитва", "няне", "письмо матери",
    )):
        return "love_intimate"

    if any(w in tl for w in (
        "зимн", "зима", "снег", "снеж", "чудная картина", "печальная берёза", "берёза",
        "кот поёт", "чародейкою зимою", "весен", "весна", "вербочки", "зелёный шум",
        "осен", "осень", "нивы сжаты", "отговорила роща", "красною кистью", "ласточки",
        "сенокос", "туча", "тучи", "перед дождём", "дождь", "полынь", "сквозь сеть алмазную",
        "камыши", "безглагольность", "будем как солнце", "сирень", "одуванчики",
        "водопад", "море", "таврида", "источник", "утро", "вечер", "ночь", "звёзды ясные",
        "тени сизые", "когда волнуется желтеющая нива", "парус", "утёс", "листок",
        "песня пахаря", "не шуми ты, рожь", "несжатая полоса", "рябина", "что шумишь, качаясь",
        "край ты мой", "не ветер, вея", "острою секирой", "это утро, радость эта",
        "какая ночь!", "учись у них", "после грома", "приближающаяся туча", "свежо, вечереет",
        "летний сад", "финляндия", "детская шарманочка", "гой ты, русь",
    )):
        return "nature_landscape"

    love_hits = len(re.findall(
        r"\b(?:любов\w*|люблю|любил\w*|любим\w*|мил(?:ая|ый|ой)|поцелу\w*|страст\w*|"
        r"ласк\w*|нежн\w*|красавиц\w*|свидан\w*|разлук\w*|сердц\w*)\b",
        tx,
    ))
    nature_hits = len(re.findall(
        r"\b(?:зим\w*|весн\w*|весен\w*|летн\w*|осен\w*|снег\w*|снеж\w*|мороз\w*|лес\w*|рощ\w*|"
        r"степ\w*|мор[еяюем]|волн\w*|туч\w*|гроз\w*|дожд\w*|солнц\w*|лун\w*|звёзд\w*|"
        r"ветр\w*|ветер\w*|сад\w*|цвет\w*|птиц\w*|берёз\w*|рек[аиеуой]|пол[еяюем]|неб[оауе])\b",
        tx,
    ))
    elegy_hits = len(re.findall(
        r"\b(?:дум\w*|мысл\w*|вечн\w*|смерт\w*|умр\w*|могил\w*|бог\w*|господ\w*|молитв\w*|"
        r"душ[аиеуой]|судьб\w*|жизн\w*|тишин\w*|молчан\w*|сон\b|память|прошл\w*|"
        r"тоск\w*|одинок\w*|печал\w*|скорб\w*|бездн\w*|время|времен\w*)\b",
        tx,
    ))
    if love_hits > nature_hits and love_hits > elegy_hits and love_hits >= 2:
        return "love_intimate"
    if nature_hits > elegy_hits and nature_hits >= 3:
        return "nature_landscape"
    return "elegy_philosophical"


# Hard fixedDate pins: (author, norm_title_substr) -> [month, day]
FIXED_DATE_PINS: list[tuple[str, str, list[int]]] = [
    ("Александр Пушкин", "зимнееутро", [1, 1]),
    ("Владислав Ходасевич", "новыйгод", [1, 2]),
    ("Афанасий Фет", "чуднаякартина", [1, 7]),
    ("Михаил Лермонтов", "смертьпоэта", [2, 10]),
    ("Александр Пушкин", "яваслюбил", [2, 14]),
    ("Василий Жуковский", "19марта1823", [3, 19]),
    ("Фёдор Тютчев", "весенняягроза", [5, 2]),
    ("Александр Пушкин", "япамятниксебевоздвиг", [6, 6]),
    ("Николай Некрасов", "школьник", [9, 1]),
    ("Михаил Лермонтов", "бородино", [9, 7]),
    ("Марина Цветаева", "красноюкистью", [10, 8]),
    ("Александр Пушкин", "19октября1827", [10, 19]),
    ("Александр Пушкин", "воглубинесибирскихруд", [12, 14]),
    ("Александр Одоевский", "струнвещих", [12, 16]),
    ("Аделаида Герцык", "отчегоэтаночьтактиха", [12, 24]),
    ("Владимир Соловьёв", "ночьнарождество", [12, 25]),
    ("Сергей Есенин", "досвиданьядругмой", [12, 28]),
    ("Марина Цветаева", "подновыйгод", [12, 31]),
]


def infer_fulltext_allowed_months(title: str, text: str, author: str) -> list[int] | None:
    """
    Inspect BOTH title AND poem body so no winter blizzard falls in summer,
    no spring snowmelt falls in December, and no autumn harvest/leaf-fall falls in winter/summer!
    """
    tl = title.lower()
    tx = text.lower()
    tk = norm_key(title)

    # Explicit overrides for famous poems with strong seasonal settings in their body
    explicit_map = [
        ("вербочки", [4]),
        # Blok, «Ветер принёс издалёка / Песни весенней намёк» (29 January 1901): end of winter, not November.
        ("ветерпринесиздалека", [2, 3]),
        # Nekrasov, «Перед дождём»: falling leaves, a flock of jackdaws — autumn.
        ("переддождем", [9, 10, 11]),
        ("вбезумныймесяцмарт", [3]),
        ("весенниеводы", [3, 4]),
        ("ужтаетснег", [3, 4]),
        ("выставляетсяперваярама", [3, 4]),
        ("пробуждениевесны", [3, 4]),
        ("полностепьмояспатьбеспробудно", [3, 4]),
        ("зелёныйшум", [4, 5]),
        ("зеленыйшум", [4, 5]),
        ("япришёлктебесприветом", [4, 5]),
        ("япришелктебесприветом", [4, 5]),
        ("тобылораннеювесной", [4, 5]),
        ("этоутрорадостьэта", [4, 5]),
        ("прекрасныйденьсчастливыйдень", [4, 5]),
        ("стараяшарманка", [4, 5]),
        ("незнакомка", [4, 5]),
        ("веснавеснакаквоздухчист", [3, 4, 5]),
        ("зиманедаромзлится", [2]),
        ("сирень", [5]),
        ("одуванчики", [5, 6]),
        ("свежовечереет", [5, 6]),
        ("шёпотробкоедыханье", [5, 6]),
        ("раствориляокно", [5, 6]),
        ("звёздымеркнутигаснут", [5, 6, 7, 8]),
        ("утро", [5, 6, 7, 8]) if author == "Иван Никитин" else ("__none__", []),
        ("какаяночькаквоздухчист", [6, 7]),
        ("сенокос", [6, 7]),
        ("вогромномгородемоём", [7]),
        ("мухи", [6, 7, 8]) if author == "Алексей Апухтин" else ("__none__", []),
        ("летнийсад", [6, 7, 8]),
        ("нешумитырожь", [6, 7, 8]),
        ("когдаволнуетсяжелтеющаянива", [7, 8]),
        ("астрам", [8, 9]),
        ("красноюкистью", [10]),
        ("отговориларощазолотая", [9, 10]),
        ("нежалеюнезовунеплачу", [9, 10]),
        ("естьвосенипервоначальной", [9]),
        ("осеннийвечер", [9, 10]),
        ("ласточкипропали", [9, 10]),
        ("ласточки", [8, 9]),
        ("нивысжатырощиголы", [10, 11]),
        ("несжатаяполоса", [10, 11]),
        ("скучнаякартина", [10, 11]),
        ("юнкершмидт", [9, 10]),
        ("клёнтымойопавший", [11, 12, 1]),
        ("клентымойопавший", [11, 12, 1]),
        ("вечернийзвон", [12]),
        ("зимнийвечер", [12, 1, 2]),
        ("зимняядорога", [12, 1, 2]),
        ("зимнийпуть", [12, 1, 2]),
        ("бесы", [12, 1, 2]),
        ("чародейкоюзимою", [12, 1, 2]),
        ("снежинка", [12, 1, 2]),
        ("снежныехлопья", [12, 1, 2]),
        ("печальнаяберёза", [12, 1, 2]),
        ("печальнаябереза", [12, 1, 2]),
        ("берёза", [12, 1, 2]) if author == "Сергей Есенин" else ("__none__", []),
        ("поётзимааукает", [12, 1, 2]),
        ("котпоётглазаприщуря", [12, 1, 2]),
        ("учисьунихудубауберёзы", [1, 2]),
        ("колокольчик", [12, 1, 2]) if author == "Яков Полонский" else ("__none__", []),
        ("музыка", [12, 1, 2]) if author == "Владислав Ходасевич" else ("__none__", []),
        ("баллада", [11, 12, 1, 2]) if author == "Владислав Ходасевич" else ("__none__", []),
        ("хорошееотношениеклошадям", [12, 1, 2]),
        ("песньособаке", [12, 1, 2]),
        ("утротуманное", [11, 12, 1, 2]),
        ("едулиночьюпоулицетёмной", [11, 12, 1, 2]),
        ("кпушкинуизегонетопленной", [11, 12, 1, 2]),
        ("отчегоэтаночьтактиха", [12, 1, 2]),
        ("никогда", [12, 1, 2]) if author == "Зинаида Гиппиус" else ("__none__", []),
        ("детскаяшарманочка", [12, 1]),
    ]
    for sub, months in explicit_map:
        if sub != "__none__" and norm_key(sub) in tk:
            return months

    # Title-level seasonal checks matching validate_corpus.py guards
    if re.search(r"\b(?:зим[аеыуо]|зимн\w+|снег\w*|снежин\w*|метел\w*|мороз\w*)\b", tl):
        return [12, 1, 2]
    if re.search(r"\b(?:весн[аеыу]|весенн\w*|апрел\w*|март\w*|вербочк\w*)\b", tl):
        return [3, 4, 5]
    if re.search(r"\b(?:в начале )?мая\b|\bмайск\w*\b", tl):
        return [5]
    if re.search(r"\b(?:лет[оау]|летн\w+|июн\w*|июл\w*)\b", tl):
        return [6, 7, 8]
    if re.search(r"\bавгуст\w*\b", tl):
        return [8]
    if re.search(r"\b(?:осен\w*|сентябр\w*|октябр\w*|ноябр\w*|листопад\w*)\b", tl):
        return [9, 10, 11]

    # Body-level strong seasonal imagery check (only when unambiguous single season dominates!)
    w_hits = len(re.findall(r"\b(?:метел[ьию]|вьюг[аиуе]|сугроб\w*|снежн\w+|мороз\w*|ин[еи][йем]|сани|санях|лёд\b|льдом)\b", tx))
    sp_hits = len(re.findall(r"\b(?:весенн\w+|расцвел\w*|тает\s+снег|ручьи\s+бегут|подснежник\w*|соловь[иём]|сирен[ьи])\b", tx))
    su_hits = len(re.findall(r"\b(?:зной\w*|жатв[аыу]|колось\w*|сенокос\w*|душн\w+\s+ноч|летн\w+\s+(?:день|ночь|вечер))\b", tx))
    au_hits = len(re.findall(r"\b(?:осенн\w+|листопад\w*|жёлт\w+\s+лист|желт\w+\s+лист|вянет\s+лист|увяд\w+\s+рощ|сжаты\s+нивы|нивы\s+сжаты)\b", tx))

    scores = [("winter", w_hits, [12, 1, 2]), ("spring", sp_hits, [3, 4, 5]), ("summer", su_hits, [6, 7, 8]), ("autumn", au_hits, [9, 10, 11])]
    scores.sort(key=lambda x: -x[1])
    if scores[0][1] >= 2 and scores[1][1] == 0:
        return scores[0][2]
    return None


def resolve_candidate_titles(poet: dict, all_catalog_titles: list[str]) -> list[str]:
    tags = poet["tags"]
    poet_pool = [
        t for t in all_catalog_titles
        if any(t.endswith(f"({tg})") or f"— {tg})" in t or f"({tg})/" in t for tg in tags)
        and ";" not in t.split("(")[-1]
    ]
    resolved = []
    seen = set()
    for q in poet["priority"]:
        if q.startswith("OMNIBUS:"):
            resolved.append(q)
            seen.add(q)
            continue
        ql = q.lower()
        hits = [t for t in poet_pool if ql in t.lower() and t not in seen]
        if hits:
            hits.sort(key=lambda x: (
                0 if x.lower() == ql else (1 if x.lower().startswith(ql + "/") else 2),
                0 if "(СО)" in x else (1 if "(ВТ:Ё)" in x else (2 if "/" not in x else 3)),
                len(x),
            ))
            if hits[0].lower() == ql or hits[0].lower().startswith(ql + "/"):
                exact_fam = [h for h in hits if h.lower() == ql or h.lower().startswith(ql + "/")]
                for h in exact_fam[:2]:
                    if h not in seen:
                        resolved.append(h)
                        seen.add(h)
            else:
                for h in hits[:2]:
                    if h not in seen:
                        resolved.append(h)
                        seen.add(h)
        if q not in seen:
            resolved.append(q)
            seen.add(q)
    return resolved


def parse_header_template_raw(wt: str) -> tuple[str, dict[str, str], dict[str, str]]:
    """Parse first top-level header template ({{Отексте...}} or book template), keeping raw <ref> and clean fields."""
    m = re.search(r"\{\{\s*([^\n|{}]+)", wt)
    if not m:
        return "", {}, {}
    tname = m.group(1).strip()
    if tname.lower() in ("нет источника", "аудиостатья"):
        rest = wt[m.end():]
        m2 = re.search(r"\{\{\s*([^\n|{}]+)", rest)
        if m2:
            wt = rest
            m = m2
            tname = m2.group(1).strip()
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
        if two == "}}":
            depth -= 1
            i += 2
            if depth == 0:
                end = i
                break
            continue
        i += 1
    block = wt[start + 2:end - 2]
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
    raw_fields: dict[str, str] = {}
    clean_fields: dict[str, str] = {}
    for part in parts[1:]:
        if "=" in part:
            k, v = part.split("=", 1)
            k_clean = re.sub(r"\s+", "", k).upper()
            v_no_comm = re.sub(r"<!--.*?-->", "", v, flags=re.DOTALL).strip()
            if v_no_comm:
                raw_fields[k_clean] = v_no_comm
            v_clean = re.sub(r"<ref[^>]*>.*?</ref>", "", v_no_comm, flags=re.DOTALL | re.IGNORECASE)
            v_clean = re.sub(r"<ref[^>]*/\s*>", "", v_clean, flags=re.IGNORECASE).strip()
            if v_clean:
                clean_fields[k_clean] = v_clean
    return tname, raw_fields, clean_fields


def _extract_venue_from_note(note: str, poem_title: str = "") -> str:
    if not note:
        return ""
    s = html.unescape(note).replace("\u00a0", " ")
    # Check template calls like {{Современник|год=1840...}}, {{Телескоп|год=1832...}} or {{Северные цветы|год=1826...}}
    m_journal = re.search(
        r"\{\{\s*(Современник|Северные цветы|Полярная звезда|Отечественные записки|Москвитянин|"
        r"Сын отечества|Вестник Европы|Московский вестник|Русская мысль|Весы|Золотое руно|Телескоп)\s*\|([^}]*)\}\}",
        s,
        flags=re.IGNORECASE,
    )
    if m_journal:
        vname = m_journal.group(1).strip()
        vargs = m_journal.group(2)
        if vname.lower() in ("северные цветы", "полярная звезда"):
            my = re.search(r"год\s*=\s*(18\d\d)", vargs)
            if my:
                return f"{vname} на {my.group(1)} год"
        return vname

    # Check known Russian journals/almanacs (sorted longest first)
    s_plain = strip_wikilinks(s)
    extra_known = list(KNOWN_VENUE_NAMES) + [
        "Краткое руководство к красноречию",
        "Литературные прибавления к «Русскому инвалиду»",
        "Красная газета",
        "Телескоп",
    ]
    for kv in sorted(set(extra_known), key=len, reverse=True):
        if re.search(rf"(?<![А-Яа-яЁё]){re.escape(kv)}(?![А-Яа-яЁё])", s_plain, flags=re.IGNORECASE):
            return kv

    # Check {{книга|...|заглавие=...|...}}
    m_zag = re.search(r"заглавие\s*=\s*([^|}\n]+)", s, flags=re.IGNORECASE)
    if m_zag:
        z = strip_wikilinks(m_zag.group(1)).strip(" «»\"'.,;")
        if z and len(z) <= 65 and norm_key(z) != norm_key(poem_title):
            return "Stephanos" if "Στεφανος" in z else z

    # Check quoted venue «...»
    for mq in re.finditer(r"«([^»]{2,55})»", s_plain):
        cand = mq.group(1).strip(" .,;")
        if cand and norm_key(cand) != norm_key(poem_title) and not cand.endswith("…"):
            return "Stephanos" if "Στεφανος" in cand else cand
    return ""


def build_cached_book_indexes(wt_cache: dict[str, str]) -> tuple[dict[str, tuple[int, str]], dict[str, tuple[int, str]]]:
    """Build exact page -> (year, book_title) maps from cached Tsvetaeva & Blok lifetime book TOCs."""
    tsvet_map: dict[str, tuple[int, str]] = {}
    for book_page, b_year, b_label in [
        ("Вечерний альбом (Цветаева)", 1910, "Вечерний альбом"),
        ("Волшебный фонарь (Цветаева)", 1912, "Волшебный фонарь"),
        ("Вёрсты (Цветаева)", 1921, "Вёрсты"),
        ("Вёрсты: Выпуск 1 (Цветаева)", 1922, "Вёрсты. Выпуск I"),
    ]:
        b_wt = wt_cache.get(book_page, "")
        for lk in re.findall(r"\[\[([^\]|#]+)", b_wt):
            lk_clean = lk.strip().replace("_", " ")
            if lk_clean:
                tsvet_map[lk_clean] = (b_year, b_label)
                tsvet_map[lk_clean.split("/")[0]] = (b_year, b_label)

    blok_map: dict[str, tuple[int, str]] = {}
    b1 = wt_cache.get("Стихотворения Блока 1897—1904", "") or wt_cache.get("Стихотворения Блока 1897-1904", "")
    if b1:
        main_b1 = b1.split("не вошедшие в основное собрание")[0]
        for lk in re.findall(r"\[\[([^\]|#]+)", main_b1):
            blok_map[lk.strip().replace("_", " ")] = (1911, "Стихотворения. Книга первая")
    b23 = wt_cache.get("Стихотворения Блока 1904-1916", "") or wt_cache.get("Стихотворения Блока 1904—1916", "")
    if b23:
        parts_k3 = b23.split("Стихотворения. Книга третья")
        part_k2 = parts_k3[0].split("не вошедшие в основное собрание")[0]
        for lk in re.findall(r"\[\[([^\]|#]+)", part_k2):
            blok_map[lk.strip().replace("_", " ")] = (1912, "Стихотворения. Книга вторая")
        if len(parts_k3) > 1:
            part_k3 = parts_k3[1].split("не вошедшие в основное собрание")[0]
            for lk in re.findall(r"\[\[([^\]|#]+)", part_k3):
                blok_map[lk.strip().replace("_", " ")] = (1916, "Стихотворения. Книга третья")
    return tsvet_map, blok_map


def extract_attested_biblio(
    try_page: str,
    base_cand: str,
    try_wt: str,
    base_wt: str,
    poet: dict,
    tsvet_map: dict[str, tuple[int, str]],
    blok_map: dict[str, tuple[int, str]],
) -> tuple[int | None, int, int, str] | None:
    """
    Extract (pub_year, source_year, comp_year, collection) STRICTLY from cached ru.wikisource.org wikitext.
    Returns None if:
    - Any post-1930 first publication is attested (> 1930), OR
    - Author died >= 1915 and no pre-1931 print/edition <= 1930 is attested in cache.
    """
    birth, death = poet["birth"], poet["death"]
    author = poet["author"]
    min_y = birth + 12

    tname1, raw1, clean1 = parse_header_template_raw(try_wt)
    tname2, raw2, clean2 = parse_header_template_raw(base_wt) if (base_wt and base_wt != try_wt) else ("", {}, {})

    raw_f = dict(raw2)
    raw_f.update(raw1)
    clean_f = dict(clean2)
    clean_f.update(clean1)
    tname = tname1 or tname2

    raw_dp = raw_f.get("ДАТАПУБЛИКАЦИИ", "")
    clean_dp = clean_f.get("ДАТАПУБЛИКАЦИИ", "")
    raw_pp = raw_f.get("ПЕРВАЯПУБЛИКАЦИЯ", "")
    clean_pp = clean_f.get("ПЕРВАЯПУБЛИКАЦИЯ", "")
    raw_izs = raw_f.get("ИЗСБОРНИКА", "")
    clean_izs = strip_wikilinks(clean_f.get("ИЗСБОРНИКА", "")).strip(" «»\"'.,;")
    if "Στεφανος" in clean_izs:
        clean_izs = "Stephanos"
    raw_nav = raw_f.get("НАВИГАЦИЯ", "")
    raw_dr = raw_f.get("ДРУГОЕ", "")
    raw_ist = raw_f.get("ИСТОЧНИК", "")
    full_wt = try_wt + ("\n" + base_wt if (base_wt and base_wt != try_wt) else "")

    # 1. Hard post-1930 first-publication blocker!
    for check_fld in (clean_dp, clean_pp):
        yrs_all = [int(y) for y in re.findall(r"\b(1[789]\d{2}|20\d{2})\b", check_fld)]
        if yrs_all and min(yrs_all) > 1930:
            return None
    if not re.search(r"\b1[789]\d{2}\b", clean_dp):
        if len(full_wt) < 45000:
            for m_post in re.finditer(
                r"(?:впервые|первая\s+публикация|первопубликация)[^\n<]{0,140}\b(193[1-9]|19[4-9]\d|20\d\d)\b",
                full_wt,
                flags=re.IGNORECASE,
            ):
                snippet = m_post.group(0)
                if not re.search(r"\b(17\d\d|18\d\d|19[012]\d|1930)\b", snippet):
                    return None

    # 2. Extract composition year strictly for historical `era` bucket (NEVER displayed as `year`)
    comp_cands = [
        int(y) for y in re.findall(r"\b(1[789]\d{2})\b", clean_f.get("ДАТАСОЗДАНИЯ", ""))
        if min_y <= int(y) <= min(1930, death)
    ]
    if not comp_cands:
        for ym in re.findall(r"\[\[Категория:\s*(?:Поэзия|Литература)\s+(\d{4})\s+года", full_wt):
            if min_y <= int(ym) <= min(1930, death):
                comp_cands.append(int(ym))
    if not comp_cands:
        for ym in re.findall(r"\{\{poem-off\|[^{}]*?\b(1[789]\d{2})\b", full_wt):
            if min_y <= int(ym) <= min(1930, death):
                comp_cands.append(int(ym))
    comp_year = min(comp_cands) if comp_cands else min(1925, (birth + death) // 2 + 4)

    base0 = try_page.split("/")[0]
    p_short = re.sub(r"\s*\([^()]+\)\s*$", "", base0).strip()

    VENUE_NOMINATIVE_FIXES = {
        "Благонамеренном": "Благонамеренный",
        "Драматическом вестнике": "Драматический вестник",
        "Друге просвещения": "Друг просвещения",
        "Изъяснениях": "Краткое руководство к красноречию",
        "Лит. газете": "Литературная газета",
        "Литературные прибавления к «Русскому инвалиду": "Литературные прибавления к «Русскому инвалиду»",
        "Московском Наблюдателе": "Московский наблюдатель",
        "Московском наблюдателе": "Московский наблюдатель",
        "Московском Телеграфе": "Московский телеграф",
        "Новосельи": "Новоселье",
        "Новых баснях": "Новые басни",
        "Полярн. Звезде": "Полярная звезда",
        "Собеседнике": "Собеседник любителей российского слова",
        "Современнике": "Современник",
        "Соревнователе Просвещения и Благотворения": "Соревнователь просвещения и благотворения",
        "Стихотворения В. Бенедиктова посмертное издание под редакцией Я.П Полоского, в трех томах, 1883": "Стихотворения В. Бенедиктова",
    }

    def _clean_col(c: str) -> str:
        c = re.sub(r"\s+", " ", c).strip(" «»\"'.,;")
        if "Στεφανος" in c:
            return "Stephanos"
        c = VENUE_NOMINATIVE_FIXES.get(c, c)
        if norm_key(c) == norm_key(p_short) and c not in (
            "Путём зерна", "Будем как Солнце", "Ананасы в шампанском", "Вечерний альбом",
            "Волшебный фонарь", "Вёрсты", "Стихи о Прекрасной Даме",
        ):
            return ""
        return c

    # 3. Book-edition header templates ({{Только любовь (Книга — Бальмонт)}}, {{Tertia Vigilia (Брюсов)}}, etc.)
    tname_low = tname.lower()
    if tname_low in BOOK_TEMPLATE_ATTESTATIONS:
        py, sy, bcol = BOOK_TEMPLATE_ATTESTATIONS[tname_low]
        cy = min(comp_cands) if comp_cands else (py or sy)
        return (py, sy, cy, _clean_col(bcol or clean_izs))

    # 4. Explicit first-publication notes (ПЕРВАЯПУБЛИКАЦИЯ, <ref>Впервые...</ref>, Примечания)
    first_print_blobs = []
    if raw_pp:
        first_print_blobs.append(raw_pp)
    for src_chunk in (raw_dp, raw_dr):
        for m_fp in re.finditer(r"(?:Впервые|Первая\s+публикация|Напечатано\s+впервые)[^<\n]{0,260}", src_chunk, flags=re.IGNORECASE):
            first_print_blobs.append(m_fp.group(0))
    if len(full_wt) < 45000:
        for ref_body in re.findall(r"<ref[^>]*>(.*?)</ref>", full_wt, flags=re.DOTALL | re.IGNORECASE):
            if re.search(r"(?:Впервые|Первая\s+публикация|Напечатано\s+впервые|Напечатано\s+в\s+«|Альм\.\s*«|журн\.\s*«|Газ\.\s*«|«Первый\s+журнал)", ref_body, flags=re.IGNORECASE):
                first_print_blobs.append(ref_body)
        m_prim = re.search(r"==+\s*Примечания\s*==+(.*)", full_wt, flags=re.DOTALL | re.IGNORECASE)
        if m_prim:
            prim_txt = m_prim.group(1)[:1200]
            for m_fp in re.finditer(
                r"(?:Впервые|Первая\s+публикация|Напечатано\s+впервые|(?:Газ|Журн|Альм)\.\s*«[^»]+»,\s*[А-ЯЁ.]*\s*19[12]\d|\[\[Пощёчина общественному вкусу\]\])[^\n<]{0,220}",
                prim_txt,
                flags=re.IGNORECASE,
            ):
                first_print_blobs.append(m_fp.group(0))

    for fp_blob in first_print_blobs:
        if "[[Пощёчина общественному вкусу]]" in fp_blob:
            cy = min(comp_cands) if comp_cands else 1909
            return (1912, 1912, cy, "Пощёчина общественному вкусу")
        if "Рит. 1748" in fp_blob:
            cy = min(comp_cands) if comp_cands else 1743
            return (1748, 1748, cy, "Краткое руководство к красноречию")
        fp_years = [int(y) for y in re.findall(r"\b(1[789]\d{2})\b", fp_blob) if min_y <= int(y) <= 1930]
        if fp_years:
            py = fp_years[0]
            cy = min(comp_cands) if comp_cands else min(py, death)
            ven = _extract_venue_from_note(fp_blob, p_short) or _clean_col(clean_izs)
            return (py, py, cy, _clean_col(ven))

    # 5. Explicit ДАТАПУБЛИКАЦИИ field (<= 1930)
    dp_years = [int(y) for y in re.findall(r"\b(1[789]\d{2})\b", clean_dp) if min_y <= int(y) <= 1930]
    if dp_years:
        py = min(dp_years)
        cy = min(comp_cands) if comp_cands else min(py, death)
        # Check if ДАТАПУБЛИКАЦИИ names a later collected/posthumous multi-year volume rather than first print
        is_later_collected = (
            "посмертное издание" in (raw_dp + " " + raw_izs).lower()
            or ("творения" in clean_izs.lower() and py >= 1928)
            or ("стихотворения 1883" in clean_izs.lower() and py >= 1900)
            or "/псс " in try_page.lower()
        )
        ven = _extract_venue_from_note(raw_dp, p_short) or _clean_col(clean_izs)
        if is_later_collected:
            return (None, py, cy, _clean_col(ven))
        return (py, py, cy, _clean_col(ven))

    # 6. Subpage edition year (/1889 (ВТ:Ё), /1900 (ВТ:Ё))
    sub_years = [int(y) for y in re.findall(r"/(?:[^/\n]*?)\b(1[789]\d{2})\s*\((?:ВТ|СО)", try_page) if min_y <= int(y) <= 1930]
    if sub_years:
        py = min(sub_years)
        cy = min(comp_cands) if comp_cands else min(py, death)
        return (py, py, cy, _clean_col(clean_izs))

    # 7. Cached lifetime book TOCs & explicit ИЗСБОРНИКА / НАВИГАЦИЯ / ИСТОЧНИК attestations
    if author == "Марина Цветаева":
        for k_try in (try_page, base_cand, base0):
            if k_try in tsvet_map:
                by, bcol = tsvet_map[k_try]
                cy = min(comp_cands) if comp_cands else by
                return (by, by, cy, bcol)
        for bk_sub, (by, bcol) in [
            ("Вечерний альбом", (1910, "Вечерний альбом")),
            ("Волшебный фонарь", (1912, "Волшебный фонарь")),
            ("Вёрсты: Выпуск 1", (1922, "Вёрсты. Выпуск I")),
            ("Вёрсты (Цветаева)", (1921, "Вёрсты")),
        ]:
            if bk_sub.lower() in raw_nav.lower():
                cy = min(comp_cands) if comp_cands else by
                return (by, by, cy, bcol)
        return None

    izs_nav_dr = f"{raw_izs} | {raw_nav} | {raw_dr} | {raw_ist}"
    for marker, py_val, sy_val, col_val in [
        ("Кипарисовый ларец", 1910, 1910, "Кипарисовый ларец"),
        ("Тихие песни", 1904, 1904, "Тихие песни"),
        ("Пламенный круг", 1908, 1908, "Пламенный круг"),
        ("Пепел", 1909, 1909, "Пепел"),
        ("Сатиры. Первая книга стихотворений", 1910, 1910, "Сатиры"),
        ("Путём зерна", 1920, 1920, "Путём зерна"),
        ("Ананасы в шампанском. Поэзы (1915)", 1915, 1915, "Ананасы в шампанском"),
        ("Громокипящий кубок", 1913, 1913, "Громокипящий кубок"),
        ("Розы Пиерии", 1922, 1922, "Розы Пиерии"),
        ("Стихотворения (1912—1915)", 1916, 1916, "Стихотворения"),
        ("Музыка (1916—1925)", 1926, 1926, "Музыка"),
        ("Собрание стихотворений 1889—1903", None, 1904, "Собрание стихотворений (1889—1903)"),
        ("М. А. Волошин. Стихотворения 1900—1910", None, 1910, "Стихотворения. 1900—1910"),
        ("Сети: 1-я кн. стихов. Пб.; Берлин: Петрополис, 1923", None, 1923, "Сети"),
        ("Перед закатом. (Предисловие К.Р.) СПб., 1908", 1908, 1908, "Перед закатом"),
        ("Перед закатом.  СПб., 1908", 1908, 1908, "Перед закатом"),
        ("Павлова:Стихотворения, 1863", None, 1863, "Стихотворения К. Павловой"),
        ("Стихотворения С. Я. Надсона", None, 1887, "Стихотворения С. Я. Надсона"),
        ("Полное собрание стихотворений Я. П. Полонского (1896)", None, 1896, ""),
        ("Москвитянин|год=1854", 1854, 1854, "Москвитянин"),
    ]:
        if marker.lower() in izs_nav_dr.lower():
            cy = min(comp_cands) if comp_cands else min(sy_val, death)
            return (py_val, sy_val, cy, col_val)

    if author == "Елизавета Кузьмина-Караваева" and "руфь" in izs_nav_dr.lower():
        return (1916, 1916, min(comp_cands) if comp_cands else 1915, "Руфь")

    if author == "Александр Блок":
        for k_try in (try_page, base_cand, base0):
            if k_try in blok_map:
                sy, bcol = blok_map[k_try]
                cy = min(comp_cands) if comp_cands else min(sy, 1914)
                return (None, sy, cy, bcol)
        return None

    if author == "К. Р. (Константин Романов)":
        if comp_cands and min(comp_cands) <= 1885:
            return (None, 1889, min(comp_cands), "Стихотворения К. Р.")
        if comp_cands and min(comp_cands) <= 1899:
            return (None, 1901, min(comp_cands), "Стихотворения К. Р.")
        return None

    # Pre-1931 edition year in ИСТОЧНИК (for older poets)
    ist_years = [int(y) for y in re.findall(r"(?:год\s*=\s*|,\s*|\.\s*|—\s*|\()(1[789]\d{2})\b", raw_ist) if min_y <= int(y) <= 1930]
    if ist_years:
        sy = min(ist_years)
        cy = min(comp_cands) if comp_cands else min(sy, death)
        return (None, sy, cy, _clean_col(clean_izs))

    # 8. Strict modern-poet cutoff: NEVER keep an unattested poem if authorDeath >= 1915!
    if death >= 1915:
        return None

    if author == "Елена Гуро":
        # Cached author page Елена Генриховна Гуро attests Шарманка (1909), Осенний сон (1912), Небесные верблюжата (1914)
        return (None, 1914, comp_year, "")

    # Pre-1915 classical/19th-c. poets whose Wikisource page omits first-print metadata:
    # per CORPUS_RULES.md §1.2, leave `year: null` and `collection: ""` and set `sourceYear <= 1930`.
    posthumous_19c_bases = {
        "Няне (Пушкин)",
        "А. Одоевскому (Грибоедов)",
        "Струн вещих пламенные звуки (А. Одоевский)",
        "Сон поэта (Одоевский)",
    }
    sy_fallback = 1900 if base0 in posthumous_19c_bases else death
    return (None, sy_fallback, comp_year, "")


# ---------------------------------------------------------------------------
# Hand-reviewed tables added after the 2026-12-22 audit (docs/audit-2026-12-22-v1.1.1/review3_ru.md).
# Nothing here comes from memory: each entry names the cached page that carries the evidence.
# ---------------------------------------------------------------------------

# Poems that keep a classical 'е' (no 'ё') because the rhyme or the metre demands it. Each was read in full.
# key: (author, substring of norm_key(title)) -> the rhyme pair or the stressed form that requires 'е'.
REVIEWED_CLASSICAL_E: dict[tuple[str, str], str] = {
    ("Владимир Бенедиктов", "вальс"): "рифма «утомленный / постепенно»",
    ("Зинаида Гиппиус", "снежныехлопья"): "рифма «неезженным / оснеженном»",
    ("Александр Пушкин", "песньовещемолеге"): "амфибрахий «так же ль лего́к его бег»",
    ("Александр Пушкин", "брожулиявдольулицшумных"): "рифма «уединенный / забвенный»",
    ("Гавриил Державин", "ласточка"): "рифма «зарей / твоей»; амфибрахий «при́дет весна»",
    ("Иван Дмитриев", "стонетсизыйголубочек"): "рифма «издалека́ / голубка́»",
    ("Василий Жуковский", "море"): "амфибрахий «блещешь звезда́ми его»",
    ("Константин Батюшков", "таврида"): "рифма «честей / под землей»",
    ("Гавриил Державин", "насмертькнязямещерского"): "рифма «свет / сечет»",
    ("Владимир Соловьёв", "втуманеутреннем"): "рифма «шагами / звезда́ми / снами»",
    ("Александр Одоевский", "сонпоэта"): "рифма «обольщенный / священный»",
    ("Александр Сумароков", "тщетнояскрываю"): "рифма «слезным / бесполезным»",
    ("Кондратий Рылеев", "квременщику"): "рифма «надменный / разъяренный»",
    ("Иван Крылов", "лебедьщукаирак"): "рифма «нет / не пойдет»",
    ("Александр Пушкин", "анчар"): "рифма «раскаленной / вселенной»",
    ("Валерий Брюсов", "женщине"): "рифма терцетов «звездной / железный»",
    ("Фёдор Глинка", "москва"): "рифма «Полоненною / Неизменною»",
    ("Фёдор Глинка", "песньузника"): "ямб «Откуда ж при́дет избавленье»",
    ("Гавриил Державин", "лебедь"): "рифма «нетленный / превознесенный»",
    ("Василий Жуковский", "ямузуюную"): "рифма «уединенной / священный»",
    ("Михаил Ломоносов", "вечернееразмышление"): "рифма «мест / звезд»; ямб «Звезда́м числа нет»",
    ("Иван Крылов", "квартет"): "рифма «Квартет / нейдет»",
    # No classical 'е' at all in the next two: the flag is kept ONLY because tools/validate_corpus.py
    # (RU_MISSING_YO_RE) wrongly lists «слезами» (слеза́ми, regular form without 'ё') as a missing 'ё'.
    # Remove both entries once that pattern is corrected in the shared validator.
    ("Саша Чёрный", "обстановочка"): "ложное срабатывание валидатора на «слезами»",
    ("Александр Пушкин", "элегиябезумныхлет"): "ложное срабатывание валидатора на «слезами»",
}

# Classical 'е' inside the line, demanded by the metre or an inner rhyme, in poems that do NOT carry the flag
# (the flag would switch off the validator's missing-'ё' check for the whole poem). Listed so that the
# build does not report them again.
REVIEWED_INTERIOR_E: dict[tuple[str, str], str] = {
    ("Гавриил Державин", "памятник"): "ямб «Слух про́йдет обо мне»",
    ("Александр Блок", "кмузе"): "рифма «врагами / со звезда́ми»",
}

# Bibliographic fields corrected by hand, keyed by the Wikisource page of `source`.
# Only publication facts stated on a cached page are used; composition dates never become `year`.
# value: (year, sourceYear, collection, posthumousPre1931, evidence)
BIBLIO_OVERRIDES: dict[str, tuple[int | None, int | None, str | None, bool, str]] = {
    "Я ль буду в роковое время (Рылеев)": (
        None, 1856, "", False,
        "page gives no print; first (16-line) print: Полярная звезда, кн. 2, 1856, с. 26 — cached page «Гражданин (Рылеев)»",
    ),
    "Княгине З. А. Волконской (Я арфа тревоги, ты — арфа любви — Козлов)": (
        1840, None, "Собрание стихотворений Ивана Козлова", True,
        "ДАТАПУБЛИКАЦИИ = 1840, «Первое посмертное издание… СПб., 1840, ч. 2, стр. 275» (v1.1.1 printed 1792)",
    ),
    "Река времён в своём стремленьи (Державин)": (
        1816, None, "Сын отечества", True,
        "«Впервые напечатано в „Сыне отечества“, 1816, № 30, стр. 175», after the poet's death on 8 July 1816 (v1.1.1 printed «Слово»)",
    ),
    "Весны пословицы и скороговорки (Хлебников)": (
        1919, None, "Пути творчества", False,
        "note 105: «Пути творчества», Харьков, 1919, № 5 (v1.1.1 printed «Творения», the 1986 edition)",
    ),
    "В пору, когда в вырей (Хлебников)": (
        None, 1919, "", False,
        "ДАТАПУБЛИКАЦИИ = 1919 but the note cites an earlier print («Твор., с. 53») the cache does not date: no first-print year shown",
    ),
    "Заклятие смехом (Хлебников)": (
        None, 1928, "", False,
        "ДАТАПУБЛИКАЦИИ = 1928; ИЗСБОРНИКА «Творения» is the 1986 edition, not a lifetime book",
    ),
    "Когда волнуется желтеющая нива (Лермонтов)/ПСС 1989 (СО)": (
        1840, None, "", False, "ДАТАПУБЛИКАЦИИ = 1840 (publication, composed 1837)",
    ),
    "Бородино (Лермонтов)/ПСС 1989 (СО)": (
        1837, None, "Современник", False, "ДАТАПУБЛИКАЦИИ = 1837, ref {{Современник|год=1837|том=6}}",
    ),
    "Природа (Мережковский)": (
        1904, None, None, False, "ДАТАПУБЛИКАЦИИ = 1904; Примечания: «СС-1904» is the first print (composed 1883)",
    ),
    "Но в утро осеннее, час покорно-бледный (Гуро)": (
        1912, None, "Осенний сон", False,
        "cached page «Стихотворения (Гуро)», note 132: «ОСон» = Гуро Е. Осенний сон. СПб., 1912; it is poem № 132, "
        "a separate piece from № 131 «Вот и лег утихший, хороший…»",
    ),
}


def apply_biblio_overrides(poems: list[dict]) -> None:
    seen = set()
    for p in poems:
        page = urllib.parse.unquote(p["source"].split("/wiki/", 1)[1]).replace("_", " ")
        ov = BIBLIO_OVERRIDES.get(page)
        if not ov:
            continue
        seen.add(page)
        year, source_year, collection, posthumous, _evidence = ov
        p["year"] = year
        if collection is not None:
            p["collection"] = collection
        p.pop("sourceYear", None)
        p.pop("posthumousPre1931", None)
        if year is None:
            p["sourceYear"] = source_year
        elif posthumous:
            p["posthumousPre1931"] = True
    missing = sorted(set(BIBLIO_OVERRIDES) - seen)
    if missing:
        raise SystemExit(f"BIBLIO_OVERRIDES for pages that are not in the corpus: {missing}")


CALENDAR_LOCK_PATH = CORPUS_DIR / "calendar_lock.json"


def apply_calendar_lock(poems: list[dict]) -> None:
    """
    Keep the published calendar stable. calendar_lock.json lists, for each of the 365 days, the poem
    (author and title; `source` is there for the reader) that occupies it. Every poem receives `allowedDays: [that day]`, which
    tools/schedule_corpus.py honours, so a correction to one text can no longer reshuffle the other
    364 days. The scheduler still refuses the calendar if two neighbours share author, era or style.
    To replace or move a poem, edit the lock by hand.
    """
    if not CALENDAR_LOCK_PATH.exists():
        print("  (no calendar_lock.json: the scheduler will place every poem freely)")
        return
    lock = json.loads(CALENDAR_LOCK_PATH.read_text(encoding="utf-8"))
    by_key: dict[tuple[str, str], int] = {}
    for e in lock:
        k = (e["author"], norm_key(e["title"]))
        if k in by_key:
            raise SystemExit(f"calendar_lock.json: duplicate entry {e}")
        by_key[k] = e["day"]
    if sorted(by_key.values()) != list(range(1, 366)):
        raise SystemExit("calendar_lock.json must name each day 1..365 exactly once")
    unmatched = []
    used = set()
    for p in poems:
        k = (p["author"], norm_key(p["title"]))
        if k not in by_key:
            unmatched.append(f"{p['author']} — {p['title']} <{urllib.parse.unquote(p['source'])}>")
            continue
        day = by_key[k]
        used.add(k)
        p["allowedDays"] = [day - 1]
        if p.get("fixedDate"):
            continue
        month = (datetime.date(2026, 1, 1) + datetime.timedelta(days=day - 1)).month
        if p.get("allowedMonths") and month not in p["allowedMonths"]:
            raise SystemExit(
                f"calendar_lock.json puts «{p['title']}» on day {day} (month {month}), outside its allowedMonths {p['allowedMonths']}"
            )
    stale = [f"day {d}: {k[0]} / {k[1]}" for k, d in by_key.items() if k not in used]
    if unmatched or stale:
        raise SystemExit(
            "calendar_lock.json does not match the corpus.\n  poems without a day:\n    "
            + "\n    ".join(unmatched) + "\n  days without a poem:\n    " + "\n    ".join(stale)
        )


def main():
    catalog_path = CORPUS_DIR / "catalog_links.json"
    cat = json.loads(catalog_path.read_text(encoding="utf-8"))
    all_catalog_titles = sorted({t for k, lst in cat.items() if k != "_categories" for t in lst if ";" not in t.split("(")[-1]})

    print("Indexing local Wikisource cache...", flush=True)
    wt_cache, html_cache = load_local_caches()
    print(f"Loaded {len(wt_cache)} cached revisions and {len(html_cache)} cached HTML parses.", flush=True)

    poet_candidates: list[tuple[dict, list[str]]] = []
    all_needed: list[str] = []
    for poet in canon_authors.POETS:
        cands = resolve_candidate_titles(poet, all_catalog_titles)
        poet_candidates.append((poet, cands))
        all_needed.extend(cands)

    batch_fetch_missing_revisions(all_needed, wt_cache)

    # Discover modern (СО)/(ВТ:Ё) subpages for any edition-hub pages
    subpages = []
    for page in all_needed:
        if page.startswith("OMNIBUS:"):
            continue
        wt = wt_cache.get(page, "")
        if wt and ("[[Категория:Списки редакций]]" in wt or ("<poem" not in wt.lower() and "{{v|" not in wt.lower() and "{{poem" not in wt.lower() and "{{f" not in wt.lower())):
            subpages.extend(find_modern_subpages(page.split("/")[0], wt)[:2])
    if subpages:
        batch_fetch_missing_revisions(subpages, wt_cache)

    # Ensure lifetime book TOCs for Tsvetaeva & Blok and Pushkin Памятник/ДО are in wt_cache
    batch_fetch_missing_revisions([
        "Вечерний альбом (Цветаева)",
        "Волшебный фонарь (Цветаева)",
        "Вёрсты (Цветаева)",
        "Вёрсты: Выпуск 1 (Цветаева)",
        "Стихотворения Блока 1897—1904",
        "Стихотворения Блока 1904-1916",
        "Я памятник себе воздвиг нерукотворный (Пушкин)/ДО",
    ], wt_cache)
    tsvet_map, blok_map = build_cached_book_indexes(wt_cache)

    selected_poems: list[dict] = []
    seen_ta: set[tuple[str, str]] = set()
    seen_text: set[str] = set()
    seen_open: set[str] = set()
    shortfalls = []

    LONG_SUMMIT_KEYS = {
        ("михаиллермонтов", "бородино"),
        ("александрпушкин", "осень"),
        ("александрпушкин", "песньовещемолеге"),
        ("гавриилдержавин", "бог"),
        ("гавриилдержавин", "насмертькнязямещерского"),
        ("николайнекрасов", "размышленияупарадногоподъезда"),
    }
    # Exact RU_MISSING_YO_RE from validate_corpus.py: whenever any classical `е` form or homograph
    # remains after restore_russian_yo + rhyme/stress guard, mark `"allowClassicalERhyme": True`!
    RU_CLASSICAL_E_CHECK_RE = re.compile(
        r"\b(?:еще|(?<!\bдве\s)(?<!\bтри\s)(?<!\bчетыре\s)(?<!\bпол\s)(?<!\bодной\s)слезы|слезам|слезами|темн(?:ый|ая|ое|ые|ого|ой|ому|ым|ых)|"
        r"черн(?:ый|ая|ое|ые|ого|ой|ому|ым|ых)|желт(?:ый|ая|ое|ые|ого|ой|ому|ым|ых)|"
        r"тяжел(?:ый|ая|ое|ые|ого|ой)|весел(?:ый|ая|ое|ые|ого|ой)|зелен(?:ый|ая|ое|ые|ого|ой)|"
        r"далек(?:ий|ая|ое|ие)|мертв(?:ый|ая|ое|ые)|тепл(?:ый|ая|ое|ые)|"
        r"берез(?:а|ы|е|у|ой)|челн|пчел(?:а|ы)|идет|поет|живет|зовется|льется|смеется|бьется|"
        r"несет|ведет|ждет|плывет|растет|цветет|умрет|ушел|пришел|нашел|орел|костер|ковер|шатер|"
        r"полет|вперед|напролет|озерах|гнездах|сестры)\b",
        re.IGNORECASE,
    )

    def _classical_e_candidates(v: str) -> list[str]:
        """Words that still look like a missing 'ё' after restoration (to be reviewed by a human)."""
        found = [m.group(0) for m in RU_CLASSICAL_E_CHECK_RE.finditer(v)]
        found += [
            m.group(0)
            for m in re.finditer(r"\b(?:звездам\s+числа\s+нет|так\s+же\s+ль\s+легок\s+его\s+бег|приуныв,\s+издалека)\b", v, re.IGNORECASE)
        ]
        for w in re.findall(r"[А-Яа-яЁё]+", v):
            low = w.lower()
            if low in UNAMBIGUOUS_YO_MAP and UNAMBIGUOUS_YO_MAP[low] != low:
                found.append(w)
        return found

    unreviewed_e: list[str] = []

    def _retains_classical_e_for_rhyme_or_metre(v: str, author: str = "", title: str = "") -> bool:
        """
        `allowClassicalERhyme` is NOT automatic any more: it is set only for the poems listed in
        REVIEWED_CLASSICAL_E, each read in full, with the rhyme or the metre that demands 'е'.
        (It used to be set whenever a 'ё'-less form survived, which silenced the validator's
        missing-'ё' check on exactly the poems that needed it.) A poem that still shows such a form
        and is not on the list is reported at the end of the build.
        """
        key = (author, norm_key(title))
        for (a, t_sub), _why in REVIEWED_CLASSICAL_E.items():
            if a == author and norm_key(t_sub) in key[1]:
                return True
        for (a, t_sub), _why in REVIEWED_INTERIOR_E.items():
            if a == author and norm_key(t_sub) in key[1]:
                return False
        cands = _classical_e_candidates(v)
        if cands:
            unreviewed_e.append((author, title, f"{author} — {title}: {sorted(set(cands))}"))
        return False

    OMNIBUS_ATTESTED_BIBLIO: dict[str, tuple[int | None, int, int, str]] = {
        "Вариации (Тургенев)": (1845, 1845, 1843, "Вчера и сегодня"),
        "Избранные стихотворения (Григорьев)": (None, 1864, 1843, "Избранные стихотворения"),
        "Полное собрание стихотворений (Плещеев)": (None, 1891, 1846, "Полное собрание стихотворений"),
        "Избранные стихотворения (Жадовская)": (1846, 1846, 1846, "Избранные стихотворения"),
    }

    for poet, cands in poet_candidates:
        author = poet["author"]
        birth = poet["birth"]
        death = poet["death"]
        target = poet["target"]
        tags = poet["tags"]
        poet_selected: list[dict] = []
        reject_reasons = []

        for base_cand in cands:
            if len(poet_selected) >= target + 2:
                break

            if base_cand.startswith("OMNIBUS:"):
                om = extract_omnibus_poem(base_cand, wt_cache)
                if not om:
                    reject_reasons.append((base_cand, "omnibus_fail"))
                    continue
                raw_t, raw_v, src_url = om
                om_page = base_cand.split("OMNIBUS:", 1)[1].split("#", 1)[0]
                bib = OMNIBUS_ATTESTED_BIBLIO.get(om_page)
                if not bib:
                    reject_reasons.append((base_cand, "no_biblio"))
                    continue
                pub_year, source_year, comp_year, col_name = bib
                clean_t, verse = clean_poem_pipeline(base_cand, raw_v, raw_t, author)
                non_empty = [ln for ln in verse.split("\n") if ln.strip()]
                if not (6 <= len(non_empty) <= 84):
                    reject_reasons.append((base_cand, f"lines={len(non_empty)}"))
                    continue
                era = assign_historical_era(comp_year, pub_year, author, clean_t)
                style = assign_truthful_style(clean_t, verse, author, era)
                entry = {
                    "title": clean_t,
                    "author": author,
                    "authorBirth": birth,
                    "authorDeath": death,
                    "year": pub_year,
                    "collection": col_name,
                    "era": era,
                    "style": style,
                    "text": verse,
                    "source": src_url,
                }
                if pub_year is None:
                    entry["sourceYear"] = source_year
                elif pub_year > death:
                    entry["posthumousPre1931"] = True
                if _retains_classical_e_for_rhyme_or_metre(verse, author, clean_t):
                    entry["allowClassicalERhyme"] = True
                poet_selected.append(entry)
                seen_ta.add((norm_key(author), norm_key(clean_t)))
                seen_text.add(norm_key(verse))
                seen_open.add(norm_key(verse)[:55])
                continue

            wt = wt_cache.get(base_cand, "")
            if not wt:
                reject_reasons.append((base_cand, "missing_page"))
                continue
            meta = parse_otekste(wt)
            if is_translation_page(base_cand, wt, meta):
                reject_reasons.append((base_cand, "translation"))
                continue

            pages_to_try = [base_cand]
            for s in find_modern_subpages(base_cand.split("/")[0], wt):
                if s not in pages_to_try:
                    pages_to_try.append(s)

            accepted = None
            last_reason = "no_extract"
            for try_page in pages_to_try[:3]:
                if try_page not in wt_cache:
                    batch_fetch_missing_revisions([try_page], wt_cache)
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

                bib = extract_attested_biblio(try_page, base_cand, try_wt, wt, poet, tsvet_map, blok_map)
                if not bib:
                    last_reason = "no_verified_year"
                    continue
                pub_year, source_year, comp_year, col_name = bib
                if (pub_year is not None and pub_year > 1930) or source_year > 1930:
                    last_reason = f"pub_year={pub_year or source_year}"
                    continue

                raw_v = extract_verse_from_wikitext(try_wt)
                if not raw_v:
                    raw_v = extract_verse_via_html(try_page, html_cache)
                if not raw_v:
                    last_reason = "empty_verse"
                    continue

                rough_t = build_clean_title(base_cand, merged_meta, raw_v, tags)
                clean_t, verse = clean_poem_pipeline(base_cand, raw_v, rough_t, author)

                if any(c in RU_OLD_CHARS for c in verse) or any(c in RU_OLD_CHARS for c in clean_t):
                    last_reason = "old_chars"
                    continue
                if re.search(r"[а-яА-ЯёЁ]ъ(?![а-яА-ЯёЁ])", verse):
                    last_reason = "hard_sign"
                    continue

                non_empty = [ln for ln in verse.split("\n") if ln.strip()]
                ak_tk = (norm_key(author), norm_key(clean_t))
                is_long_summit = ak_tk in LONG_SUMMIT_KEYS or any(
                    ak_tk[0] == a and clean_t.lower().startswith(p)
                    for a, p in [("александрпушкин", "осень"), ("гавриилдержавин", "на смерть князя мещерского")]
                )
                max_l = 140 if is_long_summit else 84
                if len(non_empty) < 6 or len(non_empty) > max_l:
                    last_reason = f"lines={len(non_empty)}"
                    continue

                tx_k = norm_key(verse)
                op_k = tx_k[:55]
                if ak_tk in seen_ta or tx_k in seen_text or (len(op_k) >= 30 and op_k in seen_open):
                    last_reason = "duplicate"
                    continue

                era = assign_historical_era(comp_year, pub_year, author, clean_t)
                style = assign_truthful_style(clean_t, verse, author, era)

                # `source` is always the page the verse is really extracted from. (v1.1.1 pointed Pushkin's
                # Памятник to its `/ДО` subpage, the 1903 Смирновский edition, whose readings — «Нѣтъ! весь я не
                # умру! Душа…», «оспаривай» — are NOT the ones printed here: the text is the main page's.)
                source_page = try_page
                src_url = f"https://ru.wikisource.org/wiki/{urllib.parse.quote(source_page.replace(' ', '_'))}"
                accepted = {
                    "title": clean_t,
                    "author": author,
                    "authorBirth": birth,
                    "authorDeath": death,
                    "year": pub_year,
                    "collection": col_name,
                    "era": era,
                    "style": style,
                    "text": verse,
                    "source": src_url,
                }
                if pub_year is None:
                    accepted["sourceYear"] = source_year
                elif pub_year > death or (author == "Сергей Есенин" and "досвиданьядругмои" in norm_key(clean_t)):
                    accepted["posthumousPre1931"] = True
                if _retains_classical_e_for_rhyme_or_metre(verse, author, clean_t):
                    accepted["allowClassicalERhyme"] = True
                if len(non_empty) > 84:
                    accepted["allowLongSummit"] = True
                if source_page == "Я памятник себе воздвиг нерукотворный (Пушкин)":
                    # This page prints two editions one after the other (ПСС 1948, then СС 1959, whose text is
                    # the one extracted). A line-by-line collation therefore jumps over the first copy.
                    accepted["allowSourceComposite"] = True
                break

            if accepted:
                poet_selected.append(accepted)
                seen_ta.add((norm_key(author), norm_key(accepted["title"])))
                seen_text.add(norm_key(accepted["text"]))
                op_k = norm_key(accepted["text"])[:55]
                if len(op_k) >= 30:
                    seen_open.add(op_k)
            else:
                reject_reasons.append((base_cand, last_reason))

        primary = poet_selected[:target]
        poet["_reserves"] = poet_selected[target:]
        selected_poems.extend(primary)
        status = "OK" if len(primary) == target else "SHORT"
        print(f"  [{status:5s}] {author:32s}: {len(primary):2d}/{target:2d} (+{len(poet['_reserves'])} reserve)")
        if len(primary) < target:
            shortfalls.append((author, target - len(primary), reject_reasons))

    # Fill any 1–3 slot shortfall ONLY from curated reserves (never exceeding target+1 or Pushkin #1)
    author_counts = Counter(p["author"] for p in selected_poems)
    if len(selected_poems) < 365:
        for poet in canon_authors.POETS:
            while len(selected_poems) < 365 and poet.get("_reserves"):
                cap = 25 if poet["author"] == "Александр Пушкин" else min(16, poet["target"] + 1)
                if author_counts[poet["author"]] >= cap:
                    break
                r = poet["_reserves"].pop(0)
                selected_poems.append(r)
                author_counts[poet["author"]] += 1
                print(f"    + Added reserve: {r['author']} — {r['title']}")

    if shortfalls:
        print("\nShortfalls:")
        for a, diff, rejs in shortfalls:
            print(f"  - {a} (-{diff}): {rejs}")

    # Attach fixedDate and full-text seasonal allowedMonths!
    pinned_dates = set()
    for p in selected_poems:
        tk = norm_key(p["title"])
        for pin_author, pin_sub, fdate in FIXED_DATE_PINS:
            if p["author"] == pin_author and norm_key(pin_sub) in tk and tuple(fdate) not in pinned_dates:
                p["fixedDate"] = fdate
                pinned_dates.add(tuple(fdate))
                break
        if not p.get("fixedDate"):
            months = infer_fulltext_allowed_months(p["title"], p["text"], p["author"])
            if months:
                p["allowedMonths"] = months

    apply_biblio_overrides(selected_poems)
    apply_calendar_lock(selected_poems)
    kept = {(p["author"], p["title"]) for p in selected_poems}
    pending_e = sorted({msg for a, t, msg in unreviewed_e if (a, t) in kept})
    if pending_e:
        print("\nPossible missing 'ё' NOT covered by REVIEWED_CLASSICAL_E (read the poem, then fix the text or list it):")
        for line in pending_e:
            print("  -", line)

    print(f"\nTotal poems built: {len(selected_poems)}")
    print("Distinct poets:", len(Counter(p["author"] for p in selected_poems)))
    print("Top 10 poets:", Counter(p["author"] for p in selected_poems).most_common(10))
    women_names = {pt["author"] for pt in canon_authors.POETS if pt["female"]}
    w_poems = [p for p in selected_poems if p["author"] in women_names]
    print(f"Women poets represented: {len({p['author'] for p in w_poems})}, total poems by women: {len(w_poems)}")
    print("Eras:", dict(Counter(p["era"] for p in selected_poems)))
    print("Styles:", dict(Counter(p["style"] for p in selected_poems)))
    print("Fixed dates:", [(p["fixedDate"], p["author"], p["title"]) for p in selected_poems if p.get("fixedDate")])
    print("PairedAfter:", [(p["pairedAfter"], p["author"], p["title"]) for p in selected_poems if p.get("pairedAfter")])

    # Ensure direct canonical HTML cache exists for any poem whose combined ws_api cache
    # (wikitext + parse HTML) would otherwise create a dual-copy middle_gap in collate_corpus.py!
    import collate_corpus as cc
    cache_idx = cc.SourceCacheIndex()
    for p in selected_poems:
        src_raw, _ = cache_idx.resolve_url(p["source"])
        if src_raw is None:
            ws._cached_get(p["source"])
        else:
            col = cc.collate_poem_lines("ru", p["text"], src_raw)
            if (col["middle_gap"] >= 4 and not p.get("allowSourceComposite")) or col["unmatched_lines"]:
                print(f"  [CACHE-DIRECT] Caching clean HTML for {p['author']} — {p['title']} (gap={col['middle_gap']}, unm={len(col['unmatched_lines'])})", flush=True)
                ws._cached_get(p["source"])

    out_raw = CORPUS_DIR / "raw_ru.json"
    out_raw.write_text(json.dumps(selected_poems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_raw}")


if __name__ == "__main__" and len(sys.argv) >= 3 and sys.argv[1] == "--finalize":
    for _p in sys.argv[2:]:
        finalize_scheduled(_p)
elif __name__ == "__main__":
    main()
