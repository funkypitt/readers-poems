# Russian Poetry Anthology (`ru`) — Editorial Sources, Legal Scope & Textual Methodology (v1.1)

## 1. Scope & Legal Boundaries (`docs/CORPUS_RULES.md`)

All 365 poems in `poems/poems_ru.json` comply simultaneously with Russian copyright law (Part IV of the Civil Code of the Russian Federation, Art. 1281) and the uniform worldwide public-domain cutoffs enforced across all six languages of *Reader's Poems* v1.1:

1. **Author death year `<= 1945` (`authorDeath`: 1765–1945)**:
   - Uniform cutoff covering countries with 70 years *post mortem auctoris*, countries with 80 years *p.m.a.*, and Russia's 4-year wartime extension (1941–1945).
   - Poets who died after 1945 — including Ivan Bunin († 1953), Vyacheslav Ivanov († 1949), Anna Akhmatova († 1966), Boris Pasternak († 1960), Nikolay Zabolotsky († 1958), and Georgy Ivanov († 1958) — are excluded until their works are unequivocally out of copyright across all target jurisdictions.
2. **Exclusion of posthumously rehabilitated victims of Soviet repression (Art. 1281 GK RF)**:
   - Under Russian law, the 70-year copyright term for repressed and posthumously rehabilitated authors runs from January 1 of the year following rehabilitation rather than death. Consequently, Nikolay Gumilyov (rehabilitated 1992), Osip Mandelstam, Nikolay Klyuev, Daniil Kharms, Alexander Vvedensky, Vladimir Narbut, Boris Kornilov, and Pavel Vasilyev are excluded.
   - Because these two legal rules exclude Acmeism's and OBERIU's central figures as well as Akhmatova and Pasternak, the Silver Age and the 1920s are represented through poets whose works are legally free worldwide in 2026: Blok, Annensky, Bryusov, Balmont, Sologub, Gippius, Voloshin, Kuzmin, Bely, Khlebnikov, Sasha Chorny, Severyanin, Guro, Gertsyk, P. Solovyova, Kuzmina-Karavaeva, Parnok, Khodasevich, Tsvetaeva, Mayakovsky, Yesenin, and Bagritsky.
3. **Verified first printed publication year `<= 1930` (`year`: 1748–1928)**:
   - Every poem's `year` records its **first printed publication** in a periodical, almanac, or book (`<= 1930`), never a manuscript composition date of a work first published after 1930.
   - Posthumous publications that appeared after 1930 are excluded — specifically Marina Tsvetaeva's *Лебединый стан* (first published 1957) and uncollected 1913–1915 lyrics first printed in 1956–1965, Vladimir Mayakovsky's *Лиличка!* (1934) and *Письмо Татьяне Яковлевой* (1956), Semyon Nadson's unfinished 1962 draft fragment, and Wilhelm Kyukhelbeker's *Участь русских поэтов* (first published 1939).
   - For **Marina Tsvetaeva** († 1941), all 12 included poems come exclusively from her verified lifetime publications `<= 1928`: *Вечерний альбом* (1910), *Волшебный фонарь* (1912), *Северные записки* (1915, № 5–6; 1917), *Вёрсты* (1921), *Вёрсты. Выпуск I* (1922), and *После России* (Paris, 1928).
   - Whenever a 19th- or early-20th-century poem was first printed posthumously but on or before 1930 (**29 entries** in total — e.g. Pushkin's *Я памятник себе воздвиг нерукотворный…* [1841] and *Во глубине сибирских руд…* [1856], Lermontov's *Выхожу один я на дорогу…* and *Утёс* [1843] and *Смерть Поэта* [1856], Ryleev's *А. А. Бестужеву* [1870, *Русская старина*], Odoevsky's *Струн вещих пламенные звуки…* [1858], Annensky's *Кипарисовый ларец* [April 1910], Guro's *Небесные верблюжата* [1914]), the entry carries `"posthumousPre1931": true`.
4. **Original Russian compositions only**:
   - Translations and direct adaptations of foreign poems (such as Zhukovsky's adaptations from Tiedge, Millevoye, and German romances, or Maikov's *Новогреческие песни*) are excluded. Classical fables freely recreated in Russian (Krylov, Dmitriev) and fully naturalized Horatian/Biblical imitations central to the Russian canon (Derzhavin's and Pushkin's *Памятник*, Derzhavin's *Властителям и судиям* and *Лебедь*) are retained per `docs/CORPUS_RULES.md` §1.3.

---

## 2. Digital Source, Extraction & Textual Normalisation (`tools/corpus/ru/build_ru.py`)

- **Digital text repository**: All 365 poems are extracted from **Russian Wikisource** (`https://ru.wikisource.org`), preferring modern post-1918 critical subpages (`(СО)` / `(ВТ:Ё)`, drawing on academic *Полные собрания сочинений* and *Библиотека поэта. Большая серия* editions). When a page hosts two parallel editions in separate `<poem>` blocks (e.g. Pushkin's *Я памятник себе воздвиг нерукотворный…*), only the single clean post-1918 edition (*СС 1959–1962*) is extracted.
- **Editorial orientation**: Selection was guided by the consensus of classical Russian anthologies (Nikolay Bannikov, *Три века русской поэзии*; *Библиотека всемирной литературы*, vols. 57, 105–106, 150; Yevgeny Yevtushenko, *Десять веков русской поэзии*), without copying protected modern editorial apparatus or compilations.
- **Structural extraction & paratext removal**:
  - `build_ru.py` strips `{{Отексте}}` metadata blocks (including poems quoted inside editorial footnotes), epigraphs (`{{эпиграф}}`, `{{right}}`, epigraph `<poem>` blocks, and inline epigraphs), dedications, subtitles, Krylov book/numeral headers, repeated non-incipit titles (while preserving verse line 1 on incipit-titled lyrics), horizontal/box-drawing rules, margin/inline verse numbers, bare stanza numerals (including Cyrillic lookalikes such as `Х`), and trailing composition dates/places.
  - Two-argument `{{indent|N|…}}` templates, `{{f0}}`/`{{f1}}`/`{{f2}}` formatted verse blocks, wiki colon-indent blocks, and HTML `<dd>` / `margin-left` / `&nbsp;` runs are preserved as `\u2003` em-spaces on heterometric verse (**53 poems** carry preserved verse indentation).
  - Stanza divisions lost or displaced in transcriptions (Polonsky *Колокольчик* `[4, 4, 4, 5, 5, 4, 5, 5]` and lyrics, Nekrasov *Памяти Добролюбова* astrophic 28-line block, Blok *Пушкинскому Дому* 10 quatrains, Koltsov *Лес* 20 quatrains, A. K. Tolstoy *Не ветер, вея с высоты…* `[5, 4, 4]`, Gertsyk *Осень* `[4, 4, 4]`, Nadson *Поэт* `[12, 12]`, Nikitin, Tsvetaeva *Книги в красном переплёте*, Sasha Chorny *Пробуждение весны*, Sologub *Я — бог таинственного мира…*, Ryleev *Гражданин*, Baratynsky *Разуверение*, Batyushkov, Pavlova, Merezhkovsky, Fofanov, Zhadovskaya, Khlebnikov) are restored to their canonical strophic structure.
- **Orthography, typography & lexical `ё` restoration**:
  - Texts are presented in **modern post-1918 Russian orthography** (including modernised Lomonosov, Sumarokov, Derzhavin, Krylov, Khomyakov, and Benediktov), while preserving classical forms required by metre or rhyme (`оне`, `от нея`, `жало мудрыя змеи`, `гордыя природы`, `на нас склоненный`, `излучистой струей`, `мятет / планет`, `плеса / леса`, `придет` in metrical positions, and Blok's intentional `жолты` / `в жолтых окнах` in *Фабрика*).
  - Combining pedagogical stress/tone marks (`U+0300`–`U+0301`, `U+0340`–`U+0341`), figure/thin/non-breaking spaces (`U+2007`, `U+2009`, `U+202F`, `U+00A0`), ASCII Moshkov stress marks, soft hyphens (`U+00AD`), and OCR Latin lookalike characters inside Cyrillic words are stripped or corrected.
  - Punctuation is normalised to Russian book typography: `«…»` guillemets (with `„…“` reserved strictly for nested inner quotations, e.g. in *Бородино* and *Слон и Моська*), `—` em-dashes (strictly horizontal-whitespace matched so line-end hyphens never fuse verse lines), and `…` ellipses.
  - The letter **`ё` is restored consistently across all 365 titles and bodies**, with all **243 occurrences of `все` (`74`) vs. `всё` (`169`)** and grammatical homographs (`две слезы` vs. `слёзы`, `чуть осел туман` vs. `Осёл`, `стук колеса` / `огневого колеса` vs. `под колёса`, `Черта начальна Божества` vs. `От чёрта`, `путём зерна` vs. `Тучные зёрна`, `щеки`/`щёки`, `звезды`/`звёзды`, `далеко`/`далёко`, `узнает`, `познает`, `шлем`) verified in verse context.

---

## 3. Canon Balance, Six Historical Eras & Seven Poetic Styles

### Leading Poets & Women Poets
- **75 canonical poets** (`authorDeath <= 1945`).
- **Alexander Pushkin leads the anthology with 24 poems**, followed by Mikhail Lermontov (16), Fyodor Tyutchev (15), Alexander Blok (14), Sergey Yesenin (14), Afanasy Fet (13), Nikolay Nekrasov (13), Marina Tsvetaeva (12), Yevgeny Baratynsky (10), Ivan Krylov (9), Vladimir Mayakovsky (9), Gavriil Derzhavin (8), Alexey Konstantinovich Tolstoy (8), Innokenty Annensky (7), and Valery Bryusov (7).
- **12 women poets contribute 47 poems (12.9% of the anthology)**: Marina Tsvetaeva (12), Zinaida Gippius (6), Karolina Pavlova (5), Sofia Parnok (4), Mirra Lokhvitskaya (4), Elena Guro (3), Poliksena Solovyova (3), Adelaida Gertsyk (3), Yulia Zhadovskaya (2), Yevdokiya Rostopchina (2), Olga Chyumina (2), and Elizaveta Kuzmina-Karavaeva (1, from *Руфь*, 1916).
- **Length**: 360 of 365 poems lie within `6–84` lines (overall range `6–110` lines, median `20` lines); only 5 indispensable summits exceed 84 lines (Derzhavin *Бог* [110] and *На смерть князя Мещерского* [88]; Pushkin *Песнь о вещем Олеге* [102] and *Осень* [89]; Lermontov *Бородино* [98]).

### Distribution by Per-Poem Historical Era (`era`)
Each poem is tagged by its own historical period rather than a fixed per-author bucket:

| Era | Period | Count | Share |
|---|---|---:|---:|
| `eighteenth_early_1810` | 1740–1812 (Lomonosov, Sumarokov, Derzhavin, Karamzin, Dmitriev, early Krylov/Batyushkov/Davydov) | 23 | 6.3% |
| `golden_age_pushkin` | 1813–1841 (Pushkin, Zhukovsky, Batyushkov, Krylov, Griboyedov, Delvig, Yazykov, Ryleev, Odoevsky, Venevitinov, Baratynsky, Lermontov, Koltsov, early Tyutchev) | 114 | 31.2% |
| `mid_nineteenth` | 1842–1880 (Nekrasov, mature Tyutchev, early/mid Fet, A. K. Tolstoy, Turgenev, Maikov, Polonsky, Grigoryev, Pavlova, Zhadovskaya, Nikitin, Pleshcheev, Prutkov) | 81 | 22.2% |
| `late_nineteenth` | 1881–1902 (late Fet *Вечерние огни*, Vl. Solovyov, Sluchevsky, Apukhtin, Nadson, Fofanov, Lokhvitskaya, K. R., Chyumina, Merezhkovsky, early Gippius/Balmont/Bryusov/Sologub/Blok) | 47 | 12.9% |
| `silver_age` | 1903–1916 (Blok, Annensky, Bryusov, Balmont, Sologub, Gippius, Voloshin, Kuzmin, Bely, Sasha Chorny, Severyanin, Guro, Gertsyk, P. Solovyova, Kuzmina-Karavaeva, Khlebnikov, early Tsvetaeva/Mayakovsky/Yesenin/Parnok) | 67 | 18.4% |
| `revolutionary_1920s` | 1917–1930 (mature Yesenin, Tsvetaeva 1917–1928 books, Mayakovsky 1918–1926, Khodasevich, Parnok 1922–1926, Bagritsky, Kuzmin 1920s, Voloshin 1918–1923, Blok 1921) | 33 | 9.0% |

### Distribution by Poetic Style (`style`)
| Style | Description | Count | Share |
|---|---|---:|---:|
| `nature_landscape` | Landscape, seasonal, sea, and steppe lyrics | 99 | 27.1% |
| `elegy_philosophical` | Philosophical meditation, elegy, memory, and mortality | 96 | 26.3% |
| `love_intimate` | Love, romance, tenderness, and intimate address | 59 | 16.2% |
| `ode_civic` | Odes, poetic vocation, civic, and historical verse | 46 | 12.6% |
| `modern_experimental` | 20th-century Futurist, Symbolist urban, and experimental verse | 31 | 8.5% |
| `ballad_fable` | Krylov/Dmitriev fables and narrative ballads | 27 | 7.4% |
| `sonnet` | Strictly verified 14-line sonnets (Pushkin, Delvig, Khomyakov, Grigoryev, Bryusov) | 7 | 1.9% |

---

## 4. Two-Phase Calendar & Alternation (`tools/schedule_corpus.py`)

- **Cultural & literary fixed-date anchors**:
  - **Jan 1 (`01-01`)**: А. С. Пушкин — *Зимнее утро* («Мороз и солнце; день чудесный!…»)
  - **Jan 2 (`01-02`)**: В. Ф. Ходасевич — *Новый год* («„С Новым годом!“ Как ясна улыбка!…»)
  - **Jan 7 (`01-07`, Orthodox Christmas)**: А. А. Фет — *Чудная картина…*
  - **Feb 10 (`02-10`, Pushkin's death anniversary)**: М. Ю. Лермонтов — *Смерть Поэта*
  - **Feb 14 (`02-14`)**: А. С. Пушкин — *Я вас любил: любовь ещё, быть может…*
  - **Mar 19 (`03-19`)**: В. А. Жуковский — *19 марта 1823*
  - **May 2 (`05-02`)**: Ф. И. Тютчев — *Весенняя гроза* («Люблю грозу в начале мая…»)
  - **Jun 6 (`06-06`, Pushkin's birthday)**: А. С. Пушкин — *Я памятник себе воздвиг нерукотворный…*
  - **Sep 1 (`09-01`, Knowledge Day)**: Н. А. Некрасов — *Школьник*
  - **Sep 7 (`09-07`, Battle of Borodino anniversary)**: М. Ю. Лермонтов — *Бородино*
  - **Oct 8 (`10-08`, St. John the Theologian / Tsvetaeva's birthday)**: М. И. Цветаева — *Красною кистью… (Стихи о Москве, 9)*
  - **Oct 19 (`10-19`, Tsarskoye Selo Lyceum Day)**: А. С. Пушкин — *19 октября 1827 («Бог помочь вам, друзья мои…»)*
  - **Dec 14 & Dec 16 (`12-14` & `12-16`, Decembrist uprising epistle & reply)**: А. С. Пушкин — *Во глубине сибирских руд…* (`12-14`, `golden_age_pushkin`) and А. И. Одоевский's reply *Струн вещих пламенные звуки…* (`12-16`, `golden_age_pushkin`), separated on `12-15` by a different historical era to preserve zero adjacent era repeats
  - **Dec 25 (`12-25`, Christmas)**: В. С. Соловьёв — *Ночь на Рождество*
  - **Dec 28 (`12-28`, Yesenin's farewell, 27–28 Dec 1925)**: С. А. Есенин — *До свиданья, друг мой, до свиданья…*
  - **Dec 31 (`12-31`, New Year's Eve)**: М. И. Цветаева — *Под Новый год*
- **Full-text northern-hemisphere seasonal harmony**: Both poem titles and body imagery constrain seasonal poems to their true months (`allowedMonths`), eliminating all winter-in-summer, snowmelt-in-December, and autumn-in-winter misplacements.
- **Strict ring alternation (including Dec 31 → Jan 1)**: `same_author_adj = 0`, `same_era_adj = 0`, `same_style_adj = 0`.
