#!/usr/bin/env python3
"""
Coarse mechanical source-cache collator for Reader's Poems.

What it checks, and what it does not:
1. Every poem's `source` URL must resolve in the local disk cache (no dead red links, no Autor: pages,
   no secondary wikipedia.org URLs).
2. Every poem line must have a similar line in the cached source (similarity >= 0.72 after a wide
   orthographic folding). This catches invented lines and wrong sources. It does NOT catch a replaced
   word inside a line.
3. Middle gaps: four or more source verse lines skipped between two matched lines are flagged.
   Lines missing before the first verse or after the last one are NOT checked here.
4. Russian poems get a line-end rhyme check for restored `ё` vs `е` and `!..` / `?..` typography.

Passing this tool is not proof of a word-for-word collation. The strict word and boundary report is
`tools/collate_strict.py`; its findings need a human reading.
"""

from __future__ import annotations

import difflib
import hashlib
import html
import json
import re
import sys
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIRS = [
    ROOT / "tools" / ".cache",
    ROOT / "tools" / "corpus" / "pt" / ".cache",
    ROOT / "docs" / "audit-2026-12-22" / "cache",
]

BANNED_URL_PATTERNS = [
    r"wikipedia\.org/",
    r"/wiki/(?:Autor|Author|Auteur|Autore|Autorin|Categoria|Catégorie|Category|Краткая|Категория|Index|Índice|Indice):",
    r"poetrydb\.org",
    r"die_zehnte_muse",
    r"kommersbuch",
    r"casadepoesiasilva\.com/?$",
]


def _strip_accents(s: str) -> str:
    nfd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfd if unicodedata.category(c) != "Mn")


def fold_for_alignment(s: str, lang: str = "") -> str:
    """Fold regular historical orthographic graphemes without hiding lexical substitutions."""
    s = s.lower()
    s = s.replace("ſ", "s").replace("œ", "oe").replace("æ", "ae").replace("ß", "ss")
    if lang == "ru":
        s = s.replace("ё", "е").replace("ѣ", "е").replace("і", "и").replace("ѳ", "ф").replace("ѵ", "и")
        s = re.sub(r"ъ\b", "", s)
        s = re.sub(r"([а-я])аго\b", r"\1ого", s)
        s = re.sub(r"([а-я])яго\b", r"\1его", s)
        s = re.sub(r"\b(бе|и|во|ра|чере|чре)з([кпстфхцчшщ])", r"\1с\2", s)
    else:
        s = _strip_accents(s)
        if lang == "pt":
            s = s.replace("ph", "f").replace("th", "t").replace("y", "i").replace("w", "v")
        elif lang == "de":
            s = s.replace("th", "t").replace("ey", "ei").replace("ay", "ai").replace("c", "k")
        elif lang == "en":
            s = s.replace("y", "i")
    s = re.sub(r"[^a-z0-9а-я]+", "", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    if lang in ("de", "pt"):
        s = s.replace("h", "")
    return s


class SourceCacheIndex:
    """Fast in-memory index over all cached Wikisource, Gutenberg, and Archive.org files."""

    def __init__(self) -> None:
        self.ws_by_lang_title: dict[tuple[str, str], str] = {}
        self.ws_any_title: dict[str, str] = {}
        self.ws_missing_titles: set[str] = set()
        self._build()

    @staticmethod
    def _norm_ws_title(t: str) -> str:
        t = urllib.parse.unquote(t).strip().replace("_", " ")
        t = t.replace("’", "'")
        return re.sub(r"\s+", " ", t).lower()

    def _add_ws(self, lang: str, title: str, content: str) -> None:
        if not title or not content:
            return
        nt = self._norm_ws_title(title)
        if lang:
            key = (lang, nt)
            prev = self.ws_by_lang_title.get(key, "")
            if content not in prev:
                self.ws_by_lang_title[key] = (prev + "\n" + content).strip() if prev else content
        prev_any = self.ws_any_title.get(nt, "")
        if content not in prev_any:
            self.ws_any_title[nt] = (prev_any + "\n" + content).strip() if prev_any else content

    def _build(self) -> None:
        files: list[Path] = []
        for cdir in CACHE_DIRS:
            if cdir.exists():
                files.extend(p for p in cdir.iterdir() if p.is_file() and not p.name.startswith("."))

        redirs: list[tuple[str, str]] = []
        for fp in files:
            try:
                raw = fp.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            if raw.startswith("{"):
                try:
                    d = json.loads(raw)
                except Exception:
                    continue
                if "parse" in d and isinstance(d["parse"], dict):
                    p = d["parse"]
                    title = p.get("title", "")
                    chunks = []
                    if isinstance(p.get("text"), dict):
                        chunks.append(p["text"].get("*", ""))
                    if isinstance(p.get("wikitext"), dict):
                        chunks.append(p["wikitext"].get("*", ""))
                    body = "\n".join(c for c in chunks if c)
                    m_lg = re.search(r"https?://([a-z]{2})\.wikisource\.org", body)
                    lg = m_lg.group(1) if m_lg else ""
                    self._add_ws(lg, title, body)
                if "query" in d and isinstance(d["query"], dict):
                    q = d["query"]
                    for r in (q.get("redirects") or []) + (q.get("normalized") or []):
                        if "from" in r and "to" in r:
                            redirs.append((self._norm_ws_title(r["from"]), self._norm_ws_title(r["to"])))
                    for pg in (q.get("pages") or {}).values():
                        if not isinstance(pg, dict):
                            continue
                        title = pg.get("title", "")
                        if "missing" in pg:
                            if title:
                                self.ws_missing_titles.add(self._norm_ws_title(title))
                            continue
                        revs = pg.get("revisions") or []
                        chunks = []
                        for rv in revs:
                            if "*" in rv:
                                chunks.append(rv["*"])
                            elif "slots" in rv:
                                chunks.append(rv["slots"].get("main", {}).get("*", ""))
                        body = "\n".join(c for c in chunks if c)
                        self._add_ws("", title, body)
            elif "<html" in raw[:1000].lower() or "<!doctype html" in raw[:1000].lower():
                m_can = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', raw)
                if m_can and "/wiki/" in m_can.group(1):
                    cu = m_can.group(1)
                    lg = urllib.parse.urlparse(cu).netloc.split(".")[0]
                    pg_t = cu.split("/wiki/", 1)[1].split("#", 1)[0]
                    self._add_ws(lg, pg_t, raw)

        # Also index any Spanish batch JSON caches if present in tools/corpus/es/
        for es_c in ("ws_resolved_cache.json", "new_ws_fetched.json"):
            es_p = ROOT / "tools" / "corpus" / "es" / es_c
            if es_p.exists():
                try:
                    d = json.loads(es_p.read_text(encoding="utf-8"))
                    for k, v in d.items():
                        txt = v.get("text", "") if isinstance(v, dict) else str(v)
                        if txt:
                            self._add_ws("es", k, txt)
                except Exception:
                    pass

        for _ in range(3):
            for src, dst in redirs:
                if dst in self.ws_any_title and src not in self.ws_any_title:
                    self.ws_any_title[src] = self.ws_any_title[dst]

    @staticmethod
    def _direct_cache_file(url: str) -> Path | None:
        s256 = hashlib.sha256(url.encode("utf-8")).hexdigest()
        s1 = hashlib.sha1(url.encode("utf-8")).hexdigest()
        for cdir in CACHE_DIRS:
            for cand in (cdir / f"{s256}.cache", cdir / s1):
                if cand.exists() and cand.stat().st_size > 40:
                    return cand
        return None

    def resolve_url(self, url: str) -> tuple[str | None, str]:
        """Return (cached_content, status_note). cached_content is None if missing/invalid."""
        for pat in BANNED_URL_PATTERNS:
            if re.search(pat, url, flags=re.IGNORECASE):
                return None, f"banned/non-primary source URL matching '{pat}'"

        direct = self._direct_cache_file(url)
        if direct is not None:
            txt = direct.read_text(encoding="utf-8", errors="replace")
            if '"missing"' in txt[:400] and '"revisions"' not in txt:
                return None, "cached API response marks page as MISSING"
            return txt, "direct-cache"

        parsed = urllib.parse.urlparse(url)
        if parsed.netloc.endswith(".wikisource.org") and "/wiki/" in url:
            lg = parsed.netloc.split(".")[0]
            # Preserve literal '?' inside wiki page names (e.g. "Nise?_Nise?...")
            raw_page = url.split("/wiki/", 1)[1].split("#", 1)[0]
            nt = self._norm_ws_title(raw_page)
            if (lg, nt) in self.ws_by_lang_title:
                return self.ws_by_lang_title[(lg, nt)], f"ws-cache({lg})"
            if nt in self.ws_any_title:
                return self.ws_any_title[nt], "ws-cache(title)"
            if nt in self.ws_missing_titles:
                return None, f"Wikisource page '{urllib.parse.unquote(raw_page)}' does NOT exist (red link)"
            return None, f"Wikisource page '{urllib.parse.unquote(raw_page)}' not found in local cache"

        if "gutenberg.org" in parsed.netloc:
            mg = re.search(r"/(\d+)", parsed.path)
            if mg:
                gid = mg.group(1)
                for cand_u in (
                    f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt",
                    f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt.utf8",
                    f"https://www.gutenberg.org/files/{gid}/{gid}-0.txt",
                    f"https://www.gutenberg.org/files/{gid}/{gid}-8.txt",
                    f"https://www.gutenberg.org/files/{gid}/{gid}.txt",
                ):
                    fp = self._direct_cache_file(cand_u)
                    if fp is not None:
                        return fp.read_text(encoding="utf-8", errors="replace"), f"gutenberg-cache({gid})"
            return None, f"Gutenberg URL '{url}' not found in local cache"

        if "archive.org" in parsed.netloc:
            aid = None
            if "/details/" in parsed.path:
                aid = parsed.path.split("/details/")[1].split("/")[0]
            elif "/download/" in parsed.path:
                aid = parsed.path.split("/download/")[1].split("/")[0]
            if aid:
                for cand_u in (
                    f"https://archive.org/download/{aid}/{aid}_djvu.txt",
                    f"https://archive.org/details/{aid}",
                ):
                    fp = self._direct_cache_file(cand_u)
                    if fp is not None:
                        return fp.read_text(encoding="utf-8", errors="replace"), f"archive-cache({aid})"
                for cdir in CACHE_DIRS:
                    local_named = cdir / f"{aid}_djvu.txt"
                    if local_named.exists():
                        return local_named.read_text(encoding="utf-8", errors="replace"), f"archive-file({aid})"
            return None, f"Archive.org item '{url}' not found in local cache"

        return None, f"Uncached external URL '{url}'"


def extract_plain_lines_from_source(raw: str, full_page: bool = False, keep_blank: bool = False) -> list[str]:
    """Convert HTML, MediaWiki wikitext, or plain/DjVu text into clean sequential lines.

    With keep_blank, runs of empty lines are kept as one "" entry (stanza breaks), for tools/collate_strict.py.
    """
    chunks: list[str] = []
    raw_l = raw.lstrip()
    is_wikitext = raw_l.startswith("{{") or ("<poem" in raw and "mw-parser-output" not in raw and "<!DOCTYPE" not in raw)
    if not is_wikitext and ("<div" in raw or "<p>" in raw or "<span" in raw or "ws-poema" in raw):
        soup = BeautifulSoup(raw, "html.parser")
        for bad in soup.select(
            ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .zeilennummer, .reference, sup, "
            ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, table.navbox, "
            ".sister-project, #ws-data, #textdaten, .ws-summary, .headertemplate, .footertemplate, "
            ".quality-msg, .interwiki-info"
        ):
            bad.decompose()
        for br in soup.find_all("br"):
            br.replace_with("\n")
        estrofas = soup.select(".ws-poema-estrofa")
        poem_divs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
        if not full_page and estrofas:
            chunks.append("\n".join(e.get_text("\n") for e in estrofas))
        elif not full_page and poem_divs:
            chunks.append("\n".join(d.get_text("\n") for d in poem_divs))
        else:
            chunks.append(soup.get_text("\n"))
    elif is_wikitext or "<poem" in raw or "{{" in raw or "[[" in raw:
        wt = re.split(r"\n==\s*(?:Варианты|Примечания|Чернов|Другие редакции)\b", raw, maxsplit=1)[0]
        wt = re.sub(r"<ref\b[^>]*?/\s*>", "", wt, flags=re.IGNORECASE)
        wt = re.sub(r"<ref\b[^>]*>.*?</ref>", "", wt, flags=re.DOTALL | re.IGNORECASE)
        wt = re.sub(r"\{\{№\|[^{}]*\}\}", "", wt)
        wt = re.sub(r"\{\{Отексте.*?\}\}", "", wt, flags=re.DOTALL)
        wt = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", wt)
        wt = re.sub(r"\{\{(?:indent|f\d*|ступенька|выступ)\|(?:\d+\|)?([^{}]*)\}\}", r"\1", wt)
        wt = re.sub(r"<[^>]+>", "\n", wt)
        chunks.append(html.unescape(wt))
    if not chunks:
        chunks.append(html.unescape(raw))

    combined = "\n".join(chunks).replace("\r\n", "\n").replace("\r", "\n")
    out: list[str] = []
    for ln in combined.split("\n"):
        s = ln.strip()
        if not s:
            if keep_blank and out and out[-1] != "":
                out.append("")
            continue
        # Skip DjVu running page headers like "28 POETAS CONTEMPORÂNEOS" or "- 217 -"
        if re.match(r"^(?:\d{1,4}\s+[A-ZÀ-ÖØ-Þ\s]{5,}|[A-ZÀ-ÖØ-Þ\s]{5,}\s+\d{1,4}|[-—–\s]*\d{1,4}[-—–\s]*)$", s):
            continue
        out.append(s)
    return out


def collate_poem_lines(lang: str, poem_text: str, source_raw: str, is_prose: bool = False) -> dict:
    """
    Align every non-empty verse line of `poem_text` against `source_raw` using histogram window clustering.
    Also detects dropped middle stanzas (`middle_gap > 0`) when matched first..last span skips source verses.
    """
    if is_prose:
        # Prose poems: check 8-word shingle overlap against full page source text (including <p> outside epigraph .poem)
        p_fold = fold_for_alignment(poem_text, lang)
        s_fold = fold_for_alignment("\n".join(extract_plain_lines_from_source(source_raw, full_page=True)), lang)
        step = max(20, len(p_fold) // 12)
        chunks = [p_fold[k: k + 35] for k in range(0, max(1, len(p_fold) - 35), step)]
        hits = sum(1 for c in chunks if c in s_fold)
        ratio = hits / max(1, len(chunks))
        unmatched = [] if ratio >= 0.75 else [(1, poem_text[:60], round(ratio, 2))]
        return {"matched_ratio": round(ratio, 4), "unmatched_lines": unmatched, "middle_gap": 0, "line_count": 1}

    p_lines = [
        ln.strip()
        for ln in poem_text.split("\n")
        if ln.strip() and not re.match(r"^(?:[IVXLCDM]+\.?|\d+\.|\*\s*\*\s*\*|…+|THE EPITAPH\.?|GRAND CHORUS\.?)$", ln.strip(), re.I)
    ]
    if not p_lines:
        return {"matched_ratio": 0.0, "unmatched_lines": [(1, "<empty>", 0.0)], "middle_gap": 0, "line_count": 0}

    s_lines = extract_plain_lines_from_source(source_raw)
    s_folded = [fold_for_alignment(ln, lang) for ln in s_lines]
    p_folded = [fold_for_alignment(ln, lang) for ln in p_lines]

    # Locate densest 40-line bucket in multi-poem books or multi-edition pages (immune to TOC/variant double-hits!)
    win_start, win_end = 0, len(s_folded)
    if len(s_folded) > max(80, len(p_folded) * 2):
        exact_positions: dict[str, list[int]] = {}
        for idx, sf in enumerate(s_folded):
            if len(sf) >= 7:
                exact_positions.setdefault(sf, []).append(idx)
        bucket_votes: Counter[int] = Counter()
        for i, pf in enumerate(p_folded):
            for pos in exact_positions.get(pf, ()):
                est_start = pos - i
                b = est_start // 40
                bucket_votes[b] += 2
                bucket_votes[b - 1] += 1
                bucket_votes[b + 1] += 1
        if not bucket_votes:
            # Fallback: 12-char prefix lookup for OCR books
            prefix_pos: dict[str, list[int]] = {}
            for idx, sf in enumerate(s_folded):
                if len(sf) >= 12:
                    prefix_pos.setdefault(sf[:12], []).append(idx)
            for i, pf in enumerate(p_folded):
                if len(pf) >= 12:
                    for pos in prefix_pos.get(pf[:12], ()):
                        b = (pos - i) // 40
                        bucket_votes[b] += 1
        if bucket_votes:
            best_bucket = bucket_votes.most_common(1)[0][0]
            est = best_bucket * 40
            if len(s_folded) > 500:
                margin = max(180, len(p_folded) * 3)
                pre_margin = 100
            else:
                margin = max(60, len(p_folded) * 2)
                pre_margin = 35
            win_start = max(0, est - pre_margin)
            win_end = min(len(s_folded), est + len(p_folded) + margin)

    sub_s = s_folded[win_start:win_end]

    sub_exact: dict[str, list[int]] = {}
    for j, sf in enumerate(sub_s):
        if sf:
            sub_exact.setdefault(sf, []).append(j)

    unmatched: list[tuple[int, str, float]] = []
    matched_indices: list[int] = []
    cursor = 0

    for i, (pln, pf) in enumerate(zip(p_lines, p_folded), start=1):
        if len(pf) <= 2:
            continue
        if pf in sub_exact:
            cands = sub_exact[pf]
            # Strictly prefer earliest match >= cursor so refrains never jump backwards and then leap +24 lines
            chosen = next((c for c in cands if c >= cursor), None)
            if chosen is None:
                chosen = cands[-1]
            matched_indices.append(win_start + chosen)
            if chosen >= cursor:
                cursor = chosen + 1
            continue

        search_lo = max(0, cursor - 15)
        search_hi = min(len(sub_s), cursor + max(140, len(p_lines) * 2))
        sub_hit = None
        for j in range(search_lo, search_hi):
            sf = sub_s[j]
            if len(pf) >= 5 and (pf in sf or (len(sf) >= 8 and sf in pf)):
                sub_hit = j
                break
            if j + 1 < len(sub_s) and len(pf) >= 8 and pf in (sf + sub_s[j + 1]):
                sub_hit = j
                break
            if j > 0 and len(pf) >= 8 and (sub_s[j - 1] + sf) == pf:
                sub_hit = j
                break
        if sub_hit is not None:
            matched_indices.append(win_start + sub_hit)
            cursor = sub_hit + 1
            continue

        best_r = 0.0
        best_j = -1
        for j in range(search_lo, search_hi):
            sf = sub_s[j]
            if not sf or abs(len(sf) - len(pf)) > max(14, len(pf) // 2):
                continue
            r = difflib.SequenceMatcher(None, pf, sf).ratio()
            if j + 1 < len(sub_s):
                r2 = difflib.SequenceMatcher(None, pf, sf + sub_s[j + 1]).ratio()
                if r2 > r:
                    r = r2
            if r > best_r:
                best_r = r
                best_j = j
        if best_r >= 0.72 and best_j >= 0:
            matched_indices.append(win_start + best_j)
            cursor = best_j + 1
        else:
            unmatched.append((i, pln, round(best_r, 2)))

    # Detect silently dropped middle stanzas (monotonically matched span skips >= 4 unmatched source lines)
    middle_gap = 0
    if len(matched_indices) >= 6:
        matched_set = set(matched_indices)
        p_folded_set = set(p_folded)
        max_jump = 0
        for a_idx, b_idx in zip(matched_indices, matched_indices[1:]):
            if b_idx > a_idx + 3 and (b_idx - a_idx) <= 70:
                skipped = [
                    ln for k, ln in enumerate(s_lines[a_idx + 1: b_idx], start=a_idx + 1)
                    if k not in matched_set
                    and len(fold_for_alignment(ln, lang)) >= 10
                    and fold_for_alignment(ln, lang) not in p_folded_set
                ]
                if len(skipped) >= 4:
                    max_jump = max(max_jump, len(skipped))
        middle_gap = max_jump

    matched_ratio = (len(p_lines) - len(unmatched)) / max(1, len(p_lines))
    return {
        "matched_ratio": round(matched_ratio, 4),
        "unmatched_lines": unmatched,
        "middle_gap": middle_gap,
        "line_count": len(p_lines),
    }


# ---------------------------------------------------------------------------
# Russian ё-rhyme and metrical stress checker (Suggestion #3)
# ---------------------------------------------------------------------------

RU_FALSE_YO_PHRASES = [
    (re.compile(r"\bЗвёздам\s+числа\s+нет\b"), "Звездам числа нет (iambic stress звезда́м)"),
    (re.compile(r"\b(?:последними|новыми)\s+звёздами\b", re.I), "звездами (stress звезда́ми)"),
    (re.compile(r"\bблещешь\s+звёздами\b", re.I), "блещешь звездами (amphibrach звезда́ми)"),
    (re.compile(r"\bтак\s+же\s+ль\s+лёгок\s+его\s+бег\b", re.I), "легок его бег (amphibrach лего́к)"),
]


def _ru_last_word(line: str) -> str:
    words = re.findall(r"[А-Яа-яЁё]+", line)
    return words[-1].lower() if words else ""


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


def check_russian_yo_rhymes_and_typography(text: str, unrhymed: bool = False) -> list[str]:
    """Detect any Russian line where restored `ё` clashes with an `е` rhyme partner or metrical stress.

    `unrhymed` (poem field `unrhymed: true`) skips the line-end rhyme pairing for blank or free verse.
    """
    issues: list[str] = []

    for rx, msg in RU_FALSE_YO_PHRASES:
        if rx.search(text):
            issues.append(f"Russian metrical ё-stress error: {msg}")

    if "!…" in text or "?…" in text:
        issues.append("Russian typography uses '!…' or '?…' instead of standard '!..' / '?..'")

    stanzas = [] if unrhymed else [st for st in text.split("\n\n") if st.strip()]
    global_line = 0
    for st in stanzas:
        st_lines = [ln.strip() for ln in st.split("\n") if ln.strip()]
        end_words = [_ru_last_word(ln) for ln in st_lines]
        for i, w in enumerate(end_words):
            line_no = global_line + i + 1
            if "ё" not in w:
                continue
            yo_pos = w.rfind("ё")
            yo_coda = _ru_rhyme_tail_from_vowel(w, yo_pos)
            if not yo_coda:
                continue
            yo_vowels_after = len(re.findall(r"[аеёиоуыэюя]", w[yo_pos + 1:]))
            win_lo = max(0, i - 3)
            win_hi = min(len(end_words), i + 4)

            # Check whether this `ё` word already has a confirmed `ё`/`о`-rhyme partner in the stanza window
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

            for j in range(win_lo, win_hi):
                if j == i:
                    continue
                w2 = end_words[j]
                if not w2 or "ё" in w2 or w2 == w:
                    continue
                w2_total_vowels = len(re.findall(r"[аеёиоуыэюя]", w2))
                for m in re.finditer(r"е", w2):
                    e_pos = m.start()
                    e_vowels_after = len(re.findall(r"[аеёиоуыэюя]", w2[e_pos + 1:]))
                    if e_vowels_after != yo_vowels_after:
                        continue
                    e_coda = _ru_rhyme_tail_from_vowel(w2, e_pos)
                    if e_coda != yo_coda:
                        continue
                    raw_yo_tail = w[yo_pos:]
                    raw_e_tail = w2[e_pos:]
                    # Ignore unstressed verb/noun endings against oxytone -ёт / -ёшь / -ём / -ёй
                    if raw_e_tail in ("ет", "ей", "ем", "ешь") and e_pos > 0 and w2[e_pos - 1] in "аеёиоуыэюя":
                        continue
                    if (
                        w2_total_vowels >= 2
                        and raw_yo_tail in ("ёт", "ёшь", "ём")
                        and re.search(r"(?:нет|мет|дем|чешь|щешь|щет|жет|шет|чет|пет|шет|дет)$", w2)
                        and w2 not in ("квартет", "секрет", "ответ", "привет", "рассвет", "завет", "совет", "поэт", "предмет", "сюжет", "сонет", "букет", "портрет", "билет", "куплет")
                    ):
                        continue
                    if (
                        len(yo_coda) >= 2
                        or (raw_yo_tail in ("ёт", "ёй", "ём") and raw_e_tail in ("ет", "ей", "ем"))
                    ):
                        issues.append(
                            f"ё-rhyme clash between L{line_no} '{w}' and L{global_line + j + 1} '{w2}' (restore 'е' in '{w}')"
                        )
                        break
        global_line += len(st_lines)
    return issues


def main() -> None:
    langs = sys.argv[1:] or ["en", "fr", "de", "es", "pt", "ru"]
    idx = SourceCacheIndex()
    total_issues = 0
    for lg in langs:
        path = ROOT / "poems" / f"poems_{lg}.json"
        poems = json.loads(path.read_text(encoding="utf-8"))
        uncached = []
        low_match = []
        gaps = []
        ru_yo = []
        for p in poems:
            day = p["day"]
            label = f"[{lg} day {day}: {p['author']} — {p['title']}]"
            src_raw, note = idx.resolve_url(p["source"])
            if src_raw is None:
                uncached.append(f"{label} {note} ({p['source']})")
            else:
                res = collate_poem_lines(lg, p["text"], src_raw, is_prose=bool(p.get("prose", False)))
                if res["unmatched_lines"]:
                    low_match.append(
                        f"{label} matched={res['matched_ratio']} unmatched={len(res['unmatched_lines'])}/{res['line_count']} "
                        f"sample={res['unmatched_lines'][:2]}"
                    )
                if res["middle_gap"] >= 4 and not p.get("allowSourceComposite"):
                    gaps.append(f"{label} skipped ~{res['middle_gap']} verse lines in middle of source!")
            if lg == "ru":
                for iss in check_russian_yo_rhymes_and_typography(p["text"], unrhymed=bool(p.get("unrhymed"))):
                    ru_yo.append(f"{label} {iss}")

        print(
            f"=== {lg.upper()} === uncached={len(uncached)} | uncollated={len(low_match)} | "
            f"middle_gaps={len(gaps)} | ru_yo={len(ru_yo)}"
        )
        for x in uncached[:10]:
            print("  UNCACHED:", x)
        for x in low_match[:10]:
            print("  MISMATCH:", x)
        for x in gaps[:10]:
            print("  MIDDLE_GAP:", x)
        for x in ru_yo[:12]:
            print("  RU_YO:", x)
        total_issues += len(uncached) + len(low_match) + len(gaps) + len(ru_yo)

    if total_issues:
        print(f"\nCOLLATION FOUND {total_issues} ISSUES TO RESOLVE.")
        sys.exit(1)
    print("\nCoarse collation passed (sources cached, every line found). Word-level check: tools/collate_strict.py")


if __name__ == "__main__":
    main()
