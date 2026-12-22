# German Poetry Anthology (`de`) — Editorial Policy, Sources & Provenance (v1.1.1)

## 1. Scope & Literary Canon

`/home/freedomfighter/code/readers-poems/poems/poems_de.json` contains **365 German-language entries** across **87 poets** from Germany, Austria, and Switzerland, spanning four centuries from the Reformation (`1524`) to Weimar Modernism (`1929`).

Selection draws on the shared canon of pre-1931 German-language reference anthologies and primary editions:
- **H. G. Fiedler (ed.)**, *Das Oxforder Buch deutscher Dichtung vom 12. bis zum 20. Jahrhundert* (Oxford: Clarendon Press, 1911) — every cited Fiedler text has been checked against complete primary prints to exclude anthology abridgements.
- **Friedrich Bruns (ed.)**, *A Book of German Lyrics* (Boston / New York: D. C. Heath, 1921).
- **Hans Bethge (ed.)**, *Deutsche Lyrik seit Liliencron* (Leipzig: Hesse & Becker, 1921).
- **Kurt Pinthus (ed.)**, *Menschheitsdämmerung: Symphonie jüngster Dichtung* (Berlin: Ernst Rowohlt, 1920).

### Exclusions & Anthology Selections (`docs/CORPUS_RULES.md`)
- **No translations or 19th-century *Nachdichtungen***: Foreign translations and 19th-century adaptations of Middle High German lyrics are excluded.
- **No Middle High German, raw 16th-century *Meisterlieder*, or regional dialect pieces**: All 365 entries are in literary New High German.
- **No Maximilian Bern (*Die zehnte Muse*, 1904), *Allgemeines Deutsches Kommersbuch*, or secondary `wikipedia.org` URLs**: `0` URLs and `0` `#textdaten` matches across all 365 poems.
- **Explicitly titled epigram selections & traditional verse hymn**: Three Baroque epigram/distich groupings are titled honestly as selections of complete epigrams from their cached primary sources — Friedrich von Logau (*Neun Sinngedichte*) and Angelus Silesius (*Sieben Sprüche aus dem Cherubinischen Wandersmann* and *Sprüche aus dem Cherubinischen Wandersmann (II)*) — and Novalis’s *Hinüber wall’ ich* presents the standalone verse hymn concluding the fourth *Hymne an die Nacht* (1800). All other 361 entries are complete standalone poems.

---

## 2. Digital Text Provenance (365 Poems — Mechanically Collated)

Every poem’s `source` URL resolves in the local disk cache (`tools/.cache/`) via `tools/wikisource_helper.py` and passes 100% line-by-line mechanical collation in `tools/collate_corpus.py de` (`uncached=0`, `uncollated=0`, `middle_gaps=0`):

1. **`https://de.wikisource.org` (272 poems)**:
   - First-edition and collected-works transcriptions (`248` extracted by `build_de.py` and `24` in `curated_texts_de.py`), verified via `#textdaten` to contain zero *Die zehnte Muse* or *Kommersbuch* pages.
2. **Project Gutenberg Public-Domain Editions (`https://www.gutenberg.org`, 44 poems across 15 eBooks)**:
   - `https://www.gutenberg.org/ebooks/8565` — Friedrich Bruns (ed.), *A Book of German Lyrics* (1921) (**17 poems**): August von Platen, Detlev von Liliencron, Eduard Mörike (5), Friedrich Hebbel (4), Gottfried Keller (2), Johann Wolfgang von Goethe (2), Joseph von Eichendorff, Theodor Storm.
   - `https://www.gutenberg.org/ebooks/28411` — Hans Bethge (ed.), *Deutsche Lyrik seit Liliencron* (1921) (**9 poems**): Arno Holz (3), Detlev von Liliencron, Ernst Stadler, Friedrich Nietzsche (2), Richard Dehmel (2).
   - `https://www.gutenberg.org/ebooks/47861` — *Martin Luthers Geistliche Lieder* (**4 poems**): Martin Luther (*Aus tiefer Not schrei ich zu dir*, *Ein feste Burg ist unser Gott*, *Frau Musica*, *Vom Himmel hoch, da komm ich her*).
   - `https://www.gutenberg.org/ebooks/48210` — *Aus des Angelus Silesius Cherubinischem Wandersmann* (1675) (**2 poems**): Angelus Silesius (*Sieben Sprüche aus dem Cherubinischen Wandersmann*, *Sprüche aus dem Cherubinischen Wandersmann (II)*).
   - `https://www.gutenberg.org/ebooks/77889` — Marie von Ebner-Eschenbach, *Gesammelte Schriften, Bd. 1: Parabeln, Märchen und Gedichte* (1893) (**2 poems**): Marie von Ebner-Eschenbach (*Das Schiff*, *Ein kleines Lied*).
   - `https://www.gutenberg.org/ebooks/2319` — Johann Wolfgang von Goethe, *West-östlicher Divan* (1819) (**1 poem**): Johann Wolfgang von Goethe (*Selige Sehnsucht*).
   - `https://www.gutenberg.org/ebooks/29006` — Georg Trakl, *Die Dichtungen* (Kurt Wolff, pre-1931) (**1 poem**): Georg Trakl (*Ein Winterabend*).
   - `https://www.gutenberg.org/ebooks/34806` — Martin Opitz, *Buch von der Deutschen Poeterey* (1624) (**1 poem**): Martin Opitz (*Ihr, Himmel, Luft und Wind*).
   - `https://www.gutenberg.org/ebooks/43821` — Novalis, *Hymnen an die Nacht* (1800) (**1 poem**): Novalis (*Hinüber wall’ ich*).
   - `https://www.gutenberg.org/ebooks/4504` — Clemens Brentano, *Aus der Chronika eines fahrenden Schülers* (1818) (**1 poem**): Clemens Brentano (*Der Spinnerin Nachtlied*).
   - `https://www.gutenberg.org/ebooks/45404` — Johann Christian Günther, *Leonorenlieder* (1724 text) (**1 poem**): Johann Christian Günther (*Abschied (Schweig du doch nur, du Hälfte meiner Brust!)*).
   - `https://www.gutenberg.org/ebooks/56641` — *Auswahl aus den Dichtungen Eduard Mörikes* (**1 poem**): Eduard Mörike (*Zum neuen Jahr*).
   - `https://www.gutenberg.org/ebooks/62671` — Richard Dehmel, *Gesammelte Werke, Bd. 1: Weib und Welt* (1896) (**1 poem**): Richard Dehmel (*Der Arbeitsmann*).
   - `https://www.gutenberg.org/ebooks/75267` — Ernst Weber (ed.), *Wald* (München: Callwey, 1927) (**1 poem**): Gottfried Keller (*Waldlied*).
   - `https://www.gutenberg.org/ebooks/78932` — Ernst Weber (ed.), *Meer* (München: Callwey, 1903) (**1 poem**): Theodor Storm (*Meeresstrand*).
3. **Internet Archive Pre-1931 Digitized Print Editions (`https://archive.org`, 49 poems across 14 volumes)**:
   - `https://archive.org/details/dasoxforderbuchd00fieduoft` — H. G. Fiedler (ed.), *Das Oxforder Buch deutscher Dichtung* (Oxford: Clarendon Press, 1911) (**34 poems**): Adelbert von Chamisso, Annette von Droste-Hülshoff (2), Carl Spitteler, Clemens Brentano (2), Emanuel Geibel, Friedrich Gottlieb Klopstock (3), Friedrich Rückert (2), Friedrich Schiller (4), Friedrich von Logau, Gottfried Keller (3), Hans Jakob Christoffel von Grimmelshausen, Joachim Neander, Justinus Kerner (2), Ludwig Christoph Heinrich Hölty, Matthias Claudius, Novalis (2), Paul Fleming (3), Paul Gerhardt, Simon Dach, Theodor Storm.
   - `https://archive.org/details/menschheitsdmm00pintuoft` — Kurt Pinthus (ed.), *Menschheitsdämmerung: Symphonie jüngster Dichtung* (Berlin: Rowohlt, 1920) (**3 poems**): Ernst Stadler (*Fahrt über die Kölner Rheinbrücke bei Nacht*), Georg Heym (*Der Krieg*), Jakob van Hoddis (*Weltende*).
   - `https://archive.org/details/10107458bsb` — Annette von Droste-Hülshoff, *Das geistliche Jahr* (Stuttgart / Tübingen: Cotta, 1851) (**1 poem**): Annette von Droste-Hülshoff (*Am letzten Tage des Jahres*).
   - `https://archive.org/details/10108204bsb` — Ferdinand Freiligrath, *Zwischen den Garben: Eine Nachlese älterer Gedichte* (Stuttgart / Tübingen: Cotta, 1849) (**1 poem**): Ferdinand Freiligrath (*O lieb, so lang du lieben kannst*).
   - `https://archive.org/details/10109874bsb` — *Johann Christian Günthers Gedichte* (6. Aufl., Breslau / Leipzig, 1764) (**1 poem**): Johann Christian Günther (*Studentenlied (Brüder, laßt uns lustig sein)*, all 6 stanzas).
   - `https://archive.org/details/10110359bsb` — *Novalis Schriften*, hrsg. Friedrich Schlegel & Ludwig Tieck, Zweiter Theil (Berlin, 1802) (**1 poem**): Novalis (*Wenn nicht mehr Zahlen und Figuren*).
   - `https://archive.org/details/11015741bsb` — *Theodor Storm’s Sämtliche Schriften, Erste Gesammtausgabe, Bd. 1* (Braunschweig: Westermann, 1872) (**1 poem**): Theodor Storm (*Hyazinthen*).
   - `https://archive.org/details/11089928bsb` — Benjamin Neukirch (ed.), *Herrn von Hoffmannswaldau und andrer Deutschen auserlesener und bißher ungedruckter Gedichte Erster Theil* (1734 reprint of 1695 edition) (**1 poem**): Christian Hoffmann von Hofmannswaldau (*Vergänglichkeit der Schönheit*).
   - `https://archive.org/details/11261403bsb` — August Graf von Platen, *Gedichte* (2. Aufl., Stuttgart / Tübingen: Cotta, 1834) (**1 poem**): August von Platen (*Tristan*).
   - `https://archive.org/details/bub_gb_3WsoAAAAMAAJ` — *Bibliothek deutscher Dichter des siebzehnten Jahrhunderts, Bd. 14: Christian Hoffmann von Hoffmannswaldau* (Leipzig: Brockhaus, 1838) (**1 poem**): Christian Hoffmann von Hofmannswaldau (*Unum discamus mori*).
   - `https://archive.org/details/bub_gb_eDVBAAAAYAAJ` — J. M. Lappenberg (ed.), *Paul Flemings Deutsche Gedichte* (Stuttgart: Litterarischer Verein, 1865) (**1 poem**): Paul Fleming (*Wie er wolle geküsset sein*).
   - `https://archive.org/details/dasjahrderseele01geor` — Stefan George, *Das Jahr der Seele* (Berlin: Blätter für die Kunst, 1897) (**1 poem**): Stefan George (*Komm in den totgesagten park und schau*).
   - `https://archive.org/details/paulusgerhardtsg01gerh` — Karl Gerok (ed.), *Paulus Gerhardt’s geistliche Lieder* (Stuttgart, 1883) (**1 poem**): Paul Gerhardt (*Wach auf, mein Herz, und singe*).
   - `https://archive.org/details/smmtlichegedic02schuuoft` — Christian Friedrich Daniel Schubart, *Sämmtliche Gedichte, Bd. 2* (Frankfurt am Main, 1829) (**1 poem**): Christian Friedrich Daniel Schubart (*Die Forelle*).

---

## 3. Editorial, Orthographic & Structural Policy

1. **Orthographic Modernisation**:
   - **Pre-1750 Reformation & Baroque texts** (`curated_texts_de.py`): Modernised editorially from their cached 16th–19th-century prints into standard reader’s orthography (`vnd` -> `und`, `jhr` -> `ihr`, `Grawen` -> `Grauen`, `Thränen` -> `Tränen`) while strictly preserving syllable count, metre, rhyme, syntax, and historical word forms (*Herze*, *gülden*, *stahn*, *Traurt jetzt*, *Heint*, *verstübt*, *Ei mein Perle*).
   - **1750–1900 texts** (`build_de.py` + `curated_texts_de.py`): Harmonised systematically to post-1901 classical German anthology spelling (`Thal` -> `Tal`, `Muth` -> `Mut`, `todt` -> `tot`, `sey`/`bey`/`frey` -> `sei`/`bei`/`frei`, `giebt` -> `gibt`, `Indeß` -> `Indes`, `Spahn` -> `Span`, `krystallenen` -> `kristallenen`, `Schneees` -> `Schnees`, Claudius’s 1776 *Rheinweinlied* spellings, and all pre-1901 preposition-article apostrophe contractions `in’s`/`an’s`/`auf’s`/`durch’s`/`über’m`/`über’s`/`bei’m` -> `ins`/`ans`/`aufs`/`durchs`/`überm`/`übers`/`beim`).
   - **Authorial typography preserved**: Stefan George’s lower-case nouns and raised interpuncts (`·`) and Hugo Ball’s Dada sound-poem (*Karawane*) are left intact.
2. **Stanza, Quotation & Paratext Hygiene**:
   - Page-break stanza splits and collapsed stanzaic blocks from DjVu scans are repaired; standalone Roman section numerals and `* * *` rules are replaced by clean `\n\n` stanza breaks (with multi-part titles marked where appropriate, e.g. *Terzinen über Vergänglichkeit (I–IV)*).
   - All 365 poems have balanced German typographic quotation marks (`„…“`, nested `‚…‘`), typographic apostrophes (`’`), em-dashes (`—`), and ellipses (`…`).
3. **Verse Length Bounds**:
   - **362 of 365 poems** have **6 to 84 non-empty verse lines** (min `6`, median `18`); only **3** whitelisted classical summits exceed 84 lines: Friedrich Schiller *An die Freude* (`96` lines), Johann Wolfgang von Goethe *Der Zauberlehrling* (`98` lines), and Friedrich Schiller *Die Bürgschaft* (`140` lines).

---

## 4. Public-Domain & Colophon Attestation (`docs/CORPUS_RULES.md` §1.1–§1.2)

- **Author Death Cutoff (`authorDeath <= 1945`)**: All 87 poets died in or before **1945** (latest: Else Lasker-Schüler † January 1945, Franz Werfel † August 1945).
- **Publication Cutoff (`year <= 1930` or `sourceYear <= 1930`)**:
  - **362 poems** carry an attested pre-1931 `year` (`1524`–`1929`, with `sourceYear <= 1930` recorded alongside whenever the cached edition is a later pre-1931 collection or anthology).
  - **3 poems** whose exact first-print year is not attested by their cached source anthology set `"year": null, "collection": ""` with `"sourceYear" <= 1921`:
    - Simon Dach, *Lied der Freundschaft* (`sourceYear: 1911`, Fiedler)
    - Detlev von Liliencron, *Die Musik kommt* (`sourceYear: 1921`, Bruns)
    - Friedrich Nietzsche, *Vereinsamt* (`sourceYear: 1921`, Bethge)
  - **25 posthumous pre-1931 editions** (`year > authorDeath`, all `<= 1921`) carry `"posthumousPre1931": true`:
    - Paul Fleming († 1640): *An Sich* (1641), *Ein getreues Herze wissen* (1642), *Laß dich nur nichts nicht dauern* (1642), *Wie er wolle geküsset sein* (1642)
    - Christian Hoffmann von Hofmannswaldau († 1679): *Vergänglichkeit der Schönheit* (1695)
    - Johann Christian Günther († 1723): *Abschied (Schweig du doch nur, du Hälfte meiner Brust!)* (1724), *Studentenlied (Brüder, laßt uns lustig sein)* (1724)
    - Ludwig Christoph Heinrich Hölty († 1776): *Aufmunterung zur Freude* (1777), *Frühlingslied (Die Luft ist blau, das Tal ist grün)* (1779)
    - Novalis († 1801): *Marienlied (Ich sehe dich in tausend Bildern)* (1802), *Wenn ich ihn nur habe* (1802), *Wenn nicht mehr Zahlen und Figuren* (1802)
    - Annette von Droste-Hülshoff († 1848): *Am letzten Tage des Jahres* (1851), *Im Grase* (1860), *Mondesaufgang* (1860)
    - Clemens Brentano († 1842): *Wiegenlied (Singet leise, leise, leise)* (1852)
    - Friedrich Rückert († 1866): *Ich hatte dich lieb, mein Töchterlein* (1872)
    - Karoline von Günderrode († 1806): *Die eine Klage* (1896)
    - Theodor Fontane († 1898): *Spätherbst* (1905)
    - Friedrich Nietzsche († 1900): *Venedig* (1908)
    - Georg Heym († 1912): *Der Krieg* (1912), *Die Stadt* (1912)
    - Georg Trakl († 1914): *Ein Winterabend* (1915), *Grodek* (1915)
    - Christian Morgenstern († 1914): *Die drei Spatzen* (1921)

---

## 5. Distribution & Calendar Summary (`poems/poems_de.json`)

- **Total Poems**: `365` (`0` validation errors, `0` adjacent author/era/style repeats including Dec 31 -> Jan 1 wrap-around)
- **Distinct Poets**: `87` (max `15` per poet: Eduard Mörike 15, Heinrich Heine 15, Johann Wolfgang von Goethe 15, Rainer Maria Rilke 15, Joseph von Eichendorff 14, Conrad Ferdinand Meyer 13, Friedrich Schiller 13, Georg Trakl 12, Theodor Storm 12, Friedrich Hölderlin 10, Hugo von Hofmannsthal 10, Christian Morgenstern 9, Wilhelm Müller 8, Else Lasker-Schüler 8)
- **Regional & Gender Representation**:
  - **Austria (10 poets, 54 poems)**: Rainer Maria Rilke (15), Georg Trakl (12), Hugo von Hofmannsthal (10), Nikolaus Lenau (6), Franz Werfel (3), Franz Grillparzer (2), Karl Kraus (2), Marie von Ebner-Eschenbach (2), Ada Christen (1), Catharina Regina von Greiffenberg (1).
  - **Switzerland (4 poets, 22 poems)**: Conrad Ferdinand Meyer (13), Gottfried Keller (6), Johann Gaudenz von Salis-Seewis (2), Carl Spitteler (1).
  - **Women Poets (8 poets, 21 poems)**: Else Lasker-Schüler (8), Annette von Droste-Hülshoff (5), Marie von Ebner-Eschenbach (2), Sophie Mereau (2), Ada Christen (1), Catharina Regina von Greiffenberg (1), Karoline von Günderrode (1), Louise Hensel (1).
- **6 Chronological Eras** (`0` adjacent repeats):
  - `renaissance_barock`: `33`
  - `aufklaerung_sturm_und_drang`: `31`
  - `klassik`: `31`
  - `romantik`: `79`
  - `realismus_neunzehntes`: `88`
  - `moderne`: `103`
- **6 Poetic Styles** (`0` adjacent repeats; all `24` `sonett` entries strictly 14 lines in `4+4+3+3` or `4+4+6`):
  - `lied_strophe`: `145`
  - `elegie_reflexion`: `87`
  - `ballade_erzaehlung`: `43`
  - `ode_hymne`: `41`
  - `freier_vers_moderne`: `25`
  - `sonett`: `24`
- **11 Hard-Pinned Calendar Anchors (`fixedDate`)**:
  - `01-01` (Day 1): Eduard Mörike — *Zum neuen Jahr* (1838)
  - `02-14` (Day 45): Johann Wolfgang von Goethe — *Willkommen und Abschied* (1789)
  - `03-18` (Day 77): Georg Herwegh — *Achtzehnter März* (1873)
  - `05-01` (Day 121): Johann Wolfgang von Goethe — *Mailied* (1789)
  - `10-31` (Day 304): Martin Luther — *Ein feste Burg ist unser Gott* (1529)
  - `12-06` (Day 340): Theodor Storm — *Knecht Ruprecht* (1862)
  - `12-22` (Day 356): Theodor Storm — *Weihnachtslied* (1852)
  - `12-23` (Day 357): Andreas Gryphius — *Über die Geburt Jesu* (1657)
  - `12-24` (Day 358): Joseph von Eichendorff — *Weihnachten* (1837)
  - `12-25` (Day 359): Martin Luther — *Vom Himmel hoch, da komm ich her* (1535)
  - `12-31` (Day 365): Annette von Droste-Hülshoff — *Am letzten Tage des Jahres* (1851)
