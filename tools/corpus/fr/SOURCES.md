# Sources, établissement des textes et droits — Anthologie française (`fr`, 365 poèmes)

Ce corpus réunit **365 poèmes du domaine public** écrits en français par **90 poètes** (France, Belgique, Suisse romande, Québec), de Christine de Pizan à Catherine Pozzi. Il ne contient aucune traduction ; six pièces sont en revanche des imitations d’un modèle étranger, classiques français à part entière : Du Bellay (*Nouveau venu, qui cherches Rome en Rome*, *D’un vanneur de blé, aux vents*, *Si notre vie est moins qu’une journée*), Desportes (*Icare*), Arvers (sonnet « imité de l’italien » selon sa source) et Louise Ackermann (d’après Shelley). La règle 1.4 de `docs/CORPUS_RULES.md`, telle qu’elle est écrite, ne les couvre pas : c’est un choix à assumer ou à revoir.

Toutes les pages sources et tous les témoins sont dans le cache local (`tools/.cache/`). Ce fichier a été récrit le 22 décembre 2026, après le troisième audit (`docs/audit-2026-12-22-v1.1.1/review3_fr.md`), dont il reprend les constats : il dit ce qui est prouvé, ce qui est fait à la main et ce qui reste ouvert.

---

## 1. Droits et colophons

1. **Auteurs morts au plus tard en 1945.** Les plus récents sont Paul Valéry et Lucie Delarue-Mardrus (1945). Sont écartés les auteurs morts après 1945 et les « Morts pour la France » de la Seconde Guerre mondiale (Max Jacob, Desnos, Saint-Pol-Roux, Fondane).
2. **Textes publiés avant 1931.** Le champ `sourceYear` va de 1545 à 1929. Pour 358 poèmes, c’est l’année de l’édition dont le texte est tiré. **Pour sept poèmes, le texte est lu dans une édition postérieure à 1930**, et `sourceYear` est alors l’année de la plus ancienne pièce imprimée, tenue dans le cache, qui prouve la parution avant 1931 :
   - **Paul Valéry, six pièces de *Charmes*** (*Les Grenades*, *Le Vin perdu*, *Cantique des colonnes*, *Les Pas*, *Palme*, *La Dormeuse*). Texte suivi : *Œuvres de Paul Valéry*, t. 3, Éditions de la N.R.F., **1933** (seule édition en cache ; sa table porte la section « Charmes »). Aucun exemplaire de *Charmes* n’a été trouvé sur Wikisource ni sur archive.org : ces six pièces ne portent donc **aucune année** (`year: null`, recueil « Charmes »). Preuves d’une parution avant 1931 : *Palme* est imprimé en entier dans *La Nouvelle Revue française* du 1er juin 1919 (`sourceYear` 1919) ; Albert Thibaudet, *Paul Valéry*, Grasset, **1923**, cite *Le Vin perdu* en entier, le premier quatrain de *La Dormeuse*, le dernier quatrain des *Pas*, et nomme *Les Grenades* et le *Cantique des colonnes* parmi les pièces de *Charmes* (`sourceYear` 1923). Pour *Les Grenades* et le *Cantique des colonnes*, le cache prouve donc l’existence de la pièce en 1923, non son texte.
   - **Catherine Pozzi, *Ave*.** Texte suivi : *Poèmes*, Mesures, **1935** (page en cache). Parution du vivant de l’auteur prouvée par le numéro 195 de *La Nouvelle Revue française*, 1er décembre 1929, en cache (« Ave », signé Karin Pozzi) ; l’OCR de ce numéro est trop abîmé pour servir de texte.
   - Les mots qui font preuve sont dans `tools/corpus/fr/witnesses_fr.py`, contrôlé à chaque construction.
3. **Année et recueil affichés (`year`, `collection`).** Une année n’est affichée que si une pièce en cache la porte : la page du poème, ou la page de titre ou la notice de l’édition suivie (`COLLECTION_YEAR_ATTESTATIONS` dans `build_fr.py`).
   - **129 poèmes** ont une année, **236** n’en ont pas (`year: null`) ; 33 n’ont pas de recueil.
   - Années rétablies par recueil d’après l’édition en cache : *Les Fleurs du mal* **1861** (seconde édition, celle qui est suivie ; 12 poèmes) et **1868** pour *Recueillement* (troisième édition) ; *Poèmes saturniens* **1866** et *Fêtes galantes* **1869** (notice de l’édition Vanier de 1902).
   - Années retirées parce qu’elles étaient celles de l’éditeur moderne : Christine de Pizan (*Cent Ballades*, édition Roy de 1886), d’Aubigné (*Le Printemps*, édition Réaume et de Caussade de 1874). Corrigées : Nelligan, **1903** (page de titre ; on lisait 1904) ; Vigny, *La Mort du Loup*, **1864** (*Les Destinées* ; 1843 était la date d’écriture).
   - **Rimbaud** : les dix pièces lues dans l’édition Vanier portent maintenant le même colophon que *Roman*, « *Poésies complètes*, 1895 », au lieu des revues nommées dans les notes de l’éditeur. *L’Éternité*, *Chanson de la plus haute tour*, *Aube* et *Fleurs* suivent *Les Illuminations*, La Vogue, 1886.
   - Restent sans année, faute d’une pièce en cache qui la donne : *Alcools*, les *Fables*, *Les Regrets*, les recueils de Lamartine, de Hugo avant 1856, de Mallarmé, etc. Les pages et les index consultés (une centaine de pages racines, 78 index « Livre: ») ne portent que l’année de la réédition.
   - **23 poèmes** ont une année postérieure à la mort de l’auteur (`posthumousPre1931`) : Desbordes-Valmore (4, *Poésies inédites*, 1860), Vigny (2, *Les Destinées*, 1864), Baudelaire (1, *Recueillement*, 1868), Rimbaud (11, 1895), Toulet (5, *Les Contrerimes*, 1921).

---

## 2. Établissement des textes

**Les textes ne sont pas tous une copie mécanique des sources.** `tools/corpus/fr/philology_fr.py` contient :

- **62 textes entiers fixés dans le fichier** (`CURATED_TEXTS`) : 46 poèmes de la Renaissance, 14 de l’âge classique, plus Millevoye (*La Chute des feuilles*) et Spiess (*Les Mains*). Pour la plupart, la source en cache est en graphie ancienne ; la graphie moderne, et une partie de la ponctuation, ont été écrites à la main d’après cette source, mot pour mot. Trois sont découpés par programme dans la source : les deux pièces de Charles d’Orléans prises à l’OCR d’archive.org et Malherbe, *Dessein de quitter une dame*.
- **des retouches ciblées sur une centaine de poèmes** (`TEXT_PATCHES`) : sauts de strophe, typographie, ponctuation, coquilles de la transcription. Elles n’ont pas de second témoin, sauf celles de la liste ci-dessous.

**Règle des mots.** Un mot ne s’écarte de la source en cache que si un second témoin du domaine public, lui aussi en cache, l’imprime. La modernisation de la graphie des textes d’avant 1700 n’est pas comptée comme un changement de mot. Écarts de mots appuyés sur un témoin (`witnesses_fr.py`) :

| Poème | Source suivie | Leçon retenue | Témoin |
|---|---|---|---|
| Rimbaud, *Le Bateau ivre* | Vanier, 1895 : « Plante folle », « Presqu’île », « tristesse », « lenteur », « muffle », « latescent » | « Planche folle », « Presque île », « tristesses », « lenteurs », « mufle », « lactescent » | Verlaine, *Les Poètes maudits* (*Œuvres complètes*, t. IV, Vanier, 1904) ; P. Berrichon, *Jean-Arthur Rimbaud*, Mercure de France, 1912, p. 118 et 120 |
| Rimbaud, *Voyelles* | Vanier, 1895 : « bombillent » | « bombinent » | Berrichon, 1912, p. 164 |
| Rimbaud, *Aube* | La Vogue, 1886 : « Je ris au wasserfall qui s’échevela » | « wasserfall blond » | manuscrit autographe, BnF, NAF 14123, f. 24 (transcription en cache ; image dans `witnesses/`) |
| Louise Labé, *Tant que mes yeux…* | « ces graces » | « tes grâces » | *Le Livre des sonnets*, Lemerre, 1893 |
| Belleau, *Avril* | « Emaillant », « labillars », « ſeconde » | « Émaillent », « babillards », « féconde » | *Les Poëtes français*, dir. E. Crépet, Gide, 1861 |
| Germain Nouveau, *Les Mains* | « leur pâleurs », « Celle », « Ce sont-vos » | « leurs pâleurs », « Celles », « Ce sont vos » | *Savoir aimer*, 1904 |
| Nelligan, *Clair de lune intellectuel* | « de fontaines » | « des fontaines » | préface de L. Dantin, même volume, 1903, p. X |

**Retouches sans témoin, retirées le 22 décembre 2026** (retour au mot de la source) : Malherbe (« mon cher souci », « à ne la souffrir plus », « Ou s’il vous en souvient »), Régnier (« Et si m’étonne fort »), Marot (*Chanson du jour de Noël* : « en jouant », « jouer » ; *De soi-même* : « Ah ! si »), Sponde (« ses flots », « ces torrents »), Viau (« au travers la porte »), Ronsard (« s’enfermer », « Dieux, que véritable »), Nerval (« qui m’a lui »), Nelligan (« poète et objet du mépris »), Passerat (« dois », « vois »), Laforgue (« pussions-nous »), Milosz (« vêtu »), Heredia (point ajouté retiré). Plusieurs de ces leçons sont sans doute des coquilles de la source ; elles y resteront tant qu’un témoin n’aura pas été mis en cache.

**Leçons de la source laissées telles quelles, faute de témoin :**

- Rimbaud, *L’Éternité* : texte de La Vogue, 1886, souvent tenu pour fautif. L’édition Berrichon (Mercure de France), en cache, donne le même texte ; l’autre état connu vient d’une édition qui n’est pas dans le domaine public.
- Rimbaud, *Le Bateau ivre* : « béni mes dérades », et le reste des leçons de Vanier que les témoins confirment.
- Les leçons que l’audit juge douteuses mais qui sont celles de la source (*Lucie*, *Ophélie*, etc.).

**Textes d’avant 1500 (10 pièces, `medievalEdition`)** : donnés dans la graphie d’une édition savante en cache, sans modernisation.

- Christine de Pizan, *Seulette suis* : *Œuvres poétiques*, éd. Maurice Roy, SATF, t. I, 1886.
- Charles d’Orléans : *Le temps a laissié son manteau*, *En regardant vers le pays de France*, *Hiver, vous n’êtes qu’un vilain* et **Allez-vous-en, allez, allez** (rondeau CX, 13 vers) : *Poésies complètes*, éd. Charles d’Héricault, Flammarion, 1915. Ce dernier remplace le texte à demi modernisé d’une anthologie de 1819 ; il est découpé dans l’OCR d’archive.org et confirmé par les pages 418 et 419 du fac-similé sur Wikisource. *Je suis déjà d’amour tanné* : éd. Champollion-Figeac, 1842.
- Villon : trois ballades d’après l’éd. Jannet, Lemerre, 1876 ; *Ballade des pendus* d’après *The Oxford Book of French Verse*, 1907.
- Les titres de ces pièces restent en graphie moderne.

**Scève, *Délie*, XXIV.** La page Wikisource en cache n’est pas relue et donne ce dizain en graphie moderne, saisie par un contributeur ; ce n’est pas le texte imprimé de 1862. L’OCR de l’édition de Lyon, Scheuring, 1862 (archive.org, en cache) confirme les mots un à un ; aucun n’a été changé.

**Intégrité.** Le poème de Rodenbach *La langueur du dimanche et son morose ennui*, coupé à un saut de page dans la version 1.1.1 (12 vers), est rendu entier (18 vers) ; la cause est corrigée dans `build_fr.py` (poèmes sans titre d’une page à plusieurs poèmes). Ailleurs, quatorze pièces environ viennent d’anthologies : le cache ne permet pas de prouver qu’elles y sont complètes. Voltaire, *À Madame du Châtelet*, suit le texte de la lettre 1457 de l’édition Garnier, qui n’est pas la version courante des *Stances*.

**Ce que prouvent les contrôles.** `tools/validate_corpus.py fr` contrôle les champs, les droits déclarés et le calendrier. `tools/collate_corpus.py fr` contrôle seulement que chaque vers ressemble à un vers de la source : il ne voit ni un mot changé ni une strophe manquante au début ou à la fin. La comparaison mot à mot est le rapport de `tools/collate_strict.py`, qui se relit à la main (il signale aussi toute graphie modernisée).

**Gabarits.** 350 poèmes en vers de 6 à 84 lignes ; 9 poèmes plus longs (*Booz endormi* 88, *Le Cor* 90, *Palme* 90, *La Mort du Loup* 91, *Le Bateau ivre* 100, *Rêve intermittent d’une nuit triste* 104, *Moïse* 116, *Les Djinns* 120, *Ballade à la lune* 136) ; 6 poèmes en prose (Bertrand *Ondine* ; Baudelaire *L’Étranger*, *Enivrez-vous* ; Rimbaud *Aube*, *Fleurs* ; Segalen *Conseils au bon voyageur*). Les 93 sonnets ont 14 vers.

---

## 3. Sources numériques en cache et répartition du corpus

### Provenance des 365 fichiers sources mis en cache (`tools/.cache/`)
- **`fr.wikisource.org`** : **360 poèmes** ;
- **`archive.org`** : **4 poèmes** (deux pièces des *Poésies complètes de Charles d’Orléans*, éd. d’Héricault, 1915 ; *The Oxford Book of French Verse*, éd. St. John Lucas, 1907 ; *Œuvres de Philippe Desportes*, éd. Alfred Michiels, Delahays, 1858 pour la villanelle *Rozette, pour un peu d’absence*) ;
- **`en.wikisource.org`** : **1 poème** en texte original français (*1911 Encyclopædia Britannica/Villanelle* pour *J’ai perdu ma tourterelle* de Jean Passerat en 19 vers).

### Répartition par époque (`era` : 6 périodes, 90 poètes, 365 poèmes)
1. **`moyen_age_renaissance`** : **53 poèmes, 14 poètes** (Christine de Pizan, Charles d’Orléans, François Villon, Clément Marot, Maurice Scève, Pernette du Guillet, Louise Labé, Joachim du Bellay, Pierre de Ronsard, Remy Belleau, Jean Passerat, Philippe Desportes, Agrippa d’Aubigné, Jean de Sponde).
2. **`classique_lumieres`** : **50 poèmes, 19 poètes** (François de Malherbe, Mathurin Régnier, François Maynard, Honorat de Bueil de Racan, Théophile de Viau, Marc-Antoine Girard de Saint-Amant, Vincent Voiture, Jacques Vallée Des Barreaux, Tristan L’Hermite, Pierre Corneille, Jean de La Fontaine, Nicolas Boileau, Antoinette Deshoulières, Jean Racine, Voltaire, Évariste de Parny, Nicolas Gilbert, Jean-Pierre Claris de Florian, André Chénier).
3. **`romantisme`** : **62 poèmes, 14 poètes** (Pierre-Jean de Béranger, Charles-Hubert Millevoye, Marceline Desbordes-Valmore, Alphonse de Lamartine, Alfred de Vigny, Victor Hugo, Charles-Augustin Sainte-Beuve [*Rêverie* de *Joseph Delorme*], Félix Arvers, Hégésippe Moreau, Aloysius Bertrand, Gérard de Nerval, Alfred de Musset, Juste Olivier, Octave Crémazie).
4. **`parnasse`** : **46 poèmes, 10 poètes** (Théophile Gautier, Louise Ackermann, Leconte de Lisle, Henri-Frédéric Amiel, Théodore de Banville, Léon Dierx, Sully Prudhomme, José-Maria de Heredia, François Coppée, Alice de Chambrier).
5. **`symbolisme_modernite`** : **87 poèmes, 16 poètes** (Charles Baudelaire, Stéphane Mallarmé, Charles Cros, Paul Verlaine, Tristan Corbière, Maurice Rollinat, Germain Nouveau, Arthur Rimbaud, Jules Laforgue, Marie Krysinska, Albert Samain, Georges Rodenbach, Émile Verhaeren, Charles Van Lerberghe, Max Elskamp, Louis Duchosal).
6. **`belle_epoque_vingtieme`** : **67 poèmes, 17 poètes** (Jean Moréas, Henri de Régnier, Francis Jammes, Anna de Noailles, Renée Vivien, Lucie Delarue-Mardrus [*Horizons* 1904, *La Figure de proue* 1908], Cécile Sauvage, Catherine Pozzi [*La Nouvelle Revue française*, 1929], Paul-Jean Toulet, Charles Péguy, Victor Segalen, O. V. de L. Milosz, Guillaume Apollinaire, Paul Valéry, Émile Nelligan, Albert Lozeau, Henry Spiess).

### Répartition par registre formel (`style` : 6 catégories)
- `sonnet` : **93** · `elegie_meditation` : **90** · `chanson_romance` : **79** · `ode_hymne` : **40** · `ballade_recit_fable` : **37** · `vers_libre_moderne` : **26**.

---

## 4. Femmes poètes, Francophonie et ancrage calendaire

- **13 femmes poètes (34 poèmes, 9,3 % du corpus)** : Louise Labé (6), Marceline Desbordes-Valmore (6), Anna de Noailles (4), Renée Vivien (3), Lucie Delarue-Mardrus (3), Louise Ackermann (2), Alice de Chambrier (2), Marie Krysinska (2), Cécile Sauvage (2), Christine de Pizan (1), Pernette du Guillet (1), Antoinette Deshoulières (1), Catherine Pozzi (1).
- **12 poètes de la Francophonie hors France (25 poèmes)** :
  - **Belgique (4 poètes, 11 poèmes)** : Émile Verhaeren (4), Georges Rodenbach (3), Charles Van Lerberghe (2), Max Elskamp (2).
  - **Québec (3 poètes, 8 poèmes)** : Émile Nelligan (5), Albert Lozeau (2), Octave Crémazie (1).
  - **Suisse romande (5 poètes, 6 poèmes)** : Alice de Chambrier (2, Neuchâtel), Juste Olivier (1, Vaud), Henri-Frédéric Amiel (1, Genève), Louis Duchosal (1, Genève), Henry Spiess (1, Genève).
- **Calendrier** (`tools/schedule_corpus.py`, puis échanges de jours déclarés dans `build_fr.py`, `CALENDAR_MOVES`) :
  - **15 dates fixes (`fixedDate`)** : `01-01` Baudelaire *Élévation* ; `01-03` Péguy *Sainte Geneviève* (la source porte « pour le vendredi 3 janvier 1913, fête de sainte Geneviève ») ; `02-14` Charles d’Orléans *Je suis déjà d’amour tanné* ; `03-20` Charles d’Orléans *Le temps a laissié son manteau* ; `05-01` Hugo *Premier mai* ; `05-02` Passerat *Ode du premier jour de mai* (le 1er mai est pris par Hugo) ; `08-15` Villon *Ballade pour prier Notre-Dame* ; `09-03` Hugo *Demain, dès l’aube…* ; `10-30` Coppée *Matin d’octobre* ; `11-02` Laforgue *Complainte de l’oubli des morts* ; `11-11` Rimbaud *Le Dormeur du val* ; `12-23` Marot *Chanson du jour de Noël* ; `12-24` Racine *Cantique spirituel IV* ; `12-25` Gautier *Noël* ; `12-31` Apollinaire *Nuit rhénane*.
  - **Six poèmes déplacés le 22 décembre 2026**, les 359 autres gardant leur jour : Péguy *Sainte Geneviève* du 28 août au 3 janvier ; Charles d’Orléans *En regardant vers le pays de France* du 27 août au 2 janvier ; Lozeau *Musique* du 2 janvier au 27 août ; Ronsard *Ciel, air et vents* du 3 janvier au 28 août ; Elskamp *Et maintenant voici l’hiver* du 28 février au 8 décembre ; Hugo *Les Djinns* du 8 décembre au 28 février.
  - Les pièces saisonnières ont des mois permis (`allowedMonths`) ; aucun voisinage de même auteur, de même époque ou de même registre, y compris du 31 décembre au 1er janvier.
