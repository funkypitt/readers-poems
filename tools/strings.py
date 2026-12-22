#!/usr/bin/env python3
"""Generates app/src/main/res/values*/strings.xml for the six Reader's languages."""
from pathlib import Path
from xml.sax.saxutils import escape

LANGS = ["en", "fr", "de", "es", "pt", "ru"]

S = {
    "app_title": ["poems", "poèmes", "Gedichte", "poemas", "poemas", "стихи"],
    "action_ok": ["ok", "ok", "ok", "ok", "ok", "ок"],
    "action_cancel": ["cancel", "annuler", "abbrechen", "cancelar", "cancelar", "отмена"],
    "settings": ["settings", "réglages", "Einstellungen", "ajustes", "definições", "настройки"],
    "today": ["today", "aujourd’hui", "heute", "hoy", "hoje", "сегодня"],
    "yesterday": ["yesterday", "hier", "gestern", "ayer", "ontem", "вчера"],
    "pair": ["%1$s · %2$s", "%1$s · %2$s", "%1$s · %2$s", "%1$s · %2$s", "%1$s · %2$s", "%1$s · %2$s"],
    "previous_days": ["previous days", "jours précédents", "vergangene Tage", "días anteriores", "dias anteriores", "прошедшие дни"],
    "share_text": ["share text", "partager le texte", "Text teilen", "compartir el texto", "partilhar o texto", "поделиться текстом"],
    "share_pdf": ["share as PDF", "partager en PDF", "als PDF teilen", "compartir en PDF", "partilhar em PDF", "поделиться PDF"],
    "previous_day": ["previous day", "jour précédent", "voriger Tag", "día anterior", "dia anterior", "предыдущий день"],
    "next_day": ["next day", "jour suivant", "nächster Tag", "día siguiente", "dia seguinte", "следующий день"],
    "poem_language": ["poem languages", "langues des poèmes", "Sprachen der Gedichte", "idiomas de los poemas", "idiomas dos poemas", "языки стихов"],
    "colours": ["colours", "couleurs", "Farben", "colores", "cores", "цвета"],
    "font": ["font", "police", "Schrift", "fuente", "tipo de letra", "шрифт"],
    "font_serif": ["serif", "serif", "Serif", "serif", "serif", "с засечками"],
    "font_sans": ["sans", "sans", "Sans", "sans", "sans", "без засечек"],
    "font_mono": ["mono", "mono", "Mono", "mono", "mono", "моноширинный"],
    "text_size": ["text size", "taille du texte", "Schriftgröße", "tamaño del texto", "tamanho do texto", "размер текста"],
    "size_small": ["small", "petit", "klein", "pequeño", "pequeno", "мелкий"],
    "size_medium": ["medium", "moyen", "mittel", "mediano", "médio", "средний"],
    "size_large": ["large", "grand", "groß", "grande", "grande", "крупный"],
    "widget_name": ["poem of the day", "poème du jour", "Gedicht des Tages", "poema del día", "poema do dia", "стихотворение дня"],
    "widget_desc": [
        "Today’s poem title and author",
        "Le titre et l’auteur du poème du jour",
        "Titel und Autor des Gedichts des Tages",
        "El título y el autor del poema del día",
        "O título e o autor do poema do dia",
        "Название и автор стихотворения дня",
    ],
    "about_line": [
        "One public-domain poem each day of the year (poems first published by 1930; Dickinson 1890–96, Wilfred Owen 1920) · Literata font (SIL OFL)",
        "Un poème du domaine public chaque jour de l’année (poèmes parus au plus tard en 1930 ; Dickinson 1890–96, Wilfred Owen 1920) · police Literata (SIL OFL)",
        "Jeden Tag im Jahr ein gemeinfreies Gedicht (bis 1930 erschienene Gedichte; Dickinson 1890–96, Wilfred Owen 1920) · Schrift Literata (SIL OFL)",
        "Un poema de dominio público cada día del año (poemas publicados hasta 1930; Dickinson 1890–96, Wilfred Owen 1920) · fuente Literata (SIL OFL)",
        "Um poema em domínio público em cada dia do ano (poemas publicados até 1930; Dickinson 1890–96, Wilfred Owen 1920) · fonte Literata (SIL OFL)",
        "Одно стихотворение из общественного достояния на каждый день года (стихи, опубликованные до 1930 г.; Дикинсон 1890–96, Уилфред Оуэн 1920) · шрифт Literata (SIL OFL)",
    ],
    "change_theme": ["change theme", "changer de thème", "Design wechseln", "cambiar de tema", "mudar de tema", "сменить тему"],
    # Shared Reader's colour theme names (+ book-paper default)
    "theme_paper": ["paper", "papier", "Papier", "papel", "papel", "бумага"],
    "theme_dark": ["white on black", "blanc sur noir", "weiß auf schwarz", "blanco sobre negro", "branco sobre preto", "белый на чёрном"],
    "theme_light": ["black on white", "noir sur blanc", "schwarz auf weiß", "negro sobre blanco", "preto sobre branco", "чёрный на белом"],
    "theme_system": ["as the phone", "comme le téléphone", "wie das Telefon", "como el teléfono", "como o telefone", "как в телефоне"],
    "theme_lavande": ["lavender", "lavande", "Lavendel", "lavanda", "lavanda", "лаванда"],
    "theme_sauge": ["sage", "sauge", "Salbei", "salvia", "sálvia", "шалфей"],
    "theme_nordique": ["nordic", "nordique", "nordisch", "nórdico", "nórdico", "северный"],
    "theme_terracotta": ["terracotta", "terracotta", "Terrakotta", "terracota", "terracota", "терракота"],
    "theme_coquette": ["coquette", "coquette", "kokett", "coqueta", "coquete", "кокетка"],
    "theme_militante": ["militant", "militante", "militant", "militante", "militante", "боевой"],
    "theme_torride": ["torrid", "torride", "glühend", "tórrido", "tórrido", "знойный"],
    "theme_nature": ["nature", "nature", "Natur", "naturaleza", "natureza", "природа"],
}


def main():
    res = Path(__file__).resolve().parent.parent / "app" / "src" / "main" / "res"
    for i, lg in enumerate(LANGS):
        folder = res / ("values" if lg == "en" else f"values-{lg}")
        folder.mkdir(parents=True, exist_ok=True)
        lines = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
        if lg == "en":
            lines.append('    <string name="app_name" translatable="false">Reader\u2019s Poems</string>')
        for key, vals in S.items():
            val = escape(vals[i]).replace("'", "\\'")
            lines.append(f'    <string name="{key}">{val}</string>')
        lines.append("</resources>\n")
        (folder / "strings.xml").write_text("\n".join(lines), encoding="utf-8")
    print("Generated strings.xml for:", ", ".join(LANGS))


if __name__ == "__main__":
    main()
