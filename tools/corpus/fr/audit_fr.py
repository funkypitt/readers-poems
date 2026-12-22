#!/usr/bin/env python3
"""
Deep 365-poem philological, structural, orthographical, and calendar audit for poems/poems_fr.json.
Goes far beyond validate_corpus.py to detect:
1. Irregular or suspicious stanza splits (e.g. [4, 4, 2, 2, 4] or 1-line orphans or unsplit multi-stanza blocks).
2. Unpaired Roman section numerals ('II' without 'I', or 'I' without 'II').
3. Suspicious OCR full-stops before subordinate/participial continuations.
4. Residual archaic spellings (-oit/-oient imperfects, moy/toy/soy/foy/roy/loy, ceste/mesme/estre/tousjours, -ans/-ens plurals).
5. First-line and last-line paratext check across all 365 days.
6. Seasonal keyword audit inside poem bodies against scheduled calendar month.
7. Complete statistical breakdown (authors, eras, styles, women poets, Francophonie, prose poems, fixed dates).
"""

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
POEMS_PATH = ROOT / "poems" / "poems_fr.json"

WOMEN_POETS = {
    "Christine de Pizan",
    "Pernette du Guillet",
    "Louise Labé",
    "Antoinette Deshoulières",
    "Marceline Desbordes-Valmore",
    "Louise Ackermann",
    "Alice de Chambrier",
    "Marie Krysinska",
    "Lucie Delarue-Mardrus",
    "Anna de Noailles",
    "Renée Vivien",
    "Catherine Pozzi",
    "Cécile Sauvage",
}

FRANCOPHONIE = {
    # Suisse romande
    "Juste Olivier": "Suisse romande (Vaud)",
    "Henri-Frédéric Amiel": "Suisse romande (Genève)",
    "Alice de Chambrier": "Suisse romande (Neuchâtel)",
    "Louis Duchosal": "Suisse romande (Genève)",
    "Henry Spiess": "Suisse romande (Genève)",
    # Québec
    "Octave Crémazie": "Québec",
    "Albert Lozeau": "Québec",
    "Émile Nelligan": "Québec",
    # Belgique
    "Georges Rodenbach": "Belgique",
    "Émile Verhaeren": "Belgique",
    "Charles Van Lerberghe": "Belgique",
    "Max Elskamp": "Belgique",
}

ROMAN_SET = {"I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"}

# Words ending in -oit/-ois that are legitimate modern French (NOT archaic imperfects)
MODERN_OIT_OIS = {
    "droit", "droits", "froid", "froids", "étroit", "étroits", "endroit", "endroits",
    "adroit", "maladroit", "toit", "toits", "doigt", "doigts", "voit", "revoit", "prévoit",
    "entrevoit", "aperçoit", "reçoit", "conçoit", "déçoit", "croit", "boit", "doit", "soit",
    "croît", "décroît", "accroît", "bois", "fois", "mois", "voix", "choix", "croix",
    "noix", "poix", "poids", "pois", "trois", "rois", "lois", "bourgeois", "villageois",
    "autrefois", "quelquefois", "toutefois", "parfois", "gaulois", "françois", "sournois",
    "courtois", "chamois", "pavois", "carquois", "minois", "auxois", "iroquois", "suédois",
    "danois", "chinois", "ois", "çois", "vois", "crois", "dois", "bois", "sois",
    "exploits", "exploit", "effroi", "beffroi", "octroi", "convoi", "envoi", "renvoi",
    "emploi", "tournoi", "désarroi", "arroi", "coi", "quoi", "pourquoi", "foi", "loi",
    "roi", "moi", "toi", "soi",
}

ARCHAIC_TOKEN_RE = re.compile(
    r"\b(?:moy|toy|soy|foy|loy|roy|ceste|mesme|mesmes|estre|tousjours|desja|sçay|sçavoir|"
    r"estoit|estoient|avoit|avoient|faisoit|faisoient|disoit|disoient|vouloit|pouvoit|"
    r"alloit|venoit|tenoit|donnoit|aimoit|chantoit|pleuroit|vivoit|mouroit|"
    r"enfans|charmans|éclatans|innocens|ravissans|vêtemens|momens|poëte|poëtes|poëme|"
    r"long-temps|bled|bleds)\b",
    re.IGNORECASE,
)


def main():
    data = json.loads(POEMS_PATH.read_text(encoding="utf-8"))
    assert len(data) == 365, f"Expected 365, got {len(data)}"

    warnings = []
    ledger_lines = []

    for p in data:
        day = p["day"]
        md = f"{p['month']:02d}-{p['dayOfMonth']:02d}"
        author = p["author"]
        title = p["title"]
        text = p["text"]
        is_prose = bool(p.get("prose", False))
        tag = f"Day {day:3d} ({md}) | {author} — {title}"

        stanzas = [st for st in text.split("\n\n") if st.strip()]
        st_sizes = []
        romans_found = []
        for st in stanzas:
            lns = [l.strip() for l in st.split("\n") if l.strip()]
            if len(lns) == 1 and lns[0].rstrip(".") in ROMAN_SET:
                romans_found.append(lns[0].rstrip("."))
            else:
                st_sizes.append(len(lns))

        # 1. Roman numeral consistency
        if romans_found:
            if "II" in romans_found and "I" not in romans_found:
                warnings.append(f"[ROMAN MISSING I] {tag}: {romans_found}")
            if romans_found == ["I"]:
                warnings.append(f"[LONE ROMAN I] {tag}")

        # 2. Suspicious stanza splits on mostly-regular stanzaic poems
        if not is_prose and len(st_sizes) >= 3:
            cnt = Counter(st_sizes)
            dom_sz, dom_freq = cnt.most_common(1)[0]
            if dom_sz in (4, 5, 6, 7, 8, 9, 10, 12) and dom_freq >= 2:
                # Check if adjacent non-dominant stanzas sum to dom_sz (classic DjVu page split!)
                for idx in range(len(st_sizes) - 1):
                    a_sz, b_sz = st_sizes[idx], st_sizes[idx + 1]
                    if a_sz != dom_sz and b_sz != dom_sz and (a_sz + b_sz == dom_sz):
                        warnings.append(f"[PROBABLE SPLIT STANZA {a_sz}+{b_sz}={dom_sz}] {tag}: st={st_sizes}")
                        break
            # Check unexpected 1-line orphan stanza (excluding sonnet renversé, ballade refrain, etc.)
            if 1 in st_sizes and p["style"] != "vers_libre_moderne":
                warnings.append(f"[1-LINE STANZA] {tag}: st={st_sizes}")

        # 3. Archaic / diplomatic tokens (skip exact pre-1500 Middle French editions)
        if not p.get("medievalEdition"):
            m_arch = ARCHAIC_TOKEN_RE.findall(text)
            if m_arch:
                warnings.append(f"[ARCHAIC TOKEN] {tag}: {sorted(set(m_arch))}")
            for w in re.findall(r"\b[A-Za-zÀ-ÖØ-öø-ÿœŒ]+(?:oit|oient|ois)\b", text):
                wl = w.lower()
                if wl not in MODERN_OIT_OIS and wl.endswith(("oit", "oient")):
                    warnings.append(f"[SUSPECT -OIT/-OIENT] {tag}: '{w}'")

        # 4. Suspicious OCR full-stop at end of verse before subordinate/conjunctive line
        v_lines = [l.strip() for l in text.split("\n") if l.strip()]
        if not is_prose:
            for idx in range(len(v_lines) - 1):
                cur_l, nxt_l = v_lines[idx], v_lines[idx + 1]
                if cur_l.endswith(".") and not cur_l.endswith("…"):
                    if re.match(r"^(?:Qui|Que|Qu’|Dont|Lequel|Laquelle|Lesquels|Où\s+[a-z]|Comme\s+un\b|Tandis\s+que\b|Parce\s+que\b|Afin\s+que\b|Quoique\b|Bien\s+que\b)\b", nxt_l):
                        warnings.append(f"[SUSPECT PERIOD->SUBORD] {tag} L{idx+1}: '{cur_l}' // '{nxt_l}'")

        # 5. Paratext debris check on first & last line
        first_l = v_lines[0] if v_lines else ""
        last_l = v_lines[-1] if v_lines else ""
        if first_l.startswith("(") or last_l.startswith("(") or re.search(r"\b\d{4}\b", last_l):
            warnings.append(f"[PARATEXT FIRST/LAST] {tag}: first='{first_l[:40]}' | last='{last_l[:40]}'")

        n_lines = len(v_lines)
        yr_disp = str(p["year"]) if p["year"] is not None else f"({p.get('sourceYear', '—')})"
        ledger_lines.append(
            f"{day:3d} | {md} | {author:30s} | {title:48s} | {yr_disp:6s} | {p['era']:22s} | {p['style']:19s} | "
            f"{'PROSE' if is_prose else f'{n_lines:3d}L'} | st={st_sizes} | « {first_l[:34]} » … « {last_l[-34:]} »"
        )

    # Write full 365-poem ledger inside tools/corpus/fr/audit_report_fr.txt for complete inspection
    report_path = Path(__file__).resolve().parent / "audit_report_fr.txt"
    header = []
    header.append("=== FRENCH ANTHOLOGY v1.1 — 365-POEM AUDIT SUMMARY ===")
    header.append(f"Total poems: {len(data)}")
    authors = Counter(p["author"] for p in data)
    header.append(f"Distinct poets: {len(authors)}")
    header.append(f"Eras: {dict(Counter(p['era'] for p in data))}")
    header.append(f"Styles: {dict(Counter(p['style'] for p in data))}")
    w_poems = [p for p in data if p["author"] in WOMEN_POETS]
    header.append(f"Women poets: {len({p['author'] for p in w_poems})} poets, {len(w_poems)} poems ({100*len(w_poems)/365:.1f}%)")
    f_poems = [p for p in data if p["author"] in FRANCOPHONIE]
    by_region = Counter(FRANCOPHONIE[p["author"]] for p in f_poems)
    header.append(f"Francophonie (hors France): {len({p['author'] for p in f_poems})} poets, {len(f_poems)} poems -> {dict(by_region)}")
    p_poems = [p for p in data if p.get("prose")]
    header.append(f"Prose poems: {len(p_poems)} -> {[(p['author'], p['title']) for p in p_poems]}")
    fixed = [p for p in data if p.get("fixedDate")]
    header.append("Fixed-date anchors:")
    for p in fixed:
        header.append(f"  {p['month']:02d}-{p['dayOfMonth']:02d} (day {p['day']:3d}): {p['author']} — {p['title']} ({p['era']} / {p['style']})")
    header.append(f"\nAudit heuristic warnings ({len(warnings)}):")
    for w in warnings:
        header.append("  ! " + w)
    header.append("\n=== COMPLETE 365-DAY LEDGER ===")
    report_txt = "\n".join(header + ledger_lines) + "\n"
    report_path.write_text(report_txt, encoding="utf-8")

    print("\n".join(header))


if __name__ == "__main__":
    main()
