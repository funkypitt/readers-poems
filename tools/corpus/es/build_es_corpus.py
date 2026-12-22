#!/usr/bin/env python3
"""
Master builder for the 365-poem Spanish public-domain anthology (Reader's Poems v1.1.0).
Enforces docs/CORPUS_RULES.md, fixes all 30 blocking poems and every systemic/text/metadata
defect documented in docs/audit-2026-12-22/review_es.md, and outputs tools/corpus/es/raw_es.json.
"""

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

CUR_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CUR_DIR))
sys.path.insert(0, "/home/freedomfighter/code/readers-poems/tools")

from parse_gutenberg_es import parse_65880, extract_from_41810
from ws_batch_es import batch_fetch_poems
from spanish_fixes import VERBATIM_CURATED_TEXTS, WITNESSED_READINGS, polish_spanish_poem


# Author registry: name -> (birth, death, default_era, country, is_woman)
AUTHORS: dict[str, tuple[int | None, int | None, str, str, bool]] = {
    # 1. Edad Media y Renacimiento
    "Anónimo (Romancero viejo)": (None, None, "edad_media_renacimiento", "España", False),
    "Marqués de Santillana": (1398, 1458, "edad_media_renacimiento", "España", False),
    "Jorge Manrique": (1440, 1479, "edad_media_renacimiento", "España", False),
    "Comendador Escrivá": (1460, 1520, "edad_media_renacimiento", "España", False),
    "Gil Vicente": (1465, 1536, "edad_media_renacimiento", "Portugal / España", False),
    "Juan del Encina": (1468, 1529, "edad_media_renacimiento", "España", False),
    "Juan Boscán": (1492, 1542, "edad_media_renacimiento", "España", False),
    "Garcilaso de la Vega": (1501, 1536, "edad_media_renacimiento", "España", False),
    "Santa Teresa de Jesús": (1515, 1582, "edad_media_renacimiento", "España", True),
    "Hernando de Acuña": (1518, 1580, "edad_media_renacimiento", "España", False),
    "Gutierre de Cetina": (1520, 1557, "edad_media_renacimiento", "España", False),
    "Fray Luis de León": (1527, 1591, "edad_media_renacimiento", "España", False),
    "Baltasar del Alcázar": (1530, 1606, "edad_media_renacimiento", "España", False),
    "Fernando de Herrera": (1534, 1597, "edad_media_renacimiento", "España", False),
    "Francisco de la Torre": (1534, 1594, "edad_media_renacimiento", "España", False),
    "San Juan de la Cruz": (1542, 1591, "edad_media_renacimiento", "España", False),

    # 2. Siglo de Oro
    "Anónimo": (None, None, "siglo_de_oro", "España", False),
    "Miguel de Cervantes": (1547, 1616, "siglo_de_oro", "España", False),
    "Lupercio Leonardo de Argensola": (1559, 1613, "siglo_de_oro", "España", False),
    "Luis de Góngora": (1561, 1627, "siglo_de_oro", "España", False),
    "Bartolomé Leonardo de Argensola": (1562, 1631, "siglo_de_oro", "España", False),
    "Lope de Vega": (1562, 1635, "siglo_de_oro", "España", False),
    "Juan de Arguijo": (1567, 1622, "siglo_de_oro", "España", False),
    "Rodrigo Caro": (1573, 1647, "siglo_de_oro", "España", False),
    "Pedro Espinosa": (1578, 1650, "siglo_de_oro", "España", False),
    "Tirso de Molina": (1579, 1648, "siglo_de_oro", "España", False),
    "Francisco de Quevedo": (1580, 1645, "siglo_de_oro", "España", False),
    "Conde de Villamediana": (1582, 1622, "siglo_de_oro", "España", False),
    "Francisco de Rioja": (1583, 1659, "siglo_de_oro", "España", False),
    "Esteban Manuel de Villegas": (1589, 1669, "siglo_de_oro", "España", False),
    "Pedro Calderón de la Barca": (1600, 1681, "siglo_de_oro", "España", False),
    "Sor Juana Inés de la Cruz": (1648, 1695, "siglo_de_oro", "México", True),

    # 3. Ilustración y Romanticismo
    "José Cadalso": (1741, 1782, "ilustracion_romanticismo", "España", False),
    "Félix María Samaniego": (1745, 1801, "ilustracion_romanticismo", "España", False),
    "Tomás de Iriarte": (1750, 1791, "ilustracion_romanticismo", "España", False),
    "Juan Meléndez Valdés": (1754, 1817, "ilustracion_romanticismo", "España", False),
    "Leandro Fernández de Moratín": (1760, 1828, "ilustracion_romanticismo", "España", False),
    "Manuel María de Arjona": (1771, 1820, "ilustracion_romanticismo", "España", False),
    "Andrés Bello": (1781, 1865, "ilustracion_romanticismo", "Venezuela", False),
    "Duque de Rivas": (1791, 1865, "ilustracion_romanticismo", "España", False),
    "José María Heredia": (1803, 1839, "ilustracion_romanticismo", "Cuba", False),
    "Juan Arolas": (1805, 1849, "ilustracion_romanticismo", "España", False),
    "José de Espronceda": (1808, 1842, "ilustracion_romanticismo", "España", False),
    "Gabriel de la Concepción Valdés (Plácido)": (1809, 1844, "ilustracion_romanticismo", "Cuba", False),
    "Gertrudis Gómez de Avellaneda": (1814, 1873, "ilustracion_romanticismo", "Cuba / España", True),
    "Enrique Gil y Carrasco": (1815, 1846, "ilustracion_romanticismo", "España", False),
    "José Zorrilla": (1817, 1893, "ilustracion_romanticismo", "España", False),
    "Pablo Piferrer": (1818, 1848, "ilustracion_romanticismo", "España", False),
    "Carolina Coronado": (1820, 1911, "ilustracion_romanticismo", "España", True),
    "Dolores Veintimilla": (1829, 1857, "ilustracion_romanticismo", "Ecuador", True),

    # 4. Posromanticismo y Siglo XIX
    "Ramón de Campoamor": (1817, 1901, "posromanticismo_xix", "España", False),
    "José Selgas": (1822, 1882, "posromanticismo_xix", "España", False),
    "Manuel del Palacio": (1831, 1906, "posromanticismo_xix", "España", False),
    "Rafael Pombo": (1833, 1912, "posromanticismo_xix", "Colombia", False),
    "Gaspar Núñez de Arce": (1834, 1903, "posromanticismo_xix", "España", False),
    "Gustavo Adolfo Bécquer": (1836, 1870, "posromanticismo_xix", "España", False),
    "Rosalía de Castro": (1837, 1885, "posromanticismo_xix", "España", True),
    "Olegario Víctor Andrade": (1839, 1882, "posromanticismo_xix", "Argentina", False),
    "Manuel González Prada": (1844, 1918, "posromanticismo_xix", "Perú", False),
    "Manuel Acuña": (1849, 1873, "posromanticismo_xix", "México", False),
    "Salomé Ureña": (1850, 1897, "posromanticismo_xix", "República Dominicana", True),
    "Mercedes Matamoros": (1851, 1906, "posromanticismo_xix", "Cuba", True),
    "Salvador Díaz Mirón": (1853, 1928, "posromanticismo_xix", "México", False),
    "Adela Zamudio": (1854, 1928, "posromanticismo_xix", "Bolivia", True),
    "José María Gabriel y Galán": (1870, 1905, "posromanticismo_xix", "España", False),

    # 5. Modernismo
    "José Martí": (1853, 1895, "modernismo", "Cuba", False),
    "Almafuerte": (1854, 1917, "modernismo", "Argentina", False),
    "Manuel Gutiérrez Nájera": (1859, 1895, "modernismo", "México", False),
    "Julián del Casal": (1863, 1893, "modernismo", "Cuba", False),
    "Luis G. Urbina": (1864, 1934, "modernismo", "México", False),
    "José Asunción Silva": (1865, 1896, "modernismo", "Colombia", False),
    "Rubén Darío": (1867, 1916, "modernismo", "Nicaragua", False),
    "Julio Flórez": (1867, 1923, "modernismo", "Colombia", False),
    "Ricardo Jaimes Freyre": (1868, 1933, "modernismo", "Bolivia", False),
    "Amado Nervo": (1870, 1919, "modernismo", "México", False),
    "José Juan Tablada": (1871, 1945, "modernismo", "México", False),
    "Guillermo Valencia": (1873, 1943, "modernismo", "Colombia", False),
    "Leopoldo Lugones": (1874, 1938, "modernismo", "Argentina", False),
    "José Santos Chocano": (1875, 1934, "modernismo", "Perú", False),
    "Julio Herrera y Reissig": (1875, 1910, "modernismo", "Uruguay", False),
    "María Eugenia Vaz Ferreira": (1875, 1924, "modernismo", "Uruguay", True),
    "Juana Borrero": (1877, 1896, "modernismo", "Cuba", True),
    "Carlos Pezoa Véliz": (1879, 1908, "modernismo", "Chile", False),
    "Porfirio Barba-Jacob": (1883, 1942, "modernismo", "Colombia", False),
    "Delmira Agustini": (1886, 1914, "modernismo", "Uruguay", True),
    "Ramón López Velarde": (1888, 1921, "modernismo", "México", False),
    "Medardo Ángel Silva": (1898, 1919, "modernismo", "Ecuador", False),

    # 6. Generación del 98 y Vanguardia <= 1930
    "Miguel de Unamuno": (1864, 1936, "generacion_98_vanguardia", "España", False),
    "Ramón María del Valle-Inclán": (1866, 1936, "generacion_98_vanguardia", "España", False),
    "José María Eguren": (1874, 1942, "generacion_98_vanguardia", "Perú", False),
    "Antonio Machado": (1875, 1939, "generacion_98_vanguardia", "España", False),
    "Evaristo Carriego": (1883, 1912, "generacion_98_vanguardia", "Argentina", False),
    "Alfonsina Storni": (1892, 1938, "generacion_98_vanguardia", "Argentina", True),
    "César Vallejo": (1892, 1938, "generacion_98_vanguardia", "Perú", False),
    "Federico García Lorca": (1898, 1936, "generacion_98_vanguardia", "España", False),
}


def md_range(month: int, d1: int, d2: int) -> list[int]:
    from datetime import date
    return [(date(2026, month, d) - date(2026, 1, 1)).days for d in range(d1, d2 + 1)]


# Each entry: (kind, ref, author, title, year, collection, style, extra_opts)
# kind:
#   "curated" -> (verbatim_key, source_url)
#   "mp"      -> Menéndez Pelayo Gutenberg #65880 index
#   "ford"    -> (start_heading, end_marker) in J.D.M. Ford Gutenberg #41810
#   "ws"      -> es.wikisource.org page title
POEM_SPECS: list[tuple] = [
    # =========================================================================
    # 1. EDAD MEDIA Y RENACIMIENTO (59 poems)
    # =========================================================================
    ("curated", ("anon_romance_del_prisionero", "https://archive.org/download/dli.ministry.04974/23229.157.E.173_djvu.txt"),
     "Anónimo (Romancero viejo)", "Romance del prisionero («Por el mes era de mayo»)", None, "Romancero viejo", "romance_balada",
     {"allowedMonths": [5], "sourceYear": 1913}),
    ("mp", 8, "Anónimo (Romancero viejo)", "Romance del conde Arnaldos", None, "Romancero viejo", "romance_balada",
     {"fixedDate": [6, 24]}),
    ("ws", "La mañana de San Juan...", "Anónimo (Romancero viejo)", "Romance de la mañana de San Juan", None, "Romancero viejo", "romance_balada",
     {"allowedMonths": [6], "allowedDays": md_range(6, 1, 22) + md_range(6, 26, 30)}),
    ("mp", 3, "Anónimo (Romancero viejo)", "Romance de Abenámar", None, "Romancero viejo", "romance_balada", {}),
    ("mp", 4, "Anónimo (Romancero viejo)", "Romance del rey moro que perdió Alhama", None, "Romancero viejo", "romance_balada", {}),
    ("mp", 5, "Anónimo (Romancero viejo)", "Romance de Rosa fresca", None, "Romancero viejo", "romance_balada", {}),
    ("mp", 6, "Anónimo (Romancero viejo)", "Romance de Fontefrida", None, "Romancero viejo", "romance_balada", {}),
    ("mp", 7, "Anónimo (Romancero viejo)", "Romance de Blanca-niña", None, "Romancero viejo", "romance_balada", {}),
    ("mp", 9, "Anónimo (Romancero viejo)", "Romance de la hija del rey de Francia", None, "Romancero viejo", "romance_balada", {}),
    ("mp", 10, "Anónimo (Romancero viejo)", "Romance de doña Alda", None, "Romancero viejo", "romance_balada", {}),
    ("ws", "En las almenas de Toro...", "Anónimo (Romancero viejo)", "Romance de las almenas de Toro", None, "Romancero viejo", "romance_balada", {}),
    ("ws", "Romance de Gerineldo", "Anónimo (Romancero viejo)", "Romance de Gerineldo", None, "Romancero viejo", "romance_balada", {}),
    ("ws", "Romance del juramento que tomó el Cid al rey don Alfonso", "Anónimo (Romancero viejo)", "La jura de Santa Gadea («En Santa Águeda de Burgos»)", None, "Romancero viejo", "romance_balada", {}),

    ("mp", 1, "Marqués de Santillana", "Serranilla de la Finojosa («Moça tan fermosa»)", None, "", "cancion_rima", {}),
    ("curated", ("santillana_lozoyuela", "https://es.wikisource.org/wiki/Illiana,_la_serrana_de_Lozoyuela"),
     "Marqués de Santillana", "Serranilla de Lozoyuela", 1852, "Obras", "cancion_rima", {}),
    ("ws", "Lejos de vos", "Marqués de Santillana", "Soneto («Lejos de vos y cerca de cuidado»)", 1852, "Sonetos fechos al itálico modo", "soneto", {}),

    ("mp", 2, "Jorge Manrique", "Coplas a la muerte de su padre", None, "", "elegia_meditacion", {"sourceYear": 1908}),
    ("ws", "Canción: Es una muerte escondida", "Jorge Manrique", "Canción («Es una muerte escondida»)", 1511, "Cancionero general", "cancion_rima", {}),
    ("ws", "Canción: No tardes, Muerte, que muero", "Jorge Manrique", "Canción («No tardes, Muerte, que muero»)", 1511, "Cancionero general", "cancion_rima", {}),

    ("ford", ("(End of fifteenth century)\n\n\nCANCIÓN", "Juan Álvarez Gato"),
     "Comendador Escrivá", "Canción («Ven, muerte, tan escondida»)", 1511, "Cancionero general", "cancion_rima", {}),

    ("curated", ("encina_mas_vale_trocar", "https://es.wikisource.org/wiki/Mas_vale_trocar"),
     "Juan del Encina", "Más vale trocar", 1496, "Cancionero", "cancion_rima", {}),

    ("curated", ("vicente_cancion_cuna", "https://es.wikisource.org/wiki/Canci%C3%B3n_de_cuna_al_ni%C3%B1o_Jesus"),
     "Gil Vicente", "Canción de cuna al Niño Jesús («Ro, ro, ro, nuestro Dios y Redentor»)", 1562, "Copilaçam de todalas obras", "cancion_rima",
     {"fixedDate": [12, 24]}),
    ("ws", "Del rosal vengo, mi madre", "Gil Vicente", "Del rosal vengo, mi madre", 1562, "Copilaçam de todalas obras", "cancion_rima", {}),

    ("ws", "Dulce soñar y dulce congojarme", "Juan Boscán", "Soneto («Dulce soñar y dulce congojarme»)", 1543, "Las obras de Boscán", "soneto", {}),
    ("ws", "Quien dice que la ausencia causa olvido", "Juan Boscán", "Soneto («Quien dice que la ausencia causa olvido»)", 1543, "Las obras de Boscán", "soneto", {}),
    ("ws", "Como aquel que en soñar gusto recibe", "Juan Boscán", "Soneto («Como aquel que en soñar gusto recibe»)", 1543, "Las obras de Boscán", "soneto", {}),

    ("ws", "Cuando me paro a contemplar mi estado (Garcilaso de la Vega)", "Garcilaso de la Vega", "Soneto I («Cuando me paro a contemplar mi estado»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "Escrito está en mi alma vuestro gesto", "Garcilaso de la Vega", "Soneto V («Escrito está en mi alma vuestro gesto»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "Oh dulces prendas, por mí mal halladas", "Garcilaso de la Vega", "Soneto X («¡Oh dulces prendas por mi mal halladas!»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "Hermosas ninfas, que, en el río metidas", "Garcilaso de la Vega", "Soneto XI («Hermosas ninfas, que en el río metidas»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "A Dafne ya los brazos le crecían", "Garcilaso de la Vega", "Soneto XIII («A Dafne ya los brazos le crecían»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "En tanto que de rosa y azucena", "Garcilaso de la Vega", "Soneto XXIII («En tanto que de rosa y azucena»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "¡Oh hado esecutivo en mis dolores", "Garcilaso de la Vega", "Soneto XXV («¡Oh hado ejecutivo en mis dolores!»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("ws", "Pasando el mar Leandro el animoso", "Garcilaso de la Vega", "Soneto XXIX («Pasando el mar Leandro el animoso»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "soneto", {}),
    ("mp", 12, "Garcilaso de la Vega", "Canción V: A la flor de Gnido («Si de mi baja lira»)", 1543, "Las obras de Boscán y algunas de Garcilaso de la Vega", "oda_himno",
     {"allowLongSummit": True}),

    ("ws", "Al Rey nuestro Señor", "Hernando de Acuña", "Al Rey Nuestro Señor («Ya se acerca, Señor, o es ya llegada»)", 1591, "Varias poesías", "soneto", {}),
    ("ford", ("Fernando de Acuña\n\n(† 1580?)\n\n\nSONETO", "Gutierre de Cetina"),
     "Hernando de Acuña", "Soneto («Cuando era nuevo el mundo y producía»)", 1591, "Varias poesías", "soneto", {}),

    ("mp", 13, "Gutierre de Cetina", "Madrigal («Ojos claros, serenos»)", 1580, "Anotaciones a Garcilaso", "cancion_rima", {}),

    ("curated", ("teresa_nada_te_turbe", "https://www.gutenberg.org/ebooks/41810"),
     "Santa Teresa de Jesús", "Nada te turbe", 1630, "Poesías", "elegia_meditacion", {}),
    ("ws", "Vivo sin vivir en mí", "Santa Teresa de Jesús", "Vivo sin vivir en mí", 1606, "Poesías", "cancion_rima", {}),
    ("ws", "Vuestra soy, para vos nací", "Santa Teresa de Jesús", "Vuestra soy, para Vos nací", 1606, "Poesías", "cancion_rima",
     {"allowLongSummit": True}),

    ("mp", 14, "Fray Luis de León", "Oda a la vida retirada («¡Qué descansada vida!»)", 1631, "Obras propias y traducciones", "oda_himno",
     {"allowLongSummit": True}),
    ("mp", 15, "Fray Luis de León", "Oda a Francisco Salinas («El aire se serena»)", 1631, "Obras propias y traducciones", "oda_himno", {}),
    ("mp", 16, "Fray Luis de León", "A Felipe Ruiz («¿Cuándo será que pueda?»)", 1631, "Obras propias y traducciones", "oda_himno", {}),
    ("mp", 17, "Fray Luis de León", "Noche serena («Cuando contemplo el cielo»)", 1631, "Obras propias y traducciones", "oda_himno", {}),
    ("mp", 18, "Fray Luis de León", "Morada del cielo («Alma región luciente»)", 1631, "Obras propias y traducciones", "oda_himno", {}),
    ("mp", 19, "Fray Luis de León", "En la Ascensión («¡Y dejas, Pastor santo!»)", 1631, "Obras propias y traducciones", "elegia_meditacion",
     {"allowedMonths": [5]}),
    ("mp", 21, "Fray Luis de León", "Soneto («Agora con la aurora se levanta»)", 1631, "Obras propias y traducciones", "soneto", {}),

    ("curated", ("alcazar_el_sueno", "https://www.gutenberg.org/ebooks/41810"),
     "Baltasar del Alcázar", "El sueño («No es el sueño cierto lance»)", 1878, "Poesías", "cancion_rima", {}),
    ("mp", 24, "Francisco de la Torre", "La cierva («Doliente cierva, que el herido lado»)", 1631, "Obras del Bachiller Francisco de la Torre", "oda_himno", {}),

    ("curated", ("herrera_lepanto", "https://www.gutenberg.org/ebooks/41810"),
     "Fernando de Herrera", "Por la victoria de Lepanto («Hondo Ponto, que bramas atronado»)", 1619, "Versos de Fernando de Herrera", "soneto", {}),
    ("curated", ("herrera_sevilla", "https://www.gutenberg.org/ebooks/41810"),
     "Fernando de Herrera", "A Sevilla («Reina del grande Océano dichosa»)", 1619, "Versos de Fernando de Herrera", "soneto", {}),
    ("ws", "Ardientes hebras do se ilustra el oro", "Fernando de Herrera", "Soneto («Ardientes hebras, do se ilustra el oro»)", 1582, "Algunas obras", "soneto", {}),
    ("ws", "Cual rociada aurora en blanco velo", "Fernando de Herrera", "Soneto («Cual rociada aurora en blanco velo»)", 1582, "Algunas obras", "soneto", {}),

    ("ws", "Noche oscura", "San Juan de la Cruz", "Noche oscura del alma", 1618, "Obras espirituales", "oda_himno", {}),
    ("ws", "Llama de amor viva", "San Juan de la Cruz", "Llama de amor viva («¡Oh llama de amor viva!»)", 1618, "Obras espirituales", "oda_himno", {}),
    ("ws", "Cantar del alma que se huelga de conocer a Dios por fe", "San Juan de la Cruz", "Cantar del alma que se huelga de conocer a Dios por fe («Qué bien sé yo la fonte»)", 1618, "Obras espirituales", "cancion_rima", {}),
    ("ws", "Coplas hechas sobre un éxtasis de harta contemplación", "San Juan de la Cruz", "Entréme donde no supe", 1618, "Obras espirituales", "elegia_meditacion", {}),
    ("ws", "Otras del mismo a lo divino", "San Juan de la Cruz", "Tras de un amoroso lance", 1618, "Obras espirituales", "cancion_rima", {}),

    # =========================================================================
    # 2. SIGLO DE ORO (64 poems)
    # =========================================================================
    ("mp", 23, "Anónimo", "Soneto a Cristo crucificado («No me mueve, mi Dios, para quererte»)", 1628, "Vida del espíritu", "soneto",
     {"fixedDate": [9, 14]}),

    ("curated", ("cervantes_marinero_soy", "https://www.gutenberg.org/ebooks/41810"),
     "Miguel de Cervantes", "Canción («Marinero soy de amor»)", 1605, "Don Quijote de la Mancha", "cancion_rima", {}),
    ("curated", ("cervantes_almas_dichosas", "https://www.gutenberg.org/ebooks/41810"),
     "Miguel de Cervantes", "Soneto («Almas dichosas que del mortal velo»)", 1605, "Don Quijote de la Mancha", "soneto", {}),

    ("mp", 37, "Lupercio Leonardo de Argensola", "Al sueño («Imagen espantosa de la muerte»)", 1634, "Rimas", "soneto", {}),
    ("mp", 38, "Lupercio Leonardo de Argensola", "Soneto («Llevó tras sí los pámpanos octubre»)", 1634, "Rimas", "soneto",
     {"allowedMonths": [10]}),
    ("mp", 36, "Lupercio Leonardo de Argensola", "A la Esperanza", 1634, "Rimas", "elegia_meditacion", {}),

    ("mp", 39, "Bartolomé Leonardo de Argensola", "Soneto («Dime, Padre común, pues eres justo»)", 1634, "Rimas", "soneto", {}),
    ("ws", "A una mujer que se afeitaba y estaba hermosa", "Bartolomé Leonardo de Argensola", "A una mujer que se afeitaba y estaba hermosa («Yo os quiero confesar, don Juan, primero»)", 1634, "Rimas", "soneto", {}),

    ("mp", 29, "Juan de Arguijo", "La tempestad y la calma", 1841, "Sonetos", "soneto", {}),
    ("curated", ("espinosa_estas_purpureas_rosas", "https://www.gutenberg.org/ebooks/41810"),
     "Pedro Espinosa", "Soneto («Estas purpúreas rosas que a la Aurora»)", 1605, "Flores de poetas ilustres", "soneto",
     {"allowedMonths": [5]}),
    ("curated", ("villamediana_el_que_fuere_dichoso", "https://www.gutenberg.org/ebooks/41810"),
     "Conde de Villamediana", "Soneto («El que fuere dichoso será amado»)", 1629, "Obras", "soneto", {}),

    ("curated", ("lope_pues_andais_en_las_palmas", "https://www.gutenberg.org/ebooks/41810"),
     "Lope de Vega", "Canción de la Virgen («Pues andáis en las palmas»)", 1612, "Pastores de Belén", "romance_balada",
     {"fixedDate": [12, 25]}),
    ("ws", "Un soneto me manda hacer Violante", "Lope de Vega", "Soneto de repente («Un soneto me manda hacer Violante»)", 1617, "La niña de plata", "soneto", {}),
    ("curated", ("lope_desmayarse", "https://archive.org/details/florestaderimasa03bohl"),
     "Lope de Vega", "Soneto CXXVI («Desmayarse, atreverse, estar furioso»)", None, "", "soneto", {"sourceYear": 1825}),
    ("ws", "Ir y quedarse, y con quedar partirse", "Lope de Vega", "Soneto LXI («Ir y quedarse, y con quedar partirse»)", 1602, "Rimas", "soneto", {}),
    ("mp", 44, "Lope de Vega", "Soneto CLXXXVIII («Suelta mi manso, mayoral extraño»)", 1602, "Rimas", "soneto", {}),
    ("mp", 45, "Lope de Vega", "Soneto XVIII («¿Qué tengo yo, que mi amistad procuras?»)", 1614, "Rimas sacras", "soneto", {}),
    ("mp", 46, "Lope de Vega", "Soneto XIV («Pastor que con tus silbos amorosos»)", 1614, "Rimas sacras", "soneto", {}),
    ("ws", "Cuando me paro a contemplar mi estado (Lope de Vega)", "Lope de Vega", "Soneto I («Cuando me paro a contemplar mi estado»)", 1614, "Rimas sacras", "soneto", {}),
    ("ws", "Esta cabeza, cuando viva, tuvo", "Lope de Vega", "A una calavera («Esta cabeza, cuando viva, tuvo»)", 1614, "Rimas sacras", "soneto", {}),
    ("mp", 43, "Lope de Vega", "Judit («Cuelga sangriento de la cama al suelo»)", 1602, "Rimas", "soneto", {}),
    ("mp", 47, "Lope de Vega", "Temores en el favor («Cuando en mis manos, Rey eterno, os miro»)", 1614, "Rimas sacras", "soneto", {}),

    ("curated", ("gongora_caido_se_le_ha_un_clavel", "https://www.gutenberg.org/ebooks/41810"),
     "Luis de Góngora", "Villancico al Nacimiento («Caído se le ha un clavel»)", None, "", "cancion_rima",
     {"allowedMonths": [12], "allowedDays": md_range(12, 20, 22), "sourceYear": 1901}),
    ("curated", ("gongora_varia_imaginacion", "https://archive.org/details/florestaderimasa03bohl"),
     "Luis de Góngora", "Al sueño («Varia imaginación que, en mil intentos»)", None, "", "soneto", {"sourceYear": 1825}),
    ("ws", "Mientras por competir con tu cabello", "Luis de Góngora", "Soneto CLXVI («Mientras por competir con tu cabello»)", 1627, "Obras en verso del Homero español", "soneto", {}),
    ("ws", "La dulce boca que a gustar convida", "Luis de Góngora", "Soneto («La dulce boca que a gustar convida»)", 1627, "Obras en verso del Homero español", "soneto", {}),
    ("ws", "A Córdoba", "Luis de Góngora", "A Córdoba («¡Oh excelso muro, oh torres coronadas!»)", 1605, "Flores de poetas ilustres", "soneto", {}),
    ("ws", "Menos solicitó veloz saeta", "Luis de Góngora", "De la brevedad engañosa de la vida («Menos solicitó veloz saeta»)", 1627, "Obras en verso del Homero español", "soneto", {}),
    ("mp", 49, "Luis de Góngora", "Romance («Servía en Orán al rey»)", 1600, "Romancero general", "romance_balada", {}),
    ("ws", "Amarrado al duro banco", "Luis de Góngora", "El forzado («Amarrado al duro banco»)", 1600, "Romancero general", "romance_balada", {}),
    ("mp", 51, "Luis de Góngora", "Letrilla («Ande yo caliente, y ríase la gente»)", 1600, "Romancero general", "cancion_rima",
     {"allowedMonths": [1]}),
    ("mp", 52, "Luis de Góngora", "Romancillo («La más bella niña»)", 1600, "Romancero general", "romance_balada", {}),

    ("ws", "Amor constante más allá de la muerte", "Francisco de Quevedo", "Amor constante más allá de la muerte («Cerrar podrá mis ojos la postrera»)", 1648, "El Parnaso español", "soneto",
     {"fixedDate": [2, 14]}),
    ("mp", 57, "Francisco de Quevedo", "Salmo XVII («Miré los muros de la patria mía»)", 1648, "El Parnaso español", "soneto",
     {"fixedDate": [11, 1]}),
    ("ws", "Represéntase la brevedad de lo que se vive", "Francisco de Quevedo", "Represéntase la brevedad de lo que se vive («¡Ah de la vida!… ¿Nadie me responde?»)", 1648, "El Parnaso español", "soneto",
     {"fixedDate": [12, 31]}),
    ("mp", 56, "Francisco de Quevedo", "Soneto («Ya formidable y espantoso suena»)", 1648, "El Parnaso español", "soneto", {}),
    ("mp", 55, "Francisco de Quevedo", "Memoria inmortal de don Pedro Girón, duque de Osuna («Faltar pudo su patria al grande Osuna»)", 1648, "El Parnaso español", "soneto", {}),
    ("curated", ("quevedo_a_una_nariz", "https://archive.org/details/florestaderimasa03bohl"),
     "Francisco de Quevedo", "A una nariz («Érase un hombre a una nariz pegado»)", None, "", "soneto", {"sourceYear": 1825}),
    ("ws", "Algunos años antes de su prisión última, me envió este excelente soneto, desde la torre", "Francisco de Quevedo", "Desde la Torre de Juan Abad («Retirado en la paz de estos desiertos»)", 1648, "El Parnaso español", "soneto", {}),
    ("ws", "Enseña a morir antes", "Francisco de Quevedo", "Enseña a morir antes («Señor don Juan, pues con la fiebre apenas»)", 1648, "El Parnaso español", "soneto", {}),
    ("mp", 58, "Francisco de Quevedo", "Letrilla satírica («Poderoso caballero es don Dinero»)", 1605, "Flores de poetas ilustres", "cancion_rima", {}),
    ("ws", "Las tres musas últimas castellanas 065",
     "Francisco de Quevedo", "Definiendo el amor («Es hielo abrasador, es fuego helado»)", 1670, "Las tres musas últimas castellanas", "soneto", {}),

    ("mp", 34, "Rodrigo Caro", "Canción a las ruinas de Itálica («Estos, Fabio, ¡ay dolor!, que ves ahora»)", 1768, "Parnaso español", "elegia_meditacion",
     {"allowLongSummit": True}),

    ("mp", 33, "Francisco de Rioja", "A la rosa («Pura, encendida rosa»)", 1797, "Poesías inéditas", "silva_verso_moderno", {}),
    ("ws", "Pasa, Tirsis, cual sombra incierta y vana", "Francisco de Rioja", "Soneto («Pasa, Tirsis, cual sombra incierta y vana»)", 1797, "Poesías inéditas", "soneto", {}),

    ("mp", 59, "Esteban Manuel de Villegas", "Oda sáfica al Céfiro («Dulce vecino de la verde selva»)", 1618, "Eróticas o amatorias", "oda_himno",
     {"allowedMonths": [4]}),
    ("ws", "Cantilena de un pajarillo", "Esteban Manuel de Villegas", "Cantilena de un pajarillo («Yo vi sobre un tomillo»)", 1618, "Eróticas o amatorias", "cancion_rima", {}),

    ("ws", "Al molino del amor", "Tirso de Molina", "Al molino del amor", 1624, "Cigarrales de Toledo", "cancion_rima", {}),
    ("ws", "Alamicos del prado", "Tirso de Molina", "Alamicos del prado", 1635, "Deleitar aprovechando", "cancion_rima", {}),

    ("mp", 60, "Pedro Calderón de la Barca", "A las flores («Estas que fueron pompa y alegría»)", 1636, "El príncipe constante", "soneto", {}),
    ("curated", ("calderon_a_las_estrellas", "https://es.wikisource.org/wiki/La_noche_(Calder%C3%B3n_de_la_Barca)"),
     "Pedro Calderón de la Barca", "A las estrellas («Esos rasgos de luz, esas centellas»)", 1636, "El príncipe constante", "soneto", {}),

    ("ws", "Redondillas", "Sor Juana Inés de la Cruz", "Redondillas («Hombres necios que acusáis»)", 1689, "Inundación castálida", "cancion_rima", {}),
    ("ws", "Soneto CXLV - A su retrato", "Sor Juana Inés de la Cruz", "A su retrato («Este que ves, engaño colorido»)", 1689, "Inundación castálida", "soneto", {}),
    ("ws", "Detente sombra", "Sor Juana Inés de la Cruz", "Soneto CLXV («Detente, sombra de mi bien esquivo»)", 1692, "Segundo volumen de las obras", "soneto", {}),
    ("ws", "Al que ingrato me deja, busco amante", "Sor Juana Inés de la Cruz", "Soneto CLXVIII («Al que ingrato me deja, busco amante»)", 1689, "Inundación castálida", "soneto", {}),
    ("ws", "Esta tarde, mi bien", "Sor Juana Inés de la Cruz", "Soneto CLXIV («Esta tarde, mi bien, cuando te hablaba»)", 1689, "Inundación castálida", "soneto", {}),
    ("ws", "Insinua su aversion a los vicios", "Sor Juana Inés de la Cruz", "Soneto CXLVI («En perseguirme, Mundo, ¿qué interesas?»)", 1689, "Inundación castálida", "soneto", {}),
    ("ws", "Feliciano me adora y le aborrezco", "Sor Juana Inés de la Cruz", "Soneto CLXVI («Feliciano me adora y le aborrezco»)", 1689, "Inundación castálida", "soneto", {}),
    ("ws", "A una Rosa", "Sor Juana Inés de la Cruz", "A una rosa («Rosa divina que en gentil cultura»)", 1689, "Inundación castálida", "soneto", {}),
    ("ws", "Verde embeleso", "Sor Juana Inés de la Cruz", "A la esperanza («Verde embeleso de la vida humana»)", 1692, "Segundo volumen de las obras", "soneto", {}),
    ("ws", "Nacimiento de Cristo", "Sor Juana Inés de la Cruz", "Al Nacimiento de Cristo («De la más fragante rosa»)", 1689, "Inundación castálida", "romance_balada",
     {"allowedMonths": [12], "allowedDays": md_range(12, 20, 23) + [md_range(12, 26, 26)[0]]}),

    # =========================================================================
    # 3. ILUSTRACIÓN Y ROMANTICISMO (44 poems)
    # =========================================================================
    ("ws", "Sobre el poder del tiempo", "José Cadalso", "Sobre el poder del tiempo", 1773, "Ocios de mi juventud", "soneto", {}),
    ("ws", "A la muerte de Filis", "José Cadalso", "A la muerte de Filis", 1773, "Ocios de mi juventud", "soneto", {}),

    ("curated", ("samaniego_cigarra_hormiga", "https://es.wikisource.org/wiki/La_cigarra_y_la_hormiga_(Samaniego)"),
     "Félix María Samaniego", "La cigarra y la hormiga", 1781, "Fábulas en verso castellano", "romance_balada", {}),
    ("curated", ("samaniego_la_lechera", "https://es.wikisource.org/wiki/La_lechera"),
     "Félix María Samaniego", "La lechera", 1781, "Fábulas en verso castellano", "silva_verso_moderno", {}),

    ("curated", ("iriarte_burro_flautista", "https://es.wikisource.org/wiki/El_burro_flautista"),
     "Tomás de Iriarte", "El burro flautista", 1782, "Fábulas literarias", "cancion_rima", {}),
    ("curated", ("iriarte_oso_mona_cerdo", "https://es.wikisource.org/wiki/El_oso,_la_mona_y_el_cerdo"),
     "Tomás de Iriarte", "El oso, la mona y el cerdo", 1782, "Fábulas literarias", "cancion_rima", {}),

    ("ws", "A Dorila: Oda VI", "Juan Meléndez Valdés", "A Dorila («¡Cómo se van las horas!»)", 1785, "Poesías", "oda_himno", {}),
    ("ws", "A un ruiseñor: Oda XI", "Juan Meléndez Valdés", "A un ruiseñor", 1785, "Poesías", "oda_himno", {}),

    ("mp", 65, "Leandro Fernández de Moratín", "Elegía a las Musas", 1825, "Obras dramáticas y líricas", "elegia_meditacion", {}),
    ("mp", 66, "Manuel María de Arjona", "La diosa del bosque", 1808, "Poesías", "oda_himno",
     {"allowedMonths": [5]}),

    ("ws", "El Anauco", "Andrés Bello", "El Anauco", 1883, "Obras completas: Poesías", "romance_balada", {}),
    ("ws", "Mis deseos (Bello)", "Andrés Bello", "Mis deseos", 1883, "Obras completas: Poesías", "soneto", {}),
    ("ws", "A la victoria de Bailén", "Andrés Bello", "A la victoria de Bailén", 1883, "Obras completas: Poesías", "soneto", {}),

    ("mp", 74, "Duque de Rivas", "Al faro de Malta", 1834, "Poesías", "oda_himno", {}),
    ("ws", "A Lucianela", "Duque de Rivas", "A Lucianela", 1834, "Poesías", "soneto", {}),
    ("curated", ("rivas_el_alamo_derribado", "https://archive.org/details/obrascompletasde01riva"),
     "Duque de Rivas", "El álamo derribado", None, "Obras completas", "soneto", {"sourceYear": 1884}),
    ("ws", "Cual suele en la floresta deliciosa", "Duque de Rivas", "Soneto («Cual suele en la floresta deliciosa»)", 1814, "Poesías", "soneto", {}),

    ("mp", 73, "José María Heredia", "Niágara", 1832, "Poesías", "oda_himno", {"allowLongSummit": True}),
    ("ws", "En una tempestad", "José María Heredia", "En una tempestad («Huracán, huracán, venir te siento»)", 1825, "Poesías", "silva_verso_moderno", {}),
    ("ws", "Inmortalidad", "José María Heredia", "Inmortalidad", 1825, "Poesías", "soneto", {}),
    ("ws", "Soneto a mi esposa", "José María Heredia", "Soneto a mi esposa", 1832, "Poesías", "soneto", {}),

    ("mp", 83, "Juan Arolas", "Sé más feliz que yo", 1840, "Poesías caballerescas y orientales", "cancion_rima", {}),

    ("curated", ("espronceda_cancion_del_pirata", "https://es.wikisource.org/wiki/Canci%C3%B3n_del_pirata"),
     "José de Espronceda", "Canción del pirata («Con diez cañones por banda»)", 1835, "El Artista", "cancion_rima",
     {"allowLongSummit": True, "sourceYear": 1876}),
    ("ws", "A la muerte de Torrijos y sus compañeros", "José de Espronceda", "A la muerte de Torrijos y sus compañeros", 1840, "Poesías", "soneto", {}),
    ("ws", "Fresca, lozana, pura y olorosa", "José de Espronceda", "Soneto («Fresca, lozana, pura y olorosa»)", 1840, "Poesías", "soneto", {}),
    ("ws", "La cautiva (Espronceda)", "José de Espronceda", "La cautiva", 1840, "Poesías", "romance_balada", {}),
    ("ws", "Serenata (Espronceda)", "José de Espronceda", "Serenata", 1840, "Poesías", "cancion_rima", {}),

    ("ford", ("PLEGARIA Á DIOS", "Carolina Coronado"),
     "Gabriel de la Concepción Valdés (Plácido)", "Plegaria a Dios («¡Ser de inmensa bondad! ¡Dios poderoso!»)", 1844, "Poesías", "elegia_meditacion", {}),

    ("mp", 82, "Enrique Gil y Carrasco", "La violeta", 1839, "El Correo Nacional", "elegia_meditacion",
     {"allowedMonths": [4]}),
    ("mp", 84, "Pablo Piferrer", "Canción de la primavera", 1848, "Composiciones poéticas", "cancion_rima",
     {"allowedMonths": [5]}),

    ("ws", "Al partir (Gómez de Avellaneda)", "Gertrudis Gómez de Avellaneda", "Al partir («¡Perla del mar! ¡Estrella de occidente!»)", 1841, "Poesías", "soneto", {}),
    ("ws", "A las estrellas", "Gertrudis Gómez de Avellaneda", "A las estrellas", 1841, "Poesías", "soneto", {}),
    ("ws", "A él (1-Gómez de Avellaneda)", "Gertrudis Gómez de Avellaneda", "A él", 1841, "Poesías", "elegia_meditacion", {}),
    ("ford", ("Á WASHINGTON", "Á UN RUISEÑOR"), "Gertrudis Gómez de Avellaneda", "A Washington", 1841, "Poesías", "soneto", {}),
    ("ws", "A un cocuyo", "Gertrudis Gómez de Avellaneda", "A un cocuyo", 1850, "Poesías", "oda_himno", {}),

    ("mp", 79, "José Zorrilla", "Introducción a los «Cantos del Trovador»", 1840, "Cantos del Trovador", "oda_himno", {}),
    ("ford", ("Á LA MEMORIA DE LARRA", "TOLEDO"), "José Zorrilla", "A la memoria desgraciada del joven literato don Mariano José de Larra", 1837, "Poesías", "elegia_meditacion", {}),
    ("ford", ("LA FUENTE", "Á LA MEMORIA DE LARRA"), "José Zorrilla", "La fuente", 1838, "Poesías", "cancion_rima", {}),

    ("ws", "Nada resta de ti", "Carolina Coronado", "Nada resta de ti", 1852, "Poesías", "elegia_meditacion", {}),
    ("ws", "La rosa blanca (Coronado)", "Carolina Coronado", "La rosa blanca", 1843, "Poesías", "soneto", {}),
    ("ws", "A una gota de rocío", "Carolina Coronado", "A una gota de rocío", 1843, "Poesías", "soneto", {}),
    ("ws", "¡Oh, cuál te adoro!", "Carolina Coronado", "¡Oh, cuál te adoro!", 1852, "Poesías", "soneto", {}),

    ("ws", "Quejas (Veintimilla)",
     "Dolores Veintimilla", "¡Quejas! («¡Y amarle pude!… Al sol de la existencia»)", 1908, "Producciones literarias", "elegia_meditacion",
     {"allowedMonths": [4]}),
    ("ws", "La noche y mi dolor", "Dolores Veintimilla", "La noche y mi dolor", 1908, "Producciones literarias", "elegia_meditacion", {}),

    # =========================================================================
    # 4. POSROMANTICISMO Y SIGLO XIX (50 poems)
    # =========================================================================
    ("ws", "Rimas (Bécquer, 1925)/Rima 53", "Gustavo Adolfo Bécquer", "Rima LIII («Volverán las oscuras golondrinas»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 7", "Gustavo Adolfo Bécquer", "Rima VII («Del salón en el ángulo oscuro»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 4", "Gustavo Adolfo Bécquer", "Rima IV («No digáis que agotado su tesoro»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 10", "Gustavo Adolfo Bécquer", "Rima X («Los invisibles átomos del aire»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 11", "Gustavo Adolfo Bécquer", "Rima XI («Yo soy ardiente, yo soy morena»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 1", "Gustavo Adolfo Bécquer", "Rima I («Yo sé un himno gigante y extraño»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 13", "Gustavo Adolfo Bécquer", "Rima XIII («Tu pupila es azul y, cuando ríes»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 15", "Gustavo Adolfo Bécquer", "Rima XV («Cendal flotante de leve bruma»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 24", "Gustavo Adolfo Bécquer", "Rima XXIV («Dos rojas lenguas de fuego»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 52", "Gustavo Adolfo Bécquer", "Rima LII («Olas gigantes que os rompéis bramando»)", 1871, "Rimas", "elegia_meditacion", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 66", "Gustavo Adolfo Bécquer", "Rima LXVI («¿De dónde vengo?… El más horrible y áspero»)", 1871, "Rimas", "elegia_meditacion", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 73", "Gustavo Adolfo Bécquer", "Rima LXXIII («Cerraron sus ojos»)", 1871, "Rimas", "elegia_meditacion",
     {"allowLongSummit": True}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 2", "Gustavo Adolfo Bécquer", "Rima II («Saeta que voladora»)", 1871, "Rimas", "cancion_rima", {}),
    ("ws", "Rimas (Bécquer, 1925)/Rima 30", "Gustavo Adolfo Bécquer", "Rima XXX («Asomaba a sus ojos una lágrima»)", 1871, "Rimas", "cancion_rima", {}),

    ("ws", "Dicen que no hablan las plantas, ni las fuentes, ni los pájaros", "Rosalía de Castro", "Dicen que no hablan las plantas", 1884, "En las orillas del Sar", "silva_verso_moderno", {}),
    ("ws", "Las campanas (Castro)", "Rosalía de Castro", "Las campanas", 1884, "En las orillas del Sar", "romance_balada", {}),
    ("ws", "Alma que vas huyendo de ti misma", "Rosalía de Castro", "Alma que vas huyendo de ti misma", 1884, "En las orillas del Sar", "elegia_meditacion", {}),
    ("ws", "Ya no mana la fuente, se agotó el manantial", "Rosalía de Castro", "Ya no mana la fuente", 1884, "En las orillas del Sar", "elegia_meditacion", {}),
    ("ws", "Hora tras hora, día tras día", "Rosalía de Castro", "Hora tras hora, día tras día", 1884, "En las orillas del Sar", "elegia_meditacion", {}),
    ("ws", "En su cárcel de espinos y rosas", "Rosalía de Castro", "En su cárcel de espinos y rosas", 1884, "En las orillas del Sar", "silva_verso_moderno", {}),
    ("ws", "Hojas marchitas", "Rosalía de Castro", "Hojas marchitas", 1857, "La flor", "elegia_meditacion", {}),

    ("mp", 89, "Ramón de Campoamor", "¡Quién supiera escribir!", 1846, "Doloras", "cancion_rima", {}),
    ("ws", "El cielo de Leopardi", "Ramón de Campoamor", "El cielo de Leopardi", 1875, "Doloras", "soneto", {}),
    ("ford", ("LAS DOS GRANDEZAS", "LAS DOS TUMBAS"), "Ramón de Campoamor", "Las dos grandezas", 1846, "Doloras", "elegia_meditacion", {}),
    ("ws", "Amar y querer", "Ramón de Campoamor", "Amar y querer", 1875, "Doloras", "soneto", {}),

    ("ford", ("José Selgas y Carrasco\n\n(1824–1882)\n\n\nLA MODESTIA", "Gustavo Adolfo Bécquer"), "José Selgas", "La modestia", 1850, "La primavera", "cancion_rima", {}),
    ("mp", 100, "Manuel del Palacio", "Amor oculto", 1884, "Melodías íntimas", "soneto", {}),

    ("ford", ("¡EXCELSIOR!", "Á ESPAÑA"), "Gaspar Núñez de Arce", "¡Excelsior!", 1875, "Gritos del combate", "oda_himno", {}),
    ("ws", "A Voltaire", "Gaspar Núñez de Arce", "A Voltaire", 1875, "Gritos del combate", "soneto", {}),

    ("ws", "De noche", "Rafael Pombo", "De noche («No ya mi corazón desasosiegan»)", 1890, "Poesías", "soneto", {}),
    ("curated", ("pombo_el_nino_y_la_mariposa", "https://es.wikisource.org/wiki/El_ni%C3%B1o_y_la_mariposa"),
     "Rafael Pombo", "El niño y la mariposa", 1867, "Cuentos pintados", "cancion_rima", {}),
    ("curated", ("pombo_la_pobre_viejecita", "https://es.wikisource.org/wiki/La_pobre_viejecita"),
     "Rafael Pombo", "La pobre viejecita", 1867, "Cuentos pintados", "romance_balada", {}),

    ("ws", "La vuelta al hogar", "Olegario Víctor Andrade", "La vuelta al hogar", 1887, "Obras poéticas", "elegia_meditacion", {}),
    ("ws", "El consejo maternal", "Olegario Víctor Andrade", "El consejo maternal", 1887, "Obras poéticas", "elegia_meditacion", {}),

    ("curated", ("prada_al_amor", "https://archive.org/details/minusculas0003edmanu"),
     "Manuel González Prada", "Al amor («Si eres un bien arrebatado al cielo»)", 1901, "Minúsculas", "soneto", {}),
    ("ws", "No me pidas una flor", "Manuel González Prada", "Rondel («No me pidas una flor»)", 1901, "Minúsculas", "cancion_rima", {}),
    ("ws", "Adónde vas tan hermosa", "Manuel González Prada", "Rondel («¿Adónde vas tan hermosa?»)", 1901, "Minúsculas", "cancion_rima", {}),

    ("curated", ("acuna_nocturno_a_rosario", "https://archive.org/details/poesasconunpr00acuuoft"),
     "Manuel Acuña", "Nocturno a Rosario", None, "Poesías", "elegia_meditacion",
     {"allowLongSummit": True, "sourceYear": 1894}),

    ("curated", ("urena_el_ave_y_el_nido", "https://archive.org/details/poesiasdesalomu00henrgoog"),
     "Salomé Ureña", "El ave y el nido", 1880, "Poesías", "cancion_rima", {}),

    ("ws", "A Gloria", "Salvador Díaz Mirón", "A Gloria", 1886, "Poesías", "oda_himno", {}),
    ("ws", "Dentro de una esmeralda", "Salvador Díaz Mirón", "Dentro de una esmeralda", 1901, "Lascas", "soneto",
     {"allowedMonths": [5]}),
    ("ws", "Copo de nieve", "Salvador Díaz Mirón", "Copo de nieve", 1886, "Poesías", "elegia_meditacion", {}),
    ("ws", "Asonancias", "Salvador Díaz Mirón", "Asonancias («Sabedlo, soberanos y vasallos»)", 1886, "Poesías", "romance_balada", {}),

    ("ws", "Nacer hombre", "Adela Zamudio", "Nacer hombre", 1887, "Ensayos poéticos", "cancion_rima", {}),
    ("curated", ("zamudio_poeta", "https://archive.org/download/parnaso-boliviano/Parnaso_boliviano_djvu.txt"),
     "Adela Zamudio", "¡Poeta! («En la ruidosa fiesta del trabajo»)", None, "Parnaso boliviano", "silva_verso_moderno",
     {"sourceYear": 1918}),

    ("ws", "A un sabio", "José María Gabriel y Galán", "A un sabio", 1902, "Castellanas", "soneto", {}),
    ("ws", "Almas", "José María Gabriel y Galán", "Almas", 1905, "Religiosas", "soneto", {}),

    # =========================================================================
    # 5. MODERNISMO (82 poems)
    # =========================================================================
    ("ws", "Versos sencillos/I", "José Martí", "Versos sencillos, I («Yo soy un hombre sincero»)", 1891, "Versos sencillos", "cancion_rima", {}),
    ("ws", "Versos sencillos/V", "José Martí", "Versos sencillos, V («Si ves un monte de espumas»)", 1891, "Versos sencillos", "cancion_rima", {}),
    ("ws", "Versos sencillos/VII", "José Martí", "Versos sencillos, VII («Para Aragón, en España»)", 1891, "Versos sencillos", "cancion_rima", {}),
    ("ws", "Versos sencillos/IX", "José Martí", "La niña de Guatemala (Versos sencillos, IX)", 1891, "Versos sencillos", "romance_balada", {}),
    ("ws", "Versos sencillos/X", "José Martí", "La bailarina española (Versos sencillos, X)", 1891, "Versos sencillos", "romance_balada", {}),
    ("ws", "Versos sencillos/XXIII", "José Martí", "Versos sencillos, XXIII («Yo quiero salir del mundo»)", 1891, "Versos sencillos", "cancion_rima", {"allowedMonths": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]}),
    ("ws", "Versos sencillos/XXV", "José Martí", "Versos sencillos, XXV («Yo pienso, cuando me alegro»)", 1891, "Versos sencillos", "cancion_rima", {}),
    ("ws", "Versos sencillos/XXXIX", "José Martí", "Versos sencillos, XXXIX («Cultivo una rosa blanca»)", 1891, "Versos sencillos", "cancion_rima", {}),
    ("ws", "Mi caballero", "José Martí", "Mi caballero («Por las mañanas, mi pequeñuelo»)", 1882, "Ismaelillo", "cancion_rima", {}),

    ("ws", "Piu Avanti", "Almafuerte", "¡Più avanti! («No te des por vencido, ni aun vencido»)", 1907, "Siete sonetos medicinales", "soneto", {"sourceYear": 1925}),
    ("ws", "Como los bueyes", "Almafuerte", "Como los bueyes", 1906, "Poesías", "soneto", {}),

    ("ws", "La duquesa job", "Manuel Gutiérrez Nájera", "La duquesa Job", 1897, "Poesías", "cancion_rima",
     {"allowLongSummit": True}),
    ("ws", "Para Entonces", "Manuel Gutiérrez Nájera", "Para entonces («Quiero morir cuando decline el día»)", 1896, "Poesías", "elegia_meditacion", {}),
    ("curated", ("najera_de_blanco", "https://archive.org/details/poesasdemanuelg00njgoog"),
     "Manuel Gutiérrez Nájera", "De blanco («¿Qué cosa más blanca que cándido lirio?»)", 1897, "Poesías", "silva_verso_moderno",
     {"allowedMonths": [4]}),
    ("ws", "Non omnis Moriar", "Manuel Gutiérrez Nájera", "Non omnis moriar («¡No moriré del todo, amiga mía!»)", 1897, "Poesías", "elegia_meditacion", {}),
    ("curated", ("najera_mariposas", "https://archive.org/details/poesasdemanuelg00njgoog"),
     "Manuel Gutiérrez Nájera", "Mariposas", 1897, "Poesías", "silva_verso_moderno", {}),

    ("curated", ("casal_elena", "https://archive.org/details/nievecas00casa"),
     "Julián del Casal", "Elena", 1892, "Nieve", "soneto", {"sourceYear": 1893}),
    ("curated", ("casal_nostalgias", "https://archive.org/details/nievecas00casa"),
     "Julián del Casal", "Nostalgias («Suspiro por las regiones»)", 1892, "Nieve", "elegia_meditacion",
     {"allowLongSummit": True, "sourceYear": 1893}),

    ("curated", ("urbina_metamorfosis", "https://archive.org/details/puetasdesoll0000luis"),
     "Luis G. Urbina", "Metamorfosis («Era un cautivo beso enamorado»)", 1910, "Puestas de sol", "silva_verso_moderno", {}),
    ("ws", "Hamlet (Urbina)", "Luis G. Urbina", "Hamlet («Allá va… mudo y triste en la suprema»)", 1898, "Almanaque de las porteñas", "soneto", {}),

    ("ws", "Nocturno (Silva)", "José Asunción Silva", "Nocturno («Una noche, una noche toda llena de perfumes…»)", 1894, "La Lectura", "silva_verso_moderno", {}),
    ("ws", "Los maderos de San Juan", "José Asunción Silva", "Los maderos de San Juan", 1908, "Poesías", "cancion_rima", {}),
    ("ws", "Día de difuntos", "José Asunción Silva", "Día de difuntos", 1908, "Poesías", "elegia_meditacion",
     {"fixedDate": [11, 2], "allowLongSummit": True}),
    ("ws", "Vejeces", "José Asunción Silva", "Vejeces («Las cosas viejas, tristes, desteñidas»)", 1908, "Poesías", "silva_verso_moderno", {}),
    ("ws", "Ars", "José Asunción Silva", "Ars («El verso es vaso santo; poned en él tan solo»)", 1908, "Poesías", "silva_verso_moderno", {}),
    ("ws", "Las voces silenciosas", "José Asunción Silva", "Las voces silenciosas", 1908, "Poesías", "elegia_meditacion", {}),

    ("ws", "Los tres reyes magos", "Rubén Darío", "Los tres Reyes Magos", 1905, "Cantos de vida y esperanza", "cancion_rima",
     {"fixedDate": [1, 6]}),
    ("ws", "Sonatina", "Rubén Darío", "Sonatina («La princesa está triste… ¿Qué tendrá la princesa?»)", 1896, "Prosas profanas y otros poemas", "silva_verso_moderno",
     {"allowedMonths": [4, 5]}),
    ("ws", "Lo fatal", "Rubén Darío", "Lo fatal («Dichoso el árbol, que es apenas sensitivo»)", 1905, "Cantos de vida y esperanza", "elegia_meditacion", {"allowedMonths": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]}),
    ("ws", "Canción de otoño en primavera", "Rubén Darío", "Canción de otoño en primavera («Juventud, divino tesoro»)", 1905, "Cantos de vida y esperanza", "cancion_rima", {}),
    ("ws", "Caupolicán", "Rubén Darío", "Caupolicán («Es algo formidable que vio la vieja raza»)", 1890, "Azul...", "soneto", {}),
    ("ws", "Yo soy aquel que ayer no más decía", "Rubén Darío", "Cantos de vida y esperanza, I («Yo soy aquel que ayer no más decía»)", 1905, "Cantos de vida y esperanza", "silva_verso_moderno",
     {"allowLongSummit": True}),
    ("ws", "A Roosevelt", "Rubén Darío", "A Roosevelt", 1905, "Cantos de vida y esperanza", "oda_himno", {}),
    ("ws", "A Margarita Debayle", "Rubén Darío", "A Margarita Debayle («Margarita, está linda la mar»)", 1910, "Poema del otoño y otros poemas", "romance_balada",
     {"allowLongSummit": True}),
    ("ws", "Marcha triunfal", "Rubén Darío", "Marcha triunfal («¡Ya viene el cortejo!»)", 1905, "Cantos de vida y esperanza", "oda_himno", {}),
    ("ws", "Sinfonía en gris mayor", "Rubén Darío", "Sinfonía en gris mayor", 1896, "Prosas profanas y otros poemas", "romance_balada", {}),
    ("ws", "Letanía de Don Quijote", "Rubén Darío", "Letanía de nuestro señor Don Quijote", 1905, "Cantos de vida y esperanza", "oda_himno",
     {"fixedDate": [4, 23]}),
    ("ws", "Salutación del optimista", "Rubén Darío", "Salutación del optimista («Ínclitas razas ubérrimas»)", 1905, "Cantos de vida y esperanza", "oda_himno", {}),
    ("ws", "Yo persigo una forma", "Rubén Darío", "Yo persigo una forma", 1901, "Prosas profanas y otros poemas", "soneto", {}),
    ("ws", "Ama tu ritmo", "Rubén Darío", "Ama tu ritmo", 1901, "Prosas profanas y otros poemas", "soneto", {}),

    ("ws", "Aún", "Julio Flórez", "Aún", 1905, "Poesías", "soneto", {}),
    ("ws", "Cuando lejos muy lejos, en hondos mares...", "Julio Flórez", "Cuando lejos, muy lejos, en hondos mares", 1909, "Gotas de ajenjo", "elegia_meditacion", {}),

    ("curated", ("freyre_aeternum_vale", "https://archive.org/details/castaliabrbara00jaim"),
     "Ricardo Jaimes Freyre", "Æternum vale («Un Dios misterioso y extraño visita la selva»)", 1899, "Castalia bárbara", "silva_verso_moderno", {}),
    ("curated", ("freyre_siempre", "https://archive.org/details/castaliabrbara00jaim"),
     "Ricardo Jaimes Freyre", "Siempre («¡Tú no sabes cuánto sufro!»)", 1899, "Castalia bárbara", "silva_verso_moderno", {}),

    ("ws", "En paz", "Amado Nervo", "En paz («Muy cerca de mi ocaso, yo te bendigo, vida»)", 1917, "Elevación", "elegia_meditacion", {}),
    ("curated", ("nervo_gratia_plena", "https://es.wikisource.org/wiki/Gratia_Plena"),
     "Amado Nervo", "Gratia plena («Todo en ella encantaba, todo en ella atraía»)", 1920, "La amada inmóvil", "silva_verso_moderno", {}),
    ("curated", ("nervo_el_dia_que_me_quieras", "https://es.wikisource.org/wiki/El_d%C3%ADa_que_me_quieras"),
     "Amado Nervo", "El día que me quieras", 1922, "El arquero divino", "silva_verso_moderno",
     {"allowedMonths": [5, 6]}),
    ("ws", "Cobardía (Nervo)", "Amado Nervo", "Cobardía («Pasó con su madre. ¡Qué rara belleza!»)", 1914, "Serenidad", "silva_verso_moderno", {}),
    ("ws", "A Kempis", "Amado Nervo", "A Kempis («Ha muchos años que busco el yermo»)", 1898, "Místicas", "elegia_meditacion", {}),
    ("ws", "Viejo estribillo", "Amado Nervo", "Viejo estribillo («¿Quién es esa sirena de la voz tan doliente?»)", 1909, "En voz baja", "cancion_rima", {}),
    ("curated", ("nervo_si_una_espina", "https://es.wikisource.org/wiki/Si_una_espina_me_hiere"),
     "Amado Nervo", "Si una espina me hiere", 1917, "Elevación", "elegia_meditacion", {}),

    ("ws", "El loro", "José Juan Tablada", "El loro", 1928, "La feria", "silva_verso_moderno",
     {"allowedMonths": [4]}),
    ("ws", "El alba en la gallera", "José Juan Tablada", "El alba en la gallera", 1928, "La feria", "silva_verso_moderno", {}),

    ("ws", "Los camellos", "Guillermo Valencia", "Los camellos («Dos lánguidos camellos, de elásticas cervices»)", 1899, "Ritos", "silva_verso_moderno", {}),

    ("ws", "Delectación morosa", "Leopoldo Lugones", "Delectación morosa («La tarde, con ligera pincelada»)", 1905, "Los crepúsculos del jardín", "soneto", {}),
    ("ws", "Alma venturosa", "Leopoldo Lugones", "Alma venturosa («Al promediar la tarde de aquel día»)", 1912, "El libro fiel", "soneto", {}),
    ("ws", "El hornero", "Leopoldo Lugones", "El hornero", 1917, "El libro de los paisajes", "romance_balada", {}),
    ("ws", "El picaflor", "Leopoldo Lugones", "El picaflor", 1917, "El libro de los paisajes", "cancion_rima", {}),
    ("ws", "La blanca soledad", "Leopoldo Lugones", "La blanca soledad", 1912, "El libro fiel", "silva_verso_moderno", {}),

    ("curated", ("chocano_blason", "https://archive.org/details/almaamricapoem00choc"),
     "José Santos Chocano", "Blasón («Soy el cantor de América autóctono y salvaje»)", 1906, "Alma América", "soneto", {}),
    ("curated", ("chocano_la_magnolia", "https://archive.org/details/almaamricapoem00choc"),
     "José Santos Chocano", "La magnolia", 1906, "Alma América", "soneto", {}),

    ("ws", "El despertar", "Julio Herrera y Reissig", "El despertar («Alisia y Cloris abren de par en par la puerta»)", 1904, "Los éxtasis de la montaña", "soneto", {}),
    ("ws", "El cura", "Julio Herrera y Reissig", "El cura", 1904, "Los éxtasis de la montaña", "soneto", {}),
    ("ws", "El regreso", "Julio Herrera y Reissig", "El regreso", 1904, "Los éxtasis de la montaña", "soneto", {"allowedMonths": [6, 7, 8]}),
    ("ws", "El ángelus", "Julio Herrera y Reissig", "El ángelus", 1904, "Los éxtasis de la montaña", "soneto", {}),
    ("ws", "Decoración heráldica", "Julio Herrera y Reissig", "Decoración heráldica", 1909, "Los peregrinos de piedra", "soneto", {}),

    # Vaz Ferreira: the cached file is the 1956 reprint (Montevideo, Biblioteca Artigas, vol. 20), whose
    # editorial note says the first edition "apareció a comienzos de 1925, aunque fechado en 1924" and is
    # reprinted "exactamente como en su primera edición". No sourceYear (it would be 1956). Printings
    # before 1931 found for the three poems are listed in SOURCES.md §3 and kept in witnesses/.
    ("curated", ("vaz_ferreira_estrella_misteriosa", "https://archive.org/download/la-isla-de-los-canticos-maria-eugenia-vaz-ferreira/La%20isla%20de%20los%20canticos%20-%20Mar%C3%ADa%20Eugenia%20Vaz%20Ferreira_djvu.txt"),
     "María Eugenia Vaz Ferreira", "La estrella misteriosa", 1925, "La isla de los cánticos", "soneto", {}),
    ("curated", ("vaz_ferreira_holocausto", "https://archive.org/download/la-isla-de-los-canticos-maria-eugenia-vaz-ferreira/La%20isla%20de%20los%20canticos%20-%20Mar%C3%ADa%20Eugenia%20Vaz%20Ferreira_djvu.txt"),
     "María Eugenia Vaz Ferreira", "Holocausto", 1925, "La isla de los cánticos", "soneto", {}),
    ("curated", ("vaz_ferreira_unico_poema", "https://archive.org/download/la-isla-de-los-canticos-maria-eugenia-vaz-ferreira/La%20isla%20de%20los%20canticos%20-%20Mar%C3%ADa%20Eugenia%20Vaz%20Ferreira_djvu.txt"),
     "María Eugenia Vaz Ferreira", "Único poema («Mar sin nombre y sin orillas»)", 1925, "La isla de los cánticos", "elegia_meditacion", {}),

    ("curated", ("matamoros_anhelos", "https://archive.org/download/cien-mejores-poesias-cubanas/cien-mejores-poesias-cubanaas_djvu.txt"),
     "Mercedes Matamoros", "Anhelos («¡Quiero aromar tus rizos abundosos!»)", 1892, "Poesías completas", "soneto",
     {"sourceYear": 1922}),
    ("curated", ("borrero_ultima_rima", "https://archive.org/download/cien-mejores-poesias-cubanas/cien-mejores-poesias-cubanaas_djvu.txt"),
     "Juana Borrero", "Última rima", 1922, "Las cien mejores poesías cubanas", "elegia_meditacion", {}),

    ("ws", "Tarde en el hospital", "Carlos Pezoa Véliz", "Tarde en el hospital", 1912, "Alma chilena", "elegia_meditacion", {}),
    ("ws", "Nada (Pezoa Véliz)", "Carlos Pezoa Véliz", "Nada («Era un pobre diablo que siempre venía»)", 1912, "Alma chilena", "romance_balada", {}),
    ("ws", "Entierro de campo", "Carlos Pezoa Véliz", "Entierro de campo", 1912, "Alma chilena", "romance_balada", {}),

    ("curated", ("barbajacob_vida_profunda", "https://archive.org/details/per_repertorio-americano-1919_repertorio-americano_1926-09-25_13_12"),
     "Porfirio Barba-Jacob", "Canción de la vida profunda", 1926, "Repertorio Americano", "elegia_meditacion",
     {"allowedMonths": [4]}),

    ("ws", "Lo inefable", "Delmira Agustini", "Lo inefable («Yo muero extrañamente… No me mata la vida»)", 1910, "Cantos de la mañana", "soneto", {}),
    ("ws", "El intruso", "Delmira Agustini", "El intruso («Amor, la noche estaba trágica y sollozante»)", 1907, "El libro blanco", "soneto", {}),
    ("ws", "Explosión", "Delmira Agustini", "Explosión («Si la vida es amor, ¡bendita sea!»)", 1907, "El libro blanco", "soneto", {}),
    ("ws", "Nocturno (Agustini)", "Delmira Agustini", "Nocturno («Engarzado en la noche el lago de tu alma»)", 1913, "Los cálices vacíos", "silva_verso_moderno", {}),
    ("ws", "Las alas", "Delmira Agustini", "Las alas («Yo tenía… ¡dos alas!…»)", 1910, "Cantos de la mañana", "silva_verso_moderno", {}),

    ("ws", "El retorno maléfico", "Ramón López Velarde", "El retorno maléfico («Mejor será no regresar al pueblo»)", 1919, "Zozobra", "silva_verso_moderno", {}),
    ("ws", "Mi prima Águeda", "Ramón López Velarde", "Mi prima Águeda", 1916, "La sangre devota", "silva_verso_moderno", {}),
    ("ws", "Hormigas", "Ramón López Velarde", "Hormigas («A la cálida vida que transcurre canora»)", 1919, "Zozobra", "silva_verso_moderno", {}),
    ("ws", "Domingos de provincia", "Ramón López Velarde", "Domingos de provincia", 1916, "La sangre devota", "soneto", {}),
    ("ws", "El candil (López Velarde)", "Ramón López Velarde", "El candil", 1919, "Zozobra", "oda_himno", {}),
    ("ws", "A la patrona de mi pueblo", "Ramón López Velarde", "A la patrona de mi pueblo", 1916, "La sangre devota", "oda_himno", {}),

    ("ws", "El alma en los labios", "Medardo Ángel Silva", "El alma en los labios («Cuando de nuestro amor la llama apasionada»)", 1919, "El Telégrafo", "elegia_meditacion", {}),
    ("ws", "Se va con algo mío", "Medardo Ángel Silva", "Se va con algo mío", 1918, "El árbol del bien y del mal", "elegia_meditacion",
     {"allowedMonths": [4]}),

    # =========================================================================
    # 6. GENERACIÓN DEL 98 Y VANGUARDIA <= 1930 (66 poems)
    # =========================================================================
    ("ws", "Castilla (Unamuno)", "Miguel de Unamuno", "Castilla («Tú me levantas, tierra de Castilla»)", 1907, "Poesías", "oda_himno", {}),
    ("ws", "A mi buitre", "Miguel de Unamuno", "A mi buitre («Este buitre voraz de ceño torvo»)", 1911, "Rosario de sonetos líricos", "soneto", {}),
    ("ws", "Al Dios de España", "Miguel de Unamuno", "Al Dios de España", 1911, "Rosario de sonetos líricos", "soneto", {}),
    ("ws", "Al Tormes", "Miguel de Unamuno", "Al Tormes", 1911, "Rosario de sonetos líricos", "soneto", {}),
    ("curated", ("unamuno_a_la_esperanza", "https://es.wikisource.org/wiki/A_la_esperanza"),
     "Miguel de Unamuno", "A la esperanza", 1911, "Rosario de sonetos líricos", "elegia_meditacion", {}),
    ("ws", "Horas serenas", "Miguel de Unamuno", "Horas serenas", 1925, "De Fuerteventura a París", "soneto", {}),
    ("ws", "Cuando duerme una madre junto al niño", "Miguel de Unamuno", "Cuando duerme una madre junto al niño", 1924, "Teresa", "elegia_meditacion", {}),
    ("ws", "En un cementerio de lugar castellano", "Miguel de Unamuno", "En un cementerio de lugar castellano", 1922, "Andanzas y visiones españolas", "elegia_meditacion",
     {"allowedMonths": [6]}),
    ("ws", "El mar de encinas", "Miguel de Unamuno", "El mar de encinas", 1907, "Poesías", "oda_himno", {}),

    ("curated", ("valle_inclan_rosa_de_melancolia", "https://es.wikisource.org/wiki/Rosa_de_Melancol%C3%ADa"),
     "Ramón María del Valle-Inclán", "Rosa de melancolía", 1920, "El pasajero", "soneto", {}),

    ("ws", "La niña de la lámpara azul", "José María Eguren", "La niña de la lámpara azul", 1916, "La canción de las figuras", "cancion_rima", {}),
    ("ws", "Los robles (José María Eguren)", "José María Eguren", "Los robles", 1911, "Simbólicas", "romance_balada", {}),

    ("curated", ("machado_caminante", "https://es.wikisource.org/wiki/Proverbios_y_cantares_(Campos_de_Castilla)"),
     "Antonio Machado", "Proverbios y cantares, XXIX («Caminante, son tus huellas»)", 1912, "Campos de Castilla", "cancion_rima",
     {"fixedDate": [1, 1]}),
    ("ws", "Retrato (Machado)", "Antonio Machado", "Retrato («Mi infancia son recuerdos de un patio de Sevilla»)", 1912, "Campos de Castilla", "silva_verso_moderno", {}),
    ("ws", "Yo voy soñando caminos", "Antonio Machado", "Yo voy soñando caminos", 1907, "Soledades. Galerías. Otros poemas", "cancion_rima", {}),
    ("ws", "He andado muchos caminos", "Antonio Machado", "He andado muchos caminos", 1907, "Soledades. Galerías. Otros poemas", "romance_balada", {}),
    ("ws", "A un olmo seco", "Antonio Machado", "A un olmo seco («Al olmo viejo, hendido por el rayo»)", 1912, "Campos de Castilla", "oda_himno",
     {"allowedMonths": [5]}),
    ("ws", "La saeta (Machado)", "Antonio Machado", "La saeta («¡Oh la saeta, el cantar!»)", 1917, "Campos de Castilla", "cancion_rima",
     {"allowedMonths": [4]}),
    ("ws", "A orillas del Duero", "Antonio Machado", "A orillas del Duero («Mediaba el mes de julio. Era un hermoso día»)", 1912, "Campos de Castilla", "silva_verso_moderno",
     {"fixedDate": [7, 15]}),
    ("ws", "A José María Palacio", "Antonio Machado", "A José María Palacio («Palacio, buen amigo»)", 1917, "Campos de Castilla", "elegia_meditacion",
     {"allowedMonths": [4]}),
    ("ws", "Anoche cuando dormía...", "Antonio Machado", "Anoche cuando dormía", 1907, "Soledades. Galerías. Otros poemas", "cancion_rima", {}),
    ("ws", "Recuerdo infantil", "Antonio Machado", "Recuerdo infantil («Una tarde parda y fría»)", 1907, "Soledades. Galerías. Otros poemas", "romance_balada", {}),
    ("ws", "Las moscas (Machado)", "Antonio Machado", "Las moscas («Vosotras, las familiares»)", 1907, "Soledades. Galerías. Otros poemas", "cancion_rima",
     {"allowedMonths": [4]}),
    ("ws", "El limonero lánguido suspende", "Antonio Machado", "VII («El limonero lánguido suspende»)", 1907, "Soledades. Galerías. Otros poemas", "silva_verso_moderno",
     {"allowedMonths": [3]}),
    ("ws", "Allá en las tierras altas", "Antonio Machado", "CXXI («Allá, en las tierras altas»)", 1917, "Campos de Castilla", "elegia_meditacion", {}),
    ("ws", "Soñé que tu me llevabas", "Antonio Machado", "CXXII («Soñé que tú me llevabas»)", 1917, "Campos de Castilla", "elegia_meditacion", {}),

    ("ws", "El camino de nuestra casa", "Evaristo Carriego", "El camino de nuestra casa", 1913, "La canción del barrio", "elegia_meditacion", {}),
    ("ws", "El alma del suburbio (poesía)", "Evaristo Carriego", "El alma del suburbio", 1908, "Misas herejes", "silva_verso_moderno", {}),
    ("ws", "En el barrio", "Evaristo Carriego", "En el barrio", 1908, "Misas herejes", "cancion_rima", {}),

    ("ws", "Tu me quieres blanca", "Alfonsina Storni", "Tú me quieres blanca", 1918, "El dulce daño", "oda_himno", {}),
    ("ws", "Hombre pequeñito...", "Alfonsina Storni", "Hombre pequeñito", 1919, "Irremediablemente", "cancion_rima", {}),
    ("ws", "Peso ancestral", "Alfonsina Storni", "Peso ancestral («Tú me dijiste: no lloró mi padre»)", 1919, "Irremediablemente", "elegia_meditacion", {}),
    ("ws", "Cuadrados y ángulos", "Alfonsina Storni", "Cuadrados y ángulos («Casas enfiladas, casas enfiladas»)", 1918, "El dulce daño", "silva_verso_moderno", {}),
    ("ws", "Dos palabras", "Alfonsina Storni", "Dos palabras («Esta noche al oído me has dicho dos palabras»)", 1918, "El dulce daño", "silva_verso_moderno", {}),
    ("ws", "Dolor (Storni)", "Alfonsina Storni", "Dolor («Quisiera esta tarde divina de octubre»)", 1925, "Ocre", "silva_verso_moderno",
     {"allowedMonths": [10]}),
    ("ws", "Alma desnuda", "Alfonsina Storni", "Alma desnuda", 1919, "Irremediablemente", "elegia_meditacion", {}),
    ("ws", "El dulce daño", "Alfonsina Storni", "El dulce daño («Me ha picado una abeja»)", 1918, "El dulce daño", "soneto", {}),
    ("ws", "Esta tarde", "Alfonsina Storni", "Esta tarde", 1920, "Languidez", "elegia_meditacion", {}),
    ("ws", "Palabras a mi madre", "Alfonsina Storni", "Palabras a mi madre", 1925, "Ocre", "soneto", {}),

    ("ws", "Los heraldos negros", "César Vallejo", "Los heraldos negros («Hay golpes en la vida, tan fuertes… ¡Yo no sé!»)", 1919, "Los heraldos negros", "elegia_meditacion", {}),
    ("ws", "Los dados eternos", "César Vallejo", "Los dados eternos («Dios mío, estoy llorando el ser que vivo»)", 1919, "Los heraldos negros", "elegia_meditacion", {}),
    ("ws", "A mi hermano Miguel", "César Vallejo", "A mi hermano Miguel («Hermano, hoy estoy en el poyo de la casa»)", 1919, "Los heraldos negros", "elegia_meditacion",
     {"allowedMonths": [8]}),
    ("ws", "Idilio muerto", "César Vallejo", "Idilio muerto («¿Qué estará haciendo esta hora mi andina y dulce Rita?»)", 1919, "Los heraldos negros", "soneto",
     {"allowedMonths": [5]}),
    ("ws", "La cena miserable", "César Vallejo", "La cena miserable («¡Hasta cuándo estaremos esperando!»)", 1919, "Los heraldos negros", "elegia_meditacion", {}),
    ("ws", "El pan nuestro", "César Vallejo", "El pan nuestro («Se bebe el desayuno… Húmeda tierra»)", 1919, "Los heraldos negros", "silva_verso_moderno", {}),
    ("ws", "Los pasos lejanos", "César Vallejo", "Los pasos lejanos («Mi padre duerme. Su semblante augusto»)", 1919, "Los heraldos negros", "elegia_meditacion", {}),
    ("ws", "Ágape", "César Vallejo", "Ágape («Hoy no ha venido nadie a preguntar»)", 1919, "Los heraldos negros", "elegia_meditacion", {}),
    ("ws", "Dios(Cesar Vallejo)", "César Vallejo", "Dios («Siento a Dios que camina»)", 1919, "Los heraldos negros", "oda_himno", {}),
    ("ws", "Espergesia", "César Vallejo", "Espergesia («Yo nací un día que Dios estuvo enfermo»)", 1919, "Los heraldos negros", "silva_verso_moderno", {}),
    ("ws", "Heces", "César Vallejo", "Heces («Esta tarde llueve, como nunca; y no»)", 1919, "Los heraldos negros", "silva_verso_moderno", {}),
    ("ws", "Trilce/III", "César Vallejo", "Trilce, III («Las personas mayores»)", 1922, "Trilce", "silva_verso_moderno", {}),

    ("curated", ("lorca_romance_sonambulo", "https://es.wikisource.org/wiki/Romance_son%C3%A1mbulo"),
     "Federico García Lorca", "Romance sonámbulo", 1928, "Primer romancero gitano", "romance_balada",
     {"allowLongSummit": True}),
    ("curated", ("lorca_romance_de_la_luna_luna", "https://es.wikisource.org/wiki/Romance_de_la_luna,_luna"),
     "Federico García Lorca", "Romance de la luna, luna", 1928, "Primer romancero gitano", "romance_balada", {}),
    ("curated", ("lorca_la_monja_gitana", "https://es.wikisource.org/wiki/La_monja_gitana"),
     "Federico García Lorca", "La monja gitana", 1928, "Primer romancero gitano", "romance_balada", {}),
    ("ws", "Reyerta", "Federico García Lorca", "Reyerta", 1928, "Primer romancero gitano", "romance_balada", {}),
    ("ws", "Romance de la pena negra", "Federico García Lorca", "Romance de la pena negra", 1928, "Primer romancero gitano", "romance_balada", {}),
    ("ws", "Prendimiento de Antoñito el Camborio en el camino a Sevilla", "Federico García Lorca", "Prendimiento de Antoñito el Camborio en el camino de Sevilla", 1928, "Primer romancero gitano", "romance_balada", {}),
    ("ws", "Muerte de Antoñito el Camborio", "Federico García Lorca", "Muerte de Antoñito el Camborio", 1928, "Primer romancero gitano", "romance_balada", {}),
    ("ws", "Canción del jinete", "Federico García Lorca", "Canción de jinete («Córdoba. Lejana y sola»)", 1927, "Canciones", "cancion_rima", {}),
    ("ws", "Despedida (Lorca)", "Federico García Lorca", "Despedida («Si muero, dejad el balcón abierto»)", 1927, "Canciones", "cancion_rima", {}),
    ("ws", "Cazador", "Federico García Lorca", "Cazador («¡Alto pinar!»)", 1927, "Canciones", "cancion_rima", {}),
    ("ws", "Caracola", "Federico García Lorca", "Caracola", 1927, "Canciones", "cancion_rima", {}),
    ("ws", "Arbolé arbolé", "Federico García Lorca", "Arbolé, arbolé", 1927, "Canciones", "cancion_rima", {}),
    ("ws", "Canción del naranjo seco", "Federico García Lorca", "Canción del naranjo seco", 1927, "Canciones", "cancion_rima", {}),
    ("ws", "La balada del agua del mar", "Federico García Lorca", "La balada del agua del mar", 1921, "Libro de poemas", "cancion_rima", {}),
    ("ws", "Alba (Lorca)", "Federico García Lorca", "Alba («Mi corazón oprimido»)", 1921, "Libro de poemas", "cancion_rima", {}),
]


# First editions that a cached piece attests for poems taken from the two anthologies
# (Gutenberg #65880 and #41810), which do not date individual poems. Nothing is filled from memory:
# - Ford, A Spanish Anthology (Gutenberg #41810), NOTES, "GARCILASO DE LA VEGA": "His verses, along
#   with those of Boscán, were first published by the latter's widow in 1543."
# - Ibid., "THE ARGENSOLAS": "The Rimas of the brothers, first published by the son of Lupercio in 1634".
# Every other anthology-sourced poem keeps year = null and collection = "".
ANTHOLOGY_COLOPHONS_ATTESTED_IN_CACHE: dict[str, tuple[int, str]] = {
    "Garcilaso de la Vega": (1543, "Las obras de Boscán y algunas de Garcilaso de la Vega"),
    "Bartolomé Leonardo de Argensola": (1634, "Rimas"),
    "Lupercio Leonardo de Argensola": (1634, "Rimas"),
}


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFD", s).lower()
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[\W_]+", "", s)


def main():
    print(f"Total curated POEM_SPECS: {len(POEM_SPECS)}")
    if len(POEM_SPECS) != 365:
        print(f"NOTE: POEM_SPECS has {len(POEM_SPECS)} items (target = 365)")

    mp_poems = parse_65880()

    # Load already-fetched Wikisource pages from ws_resolved_cache.json + fetch any missing gently
    ws_cache_path = CUR_DIR / "ws_resolved_cache.json"
    ws_texts = json.loads(ws_cache_path.read_text(encoding="utf-8")) if ws_cache_path.exists() else {}
    ws_pages = [ref for kind, ref, *_ in POEM_SPECS if kind == "ws" and not ws_texts.get(ref)]
    if ws_pages:
        ws_texts.update(batch_fetch_poems(ws_pages, batch_size=15))
        ws_cache_path.write_text(json.dumps(ws_texts, ensure_ascii=False, indent=2), encoding="utf-8")

    entries = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()

    for idx, (kind, ref, author, title, year, collection, style, opts) in enumerate(POEM_SPECS, 1):
        assert author in AUTHORS, f"Unknown author '{author}'"
        birth, death, era, country, is_woman = AUTHORS[author]
        if death is not None:
            assert death <= 1945, f"Death > 1945 for {author}: {death}"
        if year is not None:
            assert year <= 1930, f"Year > 1930 for {title}: {year}"

        raw_text = None
        src_url = ""
        if kind == "curated":
            vkey, src_url = ref
            raw_text = VERBATIM_CURATED_TEXTS[vkey]
        elif kind == "mp":
            raw_text = mp_poems[ref]["text"]
            src_url = "https://www.gutenberg.org/ebooks/65880"
        elif kind == "ford":
            raw_text = extract_from_41810(ref[0], ref[1])
            src_url = "https://www.gutenberg.org/ebooks/41810"
        elif kind == "ws":
            raw_text = ws_texts.get(ref)
            src_url = f"https://es.wikisource.org/wiki/{ref.replace(' ', '_')}"
        else:
            raise ValueError(f"Unknown kind {kind}")

        assert raw_text, f"Missing text for #{idx} {author} — {title} ({kind}:{ref})"

        # Inspect whether a 14-line poem is actually a sonnet before polishing
        prelim_lines = [l for l in raw_text.splitlines() if l.strip()]
        text = polish_spanish_poem(title, style, raw_text)
        non_empty = [ln for ln in text.splitlines() if ln.strip()]
        stanzas = [st for st in text.split("\n\n") if st.strip()]
        stanza_sizes = [len([l for l in st.splitlines() if l.strip()]) for st in stanzas]

        # Auto-verify incipit in title («...») matches actual poem opening
        m_inc = re.search(r"«([^»]+)»", title)
        if m_inc and not title.startswith("Introducción"):
            inc_k = norm_key(m_inc.group(1))[:18]
            open_k = norm_key(" ".join(non_empty[:3]))
            if len(inc_k) >= 8 and inc_k not in open_k:
                raise ValueError(
                    f"Title incipit '{m_inc.group(1)}' does not match opening '{non_empty[0]}' in {author} — {title}"
                )

        # Auto-verify sonnet label consistency
        if len(non_empty) == 14 and stanza_sizes == [4, 4, 3, 3] and style != "soneto":
            raise ValueError(f"14-line sonnet-shaped poem not tagged soneto: {author} — {title} ({style})")
        if style == "soneto" and (len(non_empty) != 14 or stanza_sizes != [4, 4, 3, 3]):
            raise ValueError(f"soneto does not have 4+4+3+3 (got {len(non_empty)}L {stanza_sizes}): {author} — {title}")

        ta = (norm_key(author), norm_key(title))
        tk = norm_key(text)
        ok = tk[:55]
        assert ta not in seen_ta, f"Duplicate (author, title): {author} — {title}"
        assert tk not in seen_text, f"Duplicate text: {author} — {title}"
        assert len(ok) < 30 or ok not in seen_open, f"Duplicate opening: {author} — {title}"
        seen_ta.add(ta)
        seen_text.add(tk)
        seen_open.add(ok)

        # Enforce CORPUS_RULES.md §1.2 (attested colophon only on anthology-sourced poems)
        opts_out = dict(opts)
        if src_url == "https://www.gutenberg.org/ebooks/65880":
            opts_out.setdefault("sourceYear", 1908)
            year = None
            collection = "Romancero viejo" if "Romancero viejo" in author else ""
            if author in ANTHOLOGY_COLOPHONS_ATTESTED_IN_CACHE:
                year, collection = ANTHOLOGY_COLOPHONS_ATTESTED_IN_CACHE[author]
        elif src_url == "https://www.gutenberg.org/ebooks/41810":
            # The cached transcription of Ford carries only "Copyright, 1901" on its title page
            opts_out.setdefault("sourceYear", 1901)
            if author in ANTHOLOGY_COLOPHONS_ATTESTED_IN_CACHE:
                year, collection = ANTHOLOGY_COLOPHONS_ATTESTED_IN_CACHE[author]
            # Only keep (year, collection) when explicitly attested in Ford #41810 NOTES
            if (year, collection) not in (
                (1605, "Don Quijote de la Mancha"),
                (1605, "Flores de poetas ilustres"),
                (1612, "Pastores de Belén"),
            ):
                year = None
                collection = ""
        elif kind == "ws" and isinstance(ref, str):
            # Record attested pre-1931 edition sourceYear where Wikisource transcludes a specific reprint
            if ref.startswith("Rimas (Bécquer, 1925)/"):
                opts_out.setdefault("sourceYear", 1925)
            elif ref in ("Escrito está en mi alma vuestro gesto", "Oh dulces prendas, por mí mal halladas",
                         "Hermosas ninfas, que, en el río metidas", "A Dafne ya los brazos le crecían",
                         "En tanto que de rosa y azucena", "¡Oh hado esecutivo en mis dolores",
                         "Pasando el mar Leandro el animoso"):
                opts_out.setdefault("sourceYear", 1919)
            elif ref in ("A la muerte de Torrijos y sus compañeros",):
                opts_out.setdefault("sourceYear", 1876)
            elif ref in ("A Voltaire",):
                opts_out.setdefault("sourceYear", 1895)
            elif ref in ("Canción de otoño en primavera", "Marcha triunfal", "Salutación del optimista"):
                opts_out.setdefault("sourceYear", 1918)
            elif ref in ("Los camellos",):
                opts_out.setdefault("sourceYear", 1914)
            elif ref in ("Tarde en el hospital", "Nada (Pezoa Véliz)", "Entierro de campo"):
                opts_out.setdefault("sourceYear", 1927)
            elif ref in ("La niña de la lámpara azul",):
                opts_out.setdefault("sourceYear", 1922)
            elif ref in ("He andado muchos caminos", "Recuerdo infantil", "El limonero lánguido suspende"):
                opts_out.setdefault("sourceYear", 1919)
        elif src_url == "https://es.wikisource.org/wiki/La_cigarra_y_la_hormiga_(Samaniego)":
            opts_out.setdefault("sourceYear", 1882)

        entry = {
            "title": title,
            "author": author,
            "authorBirth": birth,
            "authorDeath": death,
            "year": year,
            "collection": collection,
            "era": era,
            "style": style,
            "text": text,
            "source": src_url,
            "_country": country,
            "_woman": is_woman,
        }
        if isinstance(year, int) and isinstance(death, int) and year > death:
            entry["posthumousPre1931"] = True

        # Authentic stanzaic enjambement across genuine stanza boundaries (4+4+3+3 sonnets or regular stanzas)
        if re.search(r",\s*\n\n\s*[a-záéíóúüñ]", text):
            entry["allowMidSentenceBreak"] = True

        for k, v in opts_out.items():
            entry[k] = v

        entries.append(entry)

    # Every reading adopted against the declared source must be in the built poem, and the source's
    # reading must be gone: a rebuild cannot silently lose or duplicate an emendation.
    for key_sub, source_reading, adopted, witness in WITNESSED_READINGS:
        hits = [e for e in entries if e["title"] == key_sub] or [e for e in entries if key_sub in e["title"]]
        if len(hits) != 1:
            raise SystemExit(f"WITNESSED_READINGS: '{key_sub}' matches {len(hits)} titles (expected 1)")
        if adopted not in hits[0]["text"] or source_reading in hits[0]["text"]:
            raise SystemExit(f"WITNESSED_READINGS: '{adopted}' not in force in {hits[0]['title']} ({witness})")

    print(f"\nBuilt {len(entries)} entries.")
    if len(entries) != 365:
        raise SystemExit(f"ERROR: Expected 365 poems, got {len(entries)}")

    raw_path = CUR_DIR / "raw_es.json"
    # Save clean raw_es.json (keeping schedule_corpus fields, saving stats separately)
    stats = {
        "poets": len(Counter(e["author"] for e in entries)),
        "women_poets": len({e["author"] for e in entries if e["_woman"]}),
        "women_poems": sum(1 for e in entries if e["_woman"]),
        "countries": dict(Counter(e["_country"] for e in entries).most_common()),
        "eras": dict(Counter(e["era"] for e in entries)),
        "styles": dict(Counter(e["style"] for e in entries)),
        "top_authors": Counter(e["author"] for e in entries).most_common(15),
    }
    (CUR_DIR / "stats_es.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    raw_clean = []
    for e in entries:
        d = {k: v for k, v in e.items() if not k.startswith("_")}
        raw_clean.append(d)
    raw_path.write_text(json.dumps(raw_clean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("=== STATS ===")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
