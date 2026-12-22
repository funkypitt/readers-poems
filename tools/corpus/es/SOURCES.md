# Spanish Anthology Corpus — Sources & Philological Notes (`poems_es.json`, v1.1.1)

## 1. Public-Domain Thresholds (Worldwide + US)
Every poem in `poems/poems_es.json` (**365 poems**, **95 `author` labels** = **93 named poets** + **2 anonymous labels**: `"Anónimo (Romancero viejo)"` [13] and `"Anónimo"` [1]) meets both public-domain thresholds simultaneously:

1. **Author death ≤ 1945** (life + 80 years cleared in Spain and Latin America as of 2026):
   - Latest author death dates in the corpus: **José Juan Tablada** (1871–**1945**), **Guillermo Valencia** († 1943), **Porfirio Barba-Jacob** († 1942), **José María Eguren** († 1942), **Antonio Machado** († 1939), **Alfonsina Storni** († 1938), **César Vallejo** († 1938), **Leopoldo Lugones** († 1938), **Federico García Lorca** († 1936), **Miguel de Unamuno** († 1936), **Ramón María del Valle-Inclán** († 1936), **José Santos Chocano** († 1934), **Luis G. Urbina** († 1934), **Ricardo Jaimes Freyre** († 1933).
   - Poets who died after 1945 (e.g. Juan Ramón Jiménez † 1958, Gabriela Mistral † 1957, Pedro Salinas † 1951, Manuel Machado † 1947, Eduardo Marquina † 1946, Jorge Guillén † 1984, Vicente Aleixandre † 1984, Gerardo Diego † 1987, Rafael Alberti † 1999, Luis Cernuda † 1963, Pablo Neruda † 1973, Nicolás Guillén † 1989, Jorge Luis Borges † 1986, Vicente Huidobro † 1948, Xavier Villaurrutia † 1950, Juana de Ibarbourou † 1979, Julia de Burgos † 1953) are excluded.
2. **Publication / source witness `<= 1930`** (US public domain cleared):
   - Latest attested `year` values (`1920–1928`):
     - **1928**: Federico García Lorca, *Primer romancero gitano*; José Juan Tablada, *La feria*.
     - **1927**: Federico García Lorca, *Canciones*.
     - **1926**: Porfirio Barba-Jacob, *Repertorio Americano* (25 Sep 1926, Tomo XIII, n.º 12, p. 188, *Canción de la vida profunda*).
     - **1925**: Alfonsina Storni, *Ocre*; María Eugenia Vaz Ferreira, *La isla de los cánticos*; Miguel de Unamuno, *De Fuerteventura a París*.
     - **1924**: Miguel de Unamuno, *Teresa*.
     - **1922**: Amado Nervo, *El arquero divino*; César Vallejo, *Trilce*; Juana Borrero, *Las cien mejores poesías cubanas* (ed. José María Chacón y Calvo, *Última rima*); Miguel de Unamuno, *Andanzas y visiones españolas*.
     - **1921**: Federico García Lorca, *Libro de poemas*.
     - **1920**: Alfonsina Storni, *Languidez*; Amado Nervo, *La amada inmóvil*; Ramón María del Valle-Inclán, *El pasajero*.
   - Latest `sourceYear` across secondary/anthology witnesses: **1927** (*Selva lírica* / pre-1931 print witnesses; all `sourceYear <= 1930`).
   - Post-1930 publications by pre-1946 authors are excluded (Lorca's *Poema del cante jondo* [1931], *Llanto por Ignacio Sánchez Mejías* [1935], *Diván del Tamarit* [1940], *Poeta en Nueva York* [1940], *Sonetos del amor oscuro* [1983]; Vallejo's *Poemas humanos* and *España, aparta de mí este cáliz* [1939]; Storni's *Mundo de siete pozos* [1934] and *Mascarilla y trébol* [1938]; Unamuno's *Cancionero* [1953]).
   - Modern copyrighted reconstructions of traditional ballads are also excluded: the 16-line refundición of *Romance del prisionero* (*«Que por mayo era, por mayo, cuando los trigos encañan»*, Ramón Menéndez Pidal, *Flor nueva de romances viejos*, 1928; author † 1968) is replaced by the short traditional 16th-century text (*«Por el mes era de mayo, cuando hace la calor»*) printed in James Fitzmaurice-Kelly's *The Oxford Book of Spanish Verse* (1913, #48).
3. **Original Language Only**:
   - All 365 poems were originally composed in Spanish (no translations).

---

## 2. Attested Colophons (`collection`, `year`, `sourceYear`) & Posthumous Pre-1931 Prints
Following `docs/CORPUS_RULES.md` §1.2, `year` and `collection` are populated only where attested; when a poem is collated from a pre-1931 anthology or collected *Obras* / *Poesías* volume that does not date the individual poem's *editio princeps*, `year` is set to `null` (and `collection` is left `""` where no specific book title is attested) while `sourceYear` records the pre-1931 witness date:

- **287 poems** carry an explicit attested `year` (`44` of which also carry `sourceYear` where the cached digital witness is a later pre-1931 edition or anthology).
- **78 poems** have `year: null`:
  - **74 poems** carry an explicit `sourceYear <= 1930` from their cached print witness (e.g. Böhl de Faber 1825, Duque de Rivas *Obras completas* 1884, Manuel Acuña *Poesías* 1894, Menéndez Pelayo 1908, Fitzmaurice-Kelly 1913, Ford 1917, *Parnaso boliviano* 1918); **62 poems** leave `collection: ""` rather than attributing an unverified first-edition title (for example, Quevedo's manuscript-tradition *A una nariz*, collated from Böhl de Faber 1825 with `year: null`, `collection: ""`, `sourceYear: 1825`, is not misattributed to *El Parnaso español*, 1648).
  - **4 anonymous traditional ballads** (`"Anónimo (Romancero viejo)"`, `collection: "Romancero viejo"`) on `es.wikisource.org` have `authorBirth: null`, `authorDeath: null`, `year: null`.
- **73 poems across 22 named poets** carry `"posthumousPre1931": true` where an attested pre-1931 publication `year > authorDeath` is recorded:
  - **Gustavo Adolfo Bécquer** († 1870, 14 poems) — *Rimas* (**1871**)
  - **Garcilaso de la Vega** († 1536, 8 poems) — *Las obras de Boscán y algunas de Garcilaso de la Vega* (**1543**)
  - **Francisco de Quevedo** († 1645, 5 poems) — *El Parnaso español* (**1648**) and *Las tres musas últimas castellanas* (**1670**)
  - **José Asunción Silva** († 1896, 5 poems) — *Poesías* (**1908**)
  - **Manuel Gutiérrez Nájera** († 1895, 5 poems) — *Poesías* (**1896** / **1897**)
  - **San Juan de la Cruz** († 1591, 5 poems) — *Obras espirituales* (**1618**)
  - **Andrés Bello** († 1865, 3 poems) — *Obras completas: Poesías* (**1883**)
  - **Carlos Pezoa Véliz** († 1908, 3 poems) — *Alma chilena* (**1912**)
  - **Juan Boscán** († 1542, 3 poems) — *Las obras de Boscán* (**1543**)
  - **María Eugenia Vaz Ferreira** († 1924, 3 poems) — *La isla de los cánticos* (**1925**)
  - **Amado Nervo** († 1919, 2 poems) — *La amada inmóvil* (**1920**) and *El arquero divino* (**1922**)
  - **Dolores Veintimilla** († 1857, 2 poems) — *Producciones literarias* (**1908**)
  - **Gil Vicente** († 1536, 2 poems) — *Copilaçam de todalas obras* (**1562**)
  - **Jorge Manrique** († 1479, 2 poems) — *Cancionero general* (**1511**) (his *Coplas a la muerte de su padre* carries `year: null`, `sourceYear: 1908`)
  - **Marqués de Santillana** († 1458, 2 poems) — *Obras* / *Sonetos fechos al itálico modo* (**1852**)
  - **Olegario Víctor Andrade** († 1882, 2 poems) — *Obras poéticas* (**1887**)
  - **Santa Teresa de Jesús** († 1582, 2 poems) — *Poesías* (**1606**)
  - **Bartolomé Leonardo de Argensola** († 1631, 1 poem) — *Rimas* (**1634**)
  - **Evaristo Carriego** († 1912, 1 poem) — *La canción del barrio* (**1913**; *En el barrio* and *El alma del suburbio* carry lifetime `1908`, *Misas herejes*)
  - **Francisco de Rioja** († 1659, 1 poem) — *Poesías inéditas* (**1797**)
  - **Hernando de Acuña** († 1580, 1 poem) — *Varias poesías* (**1591**)
  - **Juana Borrero** († 1896, 1 poem) — *Las cien mejores poesías cubanas* (**1922**, *Última rima*)

---

## 3. Cached Digital Sources & Mechanical Collation (`365` Poems)
Every `source` URL in `poems/poems_es.json` resolves to a primary digital witness cached in `tools/.cache/` via `wikisource_helper._cached_get` and passes `tools/collate_corpus.py es` with `uncached=0`, `uncollated=0`, and `middle_gaps=0`:

| Source | Poems | Cached Witness Details |
|---|---:|---|
| **Wikisource en español** (`https://es.wikisource.org`) | 270 | Individual poem pages cached via MediaWiki `action=parse` / HTML in `tools/.cache/` |
| **Project Gutenberg #65880** (`https://www.gutenberg.org/ebooks/65880`) | 52 | Marcelino Menéndez Pelayo, *Las cien mejores poesías (líricas) de la lengua castellana* (Madrid: Victoriano Suárez, 1908; `sourceYear: 1908`) |
| **Internet Archive** (`https://archive.org`, 15 digitized pre-1931 volumes) | 24 | Digitized `_djvu.txt` witnesses cached in `tools/.cache/`: Böhl de Faber *Floresta de rimas antiguas castellanas* t. III (1825, `florestaderimasa03bohl`, 3 poems: Góngora *Varia imaginación*, Lope *Desmayarse, atreverse*, Quevedo *A una nariz*); Salomé Ureña *Poesías* (1880, `poesiasdesalomu00henrgoog`, 1); Duque de Rivas *Obras completas* t. I (1884, `obrascompletasde01riva`, 1: *El álamo derribado*); Julián del Casal *Nieve* (1892/1893, `nievecas00casa`, 2: *Elena*, *Nostalgias*); Manuel Acuña *Poesías* (Garnier, 1894, `poesasconunpr00acuuoft`, 1: *Nocturno a Rosario*); Manuel Gutiérrez Nájera *Poesías* t. II (Bouret, 1897, `poesasdemanuelg00njgoog`, 2: *De blanco*, *Mariposas*); Ricardo Jaimes Freyre *Castalia bárbara* (1899, `castaliabrbara00jaim`, 2); Manuel González Prada *Minúsculas* (1901, `minusculas0003edmanu`, 1); José Santos Chocano *Alma América* (1906, `almaamricapoem00choc`, 2); Luis G. Urbina *Puestas de sol* (1910, `puetasdesoll0000luis`, 1); James Fitzmaurice-Kelly *The Oxford Book of Spanish Verse* (1913, `dli.ministry.04974`, 1: *Romance del prisionero*); Luis F. Blanco Meaño *Parnaso boliviano* (1918, `parnaso-boliviano`, 1: Adela Zamudio *¡Poeta!*); José María Chacón y Calvo *Las cien mejores poesías cubanas* (1922, `cien-mejores-poesias-cubanas`, 2: Juana Borrero *Última rima*, Mercedes Matamoros *Anhelos*); María Eugenia Vaz Ferreira *La isla de los cánticos* (1925, `la-isla-de-los-canticos-maria-eugenia-vaz-ferreira`, 3); Porfirio Barba-Jacob *Repertorio Americano* (25 Sep 1926, `per_repertorio-americano-1919_repertorio-americano_1926-09-25_13_12`, 1) |
| **Project Gutenberg #41810** (`https://www.gutenberg.org/ebooks/41810`) | 19 | J. D. M. Ford, *A Spanish Anthology* (Boston: D. C. Heath, 1901 / 1917; `sourceYear: 1917`) |

---

## 4. Editorial, Orthographic & Structural Policy
1. **Completeness & Collation Scope**:
   - Poems are included in full from first verse to last, including multi-part lyrics such as Miguel de Unamuno's two-sonnet diptych *A la esperanza* (*Rosario de sonetos líricos* CXX, I–II, 28 lines), Manuel Gutiérrez Nájera's 10-stanza / 60-line *De blanco* and 60-line *Mariposas* (from the 1897 *Poesías* edition), Manuel Acuña's 10-décima / 100-line *Nocturno a Rosario* (from the 1894 Garnier *Poesías* edition), and Jorge Manrique's complete 40-copla / 480-line *Coplas a la muerte de su padre* (from Menéndez Pelayo 1908, stripped of its 5 editorial speaker/section headers `INVOCACIÓN`, `(HABLA LA MUERTE)`, `(RESPONDE EL MAESTRE)`, `ORACIÓN`, `CABO`).
   - Mechanical collation (`tools/collate_corpus.py es`) verifies line-by-line lexical alignment (`>= 85%`–`90%` line match, `middle_gap < 4`) against the cached source text after accent/case/punctuation normalization. Controlled editorial interventions in `tools/corpus/es/spanish_fixes.py` are restricted to:
     - Stripping pre-1959 RAE orthographic accents (`fue`, `fui`, `vio`, `dio`, `ti`, `fe`, `pie`, `pies`, `son`, `a`, `o`, `u`) and modernising 18th-century `i`/`y` tokens (`hai` → `hay`, `mui` → `muy`). (Note: Menéndez Pelayo's 1908 classical spelling of 15th-century forms in Manrique's *Coplas* — e.g. `dexó`, `fuerça`, `parescer` — and line-initial capitals in `#65880` extracts are preserved from the source edition.)
     - Normalising quotation marks to `«…»`, apostrophes to `’` (`«five o’clock»`, `v’lan`, `d’ella`), multi-dot ellipses to `…`, ASCII `--` to `—`, and balancing `¿…?` / `¡…!` where OCR or Wikisource transcriptions dropped an opening mark.
     - Correcting verified OCR/transcription slips in a cached digital witness where metre or print tradition confirms a single-word error (e.g. Wikisource's duplicate `«Vente a Granada, muchacha.»` in the first horseman passage of Lorca's *Arbolé, arbolé* restored to `«Vente a Córdoba, muchacha.»`; Ford's 7-syllable slip `al mundo le dio, y ella` in Góngora's *Caído se le ha un clavel* restored to 8-syllable `al mundo se le dio, y ella`).
2. **Strophic Formatting**:
   - Every poem tagged `"style": "soneto"` (**121 poems**) is a single 14-line sonnet formatted in **`4+4+3+3`** stanzas (multi-sonnet sequences such as Unamuno's 28-line *A la esperanza* are tagged `"elegia_meditacion"` rather than `"soneto"`).
   - Stanza divisions obscured by single-block Wikisource transcriptions are restored (e.g. Darío's *Lo fatal* `4+4+5`, Machado's *La saeta* `4×4`, Lorca's *Arbolé, arbolé* `2+26+2` and *Romance de la luna, luna* `20+4+4+4+4`, Pezoa Véliz's *Entierro de campo* break after `cuatro acompañantes viejos…`).
3. **Line-Count Distribution & Monumental Exception**:
   - **1 short traditional ballad** of **7 long (16-syllable) verse lines**: Anónimo (*Romancero viejo*), *Romance del prisionero («Por el mes era de mayo»)* (`es-142`).
   - **349 poems** between **8 and 84 verse lines**.
   - **14 extended canonical poems (`allowLongSummit: true`)** between **85 and 139 verse lines**:
     - 85L: Fray Luis de León — *Oda a la vida retirada («¡Qué descansada vida!»)* (`es-051`)
     - 86L: Federico García Lorca — *Romance sonámbulo* (`es-200`)
     - 86L: Rubén Darío — *A Margarita Debayle («Margarita, está linda la mar»)* (`es-209`)
     - 88L: Santa Teresa de Jesús — *Vuestra soy, para Vos nací* (`es-342`)
     - 96L: Julián del Casal — *Nostalgias («Suspiro por las regiones»)* (`es-247`)
     - 100L: Manuel Acuña — *Nocturno a Rosario* (`es-278`)
     - 102L: Rodrigo Caro — *Canción a las ruinas de Itálica («Estos, Fabio, ¡ay dolor!, que ves ahora»)* (`es-170`)
     - 104L: Manuel Gutiérrez Nájera — *La duquesa Job* (`es-009`)
     - 104L: Gustavo Adolfo Bécquer — *Rima LXXIII («Cerraron sus ojos»)* (`es-154`)
     - 106L: José de Espronceda — *Canción del pirata («Con diez cañones por banda»)* (`es-204`)
     - 110L: Garcilaso de la Vega — *Canción V: A la flor de Gnido («Si de mi baja lira»)* (`es-264`)
     - 112L: Rubén Darío — *Cantos de vida y esperanza, I («Yo soy aquel que ayer no más decía»)* (`es-022`)
     - 137L: José Asunción Silva — *Día de difuntos* (`es-306`)
     - 139L: José María Heredia — *Niágara* (`es-248`)
   - **1 monumental summit (`MONUMENTAL_SUMMIT_ALLOWLIST`, up to 500 lines)** of **480 verse lines**:
     - 480L: Jorge Manrique — *Coplas a la muerte de su padre* (`es-186`, all 40 *coplas* × 12 lines complete).

---

## 5. Geographic, Gender, Era & Style Distribution (Programmatic Counts)

### Country Breakdown (Spain & 12 Latin American Countries)
- **Iberian Peninsula**: **209 poems** (**España**: 207; **Portugal / España**: 2, Gil Vicente), plus **5 Cuba / España** (Gertrudis Gómez de Avellaneda).
- **Hispanoamérica**: **151 poems** (**156 poems, 42.7%**, including Gómez de Avellaneda's 5) across **12 countries**:
  - **México (37)**: Sor Juana Inés de la Cruz (10), Amado Nervo (7), Ramón López Velarde (6), Manuel Gutiérrez Nájera (5), Salvador Díaz Mirón (4), José Juan Tablada (2), Luis G. Urbina (2), Manuel Acuña (1)
  - **Argentina (22)**: Alfonsina Storni (10), Leopoldo Lugones (5), Evaristo Carriego (3), Olegario Víctor Andrade (2), Almafuerte (2)
  - **Perú (19)**: César Vallejo (12), Manuel González Prada (3), José Santos Chocano (2), José María Eguren (2)
  - **Cuba (18 + 5 Cuba / España = 23)**: José Martí (9), Gertrudis Gómez de Avellaneda (5), José María Heredia (4), Julián del Casal (2), Juana Borrero (1), Mercedes Matamoros (1), Gabriel de la Concepción Valdés [Plácido] (1)
  - **Nicaragua (14)**: Rubén Darío (14)
  - **Colombia (13)**: José Asunción Silva (6), Rafael Pombo (3), Julio Flórez (2), Guillermo Valencia (1), Porfirio Barba-Jacob (1)
  - **Uruguay (13)**: Delmira Agustini (5), Julio Herrera y Reissig (5), María Eugenia Vaz Ferreira (3)
  - **Bolivia (4)**: Ricardo Jaimes Freyre (2), Adela Zamudio (2)
  - **Ecuador (4)**: Medardo Ángel Silva (2), Dolores Veintimilla (2)
  - **Venezuela (3)**: Andrés Bello (3)
  - **Chile (3)**: Carlos Pezoa Véliz (3)
  - **República Dominicana (1)**: Salomé Ureña (1)

### Women Poets (**13 poets, 54 poems — 14.8%**)
Sor Juana Inés de la Cruz (10), Alfonsina Storni (10), Rosalía de Castro (7), Gertrudis Gómez de Avellaneda (5), Delmira Agustini (5), Carolina Coronado (4), Santa Teresa de Jesús (3), María Eugenia Vaz Ferreira (3), Dolores Veintimilla (2), Adela Zamudio (2), Juana Borrero (1), Mercedes Matamoros (1), Salomé Ureña (1).

### Eras (6) & Styles (6)
- **Eras**:
  - `edad_media_renacimiento`: **59**
  - `siglo_de_oro`: **61**
  - `ilustracion_romanticismo`: **44**
  - `posromanticismo_xix`: **48**
  - `modernismo`: **87**
  - `generacion_98_vanguardia`: **66**
- **Styles**:
  - `soneto`: **121** (all 14-line `4+4+3+3`)
  - `cancion_rima`: **76**
  - `elegia_meditacion`: **58**
  - `romance_balada`: **41**
  - `silva_verso_moderno`: **39**
  - `oda_himno`: **30**

---

## 6. Calendar Anchors & Month Constraints (`schedule_corpus.py`)
The scheduler places shared cultural and liturgical anchors (`fixedDate`) and constrains month-named or season-specific poems (`allowedMonths`) with **0 adjacent repeats** of `author`, `era`, or `style` across all 365 days (including Dec 31 → Jan 1):

- **Jan 1 (`es-001`)**: Antonio Machado — *Proverbios y cantares, XXIX («Caminante, son tus huellas»)*
- **Jan 6 (`es-006`, Día de Reyes)**: Rubén Darío — *Los tres Reyes Magos*
- **Jan 16 (`es-016`, `allowedMonths: [1]`)**: Luis de Góngora — *Letrilla («Ande yo caliente, y ríase la gente»)*
- **Feb 14 (`es-045`)**: Francisco de Quevedo — *Amor constante más allá de la muerte («Cerrar podrá mis ojos la postrera»)*
- **Mar–Apr**: Antonio Machado — *VII («El limonero lánguido suspende»)* (Mar 17, `es-076`), *La saeta* (Apr 6, `es-096`, `allowedMonths: [4]`), *Las moscas* (Apr 16, `es-106`), *A José María Palacio* (Apr 27, `es-117`); Dolores Veintimilla — *¡Quejas!* (Apr 8, `es-098`); Manuel Gutiérrez Nájera — *De blanco* (Apr 28, `es-118`)
- **Apr 23 (`es-113`, Día del Libro / Cervantes)**: Rubén Darío — *Letanía de nuestro señor Don Quijote*
- **May**: Antonio Machado — *A un olmo seco* (May 12, `es-132`); Pablo Piferrer — *Canción de la primavera* (May 13, `es-133`); Anónimo (*Romancero viejo*) — *Romance del prisionero («Por el mes era de mayo»)* (May 22, `es-142`); Fray Luis de León — *En la Ascensión* (May 31, `es-151`)
- **Jun 20 & Jun 24 (`es-171`, `es-175`, San Juan)**: Anónimo (*Romancero viejo*) — *Romance de la mañana de San Juan* (Jun 20) and *Romance del conde Arnaldos* (**Jun 24**)
- **Jul 15 (`es-196`)**: Antonio Machado — *A orillas del Duero («Mediaba el mes de julio. Era un hermoso día»)*
- **Aug 29 (`es-241`)**: César Vallejo — *A mi hermano Miguel* (*«una noche de agosto»*)
- **Sep 14 (`es-257`, Exaltación de la Santa Cruz)**: Anónimo — *Soneto a Cristo crucificado («No me mueve, mi Dios, para quererte»)*
- **Oct**: Lupercio Leonardo de Argensola — *Soneto («Llevó tras sí los pámpanos octubre»)* (Oct 4, `es-277`) and Alfonsina Storni — *Dolor («Quisiera esta tarde divina de octubre»)* (Oct 23, `es-296`)
- **Nov 1 & Nov 2 (`es-305`, `es-306`, Todos los Santos & Día de Difuntos)**: Francisco de Quevedo — *Salmo XVII («Miré los muros de la patria mía»)* (Nov 1) and José Asunción Silva — *Día de difuntos* (Nov 2)
- **Dec 20–25 (Nochebuena & Navidad)**: Sor Juana Inés de la Cruz — *Al Nacimiento de Cristo («De la más fragante rosa»)* (Dec 20, `es-354`), Luis de Góngora — *Villancico al Nacimiento («Caído se le ha un clavel»)* (Dec 22, `es-356`), Gil Vicente — *Canción de cuna al Niño Jesús («Ro, ro, ro, nuestro Dios y Redentor»)* (**Dec 24**, `es-358`), and Lope de Vega — *Canción de la Virgen («Pues andáis en las palmas»)* (**Dec 25**, `es-359`)
- **Dec 31 (`es-365`, Nochevieja)**: Francisco de Quevedo — *Represéntase la brevedad de lo que se vive («¡Ah de la vida!… ¿Nadie me responde?»)*

---

## 7. Reproducible Build, Collation & Validation Commands
```bash
python3 tools/corpus/es/build_es_corpus.py
python3 tools/schedule_corpus.py es tools/corpus/es/raw_es.json poems/poems_es.json
python3 tools/collate_corpus.py es
python3 tools/validate_corpus.py es
```
