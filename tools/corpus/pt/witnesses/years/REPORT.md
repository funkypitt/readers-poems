# Years for the Portuguese poems without a date — report (2026-12-23)

55 poems had no year. `tools/corpus/pt/years.json` holds **36 entries (one per poem)**;
`python3 tools/apply_years.py pt --dry-run` prints `36 poem(s) to change, 19 still without a year`, no ERROR.
No rights alert: no first publication after 1930 was found for any poem examined
(see the caveat on Gregório de Matos below, which could not be settled).

## Filled (36): 15 firm, 21 with `"circa": true`

Firm (reference ties the year to the poem or to its recueil):
- António Ferreira ×2 — 1598, *Poemas Lusitanos* (pt.wikipedia: his poems were published posthumously under that title).
- Garrett, *Não És Tu* — 1853, *Folhas Caídas* (pt.wikisource contents page lists the poem; category "Obras publicadas em 1853").
- Herculano, *A Tempestade* — 1838: the poem is in the first edition of *A Harpa do Crente* (Gutenberg 22742, transcribed from the 1838 edition). The JSON keeps `collection: Poesias` (1850), which is the later volume; the year is that of the first print.
- Narcisa Amália, *Fragmentos* — 1872, *Nebulosas* (citation printed under the poem in the Parnaso of 1877, the poem's own cached source).
- Fagundes Varela, *O Canto dos Sabiás* — 1869: the Parnaso cites "Ibidem, p. 34" in a run of citations opened by *Cantos do ermo e da cidade*; pt.wikipedia dates that book 1869.
- Gil Vicente, *A Barca do Senhor* — 1518 (written; pt.wikipedia article of the play names the romance "Remando vão remadores"); *Cantiga* of the *Serra da Estrela* — 1527 (performed). Both plays were first printed in the *Compilaçam* of 1562, 26 years after his death; I used the date of composition/performance (kind "written") rather than 1562. Change to 1562/"published" if the strict rule is preferred.
- Gonçalves Crespo, *Mater Dolorosa* — 1882, *Nocturnos* (Gutenberg 44211, title page and text).
- Bulhão Pato, *Se Coras Não Conto* — written 1847 ("Janeiro de 1847." printed under the poem in *Versos*, 1862, Gutenberg 25840).
- D. Francisco Manuel de Melo ×2 — 1665, *Obras Métricas* (pt.wikipedia: his poetry is in that volume, the Portuguese part being the second). The reference does not name the two sonnets; the tie is by language.
- Garção, *Cantata de Dido* — 1778 (en.wikipedia: "His works were published posthumously in 1778").

Approximate (`circa`), with the reason:
- Dom Dinis ×2 — c. 1279 (written): start of the reign, the only year the reference prints for the trovador king.
- Airas Nunes — c. 1284 (written): "entre 1284 e 1289, foi poeta na corte de Sancho IV".
- Gil Vicente, *Vilancete de Abel Pastor* — c. 1526 (written): Bell 1920 names the vilancete "Adorae montanhas" in the *Sumario da Historia de Deos* and dates the play "1526-8".
- Camões, *Um mover d'olhos* — c. 1595: first edition of the *Rimas*; no reference fetched proves this sonnet was in the 1595 edition rather than 1598 or later.
- Sá de Miranda ×3 — c. 1595: first (posthumous) edition of his works, 37 years after his death; no composition date found. This exceeds the "about 30 years" guideline: it is a not-later-than date.
- Diogo Bernardes ×2 — c. 1596: year of both his secular books (*Flores do Lima*, *O Lima*); the reference does not say which contains the sonnets. See the authorship note below.
- Rodrigues Lobo ×2 — c. 1601: earliest of his books (1601–1619); the book of each poem is not proven.
- Bernardim Ribeiro, *Cantar Romance* — c. 1554: Ferrara edition of his works; presence of this romance in it not proven.
- Bocage ×3 (*Importuna Razão*, *A Camões*, *Retrato Próprio*) — c. 1791: first volume of the *Rimas* (three volumes, 1791–1804); the volume of each sonnet is not proven.
- Bocage, *A Constância do Sábio* («Em sórdida masmorra aferrolhado») — c. 1797 (written): year of his imprisonment; the tie is the subject of the sonnet, not a statement of the reference.
- Tolentino ×2 — c. 1801: *Obras Poéticas*; the reference adds that some pieces first appeared anonymously in 1779–1783.
- António Nobre, *Ao Cair das Folhas* — c. 1898: the poem is NOT in the first edition of *Só* (1892, Gutenberg 17193, checked); the reference gives a 2nd edition "revista e aumentada" in 1898. Not proven that the poem is in it (it could be in the posthumous *Despedidas*).
- Gonçalves Crespo, *Alguém* — c. 1871: not in *Nocturnos* (checked in Gutenberg 44211); his only other book is *Miniaturas* (Coimbra, 1871 per the Parnaso; pt.wikipedia says 1870).
- Tobias Barreto, *Leocádia* — c. 1881: first edition of *Dias e Noites*; the cached text is the enlarged 1903 edition, so presence in the first edition is not proven.
- Simões Dias, *Sic Transit…* — c. 1877: not-later-than, the year of the anthology that prints it (no source cited there).

## Left empty (19)

No reference fetched gives any year for the poem:
- Gregório de Matos ×6 (pt-030, 074, 116, 214, 244, 293): circulated in manuscript; pt.wikipedia only says 39 poems were printed by Varnhagen (1850) and the rest by Afrânio Peixoto "de 1923 a 1933". Which volume holds these six sonnets was not established, so a first print after 1930 cannot be excluded for them (author died 1696).
- Pedro de Andrade Caminha ×2 (pt-321, 337): works in manuscript until 1791 (pt.wikipedia); no composition date. 1791 would be the first-print year if a date two centuries after his death is wanted.
- Cristóvão Falcão ×2 (pt-191, 271): the reference dates *Crisfal*, not the cantigas.
- Francisco de Sá de Meneses ×2 (pt-013, 156): "poemas dispersos por cancioneiros da época", no year.
- Bocage, *Meu ser evaporei na lida insana* (pt-084): no dated reference found (not in the 1791 volume as far as I know; not entered).
- Adelino Fontoura, *Rastro de Amor* (pt-256): scattered poems, no date.
- D. Manuel de Portugal (pt-204): his 1605 *Obras* are described as Castilian; no year for this Portuguese sonnet.
- D. Francisco de Portugal, *Cantiga* (pt-236): no page found tying it to the *Cancioneiro Geral* (1516).
- Fernão Correia de Lacerda (pt-322): no reference page found.
- Martim Codax (pt-282), Nuno Fernandes Torneol (pt-055): references give only "mid 13th century", no year.

## Data remarks (nothing was changed)
- *Horas breves de meu contentamento* (pt-109, given to Diogo Bernardes after Michaëlis 1910): pt.wikisource prints it under Luís de Camões (*Obras completas*, 1843). Disputed attribution.
- *Buscando a Cristo* (pt-074, Gregório de Matos): pt.wikipedia reports a dispute over its authorship.
- Diogo Bernardes: JSON has 1530–1605; pt.wikipedia gives death c. 1594–1596.
- Francisco de Sá de Meneses: JSON has 1515–1584; pt.wikipedia (1.º Conde de Matosinhos) gives c. 1510–1582.
- Rodrigues Lobo: JSON death 1621; pt.wikipedia says November 1622 in the text.
- Crespo's *Miniaturas*: 1871 in the JSON and the Parnaso, 1870 on pt.wikipedia.

## Fetching
pt.wikipedia / pt.wikisource / en.wikipedia API and gutenberg.org, one request at a time (Wikimedia answered 429 often; retried with back-off). Pages over 30 KB were cut to the relevant paragraphs, marked `[...]`.
