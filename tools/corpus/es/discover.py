#!/usr/bin/env python3
"""Polite discovery of Spanish Wikisource collection links and remaining author pages."""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools")
from wikisource_helper import ws_links, ws_search

OUT_PATH = Path(__file__).resolve().parent / "discovered_links.json"


def safe_links(page: str) -> list[str]:
    for attempt in range(8):
        try:
            res = ws_links("es", page)
            return res
        except Exception as e:
            if "429" in str(e) or "Too Many" in str(e) or "timed out" in str(e):
                wait = 5 * (attempt + 1)
                print(f"  [429 on {page}] sleeping {wait}s...", flush=True)
                time.sleep(wait)
            else:
                print(f"  [err on {page}] {e}", flush=True)
                return []
    return []


def safe_search(q: str, limit: int = 8) -> list[str]:
    for attempt in range(8):
        try:
            return ws_search("es", q, limit=limit)
        except Exception as e:
            if "429" in str(e) or "Too Many" in str(e) or "timed out" in str(e):
                time.sleep(5 * (attempt + 1))
            else:
                return []
    return []


PAGES_TO_LIST = [
    # Collections
    "El romancero viejo",
    "Rimas (Lope de Vega)",
    "Rimas sacras",
    "Fábulas literarias",
    "Fábulas literarias (1782)",
    "Fábulas de Samaniego",
    "Rimas (Bécquer, 1885)",
    "Rimas (Bécquer, 1925)",
    "En las orillas del Sar",
    "Gritos del combate",
    "Ismaelillo",
    "Versos sencillos",
    "Flores del destierro",
    "Azul...",
    "Prosas profanas y otros poemas",
    "Cantos de vida y esperanza",
    "El canto errante",
    "Ritos",
    "Soledades. Galerías. Otros poemas",
    "Campos de Castilla",
    "Nuevas canciones",
    "Poesías completas (Machado)",
    "Libro de poemas",
    "Canciones",
    "Primeras canciones",
    "Romancero gitano",
    "Los heraldos negros (1918)",
    "Trilce",
    "De Fuerteventura a París",
    "El pasajero",
    # Extra canonical authors whose Autor: name might differ
    "Autor:Íñigo López de Mendoza",
    "Autor:Gutierre de Cetina",
    "Autor:Juan de Arguijo",
    "Autor:Lupercio Leonardo de Argensola",
    "Autor:Bartolomé Leonardo de Argensola",
    "Autor:Andrés Fernández de Andrada",
    "Autor:Julián del Casal",
    "Autor:Salvador Rueda",
    "Autor:José Santos Chocano",
    "Autor:Guillermo Valencia",
    "Autor:José María Eguren",
    # Full cached authors too
    "Autor:Jorge Manrique",
    "Autor:Juan del Encina",
    "Autor:Gil Vicente",
    "Autor:Juan Boscán",
    "Autor:Garcilaso de la Vega",
    "Autor:Cristóbal de Castillejo",
    "Autor:Fray Luis de León",
    "Autor:Juan de la Cruz",
    "Autor:Santa Teresa de Jesús",
    "Autor:Fernando de Herrera",
    "Autor:Baltasar del Alcázar",
    "Autor:Lope de Vega",
    "Autor:Luis de Góngora",
    "Autor:Francisco de Quevedo",
    "Autor:Tirso de Molina",
    "Autor:Pedro Calderón de la Barca",
    "Autor:Sor Juana Inés de la Cruz",
    "Autor:Esteban Manuel de Villegas",
    "Autor:Rodrigo Caro",
    "Autor:Francisco de Rioja",
    "Autor:Juan Meléndez Valdés",
    "Autor:Tomás de Iriarte",
    "Autor:Félix María Samaniego",
    "Autor:José Cadalso",
    "Autor:Manuel José Quintana",
    "Autor:Andrés Bello",
    "Autor:José María Heredia",
    "Autor:José de Espronceda",
    "Autor:Carolina Coronado",
    "Autor:Gertrudis Gómez de Avellaneda",
    "Autor:José Zorrilla",
    "Autor:Duque de Rivas",
    "Autor:Alberto Lista",
    "Autor:Gustavo Adolfo Bécquer",
    "Autor:Rosalía de Castro",
    "Autor:Ramón de Campoamor",
    "Autor:Gaspar Núñez de Arce",
    "Autor:José Hernández",
    "Autor:Rafael Pombo",
    "Autor:Jorge Isaacs",
    "Autor:José Mármol",
    "Autor:Olegario Víctor Andrade",
    "Autor:Salvador Díaz Mirón",
    "Autor:Manuel Acuña",
    "Autor:José Martí",
    "Autor:Manuel Gutiérrez Nájera",
    "Autor:José Asunción Silva",
    "Autor:Rubén Darío",
    "Autor:Amado Nervo",
    "Autor:Delmira Agustini",
    "Autor:Julio Herrera y Reissig",
    "Autor:Leopoldo Lugones",
    "Autor:Ramón López Velarde",
    "Autor:Julio Flórez",
    "Autor:Almafuerte",
    "Autor:Evaristo Carriego",
    "Autor:Medardo Ángel Silva",
    "Autor:Miguel de Unamuno",
    "Autor:Antonio Machado",
    "Autor:Ramón del Valle-Inclán",
    "Autor:Alfonsina Storni",
    "Autor:César Vallejo",
    "Autor:Federico García Lorca",
]


def main():
    out = {}
    for p in PAGES_TO_LIST:
        lks = safe_links(p)
        out[p] = lks
        print(f"{p}: {len(lks)} links", flush=True)
        time.sleep(0.25)

    # Search for a few specific famous poems whose page titles we want to be sure of
    searches = [
        "Ojos claros, serenos Cetina",
        "Serranilla de la Finojosa",
        "Epístola moral a Fabio",
        "Nocturno José Asunción Silva",
        "Una noche toda llena de perfumes",
        "Sonatina Rubén Darío",
        "Lo fatal Rubén Darío",
        "La suave Patria",
        "Blasón José Santos Chocano",
        "Tú me quieres blanca Alfonsina Storni",
        "Peso ancestral Alfonsina Storni",
        "Hombre pequeñito Alfonsina Storni",
        "Prosas profanas",
        "Rosario de sonetos líricos Unamuno",
        "Simbólicas Eguren",
    ]
    out["__searches__"] = {}
    for q in searches:
        sr = safe_search(q, limit=6)
        out["__searches__"][q] = sr
        print(f"search [{q}] -> {sr}", flush=True)
        time.sleep(0.35)

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
