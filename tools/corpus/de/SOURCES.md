# German Poetry Anthology (`de`) — Editorial Policy, Sources & Provenance (v1.1.0)

## 1. Scope & Literary Canon

`/home/freedomfighter/code/readers-poems/poems/poems_de.json` contains **365 complete, standalone German-language poems** across **87 poets** from Germany, Austria, and Switzerland, spanning four centuries from the Reformation (`1524`) to Weimar Modernism (`1929`).

Selection follows the shared canon of standard German-language reference anthologies:
- **H. G. Fiedler (ed.)**, *Das Oxforder Buch deutscher Dichtung vom 12. bis zum 20. Jahrhundert* (Oxford: Clarendon Press, 1911; rev. 1927).
- **Friedrich Bruns (ed.)**, *A Book of German Lyrics* (Boston / New York: D. C. Heath, 1921).
- **Kurt Pinthus (ed.)**, *Menschheitsdämmerung: Symphonie jüngster Dichtung* (Berlin: Ernst Rowohlt, 1920).
- **Ludwig Reiners (ed.)**, *Der Ewige Brunnen: Ein Hausbuch deutscher Dichtung* (München: C. H. Beck) and **Theodor Echtermeyer / Benno von Wiese (eds.)**, *Deutsche Gedichte* (used solely as canon checklists; zero texts were copied from post-1930 books).

### Strict Exclusions (`docs/CORPUS_RULES.md`)
- **Zero translations or 19th-century *Nachdichtungen***: Foreign translations disguised as originals (Luther’s translation of Ambrose’s *Veni redemptor gentium*, Herder’s translation of Archilochus, High-German translations of Hebel’s Alemannic verse, and 19th-century adaptations of Kürenberg and Neidhart) are excluded.
- **Zero unglossed Middle High German, raw 16th-century *Meisterlieder*, or regional dialect pieces**: Unadapted Middle High German, raw 16th-century Hans Sachs prints, Alemannic (*Allemannische Gedichte*), Low German (*Plattdeutsch*), and Berlin-dialect cabaret pieces are excluded so every daily poem reads cleanly in standard literary High German.
- **Zero Maximilian Bern (*Die zehnte Muse*, 1904) or *Allgemeines Deutsches Kommersbuch* pages**: Every page derived from Maximilian Bern’s cabaret anthology *Die zehnte Muse: Dichtungen vom Brettl und fürs Brettl* and syllable-hyphenated *Kommersbuch* songbooks has been purged (`0` URLs and `0` `#textdaten` matches across all 365 poems).

---

## 2. Digital Text Provenance (365 Poems — Programmatically Verified)

Every poem carries its exact `source` URL, fetched and cached via `/home/freedomfighter/code/readers-poems/tools/wikisource_helper.py` (`_cached_get` / `ws_api`), and collated directly against the cached digital edition by `/home/freedomfighter/code/readers-poems/tools/corpus/de/build_de.py` and `/home/freedomfighter/code/readers-poems/tools/corpus/de/curated_texts_de.py`:

1. **`https://de.wikisource.org` (277 poems)**:
   - Proofread first-edition and collected-works transcriptions (verified via `#textdaten` to contain zero *Die zehnte Muse* or *Kommersbuch* transcriptions).
2. **Project Gutenberg Public-Domain Editions (`https://www.gutenberg.org`, 42 poems across 13 eBooks)**:
   - `https://www.gutenberg.org/ebooks/8565` — Friedrich Bruns (ed.), *A Book of German Lyrics* (1921) (**18 poems**): August von Platen, Detlev von Liliencron, Eduard Mörike (5), Friedrich Hebbel (4), Friedrich Rückert, Gottfried Keller (2), Johann Wolfgang von Goethe (2), Joseph von Eichendorff, Theodor Storm.
   - `https://www.gutenberg.org/ebooks/28411` — Hans Bethge (ed.), *Deutsche Lyrik seit Liliencron* (pre-1931) (**9 poems**): Arno Holz (3), Detlev von Liliencron, Ernst Stadler, Friedrich Nietzsche (2), Richard Dehmel (2).
   - `https://www.gutenberg.org/ebooks/47861` — *Martin Luthers Geistliche Lieder* (**4 poems**): Martin Luther (*Aus tiefer Not schrei ich zu dir*), Martin Luther (*Ein feste Burg ist unser Gott*), Martin Luther (*Frau Musica*), Martin Luther (*Vom Himmel hoch, da komm ich her*).
   - `https://www.gutenberg.org/ebooks/48210` — Angelus Silesius, *Cherubinischer Wandersmann* (1657/1675) (**2 poems**): Angelus Silesius (*Die Rose ist ohn’ Warum (Aus dem Cherubinischen Wandersmann)*), Angelus Silesius (*Mensch, werde wesentlich (Aus dem Cherubinischen Wandersmann)*).
   - `https://www.gutenberg.org/ebooks/2319` — Johann Wolfgang von Goethe, *West-östlicher Divan* (1819) (**1 poem**): Johann Wolfgang von Goethe (*Selige Sehnsucht*).
   - `https://www.gutenberg.org/ebooks/29006` — Georg Trakl, *Die Dichtungen* (Kurt Wolff, pre-1931) (**1 poem**): Georg Trakl (*Ein Winterabend*).
   - `https://www.gutenberg.org/ebooks/43821` — Novalis, *Hymnen an die Nacht* (1800) (**1 poem**): Novalis (*Hinüber wall’ ich*).
   - `https://www.gutenberg.org/ebooks/4504` — Clemens Brentano, *Aus der Chronika eines fahrenden Schülers* (1818) (**1 poem**): Clemens Brentano (*Der Spinnerin Nachtlied*).
   - `https://www.gutenberg.org/ebooks/56641` — *Auswahl aus den Dichtungen Eduard Mörikes* (**1 poem**): Eduard Mörike (*Zum neuen Jahr*).
   - `https://www.gutenberg.org/ebooks/62671` — Richard Dehmel, *Gesammelte Werke, Bd. 1* (*Weib und Welt*, 1896) (**1 poem**): Richard Dehmel (*Der Arbeitsmann*).
   - `https://www.gutenberg.org/ebooks/75267` — *Wald: Eine Anthologie* (**1 poem**): Gottfried Keller (*Waldlied*).
   - `https://www.gutenberg.org/ebooks/77889` — Marie von Ebner-Eschenbach, *Gesammelte Schriften, Bd. 1* (1893) (**1 poem**): Marie von Ebner-Eschenbach (*Ein kleines Lied*).
   - `https://www.gutenberg.org/ebooks/78932` — *Meer: Eine Anthologie* (**1 poem**): Theodor Storm (*Meeresstrand*).
3. **Internet Archive Pre-1931 Digitized Print Editions (`https://archive.org`, 43 poems across 7 volumes)**:
   - `https://archive.org/details/dasoxforderbuchd00fieduoft` — H. G. Fiedler (ed.), *Das Oxforder Buch deutscher Dichtung* (Oxford: Clarendon Press, 1911) (**35 poems**): Annette von Droste-Hülshoff (2), Carl Spitteler, Christian Hoffmann von Hofmannswaldau, Clemens Brentano (2), Emanuel Geibel (2), Ferdinand Freiligrath, Friedrich Gottlieb Klopstock (3), Friedrich Rückert, Friedrich Schiller (2), Friedrich von Logau, Gottfried Keller (3), Hans Jakob Christoffel von Grimmelshausen, Johann Christian Günther (2), Justinus Kerner (2), Ludwig Christoph Heinrich Hölty, Martin Opitz, Matthias Claudius, Novalis (2), Paul Fleming (3), Paul Gerhardt, Simon Dach, Theodor Storm.
   - `https://archive.org/details/menschheitsdmm00pintuoft` — Kurt Pinthus (ed.), *Menschheitsdämmerung: Symphonie jüngster Dichtung* (Berlin: Rowohlt, 1920) (**3 poems**): Ernst Stadler (*Fahrt über die Kölner Rheinbrücke bei Nacht*), Georg Heym (*Der Krieg*), Jakob van Hoddis (*Weltende*).
   - `https://archive.org/details/10107458bsb` — Annette von Droste-Hülshoff, *Das geistliche Jahr* (Stuttgart / Tübingen: Cotta, 1851) (**1 poem**): Annette von Droste-Hülshoff (*Am letzten Tage des Jahres*).
   - `https://archive.org/details/bub_gb_EE7iAAAAMAAJ` — Ernst Heilborn (ed.), *Novalis Schriften* (Berlin: Georg Reimer, 1901) (**1 poem**): Novalis (*Wenn nicht mehr Zahlen und Figuren*).
   - `https://archive.org/details/bub_gb_eDVBAAAAYAAJ` — J. M. Lappenberg (ed.), *Paul Flemings Deutsche Gedichte* (Stuttgart: Litterarischer Verein, 1865) (**1 poem**): Paul Fleming (*Wie er wolle geküsset sein*).
   - `https://archive.org/details/gedichte00storgoog` — Theodor Storm, *Gedichte* (Berlin: Paetel, 1889) (**1 poem**): Theodor Storm (*Hyazinthen*).
   - `https://archive.org/details/paulusgerhardtsg01gerh` — Karl Gerok (ed.), *Paulus Gerhardt’s geistliche Lieder* (Stuttgart, 1883; 1647 *Praxis Pietatis Melica* text) (**1 poem**): Paul Gerhardt (*Wach auf, mein Herz, und singe*).
4. **Verified Canonical Reference Pages (`https://de.wikipedia.org`, 3 poems)**:
   - `https://de.wikipedia.org/wiki/Die_Forelle` (**1 poem**): Christian Friedrich Daniel Schubart (*Die Forelle*, 1783).
   - `https://de.wikipedia.org/wiki/Tristan_(Platen)` (**1 poem**): August von Platen (*Tristan*, 1825).
   - `https://de.wikipedia.org/wiki/Verg%C3%A4nglichkeit_der_Sch%C3%B6nheit` (**1 poem**): Christian Hoffmann von Hofmannswaldau (*Vergänglichkeit der Schönheit*, 1695).

---

## 3. Editorial, Orthographic & Structural Policy

1. **Pre-1750 Reformation & Baroque Texts (`renaissance_barock`)**:
   - Consistently presented in modernised reader’s orthography preserving original meter, rhyme, and morphology (*Herze*, *gülden*, *stahn*, *bereit’t*, *Bis willekomm*) while removing Early New High German grapheme noise (`vnd` -> `und`, `jhr` -> `ihr`, `Grawen` -> `Grauen`), drop-cap OCR residue (`WAs` -> `Was`, `NAcht` -> `Nacht`), facsimile `/` virgules, and hymn-book `Mel.` rubrics (e.g. Joachim Neander’s *Lobe den Herren* in its clean 5-stanza form; Andreas Gryphius’s 6 sonnets all uniformly divided `4+4+3+3`, with the displaced line 3 of *An die Welt* restored).
2. **1750–1900 Classical, Romantic & Realist Texts**:
   - Harmonised with compound-safe word boundaries to unified post-1901 classical German anthology orthography (`Thal` -> `Tal`, `Thür` -> `Tür`, `Thräne` -> `Träne`, `Noth` -> `Not`, `Muth` -> `Mut`, `Gluth` -> `Glut`, `Meersfluth` -> `Meersflut` preserving hexameter, `todt` -> `tot`, `sey`/`bey`/`frey` -> `sei`/`bei`/`frei`, `giebt` -> `gibt`, `Ueber`/`Aether` -> `Über`/`Äther`, `Finsterniß`/`Fäulniß` -> `Finsternis`/`Fäulnis`, `floßen`/`Droßel` -> `flossen`/`Drossel`, while preserving metrical spellings such as Eichendorff’s disyllabic `Schneees` in *Weihnachten*).
   - `ß` vs `ss` follows classical Adelung/Heyse distribution consistently across German, Austrian, and Swiss poets (following their classical German printings); Stefan George’s intentional lower-case/interpunct typography (`·`) and Hugo Ball’s Dada sound-text (*Karawane*) are respected.
3. **Stanza, Section-Numeral & Paratext Integrity**:
   - All DjVu page-break stanza splits (across Schiller, Hölderlin, Mereau *Licht und Schatten*, Fontane, Mörike, Kopisch, Nietzsche *Sils-Maria*, Hofmannsthal, Werfel) have been rejoined, and all collapsed stanzaic poems (Schiller *Des Mädchens Klage*, *Breite und Tiefe*, *Licht und Wärme*, Chamisso *Die Kreuzschau*, Rückert *Der klare Herbst*, Rilke *Eingang*, Heine *An meine Mutter B. Heine I*, Lenau *Eitel nichts!*) have been restored.
   - Standalone section-number lines (`I.`, `II.`, `III.`, `IV.`) are consistently omitted across multi-part poems (Heym *Ophelia*, Hofmannsthal *Terzinen über Vergänglichkeit*, Nietzsche *Die Sonne sinkt*) per `docs/CORPUS_RULES.md` §2 while preserving clean `\n\n` stanza divisions.
   - Repeated title headers, ALL-CAPS location subtitles, parenthetical dedications, editorial dates, epigraphs, Fraktur continuation quotation marks, and BOM/zero-width characters have been stripped. All 365 poems have balanced German typographic quotes (`„…“`, inner `‚…‘`), typographic apostrophes (`’`), em-dashes (`—`), and ellipses (`…`).
4. **Verse Length Bounds**:
   - **362 of 365 poems** are within **6 to 84 non-empty lines** (Fontane’s *Die Brück’ am Tay* is 71 non-empty lines including `* * *` dividers, 68 verse lines); only **3** canonical summits exceed 84 lines (up to 140 max): Friedrich Schiller *An die Freude* (96 lines), Johann Wolfgang von Goethe *Der Zauberlehrling* (98 lines), Friedrich Schiller *Die Bürgschaft* (140 lines).

---

## 4. Uniform Worldwide Public-Domain Compliance (`year <= 1930` AND `authorDeath <= 1945`)

- **Author Death Cutoff (`authorDeath <= 1945`)**: Every one of the 87 poets died in or before **1945** (latest deaths: Else Lasker-Schüler † January 1945, Franz Werfel † August 1945). Post-1945 deaths (Ricarda Huch † 1947, Brecht, Benn, Hesse, Celan, Bachmann, Kästner) are excluded.
- **First Printed Publication Cutoff (`year <= 1930`)**: Every poem’s `year` records a verified pre-1931 printed publication (`1524`–`1929`). All **24** posthumous pre-1931 first prints (`year >= authorDeath`, published after the author’s death and on or before 1930) carry `"posthumousPre1931": true`:
  - Paul Fleming († 1640), *An Sich* — *Prodromus / Teütsche Poemata* (1641)
  - Paul Fleming († 1640), *Ein getreues Herze wissen* — *Teütsche Poemata* (1642)
  - Paul Fleming († 1640), *Laß dich nur nichts nicht dauern* — *Teütsche Poemata* (1642)
  - Paul Fleming († 1640), *Wie er wolle geküsset sein* — *Teütsche Poemata* (1642)
  - Christian Hoffmann von Hofmannswaldau († 1679), *Wo sind die Stunden der süßen Zeit* — *Deutsche Übersetzungen und Getichte* (1679)
  - Christian Hoffmann von Hofmannswaldau († 1679), *Vergänglichkeit der Schönheit* — *Herrn von Hoffmannswaldau und andrer Deutschen auserlesene Gedichte* (1695)
  - Johann Christian Günther († 1723), *Abendlied (Abermal ein Teil vom Jahre)* — *Sammlung von Johann Christian Günthers Gedichten* (1724)
  - Johann Christian Günther († 1723), *Studentenlied (Brüder, laßt uns lustig sein)* — *Sammlung von Johann Christian Günthers Gedichten* (1724)
  - Ludwig Christoph Heinrich Hölty († 1776), *Aufmunterung zur Freude* — *Vossischer Musenalmanach* (1777)
  - Ludwig Christoph Heinrich Hölty († 1776), *Frühlingslied (Die Luft ist blau, das Tal ist grün)* — *Vossischer Musenalmanach* (1779)
  - Novalis († 1801), *Marienlied (Ich sehe dich in tausend Bildern)* — *Geistliche Lieder* (1802)
  - Novalis († 1801), *Wenn ich ihn nur habe* — *Geistliche Lieder* (1802)
  - Novalis († 1801), *Wenn nicht mehr Zahlen und Figuren* — *Heinrich von Ofterdingen (Novalis Schriften)* (1802)
  - Annette von Droste-Hülshoff († 1848), *Am letzten Tage des Jahres* — *Das geistliche Jahr* (1851)
  - Joseph von Eichendorff († 1857), *Die Heimat* — *Sämmtliche Werke (Nachlaß)* (1864)
  - Friedrich Rückert († 1866), *Ich hatte dich lieb, mein Töchterlein* — *Kindertodtenlieder* (1872)
  - Karoline von Günderrode († 1806), *Die eine Klage* — *Briefe und Dichtungen* (1896)
  - Theodor Fontane († 1898), *Spätherbst* — *Gedichte (Nachlaß)* (1905)
  - Friedrich Nietzsche († 1900), *Venedig* — *Ecce homo* (1908)
  - Georg Heym († 1912), *Der Krieg* — *Umbra vitae* (1912)
  - Georg Heym († 1912), *Die Stadt* — *Umbra vitae* (1912)
  - Georg Trakl († 1914), *Ein Winterabend* — *Sebastian im Traum* (1915)
  - Georg Trakl († 1914), *Grodek* — *Der Brenner* (1915)
  - Christian Morgenstern († 1914), *Die drei Spatzen* — *Klein Irmchen* (1921)

---

## 5. Distribution & Two-Phase Calendar Summary (`schedule_corpus.py` + `validate_corpus.py de`)

- **Total Poems**: `365` (`0` validation errors, `0` adjacent author/era/style repeats including Dec 31 -> Jan 1 wrap-around)
- **Distinct Poets**: `87` (max `15` poems per poet: Eduard Mörike (15), Johann Wolfgang von Goethe (15), Heinrich Heine (15), Rainer Maria Rilke (15), Joseph von Eichendorff (14), Conrad Ferdinand Meyer (13), Friedrich Schiller (13), Georg Trakl (12), Theodor Storm (12), Hugo von Hofmannsthal (10), Friedrich Hölderlin (10), Christian Morgenstern (9), Wilhelm Müller (8), Else Lasker-Schüler (8))
- **Regional & Gender Representation**:
  - **Austria (10 poets, 54 poems)**: Rainer Maria Rilke (15), Georg Trakl (12), Hugo von Hofmannsthal (10), Nikolaus Lenau (6), Franz Werfel (3), Franz Grillparzer (2), Karl Kraus (2), Marie von Ebner-Eschenbach (2), Ada Christen (1), Catharina Regina von Greiffenberg (1).
  - **Switzerland (4 poets, 22 poems)**: Conrad Ferdinand Meyer (13), Gottfried Keller (6), Johann Gaudenz von Salis-Seewis (2), Carl Spitteler (1).
  - **Women Poets (8 poets, 21 poems)**: Else Lasker-Schüler (8), Annette von Droste-Hülshoff (5), Marie von Ebner-Eschenbach (2), Sophie Mereau (2), Ada Christen (1), Catharina Regina von Greiffenberg (1), Karoline von Günderrode (1), Louise Hensel (1).
- **6 Chronological Eras** (`0` adjacent repeats):
  - `renaissance_barock`: `33`
  - `aufklaerung_sturm_und_drang`: `31`
  - `klassik`: `31`
  - `romantik`: `78`
  - `realismus_neunzehntes`: `90`
  - `moderne`: `102`
- **6 Truthful Poetic Styles** (`0` adjacent repeats; all `23` `sonett` entries strictly 14 lines in `4+4+3+3` or `4+4+6`; all `25` `freier_vers_moderne` entries genuine unrhymed free verse / free rhythms):
  - `lied_strophe`: `147`
  - `elegie_reflexion`: `86`
  - `ballade_erzaehlung`: `43`
  - `ode_hymne`: `41`
  - `freier_vers_moderne`: `25`
  - `sonett`: `23`
- **Hard-Pinned Calendar Anchors (`fixedDate`)**:
  - `01-01` (Day 1): Eduard Mörike — *Zum neuen Jahr* (1838)
  - `02-14` (Day 45): Johann Wolfgang von Goethe — *Willkommen und Abschied* (1789)
  - `05-01` (Day 121): Johann Wolfgang von Goethe — *Mailied* (1789)
  - `10-31` (Day 304): Martin Luther — *Ein feste Burg ist unser Gott* (1529)
  - `12-06` (Day 340): Theodor Storm — *Knecht Ruprecht* (1862)
  - `12-21` (Day 355): Andreas Gryphius — *Über die Geburt Jesu* (1657)
  - `12-22` (Day 356): Theodor Storm — *Weihnachtslied* (1852)
  - `12-24` (Day 358): Joseph von Eichendorff — *Weihnachten* (1837)
  - `12-25` (Day 359): Martin Luther — *Vom Himmel hoch, da komm ich her* (1535)
  - `12-28` (Day 362): Theodor Fontane — *Die Brück’ am Tay* (1880)
  - `12-31` (Day 365): Annette von Droste-Hülshoff — *Am letzten Tage des Jahres* (1851)
