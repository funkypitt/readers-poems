# Spanish Anthology Corpus — Sources & Philological Verification (`poems_es.json`, v1.1.0)

## 1. Public-Domain Legal Guarantee (Worldwide + US)
Every single poem in `poems/poems_es.json` (**365 poems**, **94 `author` values** = **92 named poets** + **2 anonymous labels**: `"Anónimo (Romancero viejo)"` and `"Anónimo"`) satisfies **both** strict statutory public-domain thresholds simultaneously:

1. **Author death ≤ 1945** (**life + 80 years** cleared in Spain and across Latin America as of 2026):
   - Latest author death in the corpus: **José Juan Tablada** (1871–**1945**).
   - Also cleared: **Guillermo Valencia** († 1943), **Porfirio Barba-Jacob** († 1942), **José María Eguren** († 1942), **Antonio Machado** († 1939), **César Vallejo** († 1938), **Alfonsina Storni** († 1938), **Leopoldo Lugones** († 1938), **Federico García Lorca** († 1936), **Miguel de Unamuno** († 1936), **Ramón María del Valle-Inclán** († 1936), **José Santos Chocano** († 1934), **Luis G. Urbina** († 1934), **Ricardo Jaimes Freyre** († 1933).
   - Explicitly **excluded** due to post-1945 death dates: Juan Ramón Jiménez († 1958), Gabriela Mistral († 1957), Pedro Salinas († 1951), Manuel Machado († 1947), Eduardo Marquina († 1946), Jorge Guillén († 1984), Vicente Aleixandre († 1984), Gerardo Diego († 1987), Rafael Alberti († 1999), Luis Cernuda († 1963), Pablo Neruda († 1973), Nicolás Guillén († 1989), Jorge Luis Borges († 1986), César Moro († 1956), Vicente Huidobro († 1948), Xavier Villaurrutia († 1950), Juana de Ibarbourou († 1979), Julia de Burgos († 1953).
2. **First publication `year <= 1930`** (US public domain cleared without reliance on foreign-restoration exceptions):
   - Latest publication years in the corpus (`1920–1928`):
     - **1928**: Federico García Lorca, *Primer romancero gitano*; José Juan Tablada, *La feria*; Juana Borrero, *La poesía lírica en Cuba* (José Manuel Carbonell anthology print of her 1896 deathbed *Última rima*).
     - **1927**: Federico García Lorca, *Canciones*.
     - **1926**: Porfirio Barba-Jacob, *Repertorio Americano* (25 Sep 1926, Tomo XIII, n.º 12, p. 188, *Canción de la vida profunda*).
     - **1925**: Alfonsina Storni, *Ocre*; María Eugenia Vaz Ferreira, *La isla de los cánticos*; Miguel de Unamuno, *De Fuerteventura a París*.
     - **1924**: Miguel de Unamuno, *Teresa*.
     - **1922**: César Vallejo, *Trilce*; Amado Nervo, *El arquero divino*; Miguel de Unamuno, *Andanzas y visiones españolas*.
     - **1921**: Federico García Lorca, *Libro de poemas*.
     - **1920**: Alfonsina Storni, *Languidez*; Amado Nervo, *La amada inmóvil*; Ramón María del Valle-Inclán, *El pasajero*.
   - Explicitly **excluded** even for authors who died ≤ 1945 because first published after 1930: Lorca's *Poema del cante jondo* (1931), *Llanto por Ignacio Sánchez Mejías* (1935), *Seis poemas galegos* (1935), *Diván del Tamarit* (1940), *Poeta en Nueva York* (1940), and *Sonetos del amor oscuro* (1983); Vallejo's *Poemas humanos* (1939) and *España, aparta de mí este cáliz* (1939); Storni's *Mundo de siete pozos* (1934) and *Mascarilla y trébol* (1938); Barba-Jacob's *Canciones y elegías* (1933); Unamuno's *Cancionero* (1953); Machado's *Poesías de la guerra* (1936–1939).
3. **Anonymous & Posthumous Pre-1931 Editions (Complete List — 32 Named Poets, 98 Poems)**:
   - Anonymous *Romancero viejo* ballads (`"Anónimo (Romancero viejo)"`, 13 poems) carry `authorBirth: null`, `authorDeath: null`, `year: null`, `collection: "Romancero viejo"`. The anonymous Golden-Age *Soneto a Cristo crucificado («No me mueve, mi Dios, para quererte»)* (`"Anónimo"`, 1 poem) carries `authorBirth: null`, `authorDeath: null`, `year: 1628`, `collection: "Vida del espíritu"` (Antonio de Rojas's first printed witness).
   - **98 poems** across **32 named poets** published posthumously before 1931 (`year > authorDeath`) are explicitly flagged `"posthumousPre1931": true` with their authentic pre-1931 print date and volume:
     - **Gustavo Adolfo Bécquer** († 1870, 14 poems) → *Rimas* (**1871**).
     - **Francisco de Quevedo** († 1645, 9 poems) → *El Parnaso español* (**1648**) and *Las tres musas últimas castellanas* (**1670**), alongside 1 lifetime print in *Flores de poetas ilustres* (**1605**).
     - **Garcilaso de la Vega** († 1536, 9 poems) → *Las obras de Boscán y algunas de Garcilaso de la Vega* (**1543**).
     - **Fray Luis de León** († 1591, 7 poems) → *Obras propias y traducciones*, first printed by Francisco de Quevedo (**1631**).
     - **San Juan de la Cruz** († 1591, 5 poems) → *Obras espirituales* (**1618**).
     - **José Asunción Silva** († 1896, 4 poems) → *El libro de versos* (**1908**), alongside lifetime prints in *Poesías* (**1892**) and *La Lectura* (**1894**).
     - **Carlos Pezoa Véliz** († 1908, 3 poems) → *Alma chilena* (**1912**).
     - **Jorge Manrique** († 1479, 3 poems) → *Cancionero general* (**1511**).
     - **Juan Boscán** († 1542, 3 poems) → *Las obras de Boscán* (**1543**).
     - **Lupercio Leonardo de Argensola** († 1613, 3 poems) → *Rimas* (**1634**).
     - **Marqués de Santillana** († 1458, 3 poems) → *Nobleza del Andalucía* (**1588**, Gonzalo Argote de Molina) and *Obras* / *Sonetos fechos al itálico modo* (**1852**, Amador de los Ríos).
     - **María Eugenia Vaz Ferreira** († 1924, 3 poems) → *La isla de los cánticos* (**1925**).
     - **Santa Teresa de Jesús** († 1582, 3 poems) → *Poesías* (**1606** and **1630**).
     - **Amado Nervo** († 1919, 2 poems) → *La amada inmóvil* (**1920**) and *El arquero divino* (**1922**).
     - **Andrés Bello** († 1865, 2 poems) → *Obras completas: Poesías* (**1881**, Santiago de Chile), alongside lifetime *El Anauco* in *Repertorio Americano* (**1826**).
     - **Bartolomé Leonardo de Argensola** († 1631, 2 poems) → *Rimas* (**1634**).
     - **Dolores Veintimilla** († 1857, 2 poems) → *Lira ecuatoriana* (**1885**, Vicente Emilio Molestina).
     - **Evaristo Carriego** († 1912, 2 poems) → *La canción del barrio* (**1913**, in *Misas herejes. La canción del barrio. Poemas póstumos*), alongside lifetime *Misas herejes* (**1908**).
     - **Fernando de Herrera** († 1597, 2 poems) → *Versos de Fernando de Herrera* (**1619**), alongside 2 lifetime sonnets in *Algunas obras* (**1582**).
     - **Francisco de Rioja** († 1659, 2 poems) → *Poesías inéditas* (**1797**, Pedro Estala).
     - **Gil Vicente** († 1536, 2 poems) → *Copilaçam de todalas obras* (**1562**).
     - **Hernando de Acuña** († 1580, 2 poems) → *Varias poesías* (**1591**).
     - **Olegario Víctor Andrade** († 1882, 2 poems) → *Obras poéticas* (**1887**).
     - **Baltasar del Alcázar** († 1606, 1 poem) → *Poesías* (**1878**, Sociedad de Bibliófilos Andaluces).
     - **Conde de Villamediana** († 1622, 1 poem) → *Obras* (**1629**).
     - **Francisco de la Torre** († 1594, 1 poem) → *Obras del Bachiller Francisco de la Torre* (**1631**, ed. Quevedo).
     - **Gutierre de Cetina** († 1557, 1 poem) → *Anotaciones a Garcilaso* (**1580**, Fernando de Herrera).
     - **Juan de Arguijo** († 1622, 1 poem) → *Sonetos* (**1841**, Juan Colón y Colón).
     - **Juana Borrero** († 1896, 1 poem) → *La poesía lírica en Cuba* (**1928**, José Manuel Carbonell; *Última rima*, dictated in Key West in March 1896), alongside lifetime *Rimas* (**1895**).
     - **Julio Herrera y Reissig** († 1910, 1 poem) → *Los parques abandonados* (**1919**), alongside 4 lifetime sonnets from *Los éxtasis de la montaña* (**1904** / *Los peregrinos de piedra*).
     - **Manuel Acuña** († 1873, 1 poem) → *Poesías* (**1874**).
     - **Rodrigo Caro** († 1647, 1 poem) → *Parnaso español* (**1768**, Juan José López de Sedano).
4. **Zero Translations**:
   - Every poem is originally composed in Spanish. Translations and close paraphrases (such as Cristóbal de Castillejo's Catullus paraphrase *Al Amor*) are excluded.

---

## 2. Primary Digital Text Sources (`365` Poems Total)
Every poem in `poems/poems_es.json` points to a specific primary digital poem/edition URL (zero `Autor:` author-index pages or generic domain homepages) and was collated word-for-word against fetched digital witnesses:

| Source | Poems | Notes |
|---|---:|---|
| **Wikisource en español** (`https://es.wikisource.org`) | 279 | Collated against critical editions (e.g. *Los peregrinos de piedra* 1914, *Ocre* 1925, Méndez Plancarte); all OCR errors, broken stanzas, paratext rubrics, and pre-1959 accents repaired |
| **Project Gutenberg #65880** — Marcelino Menéndez Pelayo, *Las cien mejores poesías (líricas) de la lengua castellana* (1908) | 52 | Full poems only; 1908 RAE orthography, section numerals, and stanza-continuation guillemets normalised |
| **Project Gutenberg #41810** — J. D. M. Ford, *A Spanish Anthology* (1901 / 1917) | 19 | Collated word-for-word against `pg41810.txt` (Santa Teresa's authentic *Nada te turbe*, Herrera, Alcázar, Cervantes, Espinosa, Villamediana, Góngora, Lope, Acuña, Plácido, Avellaneda, Zorrilla, Campoamor, Selgas, Núñez de Arce) |
| **Internet Archive** (digitized pre-1931 editions & critical witnesses) | 14 | Collated word-for-word against fetched `_djvu.txt` / `_djvu.xml` files: Vaz Ferreira *La isla de los cánticos* (1925, `LaIslaDeLosCanticos`), Jaimes Freyre *Castalia bárbara* (1899, `castaliabrbara00jaim` — *Æternum vale* & *Siempre*), Chocano *Alma América* (1906, `almaamricapoem00choc`), Casal *Nieve* (1892, `nievecas00casa`) & *Bustos y rimas* (`casal-poesia-y-prosa`), Barba-Jacob *Repertorio Americano* (25 Sep 1926, `per_repertorio-americano-1919_repertorio-americano_1926-09-25_13_12`), Urbina *Puestas de sol* (1910, `puetasdesoll0000luis`), González Prada *Minúsculas* (1901, `minusculas0003edmanu`), Salomé Ureña *Poesías* (1880, `poesiasdesalomu00henrgoog`), Juana Borrero *Última rima* (`lapoesalrica00gonz` / Carbonell 1928) |
| **Biblioteca Virtual Miguel de Cervantes** | 1 | Juana Borrero, *Las hijas de Ran* (*Rimas*, 1895, `https://www.cervantesvirtual.com/obra/rimas--5/`) |

---

## 3. Philological, Orthographic & Strophic Policy
1. **Complete Autonomous Poems Only (Zero Excerpts, Mutilations, or Memory Reconstructions)**:
   - Every poem is complete from first line to last and verified against its primary witness (e.g. Vaz Ferreira's 20-line *Único poema*, Barba-Jacob's 7-stanza / 28-line 1926 *Canción de la vida profunda*, Jaimes Freyre's 30-line *Æternum vale* and 16-line *Siempre* from the 1899 *Castalia bárbara* print, Juana Borrero's authentic 16-line *Última rima*, Espinosa's 1605 *Estas purpúreas rosas*, Urbina's 1910 *Metamorfosis*, Herrera y Reissig's 1914 *El regreso* with `cefirillo tierno`, Unamuno's 14 Sapphic strophes in *El mar de encinas*, Nervo's `5+5+5` *quintetos alejandrinos* in *Si una espina me hiere*, Sor Juana's octosyllabic *Al Nacimiento de Cristo*, and Bécquer's 104-line *Rima LXXIII* stripped of divider rows).
   - Truncated fragments and dramatic excerpts disguised as lyrics (truncated *Coplas* of Manrique, truncated *Himno al Sol* of Heredia, Espronceda's *Diablo mundo* canto II excerpt mislabelled *Al Sol*, Calderón dramatic speech fragments) were removed and replaced with complete autonomous poems.
2. **Uniform Modern RAE Orthography**:
   - Opaque unmodernised 13th/14th-century texts (Berceo's *Eya velar*, Arcipreste de Hita's `nn` *Cantiga de loores*) were excluded; 15th–18th-century poems (Santillana, Encina, Fray Luis, Iriarte, Samaniego) use uniform modern Spanish orthography while preserving rhyme and metre.
   - **100% of pre-1959 RAE accents are stripped**: unaccented monosyllables `fue`, `fui`, `vio`, `dio`, `ti`, `fe`, `pie`, `pies`, `son`, and unaccented prepositions/conjunctions `a`, `o`, `u`.
3. **Typography & Strophic Integrity**:
   - **100% balanced `¿… ?`, `¡… !`, `«… »`, and `(… )`** across all 365 poems; proper Spanish em-dash spacing (`—inciso—`); typographic ellipsis (`…` with zero stray leading spaces); zero straight quotes (`"`), zero ASCII `--` or `...`, zero section rubrics (`I`, `II`, `III`, `FIN`, `EPÍLOGO`).
   - **Every Spanish sonnet (`123` poems) is formatted in `4+4+3+3` stanzas** (two quatrains + two tercets) and truthfully tagged `soneto`.
   - Line-count budget: **353 poems** are between **8 and 84 lines**, plus **12 canonical summits** between **85 and 139 lines** (*Oda a la vida retirada* 85L, *Romance sonámbulo* 86L, *A Margarita Debayle* 86L, *Vuestra soy, para Vos nací* 88L, *Canción a las ruinas de Itálica* 102L, *La duquesa Job* 104L, *Rima LXXIII* 104L, *Canción del pirata* 106L, *Canción V: A la flor de Gnido* 110L, *Cantos de vida y esperanza, I* 112L, *Día de difuntos* 137L, *Niágara* 139L).

---

## 4. Pan-Hispanic Balance, Eras, Styles & Women Poets

### Country Breakdown (Spain & 12 Latin American Nations)
- **España** (incl. bilingual Iberian court poets): **209 poems** (207 España + 2 Gil Vicente) + 5 Cuba/España (**Gertrudis Gómez de Avellaneda**)
- **Hispanoamérica**: **151 poems** (plus 5 Cuba/España = **156 poems, 42.7% of the anthology**) across **12 countries**:
  - **México** (37): Sor Juana Inés de la Cruz (10), Amado Nervo (7), Ramón López Velarde (6), Manuel Gutiérrez Nájera (5), Salvador Díaz Mirón (4), José Juan Tablada (2), Luis G. Urbina (2), Manuel Acuña (1)
  - **Argentina** (22): Alfonsina Storni (10), Leopoldo Lugones (5), Evaristo Carriego (3), Olegario Víctor Andrade (2), Almafuerte (2)
  - **Perú** (19): César Vallejo (12), Manuel González Prada (3), José Santos Chocano (2), José María Eguren (2)
  - **Cuba** (18 + 5 Cuba/España = 23): José Martí (9), Gertrudis Gómez de Avellaneda (5), José María Heredia (4), Julián del Casal (2), Juana Borrero (2), Plácido (1)
  - **Nicaragua** (14): Rubén Darío (14)
  - **Colombia** (13): José Asunción Silva (6), Rafael Pombo (3), Julio Flórez (2), Guillermo Valencia (1), Porfirio Barba-Jacob (1)
  - **Uruguay** (13): Julio Herrera y Reissig (5), Delmira Agustini (5), María Eugenia Vaz Ferreira (3)
  - **Ecuador** (4): Dolores Veintimilla (2), Medardo Ángel Silva (2)
  - **Bolivia** (4): Adela Zamudio (2), Ricardo Jaimes Freyre (2)
  - **Venezuela** (3): Andrés Bello (3)
  - **Chile** (3): Carlos Pezoa Véliz (3)
  - **República Dominicana** (1): Salomé Ureña (1)

### Women Poets (**12 poets, 54 poems — 14.8%**)
Sor Juana Inés de la Cruz (10), Alfonsina Storni (10), Rosalía de Castro (7), Gertrudis Gómez de Avellaneda (5), Delmira Agustini (5), Carolina Coronado (4), Santa Teresa de Jesús (3), María Eugenia Vaz Ferreira (3), Juana Borrero (2), Dolores Veintimilla (2), Adela Zamudio (2), Salomé Ureña (1).

### Era & Style Distribution
- **Eras (6)**:
  - `edad_media_renacimiento`: **59**
  - `siglo_de_oro`: **61**
  - `ilustracion_romanticismo`: **44**
  - `posromanticismo_xix`: **47**
  - `modernismo`: **88**
  - `generacion_98_vanguardia`: **66**
- **Styles (6)**:
  - `soneto`: **123** (100% `4+4+3+3`)
  - `cancion_rima`: **77**
  - `elegia_meditacion`: **55**
  - `romance_balada`: **43**
  - `silva_verso_moderno`: **38**
  - `oda_himno`: **29**

---

## 5. Two-Phase Seasonally-Neutral Calendar (`schedule_corpus.py`)
Because Spanish is read daily across **both hemispheres**, the calendar avoids northern-only seasonal lock-in on universal dates while pinning shared cultural/liturgical dates (`fixedDate`) and keeping **every month-named poem** strictly inside its named month (`allowedMonths`), with **0 adjacent repeats** of `author`, `era`, or `style` across all 365 days (including Dec 31 → Jan 1):

- **Jan 1 (`es-001`)**: Antonio Machado — *Proverbios y cantares, XXIX («Caminante, son tus huellas»)*
- **Jan 6 (`es-006`, Día de Reyes)**: Rubén Darío — *Los tres Reyes Magos*
- **Jan 29 (`es-029`, `allowedMonths: [1]`)**: Luis de Góngora — *Letrilla («Ande yo caliente, y ríase la gente»)*
- **Feb 14 (`es-045`)**: Francisco de Quevedo — *Amor constante más allá de la muerte («Cerrar podrá mis ojos la postrera»)*
- **Mar–Apr**: Antonio Machado — *La saeta* (Mar 14), *VII («El limonero lánguido suspende»)* (Mar 26), *A José María Palacio* (Apr 4), *Las moscas* (Apr 14); Manuel Gutiérrez Nájera — *De blanco* (Apr 3); José Juan Tablada — *El loro* (Apr 7); Enrique Gil y Carrasco — *La violeta* (Apr 9); Porfirio Barba-Jacob — *Canción de la vida profunda* (Apr 11); Esteban Manuel de Villegas — *Oda sáfica al Céfiro* (Apr 13); Rubén Darío — *Sonatina* (Apr 16); Dolores Veintimilla — *¡Quejas!* (Apr 19); Medardo Ángel Silva — *Se va con algo mío* (Apr 26)
- **May**: Manuel María de Arjona — *La diosa del bosque* (May 3); Antonio Machado — *A un olmo seco* (May 12); Fray Luis de León — *En la Ascensión* (May 14); Pablo Piferrer — *Canción de la primavera* (May 19); Salvador Díaz Mirón — *Dentro de una esmeralda* (May 20); César Vallejo — *Idilio muerto* (May 25); Pedro Espinosa — *Estas purpúreas rosas* (May 28); Anónimo (*Romancero viejo*) — *Romance del prisionero («Que por mayo era, por mayo»)* (May 29)
- **Jun**: Anónimo (*Romancero viejo*) — *Romance de la mañana de San Juan* (Jun 18) and *Romance del conde Arnaldos* (**Jun 24**, `es-175`); Amado Nervo — *El día que me quieras* (Jun 26); Miguel de Unamuno — *En un cementerio de lugar castellano* (Jun 30)
- **Jul 15 (`es-196`)**: Antonio Machado — *A orillas del Duero («Mediaba el mes de julio. Era un hermoso día»)*
- **Aug 27 (`es-239`)**: César Vallejo — *A mi hermano Miguel* (`«una noche de agosto»`)
- **Sep 14 (`es-257`, Exaltación de la Santa Cruz)**: Anónimo — *Soneto a Cristo crucificado («No me mueve, mi Dios, para quererte»)*
- **Oct**: Alfonsina Storni — *Dolor («Quisiera esta tarde divina de octubre»)* (Oct 1); Lupercio Leonardo de Argensola — *Soneto («Llevó tras sí los pámpanos octubre»)* (Oct 20)
- **Nov 1 & Nov 2 (`es-305`, `es-306`, Todos los Santos & Día de Difuntos)**: Francisco de Quevedo — *Salmo XVII («Miré los muros de la patria mía»)* (Nov 1) and José Asunción Silva — *Día de difuntos* (Nov 2)
- **Dec 20–25 (Nochebuena & Navidad)**: Sor Juana Inés de la Cruz — *Al Nacimiento de Cristo («De la más fragante rosa»)* (Dec 20), Luis de Góngora — *Villancico al Nacimiento («Caído se le ha un clavel»)* (Dec 22), Gil Vicente — *Canción de cuna al Niño Jesús («Ro, ro, ro, nuestro Dios y Redentor»)* (**Dec 24**, `es-358`), and Lope de Vega — *Canción de la Virgen («Pues andáis en las palmas»)* (**Dec 25**, `es-359`)
- **Dec 31 (`es-365`, Nochevieja)**: Francisco de Quevedo — *Represéntase la brevedad de lo que se vive («¡Ah de la vida!… ¿Nadie me responde?»)*

---

## 6. Reproducible Build & Validation Commands
```bash
python3 tools/corpus/es/build_es_corpus.py
python3 tools/schedule_corpus.py es tools/corpus/es/raw_es.json poems/poems_es.json
python3 tools/validate_corpus.py es
```
