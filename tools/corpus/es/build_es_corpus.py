#!/usr/bin/env python3
"""
Master builder for the 365-poem Spanish public-domain canon (es).
Every text is fetched verbatim from Project Gutenberg (#65880 Menéndez Pelayo, #41810 J.D.M. Ford)
or es.wikisource.org via ws_batch_es.py. Zero invented/memorized lines.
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
from wikisource_helper import clean_poem_text

# Author metadata: name -> (birth, death, era)
AUTHORS = {
    "Anónimo (Romancero viejo)": (None, None, "edad_media_renacimiento"),
    "Gonzalo de Berceo": (1197, 1264, "edad_media_renacimiento"),
    "Juan Ruiz, Arcipreste de Hita": (1283, 1350, "edad_media_renacimiento"),
    "Marqués de Santillana": (1398, 1458, "edad_media_renacimiento"),
    "Jorge Manrique": (1440, 1479, "edad_media_renacimiento"),
    "Comendador Escribá": (1460, 1520, "edad_media_renacimiento"),
    "Gil Vicente": (1465, 1536, "edad_media_renacimiento"),
    "Juan del Encina": (1468, 1529, "edad_media_renacimiento"),
    "Cristóbal de Castillejo": (1490, 1550, "edad_media_renacimiento"),
    "Juan Boscán": (1492, 1542, "edad_media_renacimiento"),
    "Garcilaso de la Vega": (1501, 1536, "edad_media_renacimiento"),
    "Santa Teresa de Jesús": (1515, 1582, "edad_media_renacimiento"),
    "Fernando de Acuña": (1520, 1580, "edad_media_renacimiento"),
    "Gutierre de Cetina": (1520, 1557, "edad_media_renacimiento"),
    "Fray Luis de León": (1527, 1591, "edad_media_renacimiento"),
    "Baltasar del Alcázar": (1530, 1606, "edad_media_renacimiento"),
    "Fernando de Herrera": (1534, 1597, "edad_media_renacimiento"),
    "Francisco de la Torre": (1534, 1594, "edad_media_renacimiento"),
    "San Juan de la Cruz": (1542, 1591, "edad_media_renacimiento"),
    "Anónimo": (None, None, "edad_media_renacimiento"),
    # Siglo de Oro / Barroco
    "Lupercio Leonardo de Argensola": (1559, 1613, "siglo_de_oro_barroco"),
    "Luis de Góngora": (1561, 1627, "siglo_de_oro_barroco"),
    "Bartolomé Leonardo de Argensola": (1562, 1631, "siglo_de_oro_barroco"),
    "Lope de Vega": (1562, 1635, "siglo_de_oro_barroco"),
    "Juan de Arguijo": (1567, 1622, "siglo_de_oro_barroco"),
    "Rodrigo Caro": (1573, 1647, "siglo_de_oro_barroco"),
    "Tirso de Molina": (1579, 1648, "siglo_de_oro_barroco"),
    "Francisco de Quevedo": (1580, 1645, "siglo_de_oro_barroco"),
    "Francisco de Rioja": (1583, 1659, "siglo_de_oro_barroco"),
    "Esteban Manuel de Villegas": (1589, 1669, "siglo_de_oro_barroco"),
    "Pedro Calderón de la Barca": (1600, 1681, "siglo_de_oro_barroco"),
    "Sor Juana Inés de la Cruz": (1648, 1695, "siglo_de_oro_barroco"),
    # Ilustración y Romanticismo
    "José Cadalso": (1741, 1782, "ilustracion_romanticismo"),
    "Félix María Samaniego": (1745, 1801, "ilustracion_romanticismo"),
    "Tomás de Iriarte": (1750, 1791, "ilustracion_romanticismo"),
    "Juan Meléndez Valdés": (1754, 1817, "ilustracion_romanticismo"),
    "Leandro Fernández de Moratín": (1760, 1828, "ilustracion_romanticismo"),
    "Manuel María de Arjona": (1771, 1820, "ilustracion_romanticismo"),
    "Manuel José Quintana": (1772, 1857, "ilustracion_romanticismo"),
    "Alberto Lista": (1775, 1848, "ilustracion_romanticismo"),
    "Andrés Bello": (1781, 1865, "ilustracion_romanticismo"),
    "Duque de Rivas": (1791, 1865, "ilustracion_romanticismo"),
    "José María Heredia": (1803, 1839, "ilustracion_romanticismo"),
    "Juan Arolas": (1805, 1849, "ilustracion_romanticismo"),
    "José de Espronceda": (1808, 1842, "ilustracion_romanticismo"),
    "Gabriel de la Concepción Valdés (Plácido)": (1809, 1844, "ilustracion_romanticismo"),
    "Nicomedes Pastor Díaz": (1811, 1863, "ilustracion_romanticismo"),
    "Gertrudis Gómez de Avellaneda": (1814, 1873, "ilustracion_romanticismo"),
    "Enrique Gil y Carrasco": (1815, 1846, "ilustracion_romanticismo"),
    "José Zorrilla": (1817, 1893, "ilustracion_romanticismo"),
    "Pablo Piferrer": (1818, 1848, "ilustracion_romanticismo"),
    "Carolina Coronado": (1820, 1911, "ilustracion_romanticismo"),
    # Posromanticismo y Siglo XIX
    "Ramón de Campoamor": (1817, 1901, "posromanticismo_XIX"),
    "José Selgas": (1822, 1882, "posromanticismo_XIX"),
    "Adelardo López de Ayala": (1828, 1879, "posromanticismo_XIX"),
    "Manuel del Palacio": (1831, 1906, "posromanticismo_XIX"),
    "Rafael Pombo": (1833, 1912, "posromanticismo_XIX"),
    "Gaspar Núñez de Arce": (1834, 1903, "posromanticismo_XIX"),
    "José Hernández": (1834, 1886, "posromanticismo_XIX"),
    "Gustavo Adolfo Bécquer": (1836, 1870, "posromanticismo_XIX"),
    "Rosalía de Castro": (1837, 1885, "posromanticismo_XIX"),
    "Jorge Isaacs": (1837, 1895, "posromanticismo_XIX"),
    "Olegario Víctor Andrade": (1839, 1882, "posromanticismo_XIX"),
    "Manuel Acuña": (1849, 1873, "posromanticismo_XIX"),
    "Salvador Díaz Mirón": (1853, 1928, "posromanticismo_XIX"),
    # Modernismo
    "José Martí": (1853, 1895, "modernismo"),
    "Almafuerte": (1854, 1917, "modernismo"),
    "Manuel Gutiérrez Nájera": (1859, 1895, "modernismo"),
    "José Asunción Silva": (1865, 1896, "modernismo"),
    "Rubén Darío": (1867, 1916, "modernismo"),
    "Julio Flórez": (1867, 1923, "modernismo"),
    "Amado Nervo": (1870, 1919, "modernismo"),
    "Guillermo Valencia": (1873, 1943, "modernismo"),
    "Leopoldo Lugones": (1874, 1938, "modernismo"),
    "Julio Herrera y Reissig": (1875, 1910, "modernismo"),
    "Delmira Agustini": (1886, 1914, "modernismo"),
    "Ramón López Velarde": (1888, 1921, "modernismo"),
    "Medardo Ángel Silva": (1898, 1919, "modernismo"),
    # Generación del 98 y Vanguardia (<= 1930)
    "Miguel de Unamuno": (1864, 1936, "generacion_98_vanguardia"),
    "Ramón María del Valle-Inclán": (1866, 1936, "generacion_98_vanguardia"),
    "José María Eguren": (1874, 1942, "generacion_98_vanguardia"),
    "Antonio Machado": (1875, 1939, "generacion_98_vanguardia"),
    "Evaristo Carriego": (1883, 1912, "generacion_98_vanguardia"),
    "Alfonsina Storni": (1892, 1938, "generacion_98_vanguardia"),
    "César Vallejo": (1892, 1938, "generacion_98_vanguardia"),
    "Federico García Lorca": (1898, 1936, "generacion_98_vanguardia"),
}


# Each tuple: (src_kind, src_ref, author, title, year, collection, style)
# src_kind: "mp" (Menéndez Pelayo #65880 poem int), "ford" ((start, end) in #41810),
#           "ws" (es.wikisource page str), "ws_join" (list of es.wikisource subpages joined)
CANDIDATES = [
    # =========================================================================
    # 1. EDAD MEDIA Y RENACIMIENTO (~62 candidates)
    # =========================================================================
    ("mp", 3, "Anónimo (Romancero viejo)", "Romance de Abenámar", 1480, "Romancero viejo", "romance_balada"),
    ("mp", 4, "Anónimo (Romancero viejo)", "Romance del rey moro que perdió Alhama", 1485, "Romancero viejo", "romance_balada"),
    ("mp", 5, "Anónimo (Romancero viejo)", "Romance de Rosa fresca", 1490, "Romancero viejo", "romance_balada"),
    ("mp", 6, "Anónimo (Romancero viejo)", "Romance de Fontefrida", 1490, "Romancero viejo", "romance_balada"),
    ("mp", 7, "Anónimo (Romancero viejo)", "Romance de Blanca-niña", 1490, "Romancero viejo", "romance_balada"),
    ("mp", 8, "Anónimo (Romancero viejo)", "Romance del conde Arnaldos", 1490, "Romancero viejo", "romance_balada"),
    ("mp", 9, "Anónimo (Romancero viejo)", "Romance de la hija del rey de Francia", 1495, "Romancero viejo", "romance_balada"),
    ("mp", 10, "Anónimo (Romancero viejo)", "Romance de doña Alda", 1495, "Romancero viejo", "romance_balada"),
    ("ws", "En las almenas de Toro...", "Anónimo (Romancero viejo)", "Romance de las almenas de Toro", 1500, "Romancero viejo", "romance_balada"),
    ("ws", "La mañana de San Juan...", "Anónimo (Romancero viejo)", "Romance de la mañana de San Juan", 1500, "Romancero viejo", "romance_balada"),

    ("ford", ("CÁNTICA DE LA VIRGEN", "Juan Ruiz"), "Gonzalo de Berceo", "Cántica de la Virgen («Eya velar»)", 1245, "El duelo de la Virgen", "cancion_rima"),
    ("ford", ("DE LAS PROPIEDADES QUE LAS DUENNAS CHICAS HAN", "CANTIGA DE CIEGOS"), "Juan Ruiz, Arcipreste de Hita", "Elogio de las dueñas chicas", 1343, "Libro de buen amor", "elegia_meditacion"),

    ("mp", 1, "Marqués de Santillana", "Serranilla de la Finojosa («Moza tan fermosa»)", 1440, "Serranillas", "cancion_rima"),
    ("ws", "Illiana, la serrana de Lozoyuela", "Marqués de Santillana", "Serranilla de Lozoyuela", 1440, "Serranillas", "cancion_rima"),
    ("ws", "Lejos de vos", "Marqués de Santillana", "Soneto («Lejos de vos y cerca de cuidado»)", 1444, "Sonetos fechos al itálico modo", "soneto"),
    ("ws", "Cuando yo veo a la gentil criatura", "Marqués de Santillana", "Soneto («Cuando yo veo la gentil criatura»)", 1444, "Sonetos fechos al itálico modo", "soneto"),

    ("ws_join", ["Coplas por la muerte de su padre/1", "Coplas por la muerte de su padre/2", "Coplas por la muerte de su padre/3"], "Jorge Manrique", "Coplas por la muerte de su padre (I–III: «Recuerde el alma dormida»)", 1476, "Coplas por la muerte de su padre", "elegia_meditacion"),
    ("ws", "Canción: Es una muerte escondida", "Jorge Manrique", "Canción («Es una muerte escondida»)", 1475, "Cancionero", "cancion_rima"),
    ("ws", "Canción: No tardes, Muerte, que muero", "Jorge Manrique", "Canción («No tardes, Muerte, que muero»)", 1475, "Cancionero", "cancion_rima"),
    ("ws", "Canción: Quien no estuviese en presencia", "Jorge Manrique", "Canción («Quien no estuviese en presencia»)", 1475, "Cancionero", "cancion_rima"),
    ("ws", "Canción: Cada vez que mi memoria", "Jorge Manrique", "Canción («Cada vez que mi memoria»)", 1475, "Cancionero", "cancion_rima"),
    ("ws", "Diciendo qué cosa es amor", "Jorge Manrique", "Diciendo qué cosa es amor", 1475, "Cancionero", "elegia_meditacion"),

    ("ford", ("(End of fifteenth century)\n\n\nCANCIÓN", "Juan Álvarez Gato"), "Comendador Escribá", "Canción («Ven, muerte, tan escondida»)", 1511, "Cancionero general", "cancion_rima"),

    ("ws", "Mas vale trocar", "Juan del Encina", "Más vale trocar", 1496, "Cancionero", "cancion_rima"),
    ("ws", "Ay triste que vengo", "Juan del Encina", "¡Ay, triste, que vengo!", 1496, "Cancionero", "cancion_rima"),
    ("ws", "Montesina era la garça", "Juan del Encina", "Montesina era la garza", 1496, "Cancionero", "romance_balada"),
    ("ws", "Mi libertad en sossiego", "Juan del Encina", "Romance («Mi libertad en sosiego»)", 1496, "Cancionero", "romance_balada"),

    ("ws", "Del rosal vengo, mi madre", "Gil Vicente", "Del rosal vengo, mi madre", 1520, "Cancionero", "cancion_rima"),
    ("ws", "Dicen que me case yo", "Gil Vicente", "Dicen que me case yo", 1523, "Farsa de Inés Pereira", "cancion_rima"),
    ("ws", "En la huerta nace la rosa", "Gil Vicente", "En la huerta nace la rosa", 1525, "Triunfo del invierno", "cancion_rima"),
    ("ws", "Halcón que se atreve", "Gil Vicente", "Halcón que se atreve con garza guerrera", 1525, "Comedia de Rubena", "cancion_rima"),
    ("ws", "Por Mayo era, por Mayo", "Gil Vicente", "Romance del prisionero («Por mayo era, por mayo»)", 1500, "Romancero", "romance_balada"),

    ("ws", "Al amor (Cristóbal de Castillejo)", "Cristóbal de Castillejo", "Al Amor", 1545, "Obras de amores", "cancion_rima"),

    ("ws", "Dulce soñar y dulce congojarme", "Juan Boscán", "Soneto («Dulce soñar y dulce congojarme»)", 1543, "Las obras de Boscán", "soneto"),
    ("ws", "Quien dice que la ausencia causa olvido", "Juan Boscán", "Soneto («Quien dice que la ausencia causa olvido»)", 1543, "Las obras de Boscán", "soneto"),
    ("ws", "Como aquel que en soñar gusto recibe", "Juan Boscán", "Soneto («Como aquel que en soñar gusto recibe»)", 1543, "Las obras de Boscán", "soneto"),

    ("ws", "Cuando me paro a contemplar mi estado (Garcilaso de la Vega)", "Garcilaso de la Vega", "Soneto I («Cuando me paro a contemplar mi estado»)", 1543, "Poesías", "soneto"),
    ("ws", "Escrito está en mi alma vuestro gesto", "Garcilaso de la Vega", "Soneto V («Escrito está en mi alma vuestro gesto»)", 1543, "Poesías", "soneto"),
    ("ws", "Oh dulces prendas, por mí mal halladas", "Garcilaso de la Vega", "Soneto X («¡Oh dulces prendas por mí mal halladas!»)", 1543, "Poesías", "soneto"),
    ("ws", "Hermosas ninfas, que, en el río metidas", "Garcilaso de la Vega", "Soneto XI («Hermosas ninfas, que en el río metidas»)", 1543, "Poesías", "soneto"),
    ("ws", "A Dafne ya los brazos le crecían", "Garcilaso de la Vega", "Soneto XIII («A Dafne ya los brazos le crecían»)", 1543, "Poesías", "soneto"),
    ("ws", "En tanto que de rosa y azucena", "Garcilaso de la Vega", "Soneto XXIII («En tanto que de rosa y azucena»)", 1543, "Poesías", "soneto"),
    ("ws", "¡Oh hado esecutivo en mis dolores", "Garcilaso de la Vega", "Soneto XXV («¡Oh hado ejecutivo en mis dolores!»)", 1543, "Poesías", "soneto"),
    ("ws", "Pasando el mar Leandro el animoso", "Garcilaso de la Vega", "Soneto XXIX («Pasando el mar Leandro el animoso»)", 1543, "Poesías", "soneto"),
    ("mp", 12, "Garcilaso de la Vega", "Canción V («A la flor de Gnido»)", 1543, "Poesías", "oda_himno"),

    ("ford", ("Fernando de Acuña\n\n(† 1580?)\n\n\nSONETO", "Gutierre de Cetina"), "Fernando de Acuña", "Soneto («Cuando era nuevo el mundo y producía»)", 1591, "Varias poesías", "soneto"),
    ("mp", 13, "Gutierre de Cetina", "Madrigal («Ojos claros, serenos»)", 1554, "Poesías", "cancion_rima"),

    ("ws", "Nada te turbe", "Santa Teresa de Jesús", "Nada te turbe", 1580, "Poesías", "elegia_meditacion"),
    ("ws", "Vivo sin vivir en mí", "Santa Teresa de Jesús", "Vivo sin vivir en mí", 1571, "Poesías", "cancion_rima"),
    ("ws", "Vuestra soy, para vos nací", "Santa Teresa de Jesús", "Vuestra soy, para Vos nací", 1575, "Poesías", "cancion_rima"),

    ("mp", 14, "Fray Luis de León", "Oda a la vida retirada («¡Qué descansada vida!»)", 1583, "Poesías", "oda_himno"),
    ("mp", 15, "Fray Luis de León", "Oda a Francisco Salinas («El aire se serena»)", 1583, "Poesías", "oda_himno"),
    ("mp", 16, "Fray Luis de León", "A Felipe Ruiz («¿Cuándo será que pueda?»)", 1583, "Poesías", "oda_himno"),
    ("mp", 17, "Fray Luis de León", "Noche serena («Cuando contemplo el cielo»)", 1583, "Poesías", "oda_himno"),
    ("mp", 18, "Fray Luis de León", "Morada del cielo («Alma región luciente»)", 1583, "Poesías", "oda_himno"),
    ("mp", 19, "Fray Luis de León", "En la Ascensión («¿Y dejas, Pastor santo?»)", 1583, "Poesías", "elegia_meditacion"),
    ("mp", 21, "Fray Luis de León", "Soneto («Agora con la aurora se levanta»)", 1583, "Poesías", "soneto"),
    ("ws", "Profecía del Tajo", "Fray Luis de León", "Profecía del Tajo («Folgaba el rey Rodrigo»)", 1583, "Poesías", "oda_himno"),

    ("mp", 32, "Baltasar del Alcázar", "Una cena («En Jaén, donde resido»)", 1590, "Poesías", "cancion_rima"),
    ("mp", 24, "Francisco de la Torre", "La cierva («Doliente cierva, que el herido lado»)", 1580, "Obras del Bachiller Francisco de la Torre", "oda_himno"),

    ("mp", 27, "Fernando de Herrera", "Canción por la pérdida del rey don Sebastián", 1582, "Algunas obras", "elegia_meditacion"),
    ("ws", "Ardientes hebras do se ilustra el oro", "Fernando de Herrera", "Soneto («Ardientes hebras, do se ilustra el oro»)", 1582, "Algunas obras", "soneto"),
    ("ws", "Cual rociada aurora en blanco velo", "Fernando de Herrera", "Soneto («Cual rociada aurora en blanco velo»)", 1582, "Algunas obras", "soneto"),
    ("ws", "Al Betis", "Fernando de Herrera", "Al Betis", 1582, "Algunas obras", "soneto"),

    ("ws", "Noche oscura", "San Juan de la Cruz", "Noche oscura del alma", 1584, "Poesías", "oda_himno"),
    ("ws", "Llama de amor viva", "San Juan de la Cruz", "Llama de amor viva («¡Oh llama de amor viva!»)", 1585, "Poesías", "oda_himno"),
    ("ws", "Cantar del alma que se huelga de conocer a Dios por fe", "San Juan de la Cruz", "Cantar del alma que se huelga de conocer a Dios por fe («Qué bien sé yo la fonte»)", 1580, "Poesías", "cancion_rima"),
    ("ws", "Coplas hechas sobre un éxtasis de harta contemplación", "San Juan de la Cruz", "Entréme donde no supe", 1582, "Poesías", "elegia_meditacion"),

    ("mp", 23, "Anónimo", "Soneto a Cristo crucificado («No me mueve, mi Dios, para quererte»)", 1590, "Poesía mística del Siglo de Oro", "soneto"),

    # =========================================================================
    # 2. SIGLO DE ORO Y BARROCO (~66 candidates)
    # =========================================================================
    ("mp", 37, "Lupercio Leonardo de Argensola", "Al sueño («Imagen espantosa de la muerte»)", 1610, "Rimas", "soneto"),
    ("mp", 38, "Lupercio Leonardo de Argensola", "Soneto («Llevó tras sí los pámpanos octubre»)", 1610, "Rimas", "soneto"),
    ("mp", 36, "Lupercio Leonardo de Argensola", "A la Esperanza", 1610, "Rimas", "elegia_meditacion"),

    ("mp", 39, "Bartolomé Leonardo de Argensola", "Soneto («Dime, Padre común, pues eres justo»)", 1634, "Rimas", "soneto"),
    ("ws", "A una mujer que se afeitaba y estaba hermosa", "Bartolomé Leonardo de Argensola", "A una mujer que se afeitaba y estaba hermosa («Yo os quiero confesar, don Juan, primero»)", 1634, "Rimas", "soneto"),

    ("mp", 28, "Juan de Arguijo", "Al Guadalquivir, en una avenida", 1612, "Sonetos", "soneto"),
    ("mp", 29, "Juan de Arguijo", "La tempestad y la calma", 1612, "Sonetos", "soneto"),
    ("mp", 31, "Juan de Arguijo", "Soneto («En segura pobreza vive Eumelo»)", 1612, "Sonetos", "soneto"),

    ("ws", "Un soneto me manda hacer Violante", "Lope de Vega", "Soneto de repente («Un soneto me manda hacer Violante»)", 1617, "La niña de plata", "soneto"),
    ("ws", "Desmayarse, atreverse, estar furioso", "Lope de Vega", "Soneto CXXVI («Desmayarse, atreverse, estar furioso»)", 1602, "Rimas", "soneto"),
    ("ws", "Ir y quedarse, y con quedar partirse", "Lope de Vega", "Soneto LXI («Ir y quedarse, y con quedar partirse»)", 1602, "Rimas", "soneto"),
    ("mp", 44, "Lope de Vega", "Soneto CLXXXVIII («Suelta mi manso, mayoral extraño»)", 1602, "Rimas", "soneto"),
    ("mp", 45, "Lope de Vega", "Soneto XVIII («¿Qué tengo yo, que mi amistad procuras?»)", 1614, "Rimas sacras", "soneto"),
    ("mp", 46, "Lope de Vega", "Soneto XIV («Pastor que con tus silbos amorosos»)", 1614, "Rimas sacras", "soneto"),
    ("ws", "Cuando me paro a contemplar mi estado (Lope de Vega)", "Lope de Vega", "Soneto I («Cuando me paro a contemplar mi estado»)", 1614, "Rimas sacras", "soneto"),
    ("ws", "Esta cabeza, cuando viva, tuvo", "Lope de Vega", "A una calavera («Esta cabeza, cuando viva, tuvo»)", 1614, "Rimas sacras", "soneto"),
    ("mp", 41, "Lope de Vega", "Romance («A mis soledades voy»)", 1632, "La Dorotea", "romance_balada"),
    ("mp", 43, "Lope de Vega", "Judit («Cuelga sangriento de la cama al suelo»)", 1602, "Rimas", "soneto"),
    ("mp", 47, "Lope de Vega", "Temores en el favor", 1602, "Rimas", "soneto"),
    ("mp", 40, "Lope de Vega", "Canción («¡Oh libertad preciosa!»)", 1598, "La Arcadia", "oda_himno"),

    ("ws", "Mientras por competir con tu cabello", "Luis de Góngora", "Soneto CLXVI («Mientras por competir con tu cabello»)", 1582, "Sonetos", "soneto"),
    ("ws", "La dulce boca que a gustar convida", "Luis de Góngora", "Soneto («La dulce boca que a gustar convida»)", 1584, "Sonetos", "soneto"),
    ("ws", "Ilustre y hermosísima María", "Luis de Góngora", "Soneto («Ilustre y hermosísima María»)", 1583, "Sonetos", "soneto"),
    ("ws", "A Córdoba", "Luis de Góngora", "A Córdoba («¡Oh excelso muro, oh torres coronadas!»)", 1585, "Sonetos", "soneto"),
    ("ws", "A un sueño", "Luis de Góngora", "Al sueño («El sueño, autor de representaciones»)", 1594, "Sonetos", "soneto"),
    ("ws", "Menos solicitó veloz saeta", "Luis de Góngora", "De la brevedad engañosa de la vida («Menos solicitó veloz saeta»)", 1623, "Sonetos", "soneto"),
    ("mp", 49, "Luis de Góngora", "Romance («Servía en Orán al rey»)", 1587, "Romances", "romance_balada"),
    ("mp", 50, "Luis de Góngora", "Romance del cautivo («Entre los sueltos caballos»)", 1585, "Romances", "romance_balada"),
    ("ws", "Amarrado al duro banco", "Luis de Góngora", "El forzado («Amarrado al duro banco»)", 1583, "Romances", "romance_balada"),
    ("mp", 51, "Luis de Góngora", "Letrilla («Ande yo caliente, y ríase la gente»)", 1581, "Letrillas", "cancion_rima"),
    ("mp", 52, "Luis de Góngora", "Romancillo («La más bella niña»)", 1580, "Romances", "romance_balada"),
    ("ws", "Aprended, Flores, en mí", "Luis de Góngora", "Letrilla («Aprended, Flores, en mí»)", 1621, "Letrillas", "cancion_rima"),

    ("ws", "Amor constante más allá de la muerte", "Francisco de Quevedo", "Amor constante más allá de la muerte («Cerrar podrá mis ojos la postrera»)", 1648, "El Parnaso español", "soneto"),
    ("mp", 57, "Francisco de Quevedo", "Salmo XVII («Miré los muros de la patria mía»)", 1613, "Heráclito cristiano", "soneto"),
    ("mp", 56, "Francisco de Quevedo", "Soneto («Ya formidable y espantoso suena»)", 1648, "El Parnaso español", "soneto"),
    ("mp", 55, "Francisco de Quevedo", "Memoria inmortal de don Pedro Girón, duque de Osuna («Faltar pudo su patria al grande Osuna»)", 1624, "El Parnaso español", "soneto"),
    ("ws", "A una nariz", "Francisco de Quevedo", "A una nariz («Érase un hombre a una nariz pegado»)", 1648, "El Parnaso español", "soneto"),
    ("ws", "Algunos años antes de su prisión última, me envió este excelente soneto, desde la torre", "Francisco de Quevedo", "Desde la Torre de Juan Abad («Retirado en la paz de estos desiertos»)", 1648, "El Parnaso español", "soneto"),
    ("ws", "Conoce la diligencia con que se acerca la muerte", "Francisco de Quevedo", "Represéntase la brevedad de lo que se vive («¡Ah de la vida!... ¿Nadie me responde?»)", 1648, "El Parnaso español", "soneto"),
    ("ws", "Enseña a morir antes", "Francisco de Quevedo", "Enseña cómo todas las cosas avisan de la muerte", 1648, "El Parnaso español", "soneto"),
    ("mp", 53, "Francisco de Quevedo", "Al Sueño («¿Con qué culpa tan grave?»)", 1648, "El Parnaso español", "silva_verso_moderno"),
    ("mp", 58, "Francisco de Quevedo", "Letrilla satírica («Poderoso caballero es don Dinero»)", 1605, "Flores de poetas ilustres", "cancion_rima"),
    ("ws", "A Roma sepultada en sus ruinas", "Francisco de Quevedo", "A Roma sepultada en sus ruinas («Buscas en Roma a Roma, ¡oh peregrino!»)", 1648, "El Parnaso español", "soneto"),
    ("ws", "Definiendo el amor", "Francisco de Quevedo", "Definiendo el amor («Es hielo abrasador, es fuego helado»)", 1648, "El Parnaso español", "soneto"),

    ("mp", 34, "Rodrigo Caro", "Canción a las ruinas de Itálica («Estos, Fabio, ¡ay dolor!, que ves ahora»)", 1614, "Poesías", "elegia_meditacion"),

    ("mp", 33, "Francisco de Rioja", "A la rosa («Pura, encendida rosa»)", 1616, "Silvas", "silva_verso_moderno"),
    ("ws", "Al Guadalquivir", "Francisco de Rioja", "Al Guadalquivir", 1616, "Sonetos", "soneto"),
    ("ws", "A un fresno", "Francisco de Rioja", "A un fresno", 1616, "Sonetos", "soneto"),
    ("ws", "Pasa, Tirsis, cual sombra incierta y vana", "Francisco de Rioja", "Soneto («Pasa, Tirsis, cual sombra incierta y vana»)", 1616, "Sonetos", "soneto"),

    ("mp", 59, "Esteban Manuel de Villegas", "Oda sáfica al Céfiro («Dulce vecino de la verde selva»)", 1618, "Eróticas o amatorias", "oda_himno"),
    ("ws", "Cantilena de un pajarillo", "Esteban Manuel de Villegas", "Cantilena de un pajarillo («Yo vi sobre un tomillo»)", 1618, "Eróticas o amatorias", "cancion_rima"),
    ("ws", "Cantilena XXXIV", "Esteban Manuel de Villegas", "Cantilena XXXIV", 1618, "Eróticas o amatorias", "cancion_rima"),

    ("ws", "Al molino del amor", "Tirso de Molina", "Al molino del amor", 1624, "Cigarrales de Toledo", "cancion_rima"),
    ("ws", "Alamicos del prado", "Tirso de Molina", "Alamicos del prado", 1624, "Poesías líricas", "cancion_rima"),
    ("ws", "A las niñas de Alcorcón", "Tirso de Molina", "A las niñas de Alcorcón", 1624, "Poesías líricas", "romance_balada"),

    ("mp", 60, "Pedro Calderón de la Barca", "A las flores («Estas que fueron pompa y alegría»)", 1629, "El príncipe constante", "soneto"),
    ("ws", "Cuentan de un sabio", "Pedro Calderón de la Barca", "Décimas de Segismundo («Cuentan de un sabio que un día»)", 1635, "La vida es sueño", "elegia_meditacion"),
    ("ws", "A la muerte (Calderón de la Barca)", "Pedro Calderón de la Barca", "A la muerte", 1650, "Poesías", "elegia_meditacion"),
    ("ws", "Cantarcillo", "Pedro Calderón de la Barca", "Cantarcillo", 1650, "Poesías", "cancion_rima"),

    ("ws", "Redondillas", "Sor Juana Inés de la Cruz", "Redondillas («Hombres necios que acusáis»)", 1689, "Inundación castálida", "cancion_rima"),
    ("ws", "Soneto CXLV - A su retrato", "Sor Juana Inés de la Cruz", "A su retrato («Este que ves, engaño colorido»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "Detente sombra", "Sor Juana Inés de la Cruz", "Soneto CLXV («Detente, sombra de mi bien esquivo»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "Al que ingrato me deja, busco amante", "Sor Juana Inés de la Cruz", "Soneto CLXVIII («Al que ingrato me deja, busco amante»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "Esta tarde, mi bien", "Sor Juana Inés de la Cruz", "Soneto CLXIV («Esta tarde, mi bien, cuando te hablaba»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "Insinua su aversion a los vicios", "Sor Juana Inés de la Cruz", "Soneto CXLVI («En perseguirme, Mundo, ¿qué interesas?»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "Feliciano me adora y le aborrezco", "Sor Juana Inés de la Cruz", "Soneto CLXVI («Feliciano me adora y le aborrezco»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "A una Rosa", "Sor Juana Inés de la Cruz", "A una rosa («Rosa divina que en gentil cultura»)", 1689, "Inundación castálida", "soneto"),
    ("ws", "Verde embeleso", "Sor Juana Inés de la Cruz", "A la esperanza («Verde embeleso de la vida humana»)", 1689, "Inundación castálida", "soneto"),

    # =========================================================================
    # 3. ILUSTRACIÓN Y ROMANTICISMO (~58 candidates)
    # =========================================================================
    ("ws", "Sobre el poder del tiempo", "José Cadalso", "Sobre el poder del tiempo", 1773, "Ocios de mi juventud", "elegia_meditacion"),
    ("ws", "A la muerte de Filis", "José Cadalso", "A la muerte de Filis", 1773, "Ocios de mi juventud", "elegia_meditacion"),

    ("ws", "La cigarra y la hormiga (Samaniego)", "Félix María Samaniego", "La cigarra y la hormiga", 1781, "Fábulas en verso castellano", "silva_verso_moderno"),
    ("ws", "La lechera", "Félix María Samaniego", "La lechera", 1781, "Fábulas en verso castellano", "silva_verso_moderno"),
    ("ws", "La zorra y las uvas (Samaniego)", "Félix María Samaniego", "La zorra y las uvas", 1781, "Fábulas en verso castellano", "silva_verso_moderno"),
    ("ws", "El cuervo y el zorro", "Félix María Samaniego", "El cuervo y el zorro", 1781, "Fábulas en verso castellano", "silva_verso_moderno"),
    ("ws", "Congreso de los ratones", "Félix María Samaniego", "El congreso de los ratones", 1781, "Fábulas en verso castellano", "silva_verso_moderno"),

    ("ws", "El burro flautista", "Tomás de Iriarte", "El burro flautista", 1782, "Fábulas literarias", "cancion_rima"),
    ("ws", "El oso, la mona y el cerdo", "Tomás de Iriarte", "El oso, la mona y el cerdo", 1782, "Fábulas literarias", "cancion_rima"),
    ("ws", "El pato y la serpiente", "Tomás de Iriarte", "El pato y la serpiente", 1782, "Fábulas literarias", "romance_balada"),
    ("ws", "El gusano de seda y la araña", "Tomás de Iriarte", "El gusano de seda y la araña", 1782, "Fábulas literarias", "silva_verso_moderno"),
    ("ws", "A los ojos de Laura", "Tomás de Iriarte", "A los ojos de Laura", 1787, "Poesías", "soneto"),

    ("mp", 64, "Juan Meléndez Valdés", "Rosana en los fuegos", 1785, "Poesías", "romance_balada"),
    ("ws", "A Dorila: Oda VI", "Juan Meléndez Valdés", "A Dorila («¡Cómo se van las horas!»)", 1785, "Odas anacreónticas", "oda_himno"),
    ("ws", "El amor mariposa: Oda II", "Juan Meléndez Valdés", "El amor mariposa", 1785, "Odas anacreónticas", "oda_himno"),
    ("ws", "De la primavera: Oda V", "Juan Meléndez Valdés", "De la primavera", 1785, "Odas anacreónticas", "oda_himno"),
    ("ws", "A un ruiseñor: Oda XI", "Juan Meléndez Valdés", "A un ruiseñor", 1785, "Odas anacreónticas", "oda_himno"),

    ("mp", 65, "Leandro Fernández de Moratín", "Elegía a las Musas", 1825, "Poesías sueltas", "elegia_meditacion"),
    ("mp", 66, "Manuel María de Arjona", "La diosa del bosque", 1808, "Poesías", "oda_himno"),
    ("mp", 67, "Alberto Lista", "Al Sueño", 1822, "Poesías", "oda_himno"),
    ("ws", "A Dafne, en sus días", "Manuel José Quintana", "A Dafne, en sus días", 1802, "Poesías", "oda_himno"),
    ("ws", "A Licoris", "Manuel José Quintana", "A Licoris", 1802, "Poesías", "oda_himno"),

    ("ws", "El Anauco", "Andrés Bello", "El Anauco", 1800, "Poesías", "romance_balada"),
    ("ws", "A un samán", "Andrés Bello", "A un samán", 1806, "Poesías", "romance_balada"),
    ("ws", "Mis deseos (Bello)", "Andrés Bello", "Mis deseos", 1800, "Poesías", "soneto"),
    ("ws", "A la victoria de Bailén", "Andrés Bello", "A la victoria de Bailén", 1808, "Poesías", "soneto"),

    ("mp", 74, "Duque de Rivas", "Al faro de Malta", 1828, "Poesías", "oda_himno"),
    ("ws", "A Lucianela", "Duque de Rivas", "A Lucianela", 1834, "Poesías", "romance_balada"),
    ("ws", "El álamo derribado", "Duque de Rivas", "El álamo derribado", 1824, "Poesías", "elegia_meditacion"),
    ("ws", "Cual suele en la floresta deliciosa", "Duque de Rivas", "Soneto («Cual suele en la floresta deliciosa»)", 1834, "Poesías", "soneto"),

    ("ws", "En una tempestad", "José María Heredia", "En una tempestad («Huracán, huracán, venir te siento»)", 1825, "Poesías", "silva_verso_moderno"),
    ("ws", "En el Teocalli de Cholula", "José María Heredia", "En el Teocalli de Cholula", 1820, "Poesías", "silva_verso_moderno"),
    ("ws", "Himno al Sol (Heredia)", "José María Heredia", "Himno al Sol", 1825, "Poesías", "oda_himno"),
    ("ws", "Inmortalidad", "José María Heredia", "Inmortalidad", 1825, "Poesías", "soneto"),
    ("ws", "Soneto a mi esposa", "José María Heredia", "Soneto a mi esposa", 1827, "Poesías", "soneto"),

    ("mp", 83, "Juan Arolas", "Sé más feliz que yo", 1840, "Poesías", "cancion_rima"),

    ("mp", 77, "José de Espronceda", "Canción del pirata («Con diez cañones por banda»)", 1835, "Poesías", "cancion_rima"),
    ("mp", 76, "José de Espronceda", "Himno al Sol («Para y óyeme, ¡oh Sol!, yo te saludo»)", 1834, "Poesías", "oda_himno"),
    ("ws", "A Jarifa en una orgía", "José de Espronceda", "A Jarifa en una orgía", 1840, "Poesías", "elegia_meditacion"),
    ("ws", "A la muerte de Torrijos y sus compañeros", "José de Espronceda", "A la muerte de Torrijos y sus compañeros", 1831, "Poesías", "soneto"),
    ("ws", "Fresca, lozana, pura y olorosa", "José de Espronceda", "Soneto («Fresca, lozana, pura y olorosa»)", 1840, "Poesías", "soneto"),
    ("ws", "El mendigo (Espronceda)", "José de Espronceda", "El mendigo", 1835, "Poesías", "cancion_rima"),
    ("ws", "A una estrella (Espronceda)", "José de Espronceda", "A una estrella", 1840, "Poesías", "elegia_meditacion"),
    ("ws", "La cautiva (Espronceda)", "José de Espronceda", "La cautiva", 1835, "Poesías", "romance_balada"),
    ("ws", "Serenata (Espronceda)", "José de Espronceda", "Serenata", 1840, "Poesías", "cancion_rima"),
    ("ws", "El pescador (Espronceda)", "José de Espronceda", "El pescador", 1840, "Poesías", "cancion_rima"),

    ("ford", ("PLEGARIA Á DIOS", "Carolina Coronado"), "Gabriel de la Concepción Valdés (Plácido)", "Plegaria a Dios («¡Ser de inmensa bondad! ¡Dios poderoso!»)", 1844, "Poesías", "elegia_meditacion"),

    ("mp", 81, "Nicomedes Pastor Díaz", "A la luna", 1840, "Poesías", "elegia_meditacion"),
    ("mp", 82, "Enrique Gil y Carrasco", "La violeta", 1839, "Poesías líricas", "elegia_meditacion"),
    ("mp", 84, "Pablo Piferrer", "Canción de la primavera", 1845, "Poesías", "cancion_rima"),

    ("ws", "Al partir (Gómez de Avellaneda)", "Gertrudis Gómez de Avellaneda", "Al partir («¡Perla del mar! ¡Estrella de occidente!»)", 1836, "Poesías", "soneto"),
    ("mp", 86, "Gertrudis Gómez de Avellaneda", "Amor y orgullo", 1841, "Poesías", "oda_himno"),
    ("ws", "A las estrellas", "Gertrudis Gómez de Avellaneda", "A las estrellas", 1841, "Poesías", "soneto"),
    ("ws", "A él (1-Gómez de Avellaneda)", "Gertrudis Gómez de Avellaneda", "A él", 1841, "Poesías", "cancion_rima"),
    ("ford", ("Á WASHINGTON", "Á UN RUISEÑOR"), "Gertrudis Gómez de Avellaneda", "A Washington", 1841, "Poesías", "soneto"),

    ("mp", 79, "José Zorrilla", "Introducción a los «Cantos del Trovador»", 1840, "Cantos del Trovador", "romance_balada"),
    ("ford", ("Á LA MEMORIA DE LARRA", "TOLEDO"), "José Zorrilla", "A la memoria desgraciada del joven literato don Mariano José de Larra", 1837, "Poesías", "elegia_meditacion"),
    ("ford", ("LA FUENTE", "Á LA MEMORIA DE LARRA"), "José Zorrilla", "La fuente", 1838, "Poesías", "romance_balada"),

    ("ws", "El amor de los amores", "Carolina Coronado", "El amor de los amores", 1852, "Poesías", "cancion_rima"),
    ("ws", "La rosa blanca (Coronado)", "Carolina Coronado", "La rosa blanca", 1843, "Poesías", "cancion_rima"),
    ("ws", "A una gota de rocío", "Carolina Coronado", "A una gota de rocío", 1843, "Poesías", "cancion_rima"),

    # =========================================================================
    # 4. POSROMANTICISMO Y SIGLO XIX (~60 candidates)
    # =========================================================================
    ("ws", "Rimas (Bécquer, 1925)/Rima 53", "Gustavo Adolfo Bécquer", "Rima LIII («Volverán las oscuras golondrinas»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 7", "Gustavo Adolfo Bécquer", "Rima VII («Del salón en el ángulo oscuro»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 4", "Gustavo Adolfo Bécquer", "Rima IV («No digáis que agotado su tesoro»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 11", "Gustavo Adolfo Bécquer", "Rima XI («Yo soy ardiente, yo soy morena»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 1", "Gustavo Adolfo Bécquer", "Rima I («Yo sé un himno gigante y extraño»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 13", "Gustavo Adolfo Bécquer", "Rima XIII («Tu pupila es azul y, cuando ríes»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 15", "Gustavo Adolfo Bécquer", "Rima XV («Cendal flotante de leve bruma»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 52", "Gustavo Adolfo Bécquer", "Rima LII («Olas gigantes que os rompéis bramando»)", 1868, "Rimas", "elegia_meditacion"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 73", "Gustavo Adolfo Bécquer", "Rima LXXIII («Cerraron sus ojos»)", 1868, "Rimas", "elegia_meditacion"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 2", "Gustavo Adolfo Bécquer", "Rima II («Saeta que voladora»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 30", "Gustavo Adolfo Bécquer", "Rima XXX («Asomaba a sus ojos una lágrima»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 41", "Gustavo Adolfo Bécquer", "Rima XLI («Tú eras el huracán y yo la alta»)", 1868, "Rimas", "cancion_rima"),
    ("ws", "Rimas (Bécquer, 1925)/Rima 33", "Gustavo Adolfo Bécquer", "Rima XXXIII («Es cuestión de palabras, y, no obstante»)", 1868, "Rimas", "cancion_rima"),

    ("ws", "Dicen que no hablan las plantas, ni las fuentes, ni los pájaros", "Rosalía de Castro", "Dicen que no hablan las plantas", 1884, "En las orillas del Sar", "silva_verso_moderno"),
    ("ws", "Las campanas (Castro)", "Rosalía de Castro", "Las campanas", 1884, "En las orillas del Sar", "romance_balada"),
    ("ws", "Alma que vas huyendo de ti misma", "Rosalía de Castro", "Alma que vas huyendo de ti misma", 1884, "En las orillas del Sar", "elegia_meditacion"),
    ("ws", "Ya no mana la fuente, se agotó el manantial", "Rosalía de Castro", "Ya no mana la fuente", 1884, "En las orillas del Sar", "elegia_meditacion"),
    ("ws", "Hora tras hora, día tras día", "Rosalía de Castro", "Hora tras hora, día tras día", 1884, "En las orillas del Sar", "elegia_meditacion"),
    ("ws", "No va solo el que llora", "Rosalía de Castro", "No va solo el que llora", 1884, "En las orillas del Sar", "cancion_rima"),
    ("ws", "A la luna (Castro)", "Rosalía de Castro", "A la luna", 1884, "En las orillas del Sar", "oda_himno"),
    ("ws", "En mi pequeño huerto", "Rosalía de Castro", "En mi pequeño huerto", 1884, "En las orillas del Sar", "silva_verso_moderno"),
    ("ws", "En su cárcel de espinos y rosas", "Rosalía de Castro", "En su cárcel de espinos y rosas", 1884, "En las orillas del Sar", "silva_verso_moderno"),
    ("ws", "Tiemblan las hojas, y mi alma tiembla", "Rosalía de Castro", "Tiemblan las hojas, y mi alma tiembla", 1884, "En las orillas del Sar", "elegia_meditacion"),
    ("ws", "Mientras el hielo las cubre", "Rosalía de Castro", "Mientras el hielo las cubre", 1884, "En las orillas del Sar", "oda_himno"),

    ("mp", 89, "Ramón de Campoamor", "¡Quién supiera escribir!", 1846, "Doloras", "cancion_rima"),
    ("ws", "El gaitero de Gijón", "Ramón de Campoamor", "El gaitero de Gijón", 1871, "Pequeños poemas", "romance_balada"),
    ("ws", "El cielo de Leopardi", "Ramón de Campoamor", "El cielo de Leopardi", 1875, "Doloras", "elegia_meditacion"),
    ("ford", ("LAS DOS GRANDEZAS", "LAS DOS TUMBAS"), "Ramón de Campoamor", "Las dos grandezas", 1846, "Doloras", "elegia_meditacion"),
    ("ws", "Amar y querer", "Ramón de Campoamor", "Amar y querer", 1886, "Humoradas", "cancion_rima"),

    ("ford", ("José Selgas y Carrasco\n\n(1824–1882)\n\n\nLA MODESTIA", "Gustavo Adolfo Bécquer"), "José Selgas", "La modestia", 1850, "La primavera", "romance_balada"),
    ("mp", 88, "Adelardo López de Ayala", "Epístola a Emilio Arrieta", 1860, "Poesías", "elegia_meditacion"),
    ("mp", 100, "Manuel del Palacio", "Amor oculto", 1870, "Melodías íntimas", "soneto"),

    ("ford", ("¡EXCELSIOR!", "Á ESPAÑA"), "Gaspar Núñez de Arce", "¡Excelsior!", 1875, "Gritos del combate", "oda_himno"),
    ("ws", "A Voltaire", "Gaspar Núñez de Arce", "A Voltaire", 1875, "Gritos del combate", "soneto"),

    ("ws", "Cantares (Hernández)", "José Hernández", "Cantares", 1872, "Poesías", "cancion_rima"),
    ("ws", "Los dos besos", "José Hernández", "Los dos besos", 1860, "Poesías", "cancion_rima"),
    ("ws", "El carpintero (Hernández)", "José Hernández", "El carpintero", 1869, "Poesías", "romance_balada"),

    ("ws", "Noche de diciembre", "Rafael Pombo", "Noche de diciembre", 1874, "Poesías", "oda_himno"),
    ("ws", "De noche", "Rafael Pombo", "De noche («No ya mi corazón desasosiegan»)", 1890, "Poesías", "soneto"),
    ("ws", "Preludio de primavera", "Rafael Pombo", "Preludio de primavera", 1860, "Poesías", "silva_verso_moderno"),
    ("ws", "El niño y la mariposa", "Rafael Pombo", "El niño y la mariposa", 1867, "Cuentos pintados", "cancion_rima"),
    ("ws", "La pobre viejecita", "Rafael Pombo", "La pobre viejecita", 1867, "Cuentos pintados", "romance_balada"),

    ("ws", "A orillas del torrente", "Jorge Isaacs", "A orillas del torrente", 1864, "Poesías", "elegia_meditacion"),
    ("ws", "La noche llega (Jorge Isaacs)", "Jorge Isaacs", "La noche llega", 1864, "Poesías", "silva_verso_moderno"),
    ("ws", "Amor eterno (Jorge Isaacs)", "Jorge Isaacs", "Amor eterno", 1864, "Poesías", "soneto"),
    ("ws", "Las gaviotas (Jorge Isaacs)", "Jorge Isaacs", "Las gaviotas", 1864, "Poesías", "oda_himno"),
    ("ws", "Canción del boga", "Jorge Isaacs", "Canción del boga ausente («Qué trijte que ejtá la noche»)", 1864, "Poesías", "cancion_rima"),

    ("ws", "La vuelta al hogar", "Olegario Víctor Andrade", "La vuelta al hogar", 1877, "Obras poéticas", "elegia_meditacion"),
    ("ws", "El consejo maternal", "Olegario Víctor Andrade", "El consejo maternal", 1878, "Obras poéticas", "oda_himno"),

    ("ws", "Nocturno a Rosario", "Manuel Acuña", "Nocturno a Rosario («¡Pues bien! yo necesito decirte que te adoro»)", 1873, "Poesías", "elegia_meditacion"),
    ("ws", "Hojas secas (Manuel Acuña)", "Manuel Acuña", "Hojas secas", 1872, "Poesías", "elegia_meditacion"),
    ("ws", "A una flor (Acuña)", "Manuel Acuña", "A una flor", 1872, "Poesías", "soneto"),
    ("ws", "Inscripción en un cráneo", "Manuel Acuña", "Inscripción en un cráneo", 1872, "Poesías", "soneto"),

    ("ws", "A Gloria", "Salvador Díaz Mirón", "A Gloria", 1886, "Poesías", "oda_himno"),
    ("ws", "Dentro de una esmeralda", "Salvador Díaz Mirón", "Dentro de una esmeralda", 1901, "Lascas", "soneto"),
    ("ws", "Copo de nieve", "Salvador Díaz Mirón", "Copo de nieve", 1886, "Poesías", "elegia_meditacion"),
    ("ws", "Asonancias", "Salvador Díaz Mirón", "Asonancias («Sabedlo, soberanos y vasallos»)", 1886, "Poesías", "romance_balada"),
    ("ws", "A Margarita", "Salvador Díaz Mirón", "A Margarita", 1886, "Poesías", "oda_himno"),
    ("ws", "Cleopatra", "Salvador Díaz Mirón", "Cleopatra", 1886, "Poesías", "silva_verso_moderno"),
    ("ws", "Beatus ille", "Salvador Díaz Mirón", "Beatus ille", 1901, "Lascas", "oda_himno"),

    # =========================================================================
    # 5. MODERNISMO (~72 candidates)
    # =========================================================================
    ("ws", "Versos sencillos/I", "José Martí", "Versos sencillos, I («Yo soy un hombre sincero»)", 1891, "Versos sencillos", "cancion_rima"),
    ("ws", "Versos sencillos/V", "José Martí", "Versos sencillos, V («Si ves un monte de espumas»)", 1891, "Versos sencillos", "cancion_rima"),
    ("ws", "Versos sencillos/VII", "José Martí", "Versos sencillos, VII («Para Aragón, en España»)", 1891, "Versos sencillos", "cancion_rima"),
    ("ws", "Versos sencillos/IX", "José Martí", "La niña de Guatemala (Versos sencillos, IX)", 1891, "Versos sencillos", "romance_balada"),
    ("ws", "Versos sencillos/X", "José Martí", "La bailarina española (Versos sencillos, X)", 1891, "Versos sencillos", "romance_balada"),
    ("ws", "Versos sencillos/XXIII", "José Martí", "Versos sencillos, XXIII («Yo quiero salir del mundo»)", 1891, "Versos sencillos", "cancion_rima"),
    ("ws", "Versos sencillos/XXV", "José Martí", "Versos sencillos, XXV («Yo pienso, cuando me alegro»)", 1891, "Versos sencillos", "cancion_rima"),
    ("ws", "Versos sencillos/XXXIX", "José Martí", "Versos sencillos, XXXIX («Cultivo una rosa blanca»)", 1891, "Versos sencillos", "cancion_rima"),
    ("ws", "Mi caballero", "José Martí", "Mi caballero («Por las mañanas, mi pequeñuelo»)", 1882, "Ismaelillo", "cancion_rima"),
    ("ws", "Sueño despierto", "José Martí", "Sueño despierto", 1882, "Ismaelillo", "silva_verso_moderno"),
    ("ws", "Príncipe enano", "José Martí", "Príncipe enano", 1882, "Ismaelillo", "cancion_rima"),

    ("ws", "Piu Avanti", "Almafuerte", "¡Più avanti! («No te des por vencido, ni aun vencido»)", 1906, "Lamentaciones", "oda_himno"),
    ("ws", "Como los bueyes", "Almafuerte", "Como los bueyes", 1906, "Poesías", "soneto"),

    ("ws", "La duquesa job", "Manuel Gutiérrez Nájera", "La duquesa Job", 1884, "Poesías", "cancion_rima"),
    ("ws", "Para Entonces", "Manuel Gutiérrez Nájera", "Para entonces («Quiero morir cuando decline el día»)", 1887, "Poesías", "elegia_meditacion"),
    ("ws", "De blanco", "Manuel Gutiérrez Nájera", "De blanco («¿Qué cosa más blanca que cándido lirio?»)", 1888, "Poesías", "silva_verso_moderno"),
    ("ws", "Non omnis Moriar", "Manuel Gutiérrez Nájera", "Non omnis moriar («¡No moriré del todo, amiga mía!»)", 1893, "Poesías", "elegia_meditacion"),
    ("ws", "La serenata de Schubert", "Manuel Gutiérrez Nájera", "La serenata de Schubert", 1888, "Poesías", "silva_verso_moderno"),
    ("ws", "Mariposas", "Manuel Gutiérrez Nájera", "Mariposas", 1887, "Poesías", "silva_verso_moderno"),

    ("ws", "Nocturno (Silva)", "José Asunción Silva", "Nocturno («Una noche, una noche toda llena de perfumes...»)", 1894, "El libro de versos", "silva_verso_moderno"),
    ("ws", "Nocturno 1 (Silva)", "José Asunción Silva", "Nocturno («A veces, cuando en alta noche tranquila»)", 1891, "El libro de versos", "silva_verso_moderno"),
    ("ws", "Los maderos de San Juan", "José Asunción Silva", "Los maderos de San Juan", 1892, "Poesías", "cancion_rima"),
    ("ws", "Día de difuntos", "José Asunción Silva", "Día de difuntos", 1891, "El libro de versos", "elegia_meditacion"),
    ("ws", "Vejeces", "José Asunción Silva", "Vejeces («Las cosas viejas, tristes, desteñidas»)", 1895, "El libro de versos", "silva_verso_moderno"),
    ("ws", "Ars", "José Asunción Silva", "Ars («El verso es vaso santo; poned en él tan solo»)", 1891, "El libro de versos", "silva_verso_moderno"),
    ("ws", "Las voces silenciosas", "José Asunción Silva", "Las voces silenciosas", 1891, "El libro de versos", "elegia_meditacion"),

    ("ws", "Sonatina", "Rubén Darío", "Sonatina («La princesa está triste... ¿Qué tendrá la princesa?»)", 1896, "Prosas profanas", "silva_verso_moderno"),
    ("ws", "Lo fatal", "Rubén Darío", "Lo fatal («Dichoso el árbol, que es apenas sensitivo»)", 1905, "Cantos de vida y esperanza", "elegia_meditacion"),
    ("ws", "Canción de otoño en primavera", "Rubén Darío", "Canción de otoño en primavera («Juventud, divino tesoro»)", 1905, "Cantos de vida y esperanza", "cancion_rima"),
    ("ws", "Caupolicán", "Rubén Darío", "Caupolicán («Es algo formidable que vio la vieja raza»)", 1888, "Azul...", "soneto"),
    ("ws", "Yo soy aquel que ayer no más decía", "Rubén Darío", "Cantos de vida y esperanza, I («Yo soy aquel que ayer no más decía»)", 1905, "Cantos de vida y esperanza", "silva_verso_moderno"),
    ("ws", "A Roosevelt", "Rubén Darío", "A Roosevelt", 1905, "Cantos de vida y esperanza", "oda_himno"),
    ("ws", "A Margarita Debayle", "Rubén Darío", "A Margarita Debayle («Margarita, está linda la mar»)", 1908, "Poema del otoño y otros poemas", "romance_balada"),
    ("ws", "Marcha triunfal", "Rubén Darío", "Marcha triunfal («¡Ya viene el cortejo!»)", 1905, "Cantos de vida y esperanza", "oda_himno"),
    ("ws", "Sinfonía en gris mayor", "Rubén Darío", "Sinfonía en gris mayor", 1896, "Prosas profanas", "romance_balada"),
    ("ws", "Letanía de Don Quijote", "Rubén Darío", "Letanía de nuestro señor Don Quijote", 1905, "Cantos de vida y esperanza", "oda_himno"),
    ("ws", "Salutación del optimista", "Rubén Darío", "Salutación del optimista («Ínclitas razas ubérrimas»)", 1905, "Cantos de vida y esperanza", "oda_himno"),
    ("ws", "El cisne (Rubén Darío)", "Rubén Darío", "El cisne («Fue en una hora divina para el género humano»)", 1896, "Prosas profanas", "soneto"),
    ("ws", "Venus (Darío)", "Rubén Darío", "Venus («En la tranquila noche, mis nostalgias amargas sufría»)", 1888, "Azul...", "soneto"),
    ("ws", "De invierno (Darío)", "Rubén Darío", "De invierno («En invernales horas, mirad a Carolina»)", 1888, "Azul...", "soneto"),
    ("ws", "Yo persigo una forma", "Rubén Darío", "Yo persigo una forma", 1896, "Prosas profanas", "soneto"),

    ("ws", "Boda negra", "Julio Flórez", "Boda negra («Oye la historia que contome un día»)", 1893, "Horas", "romance_balada"),
    ("ws", "Aún", "Julio Flórez", "Aún", 1905, "Poesías", "soneto"),
    ("ws", "Cuando lejos muy lejos, en hondos mares...", "Julio Flórez", "Cuando lejos, muy lejos, en hondos mares", 1905, "Gotas de ajenjo", "elegia_meditacion"),

    ("ws", "En paz", "Amado Nervo", "En paz («Muy cerca de mi ocaso, yo te bendigo, vida»)", 1915, "Elevación", "silva_verso_moderno"),
    ("ws", "Gratia Plena", "Amado Nervo", "Gratia plena («Todo en ella encantaba, todo en ella atraía»)", 1919, "La amada inmóvil", "silva_verso_moderno"),
    ("ws", "El día que me quieras", "Amado Nervo", "El día que me quieras", 1915, "El arquero divino", "silva_verso_moderno"),
    ("ws", "Cobardía (Nervo)", "Amado Nervo", "Cobardía («Pasó con su madre. ¡Qué rara belleza!»)", 1912, "Serenidad", "silva_verso_moderno"),
    ("ws", "A Kempis", "Amado Nervo", "A Kempis («Ha muchos años que busco el yermo»)", 1898, "Místicas", "elegia_meditacion"),
    ("ws", "Viejo estribillo", "Amado Nervo", "Viejo estribillo («¿Quién es esa sirena de la voz tan doliente?»)", 1909, "En voz baja", "cancion_rima"),
    ("ws", "Si una espina me hiere", "Amado Nervo", "Si una espina me hiere", 1916, "Elevación", "elegia_meditacion"),

    ("ws", "Los camellos", "Guillermo Valencia", "Los camellos («Dos lánguidos camellos, de elásticas cervices»)", 1899, "Ritos", "silva_verso_moderno"),

    ("ws", "Delectación morosa", "Leopoldo Lugones", "Delectación morosa («La tarde, con ligera pincelada»)", 1905, "Los crepúsculos del jardín", "soneto"),
    ("ws", "Alma venturosa", "Leopoldo Lugones", "Alma venturosa («Al promediar la tarde de aquel día»)", 1912, "El libro fiel", "silva_verso_moderno"),
    ("ws", "El hornero", "Leopoldo Lugones", "El hornero", 1917, "El libro de los paisajes", "romance_balada"),
    ("ws", "El picaflor", "Leopoldo Lugones", "El picaflor", 1917, "El libro de los paisajes", "cancion_rima"),
    ("ws", "La blanca soledad", "Leopoldo Lugones", "La blanca soledad", 1912, "El libro fiel", "silva_verso_moderno"),
    ("ws", "Oceánida", "Leopoldo Lugones", "Oceánida", 1905, "Los crepúsculos del jardín", "soneto"),

    ("ws", "El despertar", "Julio Herrera y Reissig", "El despertar («Alisa y Cloris abren de par en par la puerta»)", 1904, "Los éxtasis de la montaña", "soneto"),
    ("ws", "El cura", "Julio Herrera y Reissig", "El cura", 1904, "Los éxtasis de la montaña", "soneto"),
    ("ws", "El regreso", "Julio Herrera y Reissig", "El regreso", 1904, "Los éxtasis de la montaña", "soneto"),
    ("ws", "El ángelus", "Julio Herrera y Reissig", "El ángelus", 1904, "Los éxtasis de la montaña", "soneto"),
    ("ws", "Decoración heráldica", "Julio Herrera y Reissig", "Decoración heráldica", 1908, "Sonetos vascos", "soneto"),

    ("ws", "Lo inefable", "Delmira Agustini", "Lo inefable («Yo muero extrañamente... No me mata la vida»)", 1910, "Cantos de la mañana", "soneto"),
    ("ws", "El intruso", "Delmira Agustini", "El intruso («Amor, la noche estaba trágica y sollozante»)", 1907, "El libro blanco", "soneto"),
    ("ws", "Explosión", "Delmira Agustini", "Explosión («Si la vida es amor, ¡bendita sea!»)", 1907, "El libro blanco", "soneto"),
    ("ws", "Nocturno (Agustini)", "Delmira Agustini", "Nocturno («Engarzado en la noche el lago de tu alma»)", 1913, "Los cálices vacíos", "silva_verso_moderno"),
    ("ws", "Otra estirpe", "Delmira Agustini", "Otra estirpe («Eros, yo quiero guiarte, Padre ciego...»)", 1913, "Los cálices vacíos", "soneto"),
    ("ws", "Las alas", "Delmira Agustini", "Las alas («Yo tenía... ¡dos alas!...»)", 1910, "Cantos de la mañana", "silva_verso_moderno"),

    ("ws", "El retorno maléfico", "Ramón López Velarde", "El retorno maléfico («Mejor será no regresar al pueblo»)", 1919, "Zozobra", "silva_verso_moderno"),
    ("ws", "Mi prima Águeda", "Ramón López Velarde", "Mi prima Águeda", 1916, "La sangre devota", "silva_verso_moderno"),
    ("ws", "Hormigas", "Ramón López Velarde", "Hormigas («A la cálida vida que transcurre canora»)", 1919, "Zozobra", "silva_verso_moderno"),
    ("ws", "Domingos de provincia", "Ramón López Velarde", "Domingos de provincia", 1916, "La sangre devota", "romance_balada"),
    ("ws", "El candil (López Velarde)", "Ramón López Velarde", "El candil", 1919, "Zozobra", "oda_himno"),
    ("ws", "A la patrona de mi pueblo", "Ramón López Velarde", "A la patrona de mi pueblo", 1916, "La sangre devota", "oda_himno"),

    ("ws", "El alma en los labios", "Medardo Ángel Silva", "El alma en los labios («Cuando de nuestro amor la llama apasionada»)", 1919, "Poesías", "elegia_meditacion"),
    ("ws", "Se va con algo mío", "Medardo Ángel Silva", "Se va con algo mío", 1918, "El árbol del bien y del mal", "elegia_meditacion"),

    # =========================================================================
    # 6. GENERACIÓN DEL 98 Y VANGUARDIA <= 1930 (~68 candidates)
    # =========================================================================
    ("ws", "Castilla (Unamuno)", "Miguel de Unamuno", "Castilla («Tú me levantas, tierra de Castilla»)", 1907, "Poesías", "oda_himno"),
    ("ws", "A mi buitre", "Miguel de Unamuno", "A mi buitre («Este buitre voraz de ceño torvo»)", 1911, "Rosario de sonetos líricos", "soneto"),
    ("ws", "Al Dios de España", "Miguel de Unamuno", "Al Dios de España", 1911, "Rosario de sonetos líricos", "soneto"),
    ("ws", "Al Tormes", "Miguel de Unamuno", "Al Tormes", 1911, "Rosario de sonetos líricos", "soneto"),
    ("ws", "A la esperanza", "Miguel de Unamuno", "A la esperanza", 1911, "Rosario de sonetos líricos", "elegia_meditacion"),
    ("ws", "Horas serenas", "Miguel de Unamuno", "Horas serenas", 1907, "Poesías", "elegia_meditacion"),
    ("ws", "Cuando duerme una madre junto al niño", "Miguel de Unamuno", "Cuando duerme una madre junto al niño", 1907, "Poesías", "elegia_meditacion"),
    ("ws", "En un cementerio de lugar castellano", "Miguel de Unamuno", "En un cementerio de lugar castellano", 1923, "Andanzas y visiones españolas", "elegia_meditacion"),
    ("ws", "El mar de encinas", "Miguel de Unamuno", "El mar de encinas", 1907, "Poesías", "romance_balada"),

    ("ws", "Rosa del Caminante", "Ramón María del Valle-Inclán", "Rosa del caminante", 1920, "El pasajero", "cancion_rima"),
    ("ws", "Rosa de Melancolía", "Ramón María del Valle-Inclán", "Rosa de melancolía", 1920, "El pasajero", "elegia_meditacion"),
    ("ws", "Rosa Vespertina", "Ramón María del Valle-Inclán", "Rosa vespertina", 1920, "El pasajero", "silva_verso_moderno"),
    ("ws", "Rosa Matinal", "Ramón María del Valle-Inclán", "Rosa matinal", 1920, "El pasajero", "oda_himno"),
    ("ws", "Rosa de mi Romería", "Ramón María del Valle-Inclán", "Rosa de mi romería", 1920, "El pasajero", "cancion_rima"),

    ("ws", "La niña de la lámpara azul", "José María Eguren", "La niña de la lámpara azul", 1916, "La canción de las figuras", "cancion_rima"),
    ("ws", "Los robles (José María Eguren)", "José María Eguren", "Los robles", 1911, "Simbólicas", "romance_balada"),

    ("ws", "Retrato (Machado)", "Antonio Machado", "Retrato («Mi infancia son recuerdos de un patio de Sevilla»)", 1912, "Campos de Castilla", "silva_verso_moderno"),
    ("ws", "Yo voy soñando caminos", "Antonio Machado", "Yo voy soñando caminos", 1907, "Soledades. Galerías. Otros poemas", "cancion_rima"),
    ("ws", "He andado muchos caminos", "Antonio Machado", "He andado muchos caminos", 1907, "Soledades. Galerías. Otros poemas", "romance_balada"),
    ("ws", "A un olmo seco", "Antonio Machado", "A un olmo seco («Al olmo viejo, hendido por el rayo»)", 1912, "Campos de Castilla", "oda_himno"),
    ("ws", "La saeta (Machado)", "Antonio Machado", "La saeta («¡Oh, la saeta, el cantar!»)", 1914, "Campos de Castilla", "cancion_rima"),
    ("ws", "A orillas del Duero", "Antonio Machado", "A orillas del Duero («Mediaba el mes de julio. Era un hermoso día»)", 1912, "Campos de Castilla", "silva_verso_moderno"),
    ("ws", "A José María Palacio", "Antonio Machado", "A José María Palacio («Palacio, buen amigo»)", 1913, "Campos de Castilla", "elegia_meditacion"),
    ("ws", "Anoche cuando dormía...", "Antonio Machado", "Anoche cuando dormía", 1907, "Soledades. Galerías. Otros poemas", "cancion_rima"),
    ("ws", "Recuerdo infantil", "Antonio Machado", "Recuerdo infantil («Una tarde parda y fría»)", 1907, "Soledades. Galerías. Otros poemas", "romance_balada"),
    ("ws", "Las moscas (Machado)", "Antonio Machado", "Las moscas («Vosotras, las familiares»)", 1907, "Soledades. Galerías. Otros poemas", "cancion_rima"),
    ("ws", "El limonero lánguido suspende", "Antonio Machado", "Recuerdo («El limonero lánguido suspende»)", 1907, "Soledades. Galerías. Otros poemas", "silva_verso_moderno"),
    ("ws", "Allá en las tierras altas", "Antonio Machado", "CXXI («Allá, en las tierras altas»)", 1913, "Campos de Castilla", "romance_balada"),
    ("ws", "Soñé que tu me llevabas", "Antonio Machado", "CXXII («Soñé que tú me llevabas»)", 1913, "Campos de Castilla", "elegia_meditacion"),

    ("ws", "El camino de nuestra casa", "Evaristo Carriego", "El camino de nuestra casa", 1912, "La canción del barrio", "elegia_meditacion"),
    ("ws", "El alma del suburbio (poesía)", "Evaristo Carriego", "El alma del suburbio", 1908, "Misas herejes", "silva_verso_moderno"),
    ("ws", "En el barrio", "Evaristo Carriego", "En el barrio", 1912, "La canción del barrio", "cancion_rima"),
    ("ws", "Aquel vecino", "Evaristo Carriego", "En el patio", 1912, "La canción del barrio", "soneto"),

    # Alfonsina Storni — STRICTLY from 1916-1925 collections!
    ("ws", "Tu me quieres blanca", "Alfonsina Storni", "Tú me quieres blanca", 1918, "El dulce daño", "oda_himno"),
    ("ws", "Hombre pequeñito...", "Alfonsina Storni", "Hombre pequeñito", 1919, "Irremediablemente", "silva_verso_moderno"),
    ("ws", "Peso ancestral", "Alfonsina Storni", "Peso ancestral («Tú me dijiste: no lloró mi padre»)", 1919, "Irremediablemente", "elegia_meditacion"),
    ("ws", "Cuadrados y ángulos", "Alfonsina Storni", "Cuadrados y ángulos («Casas enfiladas, casas enfiladas»)", 1918, "El dulce daño", "silva_verso_moderno"),
    ("ws", "La caricia perdida", "Alfonsina Storni", "La caricia perdida («Se me va de los dedos la caricia sin causa»)", 1920, "Languidez", "cancion_rima"),
    ("ws", "Dolor (Storni)", "Alfonsina Storni", "Dolor («Quisiera esta tarde divina de octubre»)", 1925, "Ocre", "silva_verso_moderno"),
    ("ws", "Alma desnuda", "Alfonsina Storni", "Alma desnuda", 1919, "Irremediablemente", "elegia_meditacion"),
    ("ws", "El dulce daño", "Alfonsina Storni", "El dulce daño", 1918, "El dulce daño", "silva_verso_moderno"),
    ("ws", "Esta tarde", "Alfonsina Storni", "Esta tarde", 1920, "Languidez", "elegia_meditacion"),
    ("ws", "Palabras a mi madre", "Alfonsina Storni", "Palabras a mi madre", 1925, "Ocre", "soneto"),
    ("ws", "Dos palabras", "Alfonsina Storni", "Dos palabras («Esta noche al oído me has dicho dos palabras»)", 1918, "El dulce daño", "silva_verso_moderno"),

    # César Vallejo — STRICTLY from Los heraldos negros (1919) & Trilce (1922)!
    ("ws", "Los heraldos negros", "César Vallejo", "Los heraldos negros («Hay golpes en la vida, tan fuertes... ¡Yo no sé!»)", 1919, "Los heraldos negros", "elegia_meditacion"),
    ("ws", "Los dados eternos", "César Vallejo", "Los dados eternos («Dios mío, estoy llorando el ser que vivo»)", 1919, "Los heraldos negros", "elegia_meditacion"),
    ("ws", "A mi hermano Miguel", "César Vallejo", "A mi hermano Miguel («Hermano, hoy estoy en el poyo de la casa»)", 1919, "Los heraldos negros", "elegia_meditacion"),
    ("ws", "Idilio muerto", "César Vallejo", "Idilio muerto («Qué estará haciendo esta hora mi andina y dulce Rita»)", 1919, "Los heraldos negros", "soneto"),
    ("ws", "La cena miserable", "César Vallejo", "La cena miserable («Hasta cuándo estaremos esperando lo que»)", 1919, "Los heraldos negros", "elegia_meditacion"),
    ("ws", "El pan nuestro", "César Vallejo", "El pan nuestro («Se bebe el desayuno... Húmeda tierra»)", 1919, "Los heraldos negros", "silva_verso_moderno"),
    ("ws", "Los pasos lejanos", "César Vallejo", "Los pasos lejanos («Mi padre duerme. Su semblante augusto»)", 1919, "Los heraldos negros", "elegia_meditacion"),
    ("ws", "Ágape", "César Vallejo", "Ágape («Hoy no ha venido nadie a preguntar»)", 1919, "Los heraldos negros", "elegia_meditacion"),
    ("ws", "Dios(Cesar Vallejo)", "César Vallejo", "Dios («Siento a Dios que camina»)", 1919, "Los heraldos negros", "oda_himno"),
    ("ws", "Espergesia", "César Vallejo", "Espergesia («Yo nací un día que Dios estuvo enfermo»)", 1919, "Los heraldos negros", "cancion_rima"),
    ("ws", "Heces", "César Vallejo", "Heces («Esta tarde llueve, como nunca; y no»)", 1919, "Los heraldos negros", "silva_verso_moderno"),
    ("ws", "Trilce/III", "César Vallejo", "Trilce, III («Las personas mayores»)", 1922, "Trilce", "silva_verso_moderno"),
    ("ws", "Trilce/XXVIII", "César Vallejo", "Trilce, XXVIII («He almorzado solo ahora, y no he tenido»)", 1922, "Trilce", "silva_verso_moderno"),

    # Federico García Lorca — STRICTLY from Libro de poemas (1921), Canciones (1927), Romancero gitano (1928)!
    ("ws", "Romance de la luna, luna", "Federico García Lorca", "Romance de la luna, luna", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Preciosa y el aire", "Federico García Lorca", "Preciosa y el aire", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Reyerta", "Federico García Lorca", "Reyerta", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Romance sonámbulo", "Federico García Lorca", "Romance sonámbulo («Verde que te quiero verde»)", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "La monja gitana", "Federico García Lorca", "La monja gitana", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "La casada infiel", "Federico García Lorca", "La casada infiel", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Romance de la pena negra", "Federico García Lorca", "Romance de la pena negra", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Prendimiento de Antoñito el Camborio en el camino a Sevilla", "Federico García Lorca", "Prendimiento de Antoñito el Camborio en el camino de Sevilla", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Muerte de Antoñito el Camborio", "Federico García Lorca", "Muerte de Antoñito el Camborio", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Canción del jinete", "Federico García Lorca", "Canción del jinete («Córdoba. Lejana y sola»)", 1927, "Canciones", "cancion_rima"),
    ("ws", "Agua, ¿dónde vas?", "Federico García Lorca", "Agua, ¿dónde vas?", 1927, "Canciones", "cancion_rima"),
    ("ws", "Arbolé arbolé", "Federico García Lorca", "Arbolé, arbolé", 1927, "Canciones", "cancion_rima"),
    ("ws", "Muerto de amor", "Federico García Lorca", "Muerto de amor", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "San Miguel (Granada)", "Federico García Lorca", "San Miguel (Granada)", 1928, "Romancero gitano", "romance_balada"),
    ("ws", "Cancioncilla sevillana", "Federico García Lorca", "Cancioncilla sevillana", 1927, "Canciones", "cancion_rima"),
    ("ws", "Al oído de una muchacha", "Federico García Lorca", "Al oído de una muchacha", 1927, "Canciones", "cancion_rima"),
]


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\W_]+", "", s)


def main():
    print(f"Total candidates defined: {len(CANDIDATES)}")
    mp_poems = parse_65880()

    # Collect all Wikisource page names needed
    ws_pages = []
    for kind, ref, *_ in CANDIDATES:
        if kind == "ws":
            ws_pages.append(ref)
        elif kind == "ws_join":
            ws_pages.extend(ref)

    print(f"Fetching {len(ws_pages)} Wikisource pages in batches...")
    ws_texts = batch_fetch_poems(ws_pages, batch_size=12)

    valid = []
    failures = []
    seen_ta = set()
    seen_text = set()
    seen_open = set()

    for idx, (kind, ref, author, title, year, collection, style) in enumerate(CANDIDATES):
        assert author in AUTHORS, f"Unknown author {author}"
        birth, death, era = AUTHORS[author]
        assert death is None or death <= 1945, f"Death > 1945 for {author}: {death}"
        assert year <= 1930, f"Year > 1930 for {title}: {year}"

        text = None
        src_url = ""
        if kind == "mp":
            item = mp_poems.get(ref)
            if item:
                text = item["text"]
                src_url = "https://www.gutenberg.org/ebooks/65880"
        elif kind == "ford":
            try:
                text = extract_from_41810(ref[0], ref[1])
                src_url = "https://www.gutenberg.org/ebooks/41810"
            except Exception as e:
                failures.append((author, title, f"ford err: {e}"))
                continue
        elif kind == "ws":
            text = ws_texts.get(ref)
            src_url = f"https://es.wikisource.org/wiki/{ref.replace(' ', '_')}"
        elif kind == "ws_join":
            parts = [ws_texts.get(p) for p in ref]
            if all(parts):
                text = clean_poem_text("\n\n".join(parts))
                src_url = f"https://es.wikisource.org/wiki/{ref[0].split('/')[0].replace(' ', '_')}"

        if not text:
            failures.append((author, title, f"missing text ({kind}:{ref})"))
            continue

        vlines = [ln for ln in text.split("\n") if ln.strip()]
        if len(vlines) < 6 or len(vlines) > 120:
            failures.append((author, title, f"line count {len(vlines)} outside [6, 120] ({kind}:{ref})"))
            continue

        ta = (norm_key(author), norm_key(title))
        tk = norm_key(text)
        ok = tk[:55]
        if ta in seen_ta or tk in seen_text or (len(ok) >= 30 and ok in seen_open):
            failures.append((author, title, f"duplicate ({kind}:{ref})"))
            continue

        seen_ta.add(ta)
        seen_text.add(tk)
        seen_open.add(ok)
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
            "source": src_url,
            "_lines": len(vlines),
        })

    print(f"\nVALID: {len(valid)} | REJECTED/MISSING: {len(failures)}")
    for a, t, reason in failures:
        print(f"  [SKIP] {a} — {t}: {reason}")

    eras = Counter(p["era"] for p in valid)
    styles = Counter(p["style"] for p in valid)
    authors = Counter(p["author"] for p in valid)
    print("\nEras:", dict(eras))
    print("Styles:", dict(styles))
    print(f"Distinct poets: {len(authors)}, top 10:", authors.most_common(10))

    (CUR_DIR / "candidates_valid.json").write_text(
        json.dumps(valid, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Curate exact 365 poems:
    # 1. Enforce max 13 poems per author so no single voice dominates
    per_author = Counter()
    capped = []
    for p in valid:
        if per_author[p["author"]] < 13:
            per_author[p["author"]] += 1
            capped.append(p)

    # 2. If > 365, trim strictly from the largest (era, style) buckets and ONLY from an author's later/secondary entries!
    while len(capped) > 365:
        era_c = Counter(x["era"] for x in capped)
        style_c = Counter(x["style"] for x in capped)
        auth_c = Counter(x["author"] for x in capped)
        seen_for_auth = Counter()
        rank_in_auth = []
        for x in capped:
            seen_for_auth[x["author"]] += 1
            rank_in_auth.append(seen_for_auth[x["author"]])
        # Never trim an author's top 4 signature masterpieces; prefer trimming rank >= 7 in largest era/style
        best_i = max(
            range(len(capped)),
            key=lambda i: (
                (-10000 if rank_in_auth[i] <= 4 else rank_in_auth[i] * 12)
                + era_c[capped[i]["era"]] * 3
                + style_c[capped[i]["style"]] * 3
                + auth_c[capped[i]["author"]] * 6
            ),
        )
        removed = capped.pop(best_i)
        print(f"  [TRIMMED for 365 balance] {removed['author']} — {removed['title']} ({removed['era']} / {removed['style']})")

    assert len(capped) == 365, f"Expected 365 poems, got {len(capped)}"
    raw_out = []
    for p in capped:
        d = dict(p)
        d.pop("_lines", None)
        raw_out.append(d)

    raw_path = CUR_DIR / "raw_es.json"
    raw_path.write_text(json.dumps(raw_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n=== FINAL 365 SPANISH CANON -> {raw_path} ===")
    print("Eras:", dict(Counter(p["era"] for p in raw_out)))
    print("Styles:", dict(Counter(p["style"] for p in raw_out)))
    ac = Counter(p["author"] for p in raw_out)
    print(f"Distinct poets: {len(ac)}, top 12:", ac.most_common(12))


if __name__ == "__main__":
    main()
