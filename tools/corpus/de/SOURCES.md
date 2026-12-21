# German Poetry Canon (`de`) — Reference Anthologies & Textual Sources

## 1. Literary Reference Anthologies (Selection Consensus)

Every one of the 365 poems in `/home/freedomfighter/code/readers-poems/poems/poems_de.json` was selected from the core canon of German-language poetry (Germany, Austria, Switzerland) attested across the four standard reference anthologies of German verse:

1. **Ludwig Reiners (ed.)**, *Der Ewige Brunnen: Ein Hausbuch deutscher Dichtung* (München: C. H. Beck, 1955; rev. Albert von Schirnding).
2. **Theodor Echtermeyer & Benno von Wiese (eds.)**, *Auswahl deutscher Gedichte / Deutsche Gedichte von den Anfängen bis zur Gegenwart* (Halle / Düsseldorf: Bagel, 1836 ff.).
3. **Ulrich Knoop (ed.)**, *Freiburger Anthologie: Lyrik von 1720 bis 1933* (Deutsches Seminar der Universität Freiburg — empirical anthology-frequency canon compiled from 15 historical core anthologies and Anneliese Dühmert’s *Von wem ist das Gedicht?*).
4. **H. G. Fiedler (ed.)**, *The Oxford Book of German Verse: From the Twelfth to the Twentieth Century* (Oxford: Clarendon Press, 1911; rev. 1927).

All 365 poems are **original German-language compositions** (zero translations or foreign adaptations) and **complete standalone poems of 6 to 120 verse lines** (zero mutilated play/epic fragments and zero multi-poem chapter dumps).

---

## 2. Verbatim Digital Text Provenance (`de.wikisource.org`)

Every poem’s `text` was fetched **100% verbatim** via `/home/freedomfighter/code/readers-poems/tools/wikisource_helper.py` (`ws_api`) from scan-backed, proofread (`BEARBEITUNGSSTAND=fertig`) editions on **`https://de.wikisource.org`**, with exact per-poem `source` URLs recorded on all 365 entries.

Key critical and first-edition printings digitized on `de.wikisource.org` used in this corpus include:

- **Minnesang, Reformation & Baroque (`mittelalter_barock`, 44 poems, 16 poets):**
  - Karl Lachmann (ed.), *Die Gedichte Walthers von der Vogelweide* (*Under der linden*); *Minnesangs Frühling* / *Die zehnte Muse* (Der von Kürenberg *Falkenlied*, Neidhart *Altdeutsches Tanzlied*).
  - Martin Luther, *Erfurter Enchiridion* (1524), *Geistliche Lieder* (1529), and *Vorrhede auff alle gute Gesangbücher* (*Frau Musica*, 1538); Hans Sachs (1532, 1558); Philipp Nicolai, *FrewdenSpiegel deß ewigen Lebens* (1599).
  - Martin Opitz, *Weltliche Poemata* (1624/1644); Paul Fleming, *Teütsche Poemata* (1642); Simon Dach (1640); Josua Stegmann (1627); Michael Franck (1652); Georg Greflinger, *Seladons Weltliche Lieder* (1651); Joachim Neander, *Bundes-Lieder* (1680).
  - Andreas Gryphius, *Sonnete* / *Freuden und Trauer-Spiele auch Oden und Sonnette* (1637–1663, 14 sonnets); Catharina Regina von Greiffenberg, *Geistliche Sonnette, Lieder und Gedichte* (1662) and *Andächtige Betrachtungen* (1683); Johann Christian Günther, *Gedichte* (1718–1720).

- **Enlightenment, Sturm und Drang & Weimar Classicism (`aufklaerung_klassik`, 63 poems, 14 poets):**
  - Friedrich von Hagedorn, *Oden und Lieder* (1747); Christian Fürchtegott Gellert, *Fabeln und Erzählungen* (1746) & *Geistliche Oden und Lieder* (1757); Gotthold Ephraim Lessing, *Kleinigkeiten* (1751); Gottlieb Konrad Pfeffel, *Poetische Versuche* (1778); C. F. D. Schubart (*Die Fürstengruft*, 1780).
  - Matthias Claudius, *ASMUS omnia sua SECUM portans* (1774–1782); Johann Gottfried Herder, *Zerstreute Blätter* (1786–1787); Gottfried August Bürger, *Gedichte* (1773–1778); L. C. H. Hölty (1776); Friedrich von Matthisson (1798).
  - Johann Wolfgang von Goethe, *Schriften* (1789), *Neue Schriften* (1792–1800), *Musen-Almanach* (1798), *Ausgabe letzter Hand* (1827); Friedrich Schiller, *Anthologie auf das Jahr 1782*, *Thalia* (1785), *Musen-Almanach* (1796–1800), *Gedichte* (1800–1803).
  - Johann Peter Hebel, *Allemannische Gedichte* (1803); Friedrich Hölderlin, *Musen-Almanach*, *Taschenbuch für das Jahr 1805* (*Nachtgesänge*), and *Gedichte* (1826).

- **German Romanticism (`romantik`, 61 poems, 16 poets):**
  - August Wilhelm Schlegel (*Gedichte*, 1800); Sophie Mereau (*Gedichte*, 1800); Ludwig Tieck (*Romantische Dichtungen*, 1799; *Kaiser Octavianus*, 1804); Karoline von Günderrode (*Gedichte und Phantasien*, 1805); Clemens Brentano & Achim von Arnim; Friedrich de la Motte Fouqué (1813).
  - Adelbert von Chamisso (*Gedichte*, 1831–1837); Ludwig Uhland (*Gedichte*, 1815); Justinus Kerner (*Gedichte*, 1826); Gustav Schwab (*Gedichte*, 1828); Friedrich Rückert (*Kranz der Zeit*, 1817; *Kindertodtenlieder*, 1834; *Gedichte*, 1841); Wilhelm Hauff (1824).
  - Joseph von Eichendorff (*Ahnung und Gegenwart*, 1815; *Aus dem Leben eines Taugenichts*, 1826; *Gedichte*, 1837); Wilhelm Müller (*Sieben und siebzig Gedichte aus den hinterlassenen Papieren eines reisenden Waldhornisten / Die schöne Müllerin*, 1821); August Graf von Platen (*Balladen*, 1820; *Sonette aus Venedig*, 1825).

- **Biedermeier & Vormärz (`biedermeier_vormaerz`, 56 poems, 12 poets):**
  - Heinrich Heine, *Buch der Lieder* (1827), *Neue Gedichte* (1844), and *Romanzero* (1851); Annette von Droste-Hülshoff, *Gedichte* (1844); Eduard Mörike, *Gedichte* (1838/1867); Nikolaus Lenau, *Gedichte* (1832–1848); Franz Grillparzer; Friedrich Hebbel; August Kopisch (*Gedichte*, 1836); Emanuel Geibel.
  - Vormärz political lyric: Ferdinand Freiligrath (*Ça ira!*, 1846; *Neuere politische und sociale Gedichte*, 1849), Georg Herwegh (*Gedichte eines Lebendigen*, 1841; *Neue Gedichte*, 1877), Georg Weerth (*Hungerlied* & *Lieder aus Lancashire*, 1844–1847), Hoffmann von Fallersleben.

- **Poetic Realism, Fin de Siècle & Turn of the Century (`realismus_jahrhundertwende`, 70 poems, 12 poets):**
  - Theodor Storm, *Gedichte* (1852–1885); Gottfried Keller, *Neuere Gedichte* (1860); Klaus Groth (1854); Theodor Fontane, *Gedichte* (1851, 1889, 1898/1905); Conrad Ferdinand Meyer, *Gedichte* (1882); Wilhelm Busch, *Kritik des Herzens* (1874).
  - Detlev von Liliencron, *Adjutantenritte* (1883) & *Neue Gedichte* (1893); Friedrich Nietzsche, *Lieder des Prinzen Vogelfrei* (1887) & *Dionysos-Dithyramben* (1888/1891); Richard Dehmel, *Aber die Liebe* (1893) & *Weib und Welt* (1896).
  - Stefan George, *Der siebente Ring* (1907) & *Das neue Reich* (1919/1928); Christian Morgenstern, *Galgenlieder* (1905) & *Palmström* (1910); Hugo von Hofmannsthal, *Die Gedichte und kleinen Dramen* (1911).

- **Classical Modernism, Expressionism & Neue Sachlichkeit (`moderne_expressionismus`, 71 poems, 13 poets):**
  - Rainer Maria Rilke, *Das Buch der Bilder* (1902/1906), *Neue Gedichte* (1907), and *Der neuen Gedichte anderer Teil* (1908) — strictly pre-1931 lifetime collections.
  - Georg Trakl, *Gedichte* (Kurt Wolff, 1913) & *Sebastian im Traum* / *Der Brenner* (1914); Georg Heym, *Der ewige Tag* (Rowohlt, 1911) & *Umbra vitae* (1912); Else Lasker-Schüler, *Styx* (1902), *Der siebente Tag* (1905), *Meine Wunder* (1911), *Gesammelte Gedichte* (1917).
  - Alfred Lichtenstein, *Die Dämmerung* (1913) & *Gedichte und Geschichten* (1919); August Stramm, *Du* (1915) & *Tropfblut* (1919); Paul Boldt, *Junge Pferde! Junge Pferde!* (1914); Franz Werfel, *Wir sind* (1913); Karl Kraus, *Worte in Versen* (1916–1920).
  - Klabund, *Irene* (1916) & *Die Harfenjule* (1927); Erich Mühsam, *Der Krater* (1909) & *Brennende Erde* (1920); Joachim Ringelnatz, *Die Schnupftabaksdose* (1912), *Turngedichte* (1923), & *Allerdings* (1928); Kurt Tucholsky, *Mit 5 PS* (1928), *Das Lächeln der Mona Lisa* (1929), & *Die Weltbühne* (<= 1930).

---

## 3. Worldwide Public-Domain Compliance (2026)

- **Author death cutoff (`authorDeath <= 1955`):** Every poet in `poems_de.json` died in or before **1945** (latest deaths: Else Lasker-Schüler d. 1945, Franz Werfel d. 1945 — more than 80 years p.m.a. in 2026). Authors dying after 1955 (Bertolt Brecht d. 1956, Gottfried Benn d. 1956, Hermann Hesse d. 1962, Erich Kästner d. 1974, Paul Celan d. 1970, Ingeborg Bachmann d. 1973) are strictly excluded.
- **Publication year cutoff (`year <= 1930`):** Every single poem was published on or before **1930** (range: `1160` to `1930`), ensuring public-domain status both in life+70 jurisdictions (EU/Germany/Austria/Switzerland) and under United States pre-1931 copyright law.

---

## 4. Distribution Summary

- **Total poems:** 365
- **Distinct canonical poets:** 83 (max 14 poems per poet)
- **6 Historical Eras:**
  - `mittelalter_barock`: 44
  - `aufklaerung_klassik`: 63
  - `romantik`: 61
  - `biedermeier_vormaerz`: 56
  - `realismus_jahrhundertwende`: 70
  - `moderne_expressionismus`: 71
- **6 Poetic Styles:**
  - `natur_stimmungsgedicht`: 76
  - `lied_gesang`: 69
  - `gedankenlyrik_moderne`: 67
  - `ballade_erzaehlgedicht`: 61
  - `ode_hymne`: 50
  - `sonett`: 42
- **Calendar Alternation (`validate_corpus.py de`):** 0 adjacent author repeats, 0 adjacent era repeats, 0 adjacent style repeats (including Dec 31 -> Jan 1 wrap-around).
