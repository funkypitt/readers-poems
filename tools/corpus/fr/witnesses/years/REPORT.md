# Years for the French poems — report (2026-12-23, second pass)

No poem was found whose first publication is after 1930 (latest year entered: 1922, *Charmes* and *La Confession de Lemuel*).

## Result
- 236 poems had no year. `years.json` holds 153 entries; the dry run fills **224** poems and leaves **12** empty.
- 57 entries carry `"circa": true` (owner's amendment), covering 76 poems; the other 148 poems get a firm year.
- 110 evidence files: raw wikitext of fr.wikipedia / fr.wikisource pages (one en.wikipedia page for Chénier, one for
  Musset) fetched on 2026-12-23 (`SOURCE:` line = the URL fetched). Pages over 30 KB are cut down to the lines around
  the quoted passages (a `NOTE:` line says so). Quotes are wikitext, so they contain `[[...]]` and `{{...}}` verbatim.
- Validation: `python3 tools/apply_years.py fr --dry-run` prints no ERROR line. Nothing else was run or edited.

## What a year means here
- Recueil with a single first edition: one `"*"` entry with the recueil's year (Les Regrets 1558, Alcools 1913,
  Méditations poétiques 1820, Les Complaintes 1885, etc.). Many of these poems were printed a little earlier in a
  review; only where a reference page said so was the earlier year used (Le Pont Mirabeau 1912, Art poétique 1882,
  Enivrez-vous 1864, Mallarmé's Parnasse contemporain poems 1866, Le Manchy and Le Sommeil du condor 1857,
  Midi 1852, Le Colibri 1855, Lucie 1835, Mignonne 1553).
- Fables: each fable has its own entry from its own article (1668 for books I–VI, 1678 for books VII–VIII).
- `written` is used for Villon (Testament 1461, Ballade du concours de Blois 1458, Ballade des pendus c. 1462),
  Charles d'Orléans, Christine de Pizan, Nerval, Corneille's Stances à Marquise, Baudelaire's L'Étranger and
  Le Roi d'Yvetot (1813).

## Second pass: what changed
Proven and now firm:
- Chénier: La Jeune Captive 1795 (Décade philosophique) and La Jeune Tarentine 1801 (Mercure de France), both from
  the en.wikipedia article. (The first report wrongly said La Jeune Tarentine had c. 1819; it had no entry.)
- Musset: Chanson de Fortunio 1835. The page proves that Le Chandelier appeared in the Revue des deux Mondes in
  1835 and names Fortunio as its character; that the song is part of the play's text is not stated on the page.
- Musset: Derniers vers 1860, year of the Œuvres posthumes (en.wikipedia list); the Wikisource source page of the poem
  is in that volume.
- Tristan L'Hermite: La Comédie des fleurs 1648 (Vers héroïques, set as collection).
- Voiture: Sonnet d'Uranie 1649 (Wikisource author page; one year after his death).

Improved but still circa:
- Mallarmé: Apparition, Sainte, Le Tombeau d'Edgar Poe now c. 1883 (the Poètes maudits notices ran in Lutèce from
  August 1883 to January 1884; the Wikisource page of editions ties the three poems to Les Poètes maudits). No page
  found for the 1877 printing of the Tombeau that I remember. Le vierge, le vivace… stays c. 1887.
- Baudelaire: L'Étranger now `written` c. 1857 (the pieces of the recueil "ont été rédigées entre 1857 … et 1864").
  No page found stating the 1862 printing.

New circa entries for poems that were empty:
- Charles d'Orléans: En regardant vers le pays de France c. 1415 (captivity 1415–1440, during which the article says
  he wrote his Ballades); the four rondeaux/chansons c. 1440 (year of his return to France; the article places his
  literary circle at Blois after it). These are the weakest dates of the file: the article dates no single poem.
- Christine de Pizan: Seulette suis c. 1394 (Cent ballades "1394-1399" on her Wikisource author page).
- Malherbe: Paraphrase du Psaume CXLV, Chanson, Dessein de quitter une dame c. 1630 (the posthumous edition of 1630
  named on his Wikisource author page, which lists the three pieces): a "not later than" date, two years after his death.
- Corneille: Stances à Marquise `written` c. 1658 (section "1658-1659" of his article, on the stay of Molière's troupe
  in Rouen).
- Deshoulières: Les Moutons c. 1688 (first Poésies; an earlier printing is likely).
- Saint-Amant: La Pipe c. 1628 (the article's "Les Œuvres, Paris, F. Pomeray, 1628", set as collection; membership
  of the sonnet not stated on the page).
- Coppée: Ruines du cœur c. 1887 (the Wikisource page of the poem gives the recueil Arrière-saison, dated 1887 in his
  article; set as collection). The poem's text source is the anthology Le Livre des sonnets, whose first edition I
  believe is of the 1870s: the sonnet may be older than 1887.
- Saint-Amant, L'Hiver des Alpes: changed from firm 1659 to c. 1659. Its sister sonnet Le Printemps des environs de
  Paris is dated 1649 on the Wikisource author page, so the collection "Dernier Recueil" in the data may be wrong.

## Circa entries kept from the first pass
The reference proves the year of the recueil or of a printing, not that it is this poem's first printing.
- **Émaux et Camées** (8 poems): c. 1852, the first edition; the recueil grew until 1872 and no page says which
  edition each poem entered. From memory only: Symphonie en blanc majeur, Premier sourire du printemps and Affinités
  secrètes are 1852 pieces; the five others came with later editions (1858–1863).
- **Poèmes barbares**: Le Cœur de Hialmar, La Vérandah, Le Rêve du jaguar c. 1866 (Le Parnasse contemporain of
  1866); Les Éléphants c. 1858 (Poésies complètes of 1858; probably 1855); Les Montreurs c. 1862.
- **Musset**: Adieux à Suzon c. 1850 (Poésies nouvelles); Chanson de Barberine c. 1835 (the play).
- **Chénier**, Néère and La Flûte: c. 1819 (first collected edition).
- **Ronsard**: Les Odes c. 1550 (2 odes; book not proven); Comme un chevreuil c. 1552; Marie, levez-vous c. 1556 and
  Comme on voit sur la branche c. 1578 (years of the "Marie" cycles; the tie to each sonnet is weak).
- **La Fontaine**, Les Deux Pigeons: c. 1678 (book IX may be 1679: the second recueil came out in 1678 and 1679).
- **Nerval**: Une allée du Luxembourg `written` 1832 (firm), Fantaisie `written` c. 1832.
- By year of the recueil, membership of the poem not proven by the page: Vigny c. 1826 (4 poems); Moréas c. 1899
  (1899–1901); Samain c. 1893; Cros c. 1873 (Le Hareng saur is firm, 1873); Ackermann c. 1871; Péguy c. 1913;
  Verhaeren, Le Vent c. 1895; Marot, Ballade de Frère Lubin and Chanson du jour de Noël c. 1532; Desportes c. 1573
  (2 poems); Maynard c. 1646 (3 sonnets); Théophile de Viau c. 1621 (2 poems); Parny c. 1784; Millevoye c. 1811;
  Voiture, La Belle Matineuse c. 1635; Du Bellay, Si notre vie… c. 1549; Leconte de Lisle, La Fille aux cheveux de
  lin c. 1852.

## Collections set (`setCollection`)
Mes heures perdues (Arvers), Continuation des Amours (Ronsard, Je vous envoie un bouquet), L’Olive (Du Bellay),
L’Adolescence clémentine (Marot, 2 poems), Vers héroïques (Tristan), Les Œuvres (Saint-Amant, La Pipe),
Arrière-saison (Coppée).

## Left empty (12) and why
No fetched page (fr.wikipedia, fr.wikisource, en.wikipedia) gives a year or a range tied to the poem or its recueil.
- fr-013 Agrippa d’Aubigné, sonnet of Le Printemps — stayed in manuscript; neither article dates the recueil's writing.
- fr-026, fr-134 Tristan L’Hermite, Épitaphe and « Mon âme, éveille-toi » — his article and the recueil articles do
  not name these two pieces.
- fr-028 Des Barreaux, sonnet — undated in both articles (attribution disputed by Voltaire, they say).
- fr-038 Voltaire, Les Vous et les Tu — not mentioned in his article; the Wikisource page is a bare transclusion.
- fr-064 Racan, La Venue du Printemps — not mentioned.
- fr-076 Ronsard, Contre les bûcherons de la forêt de Gastine — named "Élégies, XXIV" on two pages, with no year.
- fr-137 Boileau, Sonnet sur la mort d’une parente — listed without date.
- fr-199 Marot, De soi-même — not mentioned.
- fr-277 Régnier, Épitaphe — quoted without date.
- fr-284 Saint-Amant, L’Automne des Canaries — not mentioned with a date.
- fr-288 Béranger, Les Hirondelles — listed without date.
Not tried: Wikidata and data.bnf.fr.

## Data remarks (nothing was changed)
- No wrong author or title was noticed.
- Saint-Amant, L’Hiver des Alpes: collection "Dernier Recueil" doubtful (see above).
- Verhaeren's Le Vent carries the collection "Poèmes (IIIe série)" (the source volume); its original recueil is
  Les Villages illusoires.
- Musset's Derniers vers carries the collection "Poésies posthumes"; the source volume is "Œuvres posthumes".

## Method limits
- The Wikipedia API returned "too many requests", so only `action=raw` pages were fetched, with pauses of 2 s.
- The "from memory" and "I believe" remarks above are hints for a later pass, not evidence.
