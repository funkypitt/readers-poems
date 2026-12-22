# Sources, politique philologique et garanties juridiques — Anthologie française (`fr`, 365 poèmes)

Ce corpus réunit **365 poèmes complets du domaine public mondial (2026)** rédigés originellement en langue française (aucune traduction), couvrant six siècles de poésie francophone (de Christine de Pizan à Catherine Pozzi ; **premières éditions imprimées : 1489–1929**, **90 poètes**) : France, Belgique, Suisse romande et Québec.

---

## 1. Garanties juridiques (Domaine public mondial uniforme en 2026)

Chaque pièce du corpus respecte simultanément les deux critères cumulatifs définis dans `docs/CORPUS_RULES.md` :

1. **Décès de l’auteur au plus tard en 1945 (`authorDeath <= 1945`)** — seuil uniforme de **80 ans post mortem auctoris** révolus au 1er janvier 2026 (couvrant les régimes *vie + 70 ans* de l’Union européenne, de la Suisse et du Royaume-Uni ainsi que *vie + 80 ans* de la Colombie). Les auteurs les plus récemment décédés du corpus sont **Paul Valéry** (1871–1945) et **Lucie Delarue-Mardrus** (1874–1945).
   - **Exclusions strictes (décès > 1945)** : Paul Éluard († 1952), Maurice Maeterlinck († 1949), Paul Claudel († 1955), Léon-Paul Fargue († 1947), Charles-Ferdinand Ramuz († 1947), Francis Carco († 1958), Paul Fort († 1960), Marie Noël († 1967), Jules Supervielle († 1960).
   - **Exclusion stricte des poètes « Morts pour la France » durant la Seconde Guerre mondiale** bénéficiant en droit français de la prorogation supplémentaire de 30 ans (art. L. 123-10 du Code de la propriété intellectuelle, Cour de cassation 2007) : Max Jacob († 1944), Robert Desnos († 1945), Saint-Pol-Roux († 1940) et Benjamin Fondane († 1944) sont exclus. En revanche, les poètes morts durant la Première Guerre mondiale — **Charles Péguy** († 1914) et **Guillaume Apollinaire** († 1918) — sont entrés dans le domaine public français le 30 septembre 2013 et leurs recueils retenus sont tous antérieurs à 1919.
2. **Première publication imprimée vérifiée au plus tard en 1930 (`year <= 1930`)** — garantissant le domaine public aux États-Unis (seuil de 95 ans révolus en 2026). Dans ce corpus, le champ `year` consigne exclusivement l’année de la **première publication imprimée** (`1489` à `1929`, depuis l’*editio princeps* de Villon chez Pierre Levet en 1489 jusqu’à *Ave* de Catherine Pozzi dans *Commerce*, hiver 1929), y compris pour les poètes médiévaux antérieurs à l’imprimerie (Charles d’Orléans, *editio princeps* P.-V. Chalvet 1803 ; Christine de Pizan, *editio princeps* Maurice Roy, SATF, 1886).
   - Aucune date de composition manuscrite ne se substitue à la date de première impression.
   - Pour les **38 poèmes** (de **16 auteurs**) dont la première édition imprimée (toutes `<= 1921`) est postérieure à l’année du décès de l’auteur (`year > authorDeath`), le champ `"posthumousPre1931": true` atteste explicitement l’édition pré-1931. Liste exhaustive et exacte des 38 pièces marquées `"posthumousPre1931": true` dans `poems_fr.json` :
     1. **François Villon** (4) : *Le Testament*, *Poésies diverses* (Pierre Levet, 1489) ;
     2. **Pierre de Ronsard** (1) : *Derniers vers* (1586) ;
     3. **Jean de Sponde** (2) : *Sonnets sur la mort* (1597) ;
     4. **Jean Passerat** (2) : *Recueil des œuvres poétiques* (1606) ;
     5. **Vincent Voiture** (2) : *Les Œuvres* (1650) ;
     6. **André Chénier** (4) : *Odes* (1795), *Bucoliques* (1801, 1819) ;
     7. **Charles d’Orléans** (5) : *Ballades*, *Chansons*, *Rondeaux* (éd. P.-V. Chalvet, 1803) ;
     8. **Aloysius Bertrand** (1) : *Gaspard de la Nuit* (1842) ;
     9. **Marceline Desbordes-Valmore** (5) : *Poésies inédites* (1860) ;
     10. **Alfred de Musset** (1) : *Poésies posthumes* (1860) ;
     11. **Alfred de Vigny** (1) : *Les Destinées* (1864) ;
     12. **Agrippa d’Aubigné** (1) : *Le Printemps* (éd. Réaume & de Caussade, 1874) ;
     13. **Alice de Chambrier** (2) : *Au delà* (1884) ;
     14. **Christine de Pizan** (1) : *Cent Ballades* (éd. Maurice Roy, SATF, 1886) ;
     15. **Arthur Rimbaud** (1) : *Poésies complètes* (*Roman*, L. Vanier, 1895 — les 14 autres pièces de Rimbaud, publiées de 1873 à octobre 1891 dans *Une saison en enfer*, *Les Poètes maudits*, *Illuminations*, l’*Anthologie* Lemerre, *La Revue indépendante*, *La Revue d’aujourd’hui* et *Reliquaire*, ont paru avant son décès du 10 novembre 1891) ;
     16. **Paul-Jean Toulet** (5) : *Les Contrerimes* (1921).
   - *(NB : *Émile Nelligan et son œuvre* a paru en 1904 du vivant d’Émile Nelligan, décédé en 1941 ; *Savoir aimer* de Germain Nouveau a paru en 1904 du vivant de l’auteur, décédé en 1920.)*

---

## 2. Politique philologique, orthographique et strophique

Conformément à `docs/CORPUS_RULES.md` (§ 2–3), les textes ne sont jamais livrés sous forme de captures brutes non relues :

- **Intégralité des textes (aucune coupure d’anthologie)** : les versions abrégées par `[…]` ou lignes de points (du type des extraits scolaires d’odes longues) sont intégralement bannies. Chaque poème est complet (`6` à `84` vers pour les pièces courantes — dont la *Consolation à M. du Périer* complète en 21 quatrains = 84 vers et *Le Matin* de Théophile de Viau en 16 quatrains = 64 vers — et jusqu’à `136` vers pour quelques sommets indivisibles autorisés : *Moïse*, *La Mort du Loup*, *Le Cor*, *Booz endormi*, *Les Djinns*, *Le Lac*, *Ballade à la lune*, *Rêve intermittent d’une nuit triste*, *Le Bateau ivre*, *Palme*), complétés par **6 poèmes en prose intégraux** (`"prose": true` : Aloysius Bertrand, Charles Baudelaire, Arthur Rimbaud, Victor Segalen).
- **Lisibilité immédiate et orthographe modernisée cohérente** :
  - L’ancien français opaque du XIIIe siècle nécessitant glose lexicale (Rutebeuf) et les graphies diplomatiques de manuscrits non normalisés ont été écartés au profit des pièces limpides du XVe siècle (Christine de Pizan, Charles d’Orléans, François Villon).
  - Pour les XVIe, XVIIe, XVIIIe et premier XIXe siècles, l’orthographe est **modernisée selon l’usage des éditions classiques de lecture** (dissociation `i/j` et `u/v`, suppression du `ſ` long et de l’esperluette `&`, terminaisons `-ait/-aient` et pluriels `-ants/-ents`, accents modernes sur `âme`, `poète`, `très`, `déjà`, ligatures `œ`/`Œ`, suppression des guillemets de continuation archaïques `» ` en tête de vers), **tout en respectant scrupuleusement la prosodie, le compte syllabique et la rime** (`encor` / `encore`, `avecque`, `jusques`, `las`, `heur`, `sourci` à la rime avec `souci` chez Du Bellay, `j’oi / doi / voi` chez Marot, `laissié` chez Charles d’Orléans, graphie d’auteur `Aliscams` chez Toulet).
  - La distinction grammaticale entre la préposition accentuée `À` en tête de vers et l’auxiliaire `A` (*avoir*) ou la voyelle `A` (*Voyelles* de Rimbaud : `A noir, E blanc…`) est vérifiée sur l’ensemble des 365 pièces.
- **Intégrité strophique et correction à la racine des sauts de page DjVu** :
  - L’extracteur `build_fr.py` supprime en amont les blocs de notes (`.references`, `ol.references`) afin qu’aucun vers cité en note critique ne se colle à la fin d’un poème, et recolle les divisions `.poem` consécutives de part et d’autre d’un saut de page DjVu par un simple retour à la ligne `\n` sauf marque explicite de changement de strophe (`<br/>`, titre de section, astérisme).
  - Tous les sonnets (`"style": "sonnet"`, 94 pièces) comptent strictement **14 vers** et sont structurés en **`4 + 4 + 3 + 3`** (deux quatrains et deux tercets ; les pièces irrégulières de 15 vers comme *Keepsake* d’Albert Samain sont classées en `elegie_meditation`). Les numéros de sections structurels (`I, II, III…`) sont restitués au complet lorsque les subdivisions sont conservées, et les mentions parasites (`ENVOI.`, dates de bas de page, épigraphes fondues dans le premier vers) sont écartées.

---

## 3. Sources numériques effectivement utilisées

Les 365 textes proviennent d’éditions du domaine public mises en ligne sur Wikisource (extraites via le cache local et le limiteur global de `tools/wikisource_helper.py`) :
- **`fr.wikisource.org`** : **364 poèmes** ;
- **`en.wikisource.org`** : **1 poème** en texte original français (*1911 Encyclopædia Britannica/Villanelle* pour le texte français complet en 19 vers de *J’ai perdu ma tourterelle* de Jean Passerat).

### Répartition par époque (`era`, 6 périodes, 90 poètes, 365 poèmes)

1. **`moyen_age_renaissance` (53 poèmes, 14 poètes)** :
   - Christine de Pizan (*Cent Ballades*, 1re éd. impr. SATF 1886), Charles d’Orléans (*Rondeaux*, *Ballades*, *Chansons*, 1re éd. impr. Chalvet 1803), François Villon (*Le Testament*, *Poésies diverses*, 1re éd. impr. Levet 1489).
   - Clément Marot (*L’Adolescence clémentine*, *Épigrammes*), Maurice Scève (*Délie*, 1544), Pernette du Guillet (*Rymes*, 1545), Louise Labé (*Sonnets*, 1555).
   - Joachim du Bellay (*L’Olive* 1550, *Les Antiquités de Rome* 1558, *Les Regrets* 1558, *Divers Jeux rustiques* 1558), Pierre de Ronsard (*Les Odes*, *Les Amours*, *Continuation des Amours*, *Sur la mort de Marie*, *Sonnets pour Hélène* 1578, *Élégies* 1584, *Derniers vers* 1586), Remy Belleau (*La Bergerie*), Jean Passerat (*Recueil des œuvres poétiques*), Philippe Desportes (*Les Amours d’Hippolyte*, *Bergeries*), Agrippa d’Aubigné (*Le Printemps*, éd. 1874), Jean de Sponde (*Sonnets sur la mort*, 1597).

2. **`classique_lumieres` (50 poèmes, 19 poètes)** :
   - François de Malherbe (*Poésies*, dont la *Consolation à M. du Périer* intégrale), Mathurin Régnier (*Épitaphe*), François Maynard (*Œuvres*), Honorat de Bueil de Racan (*Odes*), Théophile de Viau (*Les Œuvres*, dont *Le Matin* intégral), Marc-Antoine Girard de Saint-Amant (*Les Œuvres*, *Dernier Recueil*), Vincent Voiture (*Les Œuvres*, posth. 1650), Jacques Vallée Des Barreaux (*Sonnet*), Tristan L’Hermite (*Les Amours*, *Office de la Sainte Vierge*, *Vers héroïques*).
   - Pierre Corneille (*Poésies diverses*), Jean de La Fontaine (*Fables*, livres I–IX, 1668–1679), Nicolas Boileau (*Œuvres diverses*, *Œuvres poétiques*), Antoinette Deshoulières (*Poésies*), Jean Racine (*Cantiques spirituels*, 1694).
   - Voltaire (*Épîtres* 1731, *Stances* 1741), Évariste de Parny (*Élégies*, 1778), Nicolas Gilbert (*Ode imitée de plusieurs psaumes*, 1780), Jean-Pierre Claris de Florian (*Célestine* 1784, *Fables* 1792), André Chénier (*Bucoliques*, *Odes*, posth. 1801–1819).

3. **`romantisme` (62 poèmes, 14 poètes)** :
   - Pierre-Jean de Béranger (*Chansons*), Charles-Hubert Millevoye (*La Chute des feuilles*, 1812), Marceline Desbordes-Valmore (*Les Pleurs* 1833, *Poésies inédites* posth. 1860), Alphonse de Lamartine (*Méditations poétiques* 1820, *Nouvelles Méditations poétiques* 1823), Alfred de Vigny (*Poèmes antiques et modernes* 1826, *Les Destinées* posth. 1864), Victor Hugo (*Les Orientales* 1829, *Les Chants du crépuscule* 1835, *Les Rayons et les Ombres* 1840, *Les Contemplations* 1856, *La Légende des siècles* 1859, *Les Chansons des rues et des bois* 1865).
   - Charles-Augustin Sainte-Beuve (*Joseph Delorme* 1829), Félix Arvers (*Mes heures perdues* 1833), Hégésippe Moreau (*Le Myosotis* 1838), Aloysius Bertrand (*Gaspard de la Nuit*, posth. 1842), Gérard de Nerval (*Odelettes* 1832–1853, *Les Chimères* 1854), Alfred de Musset (*Contes d’Espagne et d’Italie* 1830, *Poésies nouvelles* 1835–1842, *Poésies posthumes* 1860), Juste Olivier (*Chansons lointaines*, Suisse romande, 1847), Octave Crémazie (*Les Soirées canadiennes*, Québec, 1862).

4. **`parnasse` (46 poèmes, 10 poètes)** :
   - Théophile Gautier (*Émaux et Camées*, dates exactes par pièce 1849–1872), Louise Ackermann (*Poésies philosophiques* 1874), Leconte de Lisle (*Poèmes antiques* 1852, *Poèmes barbares* 1862–1868), Henri-Frédéric Amiel (*Jour à jour*, Genève, 1880), Théodore de Banville (*Les Stalactites* 1846, *Odes funambulesques* 1857, *Trente-six Ballades joyeuses* 1873), Léon Dierx (*Les Lèvres closes* 1867), Sully Prudhomme (*Stances et Poèmes* 1865, *Les Solitudes* 1869), José-Maria de Heredia (*Les Trophées* 1893), François Coppée (*Le Reliquaire* 1866, *Le Cahier rouge* 1874), Alice de Chambrier (*Au delà*, Neuchâtel, posth. 1884).

5. **`symbolisme_modernite` (87 poèmes, 16 poètes)** :
   - Charles Baudelaire (*Les Fleurs du mal* 1857–1861, *Le Spleen de Paris* 1862–1864), Stéphane Mallarmé (*Le Parnasse contemporain* 1866, *Poésies* 1883–1898), Charles Cros (*Le Coffret de santal* 1873–1879), Paul Verlaine (*Poèmes saturniens* 1866, *Fêtes galantes* 1869, *La Bonne Chanson* 1870, *Romances sans paroles* 1874, *Sagesse* 1880, *Jadis et naguère* 1884).
   - Tristan Corbière (*Les Amours jaunes* 1873), Maurice Rollinat (*Les Névroses* 1883), Germain Nouveau (*Savoir aimer*, 1904), Arthur Rimbaud (*Une saison en enfer* 1873, *Les Poètes maudits* 1883, *Illuminations* 1886, prépublications des *Cahiers de Douai* dans l’*Anthologie des poètes français du XIXe siècle* t. IV de Lemerre 1888 [*Le Dormeur du val*, *Le Buffet*], *La Revue indépendante* 1889 [*Ma Bohème*, *Sensation*] et *La Revue d’aujourd’hui* 1890 [*Au Cabaret-Vert*], *Reliquaire* oct. 1891 [*Ophélie*, *Rêvé pour l’hiver*], *Poésies complètes* posth. 1895 [*Roman*]), Jules Laforgue (*Les Complaintes* 1885, *Derniers vers* 1886), Marie Krysinska (*Rythmes pittoresques* 1890), Albert Samain (*Au jardin de l’Infante* 1893).
   - Symbolistes belges et romands : Georges Rodenbach (*Le Règne du silence* 1891), Émile Verhaeren (*Les Villages illusoires* 1895, *Les Villes tentaculaires* 1895, *Les Heures claires* 1896, *Les Forces tumultueuses* 1902), Charles Van Lerberghe (*Entrevisions* 1898), Max Elskamp (*Enluminures* 1898), Louis Duchosal (*Le Livre de Thulé*, Genève, 1891).

6. **`belle_epoque_vingtieme` (67 poèmes, 17 poètes)** :
   - Jean Moréas (*Les Stances* 1899), Henri de Régnier (*Les Jeux rustiques et divins* 1897, *Les Médailles d’argile* 1900), Francis Jammes (*De l’Angélus de l’aube à l’Angélus du soir* 1898, *Le Deuil des primevères* 1901), Anna de Noailles (*Le Cœur innombrable* 1901), Renée Vivien (*Études et Préludes* 1901, *Cendres et Poussières* 1902), Lucie Delarue-Mardrus (*La Figure de proue* 1908, *Muses d’aujourd’hui* 1910), Cécile Sauvage (*Tandis que la terre tourne* 1910, *Le Vallon* 1913), Catherine Pozzi (*Ave*, *Commerce*, 1929).
   - Paul-Jean Toulet (*Les Contrerimes*, posth. 1921), Charles Péguy (*La Tapisserie de Sainte Geneviève et de Jeanne d’Arc* 1912–1913), Victor Segalen (*Stèles* 1912), O. V. de L. Milosz (*Le Poème des Décadences* 1899, *Symphonies* 1915, *La Confession de Lemuel* 1922), Guillaume Apollinaire (*Alcools* 1907–1913, *Calligrammes* 1918), Paul Valéry (*Album de vers anciens* 1920, *Charmes* 1922).
   - Francophonie du XXe siècle : Émile Nelligan (*Émile Nelligan et son œuvre*, Québec, 1904), Albert Lozeau (*Le Miroir des jours*, Québec, 1912), Henry Spiess (*Le Silence des heures*, Genève, 1904).

---

## 4. Femmes poètes, Francophonie et calendrier liturgique & saisonnier

- **13 femmes poètes (34 poèmes, 9,3 % du corpus)** : Christine de Pizan (1), Pernette du Guillet (1), Louise Labé (6), Antoinette Deshoulières (1), Marceline Desbordes-Valmore (6), Louise Ackermann (2), Alice de Chambrier (2), Marie Krysinska (2), Anna de Noailles (4), Renée Vivien (3), Lucie Delarue-Mardrus (3), Cécile Sauvage (2), Catherine Pozzi (1).
- **12 poètes de la Francophonie hors France métropolitaine (25 poèmes)** :
  - **Belgique (4 poètes, 11 poèmes)** : Émile Verhaeren (4), Georges Rodenbach (3), Charles Van Lerberghe (2), Max Elskamp (2).
  - **Québec (3 poètes, 8 poèmes)** : Émile Nelligan (5), Albert Lozeau (2), Octave Crémazie (1).
  - **Suisse romande (5 poètes, 6 poèmes)** : Alice de Chambrier (2, Neuchâtel), Juste Olivier (1, Vaud), Henri-Frédéric Amiel (1, Genève), Louis Duchosal (1, Genève), Henry Spiess (1, Genève).
- **Ordonnancement calendaire en deux phases (`tools/schedule_corpus.py`)** :
  - **13 dates fixes (`fixedDate`)** : `01-01` Baudelaire *Élévation* ; `02-14` Charles d’Orléans *Je suis déjà d’amour tanné* (« Ma très douce Valentinée ») ; `03-20` Charles d’Orléans *Le temps a laissié son manteau* ; `05-01` Hugo *Premier mai* ; `08-15` Villon *Ballade pour prier Notre-Dame* ; `09-03` Hugo *Demain, dès l’aube…* ; `10-30` Coppée *Matin d’octobre* ; `11-02` Laforgue *Complainte de l’oubli des morts* ; `11-11` Rimbaud *Le Dormeur du val* ; `12-23` Marot *Chanson du jour de Noël* ; `12-24` Racine *Cantique spirituel IV* ; `12-25` Gautier *Noël* ; `12-31` Apollinaire *Nuit rhénane*.
  - **Fenêtres saisonnières (`allowedMonths`)** sur toutes les pièces nommant ou peignant une saison ou un mois, et **0 répétition adjacente** (`author=0, era=0, style=0`, y compris entre le 31 décembre et le 1er janvier).
