import Foundation

private func currentUiLangIndex() -> Int {
    let preferred = (Bundle.main.preferredLocalizations.first ?? Locale.current.identifier).lowercased()
    if preferred.hasPrefix("fr") { return 1 }
    if preferred.hasPrefix("de") { return 2 }
    if preferred.hasPrefix("es") { return 3 }
    if preferred.hasPrefix("pt") { return 4 }
    if preferred.hasPrefix("ru") { return 5 }
    return 0
}

private let table: [String: [String]] = [
    "settings": ["settings", "réglages", "Einstellungen", "ajustes", "definições", "настройки"],
    "today": ["today", "aujourd’hui", "heute", "hoy", "hoje", "сегодня"],
    "yesterday": ["yesterday", "hier", "gestern", "ayer", "ontem", "вчера"],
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
    "about_line": [
        "One public-domain poem each day of the year (poems first published by 1930; Dickinson 1890–96, Wilfred Owen 1920) · Literata font (SIL OFL)",
        "Un poème du domaine public chaque jour de l’année (poèmes parus au plus tard en 1930 ; Dickinson 1890–96, Wilfred Owen 1920) · police Literata (SIL OFL)",
        "Jeden Tag im Jahr ein gemeinfreies Gedicht (bis 1930 erschienene Gedichte; Dickinson 1890–96, Wilfred Owen 1920) · Schrift Literata (SIL OFL)",
        "Un poema de dominio público cada día del año (poemas publicados hasta 1930; Dickinson 1890–96, Wilfred Owen 1920) · fuente Literata (SIL OFL)",
        "Um poema em domínio público em cada dia do ano (poemas publicados até 1930; Dickinson 1890–96, Wilfred Owen 1920) · fonte Literata (SIL OFL)",
        "Одно стихотворение из общественного достояния на каждый день года (стихи, опубликованные до 1930 г.; Дикинсон 1890–96, Уилфред Оуэн 1920) · шрифт Literata (SIL OFL)",
    ],
    "change_theme": ["change theme", "changer de thème", "Design wechseln", "cambiar de tema", "mudar de tema", "сменить тему"],
    "theme_PAPER": ["paper", "papier", "Papier", "papel", "papel", "бумага"],
    "theme_DARK": ["white on black", "blanc sur noir", "weiß auf schwarz", "blanco sobre negro", "branco sobre preto", "белый на чёрном"],
    "theme_LIGHT": ["black on white", "noir sur blanc", "schwarz auf weiß", "negro sobre blanco", "preto sobre branco", "чёрный на белом"],
    "theme_LAVANDE": ["lavender", "lavande", "Lavendel", "lavanda", "lavanda", "лаванда"],
    "theme_SAUGE": ["sage", "sauge", "Salbei", "salvia", "sálvia", "шалфей"],
    "theme_NORDIQUE": ["nordic", "nordique", "nordisch", "nórdico", "nórdico", "северный"],
    "theme_TERRACOTTA": ["terracotta", "terracotta", "Terrakotta", "terracota", "terracota", "терракота"],
    "theme_COQUETTE": ["coquette", "coquette", "kokett", "coqueta", "coquete", "кокетка"],
    "theme_MILITANTE": ["militant", "militante", "militant", "militante", "militante", "боевой"],
    "theme_TORRIDE": ["torrid", "torride", "glühend", "tórrido", "tórrido", "знойный"],
    "theme_NATURE": ["nature", "nature", "Natur", "naturaleza", "natureza", "природа"],
]

func L(_ key: String) -> String {
    guard let row = table[key] else { return key }
    let idx = currentUiLangIndex()
    return idx < row.count ? row[idx] : row[0]
}
