# Years for the Russian poems — report (2026-12-23)

- 98 poems had no year. `years.json` has **98 entries** (one per poem, no `*` entries); the dry run
  (`python3 tools/apply_years.py ru --dry-run`) prints no ERROR: **98 poems to change, 0 still without a year**.
- No first publication after 1930 was met: **no rights alert**.
- 88 entries are `written` (composition year, the Russian convention), 10 are `published`.
- **20 entries carry `"circa": true`** (owner's amendment of 2026-12-23): the 6 poems first left empty, the 13
  "not later than" datings and Polonsky's «Вечерний звон». The other 78 are firm single years.

## Where the evidence comes from

- 92 entries: the poem's own ru.wikisource page as already stored in `tools/.cache` (copied to
  `witnesses/years/ru-NNN.txt`, wikitext when the cache had it, otherwise the text of the rendered page;
  the two long anthology pages of Grigoriev and Pleshcheev are excerpts). The `FETCHED` line says that these
  are copies of the cache made today, not new downloads. The quote is the `ДАТАСОЗДАНИЯ` header field, or the
  date printed under the poem (quoted with the last verse), or the `СОДЕРЖАНИЕ` field that files the poem
  under a year («Стихотворения 1826»).
- 6 entries: pages fetched today — ru.wikisource version pages of Bryusov (`bryusov_*.txt`), ru.wikipedia
  «Заклятие смехом», «1780 год в литературе», «Лохвицкая, Мирра Александровна».

## Published (10)

| id | poem | year | evidence |
|---|---|---|---|
| ru-098 | Баратынский, «Весна, весна! как воздух чист…» | 1835 | page header: «В изд. 1835 г. — впервые» (the poem is dated «Весна 1832») |
| ru-099 | Брюсов, «Творчество» | 1895 | ДАТАПУБЛИКАЦИИ = Русские символисты, вып. 3, 1895 |
| ru-160 | Брюсов, «Юному поэту» | 1897 | ДАТАПУБЛИКАЦИИ = Me eum esse, 1897 |
| ru-105 | Державин, «Властителям и судиям» | 1780 | ru.wikipedia «1780 год в литературе» (Wikisource itself prints «1780(?)») |
| ru-119 | Хлебников, «Заклятие смехом» | 1910 | ru.wikipedia article of the poem («Студия импрессионистов», March 1910) |
| ru-146 | Плещеев, «Вперёд! без страха и сомненья…» | 1846 | notes of the cached edition: «Впервые - С. 46», and its key «С. 46 - "Стихотворения А. Плещеева. 1845-1846". СПб., 1846.» |
| ru-305 | Державин, «Лебедь» | 1808 | Derzhavin's own note: «писано в Петербурге 1804, напечатано 1808» |
| ru-345 | Крылов, «Квартет» | 1811 | «Напечатана в «Новых баснях» 1811 года» |
| ru-255, ru-287 | Лохвицкая, «Душе очарованной…», «Две красоты» | 1896 | see below |

## Entries that rest on weaker evidence (to review if wanted)

The "not later than" datings and Polonsky below are now marked `circa`; the others stay firm.


- **Lokhvitskaya ru-255, ru-287 (1896, published, `setCollection` «Стихотворения (1889—1895)»)**: a two-step
  proof. The poem pages only say «1889—1895» and give as source vol. I (1889—1895) of the collected works;
  ru.wikipedia says that this first collection came out in 1896 and that vol. I of the collected works is the
  Moscow 1896 volume. Both passages are in `lokhvitskaya_1896.txt`. I did not see the contents list of the
  1896 volume itself.
- **Polonsky ru-341 «Вечерний звон» (1890, circa)**: the only dating on the page is its category
  «Поэзия 1890 года» (the header files it under «Стихотворения 1886—1898»).
- **"Not later than" datings (all 13 circa)**: Wikisource prints these years in angle brackets (the editors' sign for
  "no later than", usually the year of first printing), and classes the poem under that single year. Entered as
  `written`: ru-009 and ru-360 (A. K. Tolstoy, 1858), ru-062 (Гуро, 1913), ru-086 (Одоевский «Бал», 1825),
  ru-101 (Некрасов, «Начало 1863 года»), ru-140 (Грибоедов, 1826; the header adds «Написано после июля 1826 года»),
  ru-156 (Соловьёв, 1884), ru-166 (Суриков «Рябина», 1864), ru-206 (Рылеев «Гражданин», 1824),
  ru-231 («Анчар», 1828), ru-236 (Хлебников, 1908), ru-259 (Кюхельбекер, 1819), ru-330 (Хомяков, 1846).
- **Bryusov ru-124 «Сонет к форме» (1894, written)**: the year printed under the poem in the 1913 collected
  works (the author's own edition), as transcribed on the cached page.
- **`ДАТАПУБЛИКАЦИИ` fields not used** because they give the date of the edition transcribed, not of the first
  printing: Бенедиктов «Вальс» (1883, posthumous edition; entered as written 1840), Хлебников «В пору, когда в
  вырей…» (1919; entered as written 1908), Хлебников «Заклятие смехом» (1928 on Wikisource; 1910 per Wikipedia),
  Брюсов «Сонет к форме» (1913).
- ru-019 Блок «Фабрика»: the header has a typo («24 ноябре 1903»), quoted as it stands.

## Approximate dates for the six poems first left empty (all `circa`, `written`, earlier year of the range)

| id | poem | year | what the page prints |
|---|---|---|---|
| ru-134 | Волошин, «Сквозь сеть алмазную зазеленел восток…» | c. 1903 | «1903 или 1904» |
| ru-145 | Фет, «Это утро, радость эта…» | c. 1881 | «1881?» |
| ru-188 | Фет, «Какая ночь! Как воздух чист…» | c. 1857 | «1857?» |
| ru-162 | Одоевский, «Сон поэта» | c. 1826 | «Между июлем 1826 и февралем 1827» |
| ru-350 | Одоевский, «Струн вещих пламенные звуки…» | c. 1828 | «Конец 1828 или начало 1829 (?)» |
| ru-221 | Соловьёв, «У царицы моей есть высокий дворец…» | c. 1875 | «Между концом ноября 1875 и 6 марта 1876» |

Державин «Властителям и судиям» (ru-105) stays firm: the entry rests on the ru.wikipedia sentence
«В 1780 году впервые вышла в печати…», which states the year plainly, not on Wikisource's «1780(?)».

## Left without a year

None.

## Data remarks (nothing changed)

- No wrong author or title noticed.
- Years were not cross-checked against a second source: each rests on the single page quoted.
