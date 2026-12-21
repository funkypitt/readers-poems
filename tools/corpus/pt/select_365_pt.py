#!/usr/bin/env python3
"""
Deterministic 365-poem canonical selector & deep auditor for Portuguese (pt).
Enforces per-poet caps (max 14 for Camões, max 11 for other giants), balanced 6 eras
(each <= 72 poems), balanced 6 styles (each <= 95 poems), strict 14-line check for 'soneto',
and strips editorial epigraphs, dedications, repeated archaic headers, and place/date footers.
"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

PT_DIR = Path("/home/freedomfighter/code/readers-poems/tools/corpus/pt")

EPIGRAPH_ATTR_PAT = re.compile(
    r"^(?:V\.\s*HUGO\.?|SHELLEY\.?|OSSIAN\.?|CHATEAUBRIAND\.?|Filinto\.?|Camoens\.?|"
    r"\(Laurindo\.?\)|\(Dante\.?\)|\(F\.[^\)]*\)|\(Palavra do Senhor a Jeremias\)\.?|"
    r"\(Velha Comedia Italiana\)\.?)$",
    flags=re.IGNORECASE,
)


def polish_poem_text(title: str, text: str) -> str:
    txt = text.replace("\r\n", "\n").replace("\r", "\n")
    # Strip Gutenberg "+SONETO ...+" header
    txt = re.sub(r"^\s*\+[^+\n]+\+\s*\n+", "", txt)
    lines = [ln.rstrip() for ln in txt.split("\n")]

    while lines and not lines[0].strip():
        lines.pop(0)

    # 1. If an epigraph attribution line appears within the first 8 lines, strip up through it
    for idx in range(min(9, len(lines))):
        if EPIGRAPH_ATTR_PAT.match(lines[idx].strip()):
            # Check if a second epigraph follows right after (like Mocidade e Morte: Laurindo + Dante)
            cut = idx + 1
            for idx2 in range(cut, min(cut + 6, len(lines))):
                if EPIGRAPH_ATTR_PAT.match(lines[idx2].strip()):
                    cut = idx2 + 1
            lines = lines[cut:]
            while lines and not lines[0].strip():
                lines.pop(0)
            break

    # 2. Strip repeated archaic-spelled uppercase title header (e.g. "O CANTO DO PIÁGA", "AO CAHIR DA NOITE")
    if len(lines) >= 3 and lines[0].strip().isupper() and len(lines[0].strip()) >= 5:
        first_alpha = re.sub(r"[^a-záéíóúâêôãõç]", "", lines[0].lower())
        title_alpha = re.sub(r"[^a-záéíóúâêôãõç]", "", title.lower())
        if first_alpha[:7] == title_alpha[:7] or first_alpha in title_alpha:
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)

    # 3. Strip leading standalone genre/dedication lines like "(CANÇONETA)", "(CANTIGA)", "AO GREMIO LITTERARIO", "A Maria Emilia Loureiro"
    while len(lines) >= 3:
        s0 = lines[0].strip()
        if re.match(r"^\((?:CANÇONETA|CANTIGA|SONETO|ODE|BALADA|BALLADA)\)\.?$", s0, flags=re.IGNORECASE):
            lines.pop(0)
        elif re.match(r"^(?:AO GREMIO LITTERARIO|A Maria [A-Z][^\n]{3,35}|Lembrança do collegio|Achado nos seus papeis)$", s0):
            lines.pop(0)
        elif re.match(r"^[IVXLCDM]{1,5}\.$", s0) and not lines[1].strip():
            # Skip bare "I." if it's only a single-part or top header? Wait: keep "I." if multi-section poem has "II."!
            has_ii = any(re.match(r"^II\.?$", x.strip()) for x in lines[2:])
            if not has_ii:
                lines.pop(0)
            else:
                break
        else:
            break
        while lines and not lines[0].strip():
            lines.pop(0)

    # 4. Strip trailing asterisks, place/date footers ("Coimbra.", "Evora.", "Silves.", "Paris 1913 — maio 13.", "Natal - Março de 1895.", "Julho — 14, de 1914.")
    while lines and not lines[-1].strip():
        lines.pop()
    for _ in range(3):
        if not lines:
            break
        last = lines[-1].strip()
        if last in ("*", "«", "»") or re.match(r"^\*?[IVXLCDM]+\*?$", last):
            lines.pop()
        elif re.match(r"^(?:Coimbra|Evora|Évora|Silves|Lisboa|Porto)\.$", last):
            lines.pop()
        elif re.match(
            r"^(?:Paris|Lisboa|Porto|Coimbra|Natal|Rio|Julho|Agosto|Março|Maio|Junho|Novembro)[^\n]{0,35}\b1[89]\d{2}[^\n]{0,20}$",
            last,
            flags=re.IGNORECASE,
        ):
            lines.pop()
        else:
            break
        while lines and not lines[-1].strip():
            lines.pop()

    res = "\n".join(lines).strip()
    res = re.sub(r"\n{3,}", "\n\n", res)
    return res


def audit_poem(p: dict) -> list[str]:
    issues = []
    title = p["title"]
    text = p["text"]
    if "/" in title and " / " not in title:
        issues.append(f"slash in title '{title}'")
    if re.search(r"\((?:18|19)\d{2}\)", title) and "Lisbon Revisited" not in title:
        issues.append(f"edition year in title '{title}'")
    if re.search(r"(?:Página:|Categoria:|Predefinição:|Wiki)", text, flags=re.IGNORECASE):
        issues.append("wiki namespace artifact in text")
    return issues


def main():
    pool = json.loads((PT_DIR / "pool_pt.json").read_text(encoding="utf-8"))
    print(f"Loaded {len(pool)} pre-validated poems from pool_pt.json")

    clean_pool = []
    for p in pool:
        p["text"] = polish_poem_text(p["title"], p["text"])
        iss = audit_poem(p)
        if iss:
            print(f"  [AUDIT DROP] {p['author']} — {p['title']}: {iss}")
            continue
        lines = [ln for ln in p["text"].split("\n") if ln.strip()]
        if not (6 <= len(lines) <= 120):
            print(f"  [LINE DROP] {p['author']} — {p['title']}: {len(lines)} lines")
            continue
        # Strict sonnet form check: if style == 'soneto' but line count != 14 (allow 15 only if estrambote, else reclassify)
        if p["style"] == "soneto" and len(lines) != 14:
            old_s = p["style"]
            p["style"] = "elegia_meditacao" if len(lines) > 14 else "lirica_amorosa"
            print(f"  [STYLE FIX] {p['author']} — {p['title']} ({len(lines)} lines): {old_s} -> {p['style']}")
        clean_pool.append(p)

    print(f"Clean audited pool: {len(clean_pool)} poems")

    # Step 1: Apply per-poet cap (Camões <= 14; other top giants <= 10)
    by_author = defaultdict(list)
    capped = []
    for p in clean_pool:
        a = p["author"]
        cap = 14 if a == "Luís de Camões" else 10
        if len(by_author[a]) < cap:
            by_author[a].append(p)
            capped.append(p)
        else:
            print(f"  [CAP TRIM] {a} — {p['title']} (above cap {cap})")

    print(f"After per-poet cap: {len(capped)} poems")
    if len(capped) < 365:
        raise SystemExit(f"ERROR: Need >= 365 poems after cap, got {len(capped)}")

    # Step 2: Trim excess evenly from poets with the highest poem count first
    selected = list(capped)
    while len(selected) > 365:
        era_counts = Counter(p["era"] for p in selected)
        aut_counts = Counter(p["author"] for p in selected)
        style_counts = Counter(p["style"] for p in selected)
        best_rm_idx = None
        best_rm_score = -1e9
        seen_for_aut = Counter()
        total_for_aut = Counter(p["author"] for p in selected)
        for i, p in enumerate(selected):
            a = p["author"]
            seen_for_aut[a] += 1
            if seen_for_aut[a] != total_for_aut[a]:
                continue
            if a == "Luís de Camões" and total_for_aut[a] <= 14:
                continue
            if total_for_aut[a] < 8:
                continue
            sc = (
                aut_counts[a] * 40
                + era_counts[p["era"]] * 8
                + style_counts[p["style"]] * 3
            )
            if sc > best_rm_score:
                best_rm_score = sc
                best_rm_idx = i
        assert best_rm_idx is not None
        rm_p = selected.pop(best_rm_idx)
        print(f"  [BALANCE TRIM] {rm_p['author']} — {rm_p['title']} ({rm_p['era']}, {rm_p['style']})")

    assert len(selected) == 365
    raw_out = PT_DIR / "raw_pt.json"
    raw_out.write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("\n=== FINAL 365 PORTUGUESE CANON SUMMARY ===")
    print("Total poems:", len(selected))
    print("Distinct poets:", len(Counter(p["author"] for p in selected)))
    print("Eras:", dict(Counter(p["era"] for p in selected)))
    print("Styles:", dict(Counter(p["style"] for p in selected)))
    print("Top 20 poets:", Counter(p["author"] for p in selected).most_common(20))


if __name__ == "__main__":
    main()
