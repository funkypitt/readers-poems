#!/usr/bin/env python3
"""
Fetch, clean, and verify the 365-poem French public-domain canon from fr.wikisource.org.
Never invents or types poem texts from memory — every verse comes verbatim from fr.wikisource.org.
"""
import json
import re
import sys
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString

HERE = Path(__file__).resolve().parent
TOOLS_DIR = HERE.parents[1]
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(HERE))

import wikisource_helper as wh
from ws_fr import fr_api, fr_poem
from poems_spec import SPECS

ROMAN_RE = re.compile(r"^M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})\.?$")

LIGATURE_MAP = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\ufb05": "st",
    "\ufb06": "st",
    "\u2212": "-",
}

BAD_PATTERNS = [
    r"\[\[", r"\]\]", r"\{\{", r"\}\}",
    r"<poem", r"</poem", r"<div", r"<span", r"<br", r"<ref", r"</p>",
    r"&nbsp;", r"&#\d+;", r"https?://",
    r"wikisource", r"gutenberg",
    r"\[\.\.\.\]", r"\[…\]",
    r"\[\d+\]",
]


def norm_match(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("ſ", "s").replace("œ", "oe").replace("æ", "ae")
    return re.sub(r"[\W_]+", "", s)


def fix_lettrine(first_line: str) -> str:
    """Fix Wikisource {{lettrine}} drop-cap rendering like 'QUEL charme' -> 'Quel charme' or 'J’AI' -> 'J’ai'."""
    stripped = first_line.lstrip()
    indent = first_line[: len(first_line) - len(stripped)]
    stripped = re.sub(r"([’'])IL(?=\s)", r"\1il", stripped)
    # Case 1: L’AMOUR or J’AI or QU’IL at start of line
    m_apos = re.match(r"^([A-ZÀ-ÖØ-ÞŒ]{1,2})([’'])([A-ZÀ-ÖØ-ÞŒ]+)(?=\s|[,;:.!?]|$)", stripped)
    if m_apos:
        prefix, ap, word = m_apos.group(1), m_apos.group(2), m_apos.group(3)
        fixed = prefix[0] + prefix[1:].lower() + ap + word.lower()
        return indent + fixed + stripped[m_apos.end():]
    # Case 2: TA douleur / QUEL charme / HEUREUX qui / IL faut
    m_word = re.match(r"^([A-ZÀ-ÖØ-ÞŒ])([A-ZÀ-ÖØ-ÞŒ]+)(?=\s|[,;:.!?’']|$)", stripped)
    if m_word:
        full = m_word.group(0)
        if not (full and ROMAN_RE.match(full)):
            fixed = m_word.group(1) + m_word.group(2).lower()
            return indent + fixed + stripped[m_word.end():]
    return indent + stripped


def clean_fr_poem(raw: str, title: str) -> str:
    # 1. Strip invisible zero-width chars, normalize facsimile long-s and Unicode presentation ligatures
    t = re.sub(r"[\ufeff\u200b\u200e\u200f]", "", raw)
    t = t.replace("ſ", "s")
    for k_lig, v_lig in LIGATURE_MAP.items():
        t = t.replace(k_lig, v_lig)
    # Rejoin floating woodcut initial letter separated by newline from rest of first word (e.g. "P\nrenez")
    t = re.sub(r"^(\s*[«„\"'’]*[A-ZÀ-ÖØ-ÞŒ])\s*\n+\s*([a-zà-öø-ÿœ])", r"\1\2", t.lstrip())
    t = wh.clean_poem_text(t)
    t = wh.strip_leading_title(t, title)

    # Strip editorial margin line numbers (glued/1-space leading or 1-space trailing digits)
    stripped_num_lines = []
    for ln in t.split("\n"):
        ln = re.sub(r"^(\s*)\d{1,3}\s*(?=[A-ZÀ-ÖØ-ÞŒ«„\"'’])", r"\1", ln)
        ln = re.sub(r"(?<=\S)\s+\d{1,3}\s*$", "", ln)
        stripped_num_lines.append(ln.rstrip())
    t = "\n".join(stripped_num_lines)

    lines = [ln.rstrip() for ln in t.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    # 2. Strip leading Roman numeral, "SONNET XII" header, pure-dot lacuna line, or "a. " song label
    while len(lines) >= 3:
        top = lines[0].strip()
        if (
            (top and ROMAN_RE.match(top))
            or re.match(r"^[.\s…]{4,}$", top)
            or re.match(r"^(?:SONNET|ODE|ODELETTE|BALLADE|RONDEAU|STANCES?|ÉLÉGIE|CHANSON)\s*[IVXLCDM0-9]*\.?$", top, re.IGNORECASE)
        ):
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
        else:
            break
    if lines and re.match(r"^[a-f]\.\s+(?=[A-ZÀ-ÖØ-ÞŒ])", lines[0]):
        lines[0] = re.sub(r"^[a-f]\.\s+", "", lines[0])

    # Also strip dedication line like "À Théophile Gautier." at top if followed by blank line & short
    if len(lines) >= 4 and not lines[1].strip():
        top = lines[0].strip()
        if re.match(r"^(?:À|Pour)\s+[A-ZÀ-ÖØ-ÞM][^.!?]{2,45}\.?$", top) and len(top) < 42:
            # Only strip if title itself doesn't start with that dedication
            if not norm_match(title).startswith(norm_match(top)[:10]):
                lines = lines[2:]
                while lines and not lines[0].strip():
                    lines.pop(0)

    # 3. Strip trailing editorial date / place-date / signature lines
    while len(lines) >= 3:
        last = lines[-1].strip()
        prev_blank = not lines[-2].strip()
        if re.match(r"^[‹<\[\(]?\d{4}(?:\s*[-–]\s*\d{4})?[›>\]\)]?\.?$", last):
            lines.pop()
        elif prev_blank and re.match(
            r"^(?:[A-ZÀ-ÖØ-Þ][\w’'\-\s]+,\s*)?(?:\d{1,2}\s+)?(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)?\s*\d{4}\.?$",
            last,
            re.IGNORECASE,
        ):
            lines.pop()
        elif prev_blank and re.match(r"^(?:FIN|NOTES?)\b", last, re.IGNORECASE):
            lines.pop()
        else:
            break
        while lines and not lines[-1].strip():
            lines.pop()

    # 4. Fix drop-cap lettrine on first verse line
    if lines:
        lines[0] = fix_lettrine(lines[0])

    t = "\n".join(lines)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t


def extract_from_wikisource(page: str, title: str, incipit: str | None) -> str | None:
    """
    Fetch poem from fr.wikisource.org:
    - First inspect parsed HTML poem divs via ws_api so that on multi-poem pages (or pages with
      epigraphs/notes in separate .poem divs) we can select the exact poem matching `incipit`.
    - On single-poem dedicated pages without ambiguity, uses ws_poem directly.
    """
    try:
        data = fr_api({"action": "parse", "page": page, "prop": "text", "redirects": "1"})
    except Exception:
        return None
    if "parse" not in data:
        return None

    raw_html = data["parse"]["text"]["*"]
    soup = BeautifulSoup(raw_html, "html.parser")
    for bad in soup.select(
        ".ws-noexport, .pagenum, .PageNumber, .pr1pn, .reference, sup.reference, sup, "
        ".mw-editsection, .linenum, .ws-line-number, .noprint, style, script, table.navbox, "
        ".sister-project, #ws-data, #textdaten, .ws-summary, .headertemplate, .footertemplate, "
        ".quality-msg, .interwiki-info"
    ):
        bad.decompose()

    # Replace woodcut drop-cap <img alt="A"> initials inside .poem divs with their literal letter
    for img in soup.select(".poem img[alt]"):
        alt = (img.get("alt") or "").strip()
        if re.match(r"^[A-ZÀ-ÖØ-ÞŒ]$", alt):
            img.replace_with(NavigableString(alt))

    poem_divs = [d for d in soup.select(".poem") if not d.find_parent(class_="poem")]
    if not poem_divs:
        return None

    # If multiple .poem divs exist AND incipit is given:
    # Check whether this is a multi-poem anthology/collection page (> 6 .poem divs)
    # vs a multi-page djvu transclusion of ONE single poem (2..6 .poem divs across page breaks).
    if len(poem_divs) == 1:
        raw_text = wh._extract_poem_div(poem_divs[0])
        return clean_fr_poem(raw_text, title)

    inc_norm = norm_match(incipit) if incipit else ""

    # Multi-poem collection page (like Les Regrets, Les Antiquités de Rome, Les Contrerimes, L'Amour la poésie)
    MULTI_POEM_PAGES = {
        "Les Regrets (du Bellay)",
        "Les Antiquités de Rome",
        "Le second livre des Sonnets pour Hélène",
        "Les Contrerimes/Contrerimes",
        "Les Contrerimes/Chansons",
        "Le Règne du silence/La Vie des chambres",
        "Le Règne du silence/Cloches du dimanche",
        "Le Règne du silence/Paysages de ville",
        "Capitale de la douleur/Mourir de ne pas mourir",
        "Capitale de la douleur/Nouveaux Poèmes",
        "L'Amour, la poésie",
    }
    SONNET_PAGES = {
        "Les Regrets (du Bellay)",
        "Les Antiquités de Rome",
        "Le second livre des Sonnets pour Hélène",
    }
    if page in MULTI_POEM_PAGES:
        if not inc_norm:
            return None
        for idx_d, d in enumerate(poem_divs):
            cand = wh._extract_poem_div(d)
            if inc_norm in norm_match(cand):
                cleaned = clean_fr_poem(cand, title)
                c_lines = [ln for ln in cleaned.split("\n") if ln.strip()]
                if page in SONNET_PAGES and len(c_lines) < 14 and idx_d + 1 < len(poem_divs):
                    nxt = clean_fr_poem(wh._extract_poem_div(poem_divs[idx_d + 1]), "")
                    n_lines = [ln for ln in nxt.split("\n") if ln.strip()]
                    if len(c_lines) + len(n_lines) == 14:
                        cleaned = clean_fr_poem(cleaned + "\n\n" + nxt, title)
                return cleaned
        return None

    # Otherwise it's a dedicated single-poem page (possibly spanning 2-4 djvu pages or with a 1-2 line epigraph div)
    # Check if div[0] is a short epigraph (< 4 lines, doesn't match incipit) while div[1..] is the poem!
    parts = [wh._extract_poem_div(d) for d in poem_divs]
    parts = [p for p in parts if p]
    if not parts:
        return None

    if inc_norm and len(parts) >= 2 and inc_norm not in norm_match(parts[0]):
        # Drop leading epigraph div(s) before the incipit div
        for idx, pt in enumerate(parts):
            if inc_norm in norm_match(pt):
                parts = parts[idx:]
                break

    # Use ws_poem or joined parts
    full = "\n\n".join(parts)
    return clean_fr_poem(full, title)


def check_poem_quality(text: str, title: str, incipit: str | None, style: str = "") -> str | None:
    """Return None if valid, else an error reason string."""
    if not text:
        return "empty/not_found"
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) < 6:
        return f"too_short({len(lines)})"
    if len(lines) > 120:
        return f"too_long({len(lines)})"
    if style == "sonnet" and not (14 <= len(lines) <= 16):
        return f"sonnet_bad_length({len(lines)})"
    if incipit and norm_match(incipit) not in norm_match(text):
        return f"incipit_mismatch('{incipit}')"
    for pat in BAD_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE) or re.search(pat, title, flags=re.IGNORECASE):
            return f"bad_pattern({pat})"
    for ln in lines:
        if re.search(r"(?<=\S)\s{3,}\d{1,3}\s*$", ln) or re.match(r"^\d{1,3}\s*$", ln.strip()):
            return f"arabic_line_num('{ln[:30]}')"
    return None


def main():
    valid = []
    rejected = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()

    for idx, spec in enumerate(SPECS, 1):
        author, birth, death, title, page, incipit, year, collection, era, style = spec
        ta_key = (norm_match(author), norm_match(title))
        if ta_key in seen_ta:
            rejected.append((author, title, page, "dup_title_author"))
            continue

        text = extract_from_wikisource(page, title, incipit)
        err = check_poem_quality(text or "", title, incipit, style=style)
        if err:
            rejected.append((author, title, page, err))
            print(f"  [REJECT {idx:3d}] {author} — {title} ({page}): {err}")
            continue

        t_key = norm_match(text)
        open_key = t_key[:55]
        if t_key in seen_text or (len(open_key) >= 30 and open_key in seen_open):
            rejected.append((author, title, page, "dup_text_or_opening"))
            print(f"  [REJECT {idx:3d}] {author} — {title}: dup_text_or_opening")
            continue

        seen_ta.add(ta_key)
        seen_text.add(t_key)
        seen_open.add(open_key)

        url_page = urllib.parse.quote(page.replace(" ", "_"), safe="/:")
        valid.append({
            "title": title,
            "author": author,
            "authorBirth": birth,
            "authorDeath": death,
            "year": year,
            "collection": collection,
            "era": era,
            "style": style,
            "text": text,
            "source": f"https://fr.wikisource.org/wiki/{url_page}",
        })
        n_lines = sum(1 for ln in text.split("\n") if ln.strip())
        print(f"  [OK {len(valid):3d}/{idx:3d}] {author} — {title} ({n_lines} lines)")

    print(f"\nFetched: {len(valid)} valid poems, {len(rejected)} rejected out of {len(SPECS)}")
    print("Eras:", Counter(p["era"] for p in valid))
    print("Styles:", Counter(p["style"] for p in valid))
    print("Authors:", len(set(p["author"] for p in valid)), "top:", Counter(p["author"] for p in valid).most_common(10))

    (HERE / "all_valid_fr.json").write_text(
        json.dumps(valid, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (HERE / "rejected_fr.json").write_text(
        json.dumps(rejected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Curated secondary pieces to drop first when > 365 so every supreme monument stays in the 365 canon
    CURATED_SURPLUS = {
        ("Christine de Pizan", "Mon doux ami, vueilliez moy pardonner"),
        ("Charles d’Orléans", "Nouvelles ont couru en France"),
        ("François Villon", "Ballade des menus propos"),
        ("Pierre de Ronsard", "Je voudrais bien richement jaunissant"),
        ("Leconte de Lisle", "Vénus de Milo"),
        ("Leconte de Lisle", "Nox"),
        ("José-Maria de Heredia", "Le Lit"),
        ("Émile Verhaeren", "Chaque heure, où je songe à ta bonté"),
        ("Paul-Jean Toulet", "Avril, dont l’odeur nous augure"),
        ("Paul Valéry", "Féerie"),
        ("Paul Éluard", "Ta chevelure d’oranges"),
    }

    selected = []
    author_cnt = Counter()
    for p in valid:
        if (p["author"], p["title"]) in CURATED_SURPLUS and len(valid) - len(CURATED_SURPLUS) >= 365:
            print(f"  [CURATED TRIM] Skipping secondary piece: {p['author']} — {p['title']}")
            continue
        if author_cnt[p["author"]] < 13:
            selected.append(p)
            author_cnt[p["author"]] += 1

    # Fallback trim if still > 365
    while len(selected) > 365:
        era_c = Counter(p["era"] for p in selected)
        sty_c = Counter(p["style"] for p in selected)
        aut_c = Counter(p["author"] for p in selected)
        best_drop = None
        best_drop_score = -1
        for idx_s in range(len(selected) - 1, -1, -1):
            p = selected[idx_s]
            if aut_c[p["author"]] <= 4:
                continue
            sc = aut_c[p["author"]] * 10 + era_c[p["era"]] * 2 + sty_c[p["style"]] * 2
            if sc > best_drop_score:
                best_drop_score = sc
                best_drop = idx_s
        assert best_drop is not None
        dropped = selected.pop(best_drop)
        print(f"  [TRIM -> 365] Dropped surplus: {dropped['author']} — {dropped['title']}")

    print(f"\n=== FINAL SELECTED: {len(selected)} poems ===")
    print("Eras:", Counter(p["era"] for p in selected))
    print("Styles:", Counter(p["style"] for p in selected))
    print("Distinct poets:", len(set(p["author"] for p in selected)))
    print("Top poets:", Counter(p["author"] for p in selected).most_common(12))

    if len(selected) == 365:
        (HERE / "raw_fr.json").write_text(
            json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print("Wrote raw_fr.json (365 poems)!")
    else:
        print(f"WARNING: Need {365 - len(selected)} more poems to reach 365!")


if __name__ == "__main__":
    main()
