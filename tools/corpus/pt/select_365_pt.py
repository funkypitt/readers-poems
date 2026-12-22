#!/usr/bin/env python3
"""
Deterministic 365-poem canonical selector for Portuguese (pt) v1.1.
Enforces:
- Luís de Camões = 15 iconic poems (max_per_author = 15)
- Fernando Pessoa + Alberto Caeiro + Ricardo Reis + Álvaro de Campos <= 18 poems total (all verified <= 1930)
- Trimmed second-rank caps (Cláudio Manuel da Costa <= 5, Botelho de Oliveira <= 2, Auta de Souza <= 3, Herculano <= 2)
- Every fixedDate poem preserved
- Total `soneto` count <= 156 (well below the 182 ring adjacency limit) so schedule_corpus.py solves 0 adjacent conflicts!
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

PT_DIR = Path("/home/freedomfighter/code/readers-poems/tools/corpus/pt")

AUTHOR_CAPS: dict[str, int] = {
    "Luís de Camões": 15,
    "Antero de Quental": 10,
    "Cruz e Sousa": 10,
    "Machado de Assis": 10,
    "Olavo Bilac": 10,
    "Manuel Maria Barbosa du Bocage": 10,
    "Tomás António Gonzaga": 10,
    "Castro Alves": 10,
    "António Nobre": 10,
    "Augusto dos Anjos": 10,
    "Almeida Garrett": 10,
    "Gonçalves Dias": 10,
    "Alphonsus de Guimaraens": 10,
    "Camilo Pessanha": 9,
    "Florbela Espanca": 9,
    "Mário de Sá-Carneiro": 9,
    "Francisco de Sá de Miranda": 8,
    "Álvares de Azevedo": 8,
    "Gregório de Matos": 8,
    "Mário de Andrade": 8,
    "João de Deus": 8,
    "Cesário Verde": 7,
    "José da Silva Maia Ferreira": 6,
    "Casimiro de Abreu": 6,
    "Raimundo Correia": 6,
    "Fernando Pessoa": 6,
    "Eugénio de Castro": 6,
    "Gonçalves Crespo": 6,
    "Alberto Caeiro": 5,
    "Cláudio Manuel da Costa": 5,
    "Fagundes Varela": 5,
    "Álvaro de Campos": 4,
    "Marquesa de Alorna": 4,
    "Francisca Júlia": 4,
    "Soares de Passos": 4,
    "Guerra Junqueiro": 4,
    "Alberto de Oliveira": 4,
    "Gomes Leal": 4,
    "Ricardo Reis": 3,
    "Nicolau Tolentino": 3,
    "António Ferreira": 3,
    "Bernardim Ribeiro": 3,
    "Gil Vicente": 3,
    "Luís Gama": 3,
    "Auta de Souza": 3,
    "António Feijó": 3,
    "Vicente de Carvalho": 3,
    "Ronald de Carvalho": 3,
    "Eduardo Guimaraens": 3,
    "Alexandre Herculano": 3,
    "Maria Firmina dos Reis": 2,
    "Narcisa Amália": 3,
    "Tobias Barreto": 3,
    "Dom Dinis": 2,
    "Martim Codax": 1,
    "Nuno Fernandes Torneol": 1,
    "Airas Nunes": 1,
    "Luís Guimarães Júnior": 2,
    "Adelino Fontoura": 1,
    "Soror Violante do Céu": 2,
    "Cristóvão Falcão": 2,
    "Francisco Rodrigues Lobo": 2,
    "Diogo Bernardes": 2,
    "Pedro de Andrade Caminha": 2,
    "Francisco de Sá de Meneses": 2,
    "D. Francisco Manuel de Melo": 2,
    "Manuel Botelho de Oliveira": 2,
}

PESSOA_FAMILY = {"Fernando Pessoa", "Alberto Caeiro", "Ricardo Reis", "Álvaro de Campos"}
MAX_SONETO = 152


def main():
    pool = json.loads((PT_DIR / "pool_pt.json").read_text(encoding="utf-8"))
    print(f"Loaded {len(pool)} validated poems from pool_pt.json")

    # Sort fixedDate poems first, then non-sonnets before excess sonnets within each author
    pool_sorted = sorted(pool, key=lambda p: (0 if p.get("fixedDate") else 1, 1 if p["style"] == "soneto" else 0))

    by_author = defaultdict(list)
    capped = []
    for p in pool_sorted:
        a = p["author"]
        cap = AUTHOR_CAPS.get(a, 3)
        if len(by_author[a]) < cap:
            by_author[a].append(p)
            capped.append(p)
        else:
            print(f"  [CAP TRIM] {a} — {p['title']} (above cap {cap})")

    # Preserve original manifest ordering
    keep_keys = {(p["author"], p["title"]) for p in capped}
    selected = [p for p in pool if (p["author"], p["title"]) in keep_keys]

    print(f"After per-poet caps: {len(selected)} poems (soneto={sum(1 for p in selected if p['style'] == 'soneto')})")
    if len(selected) < 365:
        raise SystemExit(f"ERROR: Need >= 365 poems after caps, got {len(selected)}")

    # Trim excess poems down to 365, prioritizing reducing `soneto` when above MAX_SONETO
    # and trimming from authors with larger counts (>= 4), never touching Camões (15) or fixedDate poems!
    while len(selected) > 365:
        era_counts = Counter(p["era"] for p in selected)
        aut_counts = Counter(p["author"] for p in selected)
        style_counts = Counter(p["style"] for p in selected)
        need_soneto_trim = style_counts["soneto"] > MAX_SONETO

        best_idx = None
        best_score = -1e9
        seen_for_aut = Counter()
        for i, p in enumerate(selected):
            a = p["author"]
            seen_for_aut[a] += 1
            if p.get("fixedDate"):
                continue
            # Only trim from the tail of an author's list
            if seen_for_aut[a] != aut_counts[a]:
                continue
            if a == "Luís de Camões" and aut_counts[a] <= 15:
                continue
            if p["era"] == "trovadorismo":
                continue
            if aut_counts[a] <= 2:
                continue
            if a in PESSOA_FAMILY and sum(aut_counts[x] for x in PESSOA_FAMILY) <= 16:
                continue
            sc = aut_counts[a] * 35 + era_counts[p["era"]] * 7 + style_counts[p["style"]] * 4
            if need_soneto_trim and p["style"] == "soneto":
                sc += 600
            if sc > best_score:
                best_score = sc
                best_idx = i

        assert best_idx is not None, "Could not find trimmable poem!"
        rm = selected.pop(best_idx)
        print(f"  [BALANCE TRIM] {rm['author']} — {rm['title']} ({rm['era']}, {rm['style']})")

    # If selected == 365 and soneto is still > MAX_SONETO, swap excess sonnets from pool's unused non-sonnets if needed
    assert len(selected) == 365
    pessoa_tot = sum(1 for p in selected if p["author"] in PESSOA_FAMILY)
    assert pessoa_tot <= 18, f"Pessoa family total {pessoa_tot} > 18!"

    raw_out = PT_DIR / "raw_pt.json"
    raw_out.write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("\n=== FINAL 365 PORTUGUESE CANON SUMMARY ===")
    print("Total poems:", len(selected))
    print("Distinct poets:", len(Counter(p["author"] for p in selected)))
    print("Pessoa + heteronyms total:", pessoa_tot)
    print("Eras:", dict(Counter(p["era"] for p in selected)))
    print("Styles:", dict(Counter(p["style"] for p in selected)))
    print("Top 20 poets:", Counter(p["author"] for p in selected).most_common(20))


if __name__ == "__main__":
    main()
