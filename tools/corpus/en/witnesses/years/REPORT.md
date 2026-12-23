# English: years supplied from reference pages (2026-12-23, second pass included)

No rights alert: no first publication after 1930 was found.

- Poems without a year before: 182
- Entries in `years.json`: 174 (one per poem) -> 174 poems filled (dry run: "174 poem(s) to change, 8 still without a year", no ERROR)
- Of these: 147 `published`, 27 `written`; 48 carry `circa: true`
- Left empty: 8

## How the evidence was gathered
English Wikipedia and English Wikisource (including its transcriptions of the Dictionary of National Biography, the
1911 Encyclopaedia Britannica and first editions), fetched on 2026-12-23 through the MediaWiki API.
`wpintro_*` = plain-text introduction of a Wikipedia article; `wp_*` = wikitext of a Wikipedia article;
`ws_*` = wikitext of a Wikisource page; `wstext_*` = rendered text of a Wikisource page (HTML tags removed, needed for
transcluded pages such as DNB / EB1911). Pages over ~28 KB are saved as excerpts around the quoted passages (line 3 says so).
Every quote was checked mechanically against its file.

## Firm entries that deserve a glance
- **Songs from plays / a novel** (year = first printing of the parent work, `setCollection` = that work): Proud Maisie,
  Blow Blow, Fear No More, Full Fathom Five, Winter, the two Nashe lyrics, Why So Pale, Death the Leveller, Peele,
  Goldsmith (Vicar of Wakefield 1766; the song is in Wikisource's chapter 24, not in the saved file), Behn (DNB names the song),
  Jonson's Hymn to Diana (`written` 1600, first performance of Cynthia's Revels; the tie "Song from Cynthia's Revels" is on
  Wikisource's Hundred Best Poems page, not in the saved file) and Still to Be Neat (`written` 1609, first performance).
  For Proud Maisie the tie is on Wikipedia "Walter Scott", not in the saved file.
- **`written` used although printed in the author's lifetime**, because the saved reference states only the composition
  year: La Belle Dame, Ode to Psyche, To Althea, Auld Lang Syne, Ae Fond Kiss, St. Cecilia, Gray's Cat, Hohenlinden,
  Home-Thoughts, Donne's Hymn, Royal George, Woodspurge, Cross of Snow.
- **References that disagree** (second pass found no better page): After Blenheim: the poem's article says "written ... in
  1796", the Southey article lists it as (1798); 1798 kept. Cherry-Ripe: Wikipedia "published in 1617" kept; Wikisource
  author page says (1619); EB1911 says the Third and Fourth Booke of Ayres appeared "some time in or after 1617".
  Ode on Solitude: Wikisource "First published in 1726" kept; Wikipedia "written in 1700".
- Sir Patrick Spens is given 1765 (Percy's Reliques), a publication year for a much older ballad.
- Possible data remark (not changed): en-219 "My Last Duchess" has collection "Dramatic Romances"; the reference says it
  first appeared in Dramatic Lyrics (1842).

## Circa entries (48)
### Reference itself gives a range, a "c." or an earliest/latest date
Barbara Allen (1666, earliest mention), The Unquiet Grave (1868, collected by Child), Sally in Our Alley (c. 1717),
Flowers of the Forest (1756 or 1758), When We Two Parted (1815-16), Milton's Piedmont (1655, date of the massacre),
No Coward Soul (around autumn 1845), Burning Babe (shortly after 1595), Pope's Certain Lady (c. 1710-1730, very loose),
Vaughan They Are All Gone (1650, second part 1655), Bridges Nightingales (Shorter Poems 1890, 1894), Meynell Shepherdess
(Later Poems "1901 or 1902"; I believe the poem is from the 1890s), Levet (his death, 1782), Mary Morison (sent to Thomson
1793, written earlier), Ye Mariners (winter after December 1800), Land o' the Leal ("the following year" after 1797),
Rose Aylmer (her death, 1800), Helen of Kirkconnell (Minstrelsy first published 1802; the ballad is in its volume 3).
### Rule (b): only the poet's collection / first collected verse is proven; the poem's presence in it is NOT evidenced
Carew x2 (Poems 1640; Disdain Returned was, I believe, printed earlier), Wotton x2 (Reliquiae Wottonianae 1651, posthumous;
both poems were printed decades earlier, I believe), Crashaw (1646), Clough Latest Decalogue (Poems 1862), Hood x2 (Plea of
the Midsummer Fairies 1827), Landor Twenty Years Hence (Works 1846), Henley (Book of Verses 1888), Thompson Kingdom of God
(Selected Poems 1908), Dowson Cynara (Verses 1896; a magazine printing a few years earlier is likely), Rossetti Sudden
Light (Poems 1870; I believe it was printed in 1863), Vaughan Peace (Silex 1650; EB1911 names the poem), Wyatt x2 (Tottel
1557; "Forget Not Yet" is a manuscript poem and was probably not in Tottel), Dekker (Patient Grissil 1603, "the songs"),
Campion Follow Thy Fair Sun (A Booke of Ayres 1601), Arnold x3 (Shakespeare: The Strayed Reveller 1849; Philomela and
Requiescat: Poems 1853 -- the choice of volume is mine, the pages do not name the poems), Suckling Constant Lover
(Fragmenta Aurea 1646; I believe it first appeared in 1659), Patmore The Toys (Unknown Eros 1877; EB1911 names the poem).
### Collection proven, earlier periodical printing suspected (second pass found no page to settle it)
Rossetti "A Birthday" and "Up-Hill" (1862; Macmillan's Magazine 1861 not confirmed by any page fetched), E. B. Browning
"A Musical Instrument" (Last Poems 1862; Cornhill 1860 not confirmed), J. W. Johnson x2 (Fifty Years 1917, poems
"date from 1900 to 1917"), Meynell "Renouncement" (Preludes 1875 per Wikipedia, doubtful) and "A Thrush Before Dawn" (1917).

## Left empty (8)
- en-029 Alexander Pope, The Dying Christian to His Soul: no reference page found that dates it (the Wikisource page lists only late chapbook reprints)
- en-071 Samuel Daniel, Love Is a Sickness Full of Woes: Hymen's Triumph is dated (1615) but no saved page ties the song to it, and no collected edition is evidenced
- en-089 Robert Southey, My Days Among the Dead Are Past: no reference page dates it
- en-159 Thomas Traherne, News (“News from a foreign country came”): only the first printing (1903, 229 years after his death) is evidenced; no page gives any composition date
- en-208 Sir Philip Sidney, My True Love Hath My Heart: Arcadia (1590) is dated but no saved page ties the song to it
- en-302 Sir Walter Raleigh, Even Such Is Time: Wikisource says only that it was inscribed in his Bible; no page prints a year for it
- en-327 Queen Elizabeth I, On Monsieur’s Departure: no page prints a usable year (DNB: 'the Anjou marriage (1570-1581)' would give c. 1570, which I judged misleading)
- en-339 Francis Beaumont, On the Tombs in Westminster Abbey: no reference page dates it
