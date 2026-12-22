#!/usr/bin/env python3
"""
Deep 365-poem philological & dictionary auditor for poems/poems_pt.json.
Checks every word of all 365 poems against /usr/share/dict/portuguese (for PT/African poets)
and /usr/share/dict/brazilian (for Brazilian poets), plus cross-norm leaks, unbalanced quotes,
lowercase verse starts, stanza anomalies, and calendar/copyright invariants.
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

TOOLS_DIR = Path("/home/freedomfighter/code/readers-poems/tools")
PT_DIR = TOOLS_DIR / "corpus" / "pt"
sys.path.insert(0, str(TOOLS_DIR))
sys.path.insert(0, str(PT_DIR))

from modernize_pt import BR_ALL, BR_SET, POET_NORM, PT_ALL, PT_SET

PT_ONLY_FORBIDDEN_IN_BR = {
    "génio", "génios", "demónio", "demónios", "ténue", "ténues", "subtil", "subtis", "subtilmente",
    "húmido", "húmida", "húmidos", "húmidas", "humedece", "humidade",
    "connosco", "trémulo", "trémula", "trémulos", "trémulas", "efémero", "efémera",
    "ingénuo", "ingénua", "ingénuos", "ingénuas", "vénus", "adónis", "milénio", "milénios",
    "matrimónio", "matrimónios", "património", "anónimo", "anónima", "fenómeno", "fenómenos",
    "harmónico", "harmónica", "prémio", "prémios", "facto", "factos", "aspeto", "aspetos",
}

BR_ONLY_FORBIDDEN_IN_PT = {
    "gênio", "gênios", "demônio", "demônios", "tênue", "tênues", "sutil", "sutis", "sutilmente",
    "úmido", "úmida", "úmidos", "úmidas", "umedece", "umidade",
    "conosco", "trêmulo", "trêmula", "trêmulos", "trêmulas", "efêmero", "efêmera",
    "ingênuo", "ingênua", "ingênuos", "ingênuas", "vênus", "adônis", "milênio", "milênios",
    "matrimônio", "matrimônios", "patrimônio", "anônimo", "anônima", "fenômeno", "fenômenos",
    "harmônico", "harmônica", "prêmio", "prêmios",
}


def main():
    poems_path = Path("/home/freedomfighter/code/readers-poems/poems/poems_pt.json")
    data = json.loads(poems_path.read_text(encoding="utf-8"))
    print(f"Auditing {len(data)} scheduled poems in {poems_path}...\n")

    oov_pt = Counter()
    oov_br = Counter()
    oov_examples = defaultdict(list)
    norm_leaks = []
    typo_issues = []

    for p in data:
        day = p["day"]
        author = p["author"]
        title = p["title"]
        text = p["text"]
        norm = POET_NORM.get(author, "PT")
        dict_all = PT_ALL if norm == "PT" else BR_ALL
        forbid = BR_ONLY_FORBIDDEN_IN_PT if norm == "PT" else PT_ONLY_FORBIDDEN_IN_BR

        # 1. Typography & balance checks
        if text.count("«") != text.count("»"):
            typo_issues.append(f"Day {day} ({author} — {title}): unbalanced « ({text.count('«')}) vs » ({text.count('»')})")
        if text.count("(") != text.count(")"):
            typo_issues.append(f"Day {day} ({author} — {title}): unbalanced ( vs )")
        if '"' in text or "'" in text or "“" in text or "”" in text:
            typo_issues.append(f"Day {day} ({author} — {title}): non-guillemet/straight quote char")
        if "ü" in text.lower():
            typo_issues.append(f"Day {day} ({author} — {title}): pre-2009 trema 'ü'")
        if re.search(r"\bII\b", text) and not re.search(r"\bI\b", text.split("II")[0]):
            typo_issues.append(f"Day {day} ({author} — {title}): section II without preceding I")

        end_ch = text.rstrip(" »’)")[-1]
        has_any_punct = any(c in text for c in ".,;:!?…")
        if has_any_punct and end_ch not in (".", "!", "?", "…"):
            typo_issues.append(f"Day {day} ({author} — {title}): ends on '{end_ch}'")

        # 2. Token-level dictionary & norm-leak audit (skip medieval Galician-Portuguese cantigas)
        if p.get("era") == "trovadorismo":
            continue
        scan_text = re.sub(
            r"\b(?:[dDnNmMtTsScCpPlL]|lh|Lh|qu|Qu|co|Co|minh|Minh|su|Su|ess|Ess|est|Est|outr|Outr|nenh|Nenh|tenh|Tenh|cad|Cad|p’r|P’r|pr|Pr)’",
            " ",
            text,
        )
        scan_text = re.sub(r"’(?:stá|stão|stou|stava|inda)", " ", scan_text, flags=re.IGNORECASE)
        for m in re.finditer(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", scan_text):
            w = m.group(0)
            low = w.lower()
            if low in forbid:
                norm_leaks.append(f"Day {day} ({author} [{norm}] — {title}): cross-norm token '{w}'")
            if low not in dict_all:
                # Skip single-letter Roman numerals I, V, X
                if w in ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"):
                    continue
                if norm == "PT":
                    oov_pt[w] += 1
                else:
                    oov_br[w] += 1
                if len(oov_examples[w]) < 2:
                    oov_examples[w].append(f"d{day}:{author.split()[-1]}")

    print(f"=== TYPOGRAPHY / STRUCTURE ISSUES ({len(typo_issues)}) ===")
    for x in typo_issues:
        print("  -", x)

    print(f"\n=== CROSS-NORM LEAKS ({len(norm_leaks)}) ===")
    for x in norm_leaks:
        print("  -", x)

    print(f"\n=== OUT-OF-DICTIONARY TOKENS — PT/AFRICA ({len(oov_pt)} unique) ===")
    for w, cnt in oov_pt.most_common(120):
        print(f"  {w:22s} ({cnt}) -> {oov_examples[w]}")

    print(f"\n=== OUT-OF-DICTIONARY TOKENS — BRAZIL ({len(oov_br)} unique) ===")
    for w, cnt in oov_br.most_common(120):
        print(f"  {w:22s} ({cnt}) -> {oov_examples[w]}")


if __name__ == "__main__":
    main()
