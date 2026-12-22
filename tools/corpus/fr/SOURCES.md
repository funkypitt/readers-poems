# Sources, politique philologique et garanties juridiques — Anthologie française (`fr`, 365 poèmes)

Ce corpus réunit **365 poèmes complets du domaine public mondial (2026)** écrits originellement en langue française (aucune traduction ni imitation directe d’un poème étranger), couvrant six siècles de poésie francophone (de Christine de Pizan à Catherine Pozzi ; **90 poètes**, France, Belgique, Suisse romande et Québec). Toutes les pages sources sont conservées dans le cache local (`tools/.cache/`) et vérifiées mécaniquement par `tools/collate_corpus.py fr` et `tools/validate_corpus.py fr`.

---

## 1. Garanties juridiques et politique d’attestation des colophons

Chaque pièce du corpus respecte simultanément les règles définies dans `docs/CORPUS_RULES.md` (§ 1.1, § 1.2, § 1.4) :

1. **Décès de l’auteur au plus tard en 1945 (`authorDeath <= 1945`)** — seuil uniforme de **80 ans post mortem auctoris** révolus au 1er janvier 2026 (couvrant les régimes *vie + 70 ans* et *vie + 80 ans*). Les auteurs les plus récemment décédés du corpus sont **Paul Valéry** (1871–1945) et **Lucie Delarue-Mardrus** (1874–1945).
   - **Exclusions strictes (décès > 1945)** : Paul Éluard († 1952), Maurice Maeterlinck († 1949), Paul Claudel († 1955), Léon-Paul Fargue († 1947), Charles-Ferdinand Ramuz († 1947), Francis Carco († 1958), Paul Fort († 1960), Marie Noël († 1967), Jules Supervielle († 1960).
   - **Exclusion des poètes « Morts pour la France » durant la Seconde Guerre mondiale** soumis en droit français à la prorogation supplémentaire de 30 ans (art. L. 123-10 du CPI) : Max Jacob († 1944), Robert Desnos († 1945), Saint-Pol-Roux († 1940), Benjamin Fondane († 1944). Les poètes morts durant la Première Guerre mondiale — **Charles Péguy** († 1914) et **Guillaume Apollinaire** († 1918) — sont dans le domaine public français depuis le 30 septembre 2013 et leurs textes retenus proviennent tous d’éditions antérieures à 1920.
2. **Éditions sources antérieures ou égales à 1930 (`sourceYear <= 1930`) et colophons strictement attestés (`CORPUS_RULES.md` § 1.2)** :
   - Les **365 poèmes** sont extraits d’éditions imprimées publiées au plus tard en 1930 (`sourceYear` compris entre **`1545`** et **`1929`** sur l’ensemble des 365 entrées, garantissant le domaine public aux États-Unis au seuil des 95 ans révolus en 2026).
   - Conformément à `docs/CORPUS_RULES.md` (§ 1.2), aucune date de première publication ni aucun titre de recueil ne sont restitués de mémoire lorsqu’ils ne figurent pas sur la source primaire mise en cache :
     - **`107` poèmes** portent un champ `year` non nul (`1545` à `1929`, depuis les *Rymes* de Pernette du Guillet en 1545 jusqu’à *Ave* de Catherine Pozzi paru dans *La Nouvelle Revue française* du 1er décembre 1929), attesté directement par la page source mise en cache.
     - **`258` poèmes** extraits d’éditions collectives ultérieures ou d’anthologies pré-1931 qui n’indiquent pas l’année de première publication de la pièce portent `"year": null` (ainsi que `"collection": ""` lorsqu’une anthologie multi-auteurs n’atteste pas le recueil d’origine) et s’appuient sur `"sourceYear"` (`<= 1930`) pour documenter la date de l’édition publique utilisée.
   - Parmi les 107 pièces à `year` attesté, **13 poèmes** (de **6 auteurs**) ont une publication attestée postérieure au décès de l’auteur (`year > authorDeath`, toutes `<= 1921`) et portent `"posthumousPre1931": true` :
     1. **Marceline Desbordes-Valmore** (4) : *Poésies inédites* (éd. Gustave Revilliod, 1860 : *La Couronne effeuillée*, *Les Roses de Saadi*, *Renoncement*, *Rêve intermittent d’une nuit triste*) ;
     2. **Alfred de Vigny** (1) : *Les Destinées* (*L’Esprit pur*, 1864) ;
     3. **Agrippa d’Aubigné** (1) : *Le Printemps* (*Œuvres complètes*, éd. Réaume & de Caussade, 1874) ;
     4. **Christine de Pizan** (1) : *Cent Ballades* (*Œuvres poétiques*, éd. Maurice Roy, SATF, 1886) ;
     5. **Arthur Rimbaud** (1) : *Poésies complètes* (*Roman*, Léon Vanier, 1895 — tandis que *L’Éternité*, *Chanson de la plus haute tour*, *Aube* et *Fleurs* suivent l’édition originale des *Illuminations*, Publications de *La Vogue*, 1886) ;
     6. **Paul-Jean Toulet** (5) : *Les Contrerimes* (Émile-Paul, 1921).

---

## 2. Politique philologique et éditions des textes pré-1500

1. **Moyen français pré-1500 sans modernisation artisanale (`"medievalEdition": true`, 10 poèmes)** :
   Conformément à `docs/CORPUS_RULES.md` (§ 2 et § 3.1), aucune réécriture ou modernisation lexicale/morphologique maison n’est appliquée aux textes médiévaux. Les **10 pièces du XVe siècle** reproduisent exactement le texte d’une édition imprimée du domaine public mise en cache (normalisation restreinte à la seule typographie : apostrophes `’`, guillemets `« … »`, tirets `—`, `ſ → s`), conservant intacts la morphologie verbale, la syntaxe, les rimes et le mètre :
   - **Christine de Pizan (1 poème)** :
     - *Seulette suis, et seulette veux être* — *Œuvres poétiques de Christine de Pisan*, éd. Maurice Roy, Société des anciens textes français (SATF), Firmin-Didot, t. I, **1886** (*Cent Ballades*, XI ; `fr.wikisource.org`, « Seulete suy, ou je voise ou je siée »).
   - **Charles d’Orléans (5 poèmes)** :
     - *Le temps a laissié son manteau*, *En regardant vers le pays de France* (*Ballade XXIV*) et *Hiver, vous n’êtes qu’un vilain* (*Chanson LXXXII*) — *Poésies complètes de Charles d’Orléans*, éd. Charles d’Héricault, Flammarion, **1915** (`fr.wikisource.org` et `archive.org/details/posiescomplt00charuoft`).
     - *Je suis déjà d’amour tanné* — *Les Poésies du duc Charles d’Orléans*, éd. Aimé Champollion-Figeac, Belin-Leprieur et Colomb de Batines, **1842** (`fr.wikisource.org`).
     - *Allez-vous-en, allez, allez* — *Nouvelle Encyclopédie poétique*, éd. Pierre Capelle, t. XVIII, **1819** (`fr.wikisource.org`).
   - **François Villon (4 poèmes)** :
     - *Ballade des dames du temps jadis*, *Ballade pour prier Notre-Dame* (*Le Grand Testament*) et *Ballade du concours de Blois* — *Œuvres complètes de François Villon*, éd. Pierre Jannet, Alphonse Lemerre, **1876** (`fr.wikisource.org`).
     - *Ballade des pendus* (« Frères humains, qui après nous vivez ») — texte critique d’Auguste Longnon (1892) reproduit en caractères romains dans *The Oxford Book of French Verse*, éd. St. John Lucas, Clarendon Press, **1907** (`archive.org/details/oxfordbookoffren00lucauoft`, leçon « Hommes, icy n’a point de moquerie »).
2. **XVIe–XXe siècles, prosodie et collation mécanique** :
   - Pour la Renaissance et l’âge classique, les textes suivent fidèlement la source mise en cache ou sa graphie classique modernisée d’usage, sans jamais fausser le compte syllabique ni la rime (élision décasyllabique `Je vous suppli’` dans *Ciel, air et vents…* de Ronsard d’après le texte de 1578 édité par Vaganay en 1923 ; rimes `Je le tien / bien` chez Marot, `Ses fruits meurs / fraîcheurs` chez Belleau, `sourci / souci` chez Du Bellay).
   - Les **365 entrées** sont collationnées mécaniquement vers par vers contre leur fichier source dans `tools/.cache/` via `tools/collate_corpus.py fr` (`uncached=0`, `uncollated=0`, `middle_gaps=0`).
3. **Intégralité des textes et structure strophique** :
   - Aucune coupure d’anthologie `[…]` ni omission de saut de page DjVu (notamment *Lucie* d’Alfred de Musset restitué au complet en 76 lignes d’après *Poésies*, éd. 1895, et *À Madame du Châtelet* de Voltaire restitué intégralement en 8 quatrains d’après la *Lettre 1457* de l’édition Garnier).
   - L’extracteur `build_fr.py` supprime les appels et listes de notes (`.references`, `ol.references`), défait les boîtes de vers longs (`{{vers long}}` en `display:inline-block`, préservant les paragraphes authentiques de *La Jolie Rousse* d’Apollinaire) et recolle les divisions `.poem` de part et d’autre des sauts de page DjVu sauf marque explicite de changement de strophe.
   - **Gabarits** : 350 poèmes en vers de `7` à `84` lignes, **9 grands poèmes indivisibles autorisés au-delà de 84 vers** (*Booz endormi* [88], *Le Cor* [90], *Palme* [90], *La Mort du Loup* [91], *Le Bateau ivre* [100], *Rêve intermittent d’une nuit triste* [104], *Moïse* [116], *Les Djinns* [120], *Ballade à la lune* [136]), et **6 poèmes en prose intégraux** (`"prose": true` : Aloysius Bertrand *Ondine* ; Charles Baudelaire *L’Étranger*, *Enivrez-vous* ; Arthur Rimbaud *Aube*, *Fleurs* ; Victor Segalen *Conseils au bon voyageur*).
   - Les **93 sonnets** (`"style": "sonnet"`) comptent tous 14 vers répartis en deux quatrains et deux tercets (`4 + 4 + 3 + 3`, ou `4 + 4 + 6`).

---

## 3. Sources numériques en cache et répartition du corpus

### Provenance des 365 fichiers sources mis en cache (`tools/.cache/`)
- **`fr.wikisource.org`** : **361 poèmes** ;
- **`archive.org`** : **3 poèmes** (*Poésies complètes de Charles d’Orléans*, éd. d’Héricault, 1915 ; *The Oxford Book of French Verse*, éd. St. John Lucas / texte Longnon, 1907 ; *Œuvres de Philippe Desportes*, éd. Alfred Michiels, Delahays, 1858 pour la villanelle *Rozette, pour un peu d’absence*) ;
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
- **Ordonnancement calendaire (`tools/schedule_corpus.py`)** :
  - **14 dates fixes (`fixedDate`)** : `01-01` Baudelaire *Élévation* ; `02-14` Charles d’Orléans *Je suis déjà d’amour tanné* (« Ma très doulce Valentinée ») ; `03-20` Charles d’Orléans *Le temps a laissié son manteau* ; `05-01` Hugo *Premier mai* ; `05-02` Jean Passerat *Ode du premier jour de mai* ; `08-15` Villon *Ballade pour prier Notre-Dame* ; `09-03` Hugo *Demain, dès l’aube…* ; `10-30` Coppée *Matin d’octobre* ; `11-02` Laforgue *Complainte de l’oubli des morts* ; `11-11` Rimbaud *Le Dormeur du val* ; `12-23` Marot *Chanson du jour de Noël* ; `12-24` Racine *Cantique spirituel IV* ; `12-25` Gautier *Noël* ; `12-31` Apollinaire *Nuit rhénane*.
  - **Cohérence saisonnière (`allowedMonths`)** vérifiée sur les pièces saisonnières (dont *Il fera longtemps clair ce soir* d’Anna de Noailles en avril-mai, *Après trois ans* de Paul Verlaine de mai à août, *L’Automne* d’Alice de Chambrier en septembre-octobre), avec **0 répétition adjacente** (`author=0, era=0, style=0`, y compris entre le 31 décembre et le 1er janvier).
