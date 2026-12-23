# Years for the Spanish poems without a date — report (2026-12-23)

No rights alert: no first publication after 1930 was found.

73 poems had no year. After the second pass `years.json` holds 67 entries (one per poem), all accepted by
`python3 tools/apply_years.py es --dry-run` (67 to change, 6 still without a year, no ERROR).
32 entries carry a firm year, 35 carry `circa`.

## Filled in the first pass (48)

Firm year (31):
- Lope de Vega: sonnets CXXVI and CLXXXVIII, *Rimas* 1602 (es.wikipedia names sonnets 126 and 188 of the recueil); sonnets XIV and XVIII, *Rimas sacras* 1614 (index of the recueil on Wikisource).
- Fray Luis de León, 7 poems: published 1631 (Quevedo's edition, "imprimió por primera vez"). The poet died in 1591, so this is 40 years posthumous; no reference gives a year of composition, so the first print is used. The statement covers his poems as a whole; the presence of each of the seven in the 1631 volume was not checked on a scan.
- Francisco de la Torre, *La cierva*: published 1631 (Ford's notes and es.wikipedia; same remark, statement about the volume).
- Hernando de Acuña, sonnet: *Varias poesías* 1591 (same remark).
- Quevedo: *Memoria inmortal de don Pedro Girón* and *A una nariz*, *El Parnaso español* 1648; *Salmo XVII* ("Miré los muros"), written 1613 (*Heráclito cristiano*).
- Góngora, written (dates of the Chacón manuscript as given by the index of uv.es/ivorra, a personal page hosted by the Universitat de València, and by the Wikisource author page): *La más bella niña* 1580, *Ande yo caliente* 1581, *Servía en Orán al rey* 1587, *Al sueño* 1584.
- Calderón, *A las flores*: published 1636 (first print of *El príncipe constante*, written 1629).
- Villegas, *Oda sáfica*: *Eróticas o amatorias* 1618. Rodrigo Caro: written 1618 (third version, the one in the corpus). Anonymous *Soneto a Cristo crucificado*: published 1628.
- Zorrilla: poem on Larra, written 1837; *Introducción a los «Cantos del Trovador»*, 1840. Heredia, *Niágara*: written 1824. Plácido, *Plegaria a Dios*: written 1844 (composed days before his execution on 28 June 1844; the quote is the date of the execution, the notes of Ford and of Hills & Morley in the same file tie the poem to it).
- Núñez de Arce, *¡Excelsior!*: written 1872 (date printed under the poem in *Gritos del combate*, archive.org scan). Manuel del Palacio, *Amor oculto*: *Cien sonetos* 1870. Piferrer, *Canción de la primavera*: 1851 (posthumous volume edited by Milá).

With `circa` (17):
- Comendador Escrivá: *Cancionero general* 1511 (Ford says the poem is in the *Cancionero General*; that it is in the 1511 printing itself was not checked).
- Villamediana, sonnet: 1629, first collection of his *Obras* (presence of this sonnet not checked).
- Manrique, *Coplas*: written c. 1476 ("con posterioridad al 11 de noviembre de 1476").
- Duque de Rivas, *Al faro de Malta*: written c. 1828. **The references disagree**: the UNED sheet prints "El faro de Malta (1828)" (in a list headed "Obras de Teatro"), es.wikipedia prints "Al faro de Malta (1824)", the chronology of the Biblioteca Virtual Miguel de Cervantes files it under 1825. 1828 was kept; to be confirmed by the owner.
- The 13 romances of the Romancero viejo are dated by the oldest dated print that Wolf & Hofmann (*Primavera y flor de romances*, 1856) name under each romance; this is a "not later than" date (most are also in the undated Antwerp *Cancionero de romances*, c. 1547-48):
  - 1550 (*Cancionero de romances* 1550 or *Silva* 1550): hija del rey de Francia, doña Alda, prisionero, mañana de San Juan, conde Arnaldos, Santa Gadea, Abenámar, Blanca-niña, Rosa fresca, Fontefrida.
  - Gerineldo: 1537 (pliego suelto "s. l. 1537").
  - Almenas de Toro: 1573 (Timoneda's *Rosa española*; year of the *Rosa de romances* from es.wikipedia).
  - Alhama ("¡Ay de mi Alhama!" version): 1595 (Pérez de Hita; year from es.wikipedia).
  - Rosa fresca and Fontefrida are also cited from the *Cancionero general* (W&H: "ed. de Toledo", year unreadable in the OCR; Constantina, undated): an earlier print probably exists, 1550 is only an upper bound.
  - The evidence files are raw OCR; the quotes are OCR strings ("Gane, de Rom, 1550", "fol. 2S8").

## Added in the second pass (19; owner's rule: an approximate date rather than none)

Firm (1):
- Quevedo, *Poderoso caballero es don Dinero*: published 1605, *Flores de poetas ilustres* (Centro Virtual Cervantes, AIH Actas V, footnote: "La incluye Pedro de Espinosa en la Primera parte de las flores de poetas ilustres de España (Valladolid, Luys Sánchez, 1605)").

With `circa`, a year or range tied to the poem (4):
- Santillana, *Serranilla de la Finojosa*: written c. 1431 (Biblioteca Virtual Miguel de Cervantes: set in the Sierra de Córdoba crossed in 1438, "aunque también puede corresponder a su convalecencia cordobesa en 1431"; earlier year of the two).
- Góngora, *Caído se le ha un clavel*: written c. 1617 (Cátedra Góngora, Universidad de Córdoba: "ya compuesta en Madrid"; es.wikipedia: in Madrid from 1617 to 1626; earlier year of the range. The hint 1621 was not found on any page I could save).
- Santa Teresa, *Nada te turbe*: c. 1582, a "not later than" date (teresavila.com: the letrilla she carried in her breviary when she died in 1582). The site is a Teresian reference site, not one of the listed kinds of reference; no date of composition exists.
- Manuel Acuña, *Nocturno a Rosario*: c. 1873, a "not later than" date: the quote is the date of his death (6 December 1873) in the paragraph of es.wikipedia that speaks of the poem. No saved page says "written in 1873".

With `circa`, last resort: the first book of verse of the poet, or the recueil the poem is commonly placed in, **without proof that this poem is in it** (14):
- Herrera, *Por la victoria de Lepanto* and *A Sevilla*: *Algunas obras* 1582 (es.wikipedia also mentions a Lepanto sonnet in *Versos*, 1619, without naming it).
- Campoamor, *Las dos grandezas* and *¡Quién supiera escribir!*: *Doloras*, begun in 1846 (both may be later additions to the series).
- Lope de Vega, *Judit*: *Rimas* 1602. Quevedo, *Ya formidable y espantoso suena*: *El Parnaso español* 1648.
- Moratín, *Elegía a las Musas*: *Obras dramáticas y líricas*, Paris 1825. Duque de Rivas, *El álamo derribado*: *Poesías* 1814. Zorrilla, *La fuente*: *Poesías* 1837 (first of eight volumes, 1837-1840).
- Gil y Carrasco, *La violeta*: 1838 (es.wikipedia: his poems appeared in periodicals in 1838-1839; the hint 1839 for this poem was not found).
- Arolas, *Sé más feliz que yo*: 1840 (first of the collections named, 1840 and 1843). Selgas, *La modestia*: *La primavera* 1850. Avellaneda, *A Washington*: *Poesías* 1841. Zamudio, *¡Poeta!*: *Ensayos poéticos* 1887 (her only book of verse before 1914).
These 14 are the weakest entries of the file; any of them may be off by years.

## Left empty (6)

No reference found that gives any usable year: the poets died without a printed collection and the pages give no date of composition; a date centuries later (first edition of 1797, 1878, 1895…) would mislead under the poem.
- Gutierre de Cetina, *Madrigal* («Ojos claros, serenos»)
- Juan de Arguijo, *La tempestad y la calma*
- Baltasar del Alcázar, *El sueño* (es.wikipedia: died in 1606 "sin haber publicado ninguna de sus poesías")
- Francisco de Rioja, *A la rosa*
- Manuel María de Arjona, *La diosa del bosque*
- Lope de Vega, *Temores en el favor* (not in the Wikisource index of the *Rimas sacras*; no page names it)

Rivas, *Al faro de Malta*: no better source was found in the second pass (Biblioteca Virtual Miguel de Cervantes pages other than the portals are behind a JavaScript check; dbe.rah.es and inba.gob.mx refuse the request). It stays c. 1828 with the disagreement described above.

## Remarks on the data
- es.wikipedia "A una nariz" says the *Parnaso español* appeared in 1647; the article on Quevedo, the disambiguation page and Wikisource say 1648 (used). The contradictory passage is kept in the evidence file.
- Wikisource has a page "Las dos grandezas" that is a different poem (Eduardo de la Barra); not a data error in the corpus, just not usable.
- The Wikimedia API (api.php) was rate-limited throughout; pages were fetched as raw wikitext (index.php?action=raw), so quotes contain wiki markup (`[[...]]`, `''`).
