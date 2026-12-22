# Russian Poetry Anthology (`ru`) — Sources, Legal Scope & Textual Methodology (v1.1.1)

## 1. Scope & Legal Boundaries (`docs/CORPUS_RULES.md`)

All 365 poems in `poems/poems_ru.json` follow the project-wide public-domain rules in `docs/CORPUS_RULES.md` and Part IV of the Civil Code of the Russian Federation (Art. 1281):

1. **Author death year `<= 1945` (`authorDeath`: `1765–1945`, `authorBirth`: `1711–1895`)**:
   - Covers jurisdictions with 70 years *post mortem auctoris*, 80 years *p.m.a.*, and Russia's 4-year wartime extension (1941–1945).
   - Poets who died after 1945 (including Ivan Bunin † 1953, Vyacheslav Ivanov † 1949, Anna Akhmatova † 1966, Boris Pasternak † 1960, Nikolay Zabolotsky † 1958, and Georgy Ivanov † 1958) are excluded.
2. **Exclusion of posthumously rehabilitated victims of Soviet repression (Art. 1281 GK RF)**:
   - Because Russian copyright terms for repressed and posthumously rehabilitated authors run from the year following rehabilitation rather than death, Nikolay Gumilyov, Osip Mandelstam, Nikolay Klyuev, Daniil Kharms, Alexander Vvedensky, Vladimir Narbut, Boris Kornilov, and Pavel Vasilyev are excluded.
   - Silver Age and 1920s poetry is represented by poets whose works are free of both constraints: Blok, Annensky, Bryusov, Balmont, Sologub, Gippius, Voloshin, Kuzmin, Bely, Khlebnikov, Sasha Chorny, Severyanin, Guro, Gertsyk, P. Solovyova, Kuzmina-Karavaeva, Parnok, Khodasevich, Tsvetaeva, Mayakovsky, Yesenin, and Bagritsky.
3. **Source-attested pre-1931 publication (`<= 1930`) and elimination of memory-guessed dates**:
   - Bibliographic fields (`year`, `sourceYear`, `collection`, `posthumousPre1931`) are derived programmatically in `build_ru.py` (`extract_attested_biblio`) from the cached `ru.wikisource.org` page templates (`{{Отексте}}`, `ДАТАПУБЛИКАЦИИ`, `ПЕРВАЯПУБЛИКАЦИЯ`, `ИЗСБОРНИКА`, editorial `<ref>` notes, `Примечания`, and cached lifetime book tables of contents), without hand-maintained memory tables.
   - **264 poems** carry an explicit first-print `year` (`1747–1927`) attested on their cached Wikisource page; **255 poems** carry an attested `collection` (periodical, almanac, or book).
   - **101 poems** whose cached Wikisource page does not state an exact first-print year set `"year": null` and carry `"sourceYear"` (`1765–1928`, all `<= 1930`). For any poet who died `>= 1915`, a poem is retained only when its cached Wikisource page or cached lifetime collection table of contents attests a pre-1931 print or edition `<= 1930` (e.g. Blok's *Стихотворения*, Kn. I–III [1911–1916]; Gippius's *Собрание стихотворений* [1904]; Voloshin's *Стихотворения. 1900–1910* [1910]; Bryusov's *Полное собрание сочинений и переводов* [1913]; Kuzmin's *Сети* [1923]; Khlebnikov's *Творения* [1928]; K. R.'s *Стихотворения* [1889/1901]).
   - Any poem whose Wikisource apparatus records a first publication after 1930 (including F. Glinka's *Две дороги* [1949], A. Bely's *А. А. Блоку* [1940], M. Tsvetaeva's *Лебединый стан* [1957], V. Mayakovsky's *Лиличка!* [1934], and W. Kyukhelbeker's *Участь русских поэтов* [1939]) is excluded.
   - All **12 Marina Tsvetaeva poems** come from her four cached lifetime collections `<= 1922`: *Вечерний альбом* (1910, 2 poems), *Волшебный фонарь* (1912, 2 poems), *Вёрсты* (1921, 2 poems), and *Вёрсты. Выпуск I* (1922, 6 poems).
   - **23 poems** attested as first printed after the author's death but on or before 1930 carry `"posthumousPre1931": true` (`year`: `1781–1925`).
4. **Original Russian compositions**:
   - Foreign translations and direct adaptations are excluded. Classical fables freely recreated in Russian (Krylov, Dmitriev) and canonical Russian imitations of Horatian or Biblical themes (Derzhavin's and Pushkin's *Памятник*, Derzhavin's *Властителям и судиям* and *Лебедь*) are included per `docs/CORPUS_RULES.md` §1.3.

---

## 2. Primary Source Cache, Collation & Textual Normalisation

- **Cached primary texts**: All 365 poems come from cached pages on **Russian Wikisource** (`https://ru.wikisource.org`): **360 standalone poem pages** and **5 poems** extracted from 4 cached pre-1931 Wikisource collection pages (`Вариации (Тургенев)`, `Избранные стихотворения (Григорьев)`, `Избранные стихотворения (Жадовская)`, and `Полное собрание стихотворений (Плещеев)`). All 365 entries are mechanically collated line-by-line against `tools/.cache/` by `tools/collate_corpus.py ru` (`uncached=0`, `uncollated=0`, `middle_gaps=0`, `ru_yo=0`).
- **Paratext & stanza handling**:
  - `build_ru.py` removes `{{Отексте}}` headers, editorial footnotes, inline line-number templates (`{{№|…}}`, `{{nr|…}}`), epigraphs, Krylov book/roman headers, repeated non-incipit titles, horizontal rule dividers, and trailing composition dates/places, while keeping essential authorial subtitles in titles where appropriate (e.g. Козьма Прутков *Осень (С персидского, из Ибн-Фета)*, Алексей Кольцов *Лес (Посвящено памяти А. С. Пушкина)*).
  - Heterometric and fable indentation from `{{indent|…}}`, wiki colons, and `<poem>` leading-space offsets is preserved as `\u2003` em-spaces across **65 poems** (including all 9 Krylov fables).
  - Strophic poems whose Wikisource transcriptions omitted blank lines are restored to their stanza divisions, whereas astrophic poems (e.g. Батюшков *Мой гений*, Дельвиг *Русская песня («Соловей мой, соловей…»)*, Лермонтов *Кинжал*, Некрасов *Памяти Добролюбова*, Веневитинов *Завещание*, Маяковский *Хорошее отношение к лошадям* and *Послушайте!*) are kept as single continuous blocks.
- **Orthography, punctuation & rhyme/metre-guarded `ё`**:
  - Pre-1918 orthography (`і`, `ѣ`, `ѳ`, word-final `ъ`, `-аго`/`-яго`, `-ыя`/`-ія`) is modernised to post-1918 spelling, while preserving authorial or metrical forms attested in the source (such as Blok's `в жолтых окнах` in *Фабрика* or classical archaisms required by metre).
  - Punctuation follows Russian literary conventions: `«…»` outer guillemets (`„…“` for nested inner quotes), `—` em-dashes, modernised Russian dialogue dashes across Krylov's fables, and combined **`!..`** / **`?..`** two-dot suspension marks after exclamation and question marks.
  - Lexical `ё` restoration in `build_ru.py` includes a stanza-window rhyme guard (`revert_rhyme_clashing_yo`, including adjacent `3+3` sonnet tercets) and metrical-stress guards (`звезда́ми`, `звезда́м`, `лего́к`, `при́дет`, `издалека́`). Whenever a classical `е` form is retained for rhyme parity with `е` (e.g. `утомленный / постепенно`, `раскаленной / вселенной`, `оснеженном / неезженным`, `дале звезд / ближних мест`, `короной звездной / ярем железный`, `зарей / твоей`, `черны / подземны`, `под землей / честей`, `дает / нет`, `не пойдет / нет`, `нейдет / секрет`, `сечет / свет`, `слезным / бесполезным`) or for classical metrical stress, the entry carries `"allowClassicalERhyme": true` (**25 poems**).

---

## 3. Programmatic Corpus Summary (`poems/poems_ru.json`)

### Poets, Women Poets & Poem Lengths
- **Total poems**: `365` across **75 poets**.
- **Top poets by poem count**: Александр Пушкин (25), Михаил Лермонтов (16), Фёдор Тютчев (15), Александр Блок (14), Сергей Есенин (14), Афанасий Фет (13), Николай Некрасов (13), Марина Цветаева (12), Евгений Баратынский (10), Иван Крылов (9), Алексей Константинович Толстой (8), Гавриил Державин (8), Владимир Маяковский (8), Валерий Брюсов (7), Иннокентий Анненский (7), Аполлон Майков (6).
- **Women poets**: **12 poets contributing 47 poems (12.9%)** — Марина Цветаева (12), Зинаида Гиппиус (6), Каролина Павлова (5), София Парнок (4), Поликсена Соловьёва (4), Мирра Лохвицкая (4), Елена Гуро (3), Евдокия Ростопчина (2), Ольга Чюмина (2), Юлия Жадовская (2), Аделаида Герцык (2), Елизавета Кузьмина-Караваева (1).
- **Verse length**: `6–110` non-empty lines (median `20` lines). `360` poems are `6–84` lines; **5 whitelisted canonical summits** exceed 84 lines: Гавриил Державин *Бог* (110) and *На смерть князя Мещерского* (88), Александр Пушкин *Песнь о вещем Олеге* (102) and *Осень* (89), and Михаил Лермонтов *Бородино* (98).

### Distribution by Historical Era (`era`)
| Era | Period | Count | Share |
|---|---|---:|---:|
| `eighteenth_early_1810` | 1740–1812 | 23 | 6.3% |
| `golden_age_pushkin` | 1813–1841 | 116 | 31.8% |
| `mid_nineteenth` | 1842–1880 | 79 | 21.6% |
| `late_nineteenth` | 1881–1902 | 41 | 11.2% |
| `silver_age` | 1903–1916 | 74 | 20.3% |
| `revolutionary_1920s` | 1917–1930 | 32 | 8.8% |

### Distribution by Poetic Style (`style`)
| Style | Description | Count | Share |
|---|---|---:|---:|
| `elegy_philosophical` | Philosophical meditation, elegy, memory, mortality | 101 | 27.7% |
| `nature_landscape` | Landscape, seasons, sea, steppe, sky | 99 | 27.1% |
| `love_intimate` | Love, romance, tenderness, intimate address | 57 | 15.6% |
| `ode_civic` | Odes, poetic vocation, civic & historical verse | 46 | 12.6% |
| `modern_experimental` | 20th-century Futurist, Symbolist urban & accentual verse | 30 | 8.2% |
| `ballad_fable` | Krylov/Dmitriev fables & narrative ballads | 25 | 6.8% |
| `sonnet` | 14-line sonnets | 7 | 1.9% |

---

## 4. Calendar Anchors & Ring Alternation (`tools/schedule_corpus.py`)

- **18 fixed calendar anchors (`fixedDate`)**:
  - `01-01` (Day 1): Александр Пушкин — *Зимнее утро*
  - `01-02` (Day 2): Владислав Ходасевич — *Новый год*
  - `01-07` (Day 7, Orthodox Christmas): Афанасий Фет — *Чудная картина…*
  - `02-10` (Day 41, Pushkin's death anniversary): Михаил Лермонтов — *Смерть Поэта*
  - `02-14` (Day 45): Александр Пушкин — *Я вас любил: любовь ещё, быть может…*
  - `03-19` (Day 78): Василий Жуковский — *19 марта 1823*
  - `05-02` (Day 122): Фёдор Тютчев — *Весенняя гроза*
  - `06-06` (Day 157, Pushkin's birthday): Александр Пушкин — *Я памятник себе воздвиг нерукотворный…*
  - `09-01` (Day 244, Knowledge Day): Николай Некрасов — *Школьник*
  - `09-07` (Day 250, Battle of Borodino anniversary): Михаил Лермонтов — *Бородино*
  - `10-08` (Day 281, St. John the Theologian / Tsvetaeva's birthday): Марина Цветаева — *Красною кистью… (Стихи о Москве, 9)*
  - `10-19` (Day 292, Tsarskoye Selo Lyceum Day): Александр Пушкин — *19 октября 1827 («Бог помочь вам, друзья мои…»)*
  - `12-14` (Day 348, Decembrist uprising epistle): Александр Пушкин — *Во глубине сибирских руд…*
  - `12-16` (Day 350, Decembrist reply): Александр Одоевский — *Струн вещих пламенные звуки…*
  - `12-24` (Day 358, Christmas Eve): Аделаида Герцык — *Отчего эта ночь так тиха, так бела?..*
  - `12-25` (Day 359, Christmas): Владимир Соловьёв — *Ночь на Рождество*
  - `12-28` (Day 362, Yesenin's farewell): Сергей Есенин — *До свиданья, друг мой, до свиданья…*
  - `12-31` (Day 365, New Year's Eve): Марина Цветаева — *Под Новый год*
- **Seasonal & ring constraints**: Seasonal lyrics are constrained by title and full-text imagery (`allowedMonths`), and adjacent days across the 365-day ring (including Dec 31 → Jan 1) satisfy `adj repeats: author=0, era=0, style=0`.
