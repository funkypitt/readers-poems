# Reader's Poems — Charte éditoriale et technique du corpus (v1.1.1)

Ce document fixe les règles appliquées aux six anthologies de 365 poèmes (`fr`, `en`, `de`, `es`, `pt`, `ru`) à la suite de l'audit et du contre-audit du 22 décembre 2026 (`problemes_critiques.md` et `problemes_critiques_v1.1.md`).

## 1. Droit d'auteur, provenance en cache et colophon

1. **Source primaire obligatoirement en cache local (`tools/.cache/`) et publiée au plus tard en 1930** :
   - Chaque poème doit pointer vers une URL `source` primaire **réellement présente dans le cache local** (aucun lien rouge Wikisource, aucune page `Autor:` sans le texte du poème, aucun article secondaire Wikipedia, aucun texte saisi de mémoire sans témoin numérique en cache).
   - L'appartenance au domaine public avant 1931 doit être établie par la source primaire en cache (`sourceYear <= 1930` ou première publication `year <= 1930` attestée sur la page source). Tout texte publié pour la première fois après 1930 (ex. F. Glinka *Две дороги* [1949], Pessoa posthumes [1932–1946], Smart *Jubilate Agno* [1939], inédits post-1930 de Tsvetaïeva ou Owen) est exclu.
2. **Colophon (`collection`, `year`) attesté sur pièce uniquement** :
   - Les champs `collection` et `year` affichés sous le poème ne sont renseignés **que sur pièce**, jamais de mémoire. Deux pièces sont admises :
     1. la source primaire en cache (en-tête `#textdaten` / notice bibliographique de la page Wikisource, page de titre ou table du volume Gutenberg / Archive.org en cache) ;
     2. depuis le 2026-12-23, une **page de référence nommée** (article ou bibliographie Wikipédia, en-tête Wikisource d'une autre édition, Wikidata, bibliothèque nationale), dont l'extrait est conservé dans `tools/corpus/<lang>/witnesses/years/` et cité mot pour mot dans `tools/corpus/<lang>/years.json`. `tools/apply_years.py` refuse toute entrée dont la citation ne figure pas dans le fichier conservé ou ne contient pas l'année.
   - `year` est l'année de **première parution** (`kind: published`). Quand le poème n'a été imprimé que longtemps après la mort de l'auteur (manuscrits médiévaux et de la Renaissance) et que la référence donne une date de composition, c'est celle-ci qui est affichée (`kind: written`).
   - Faute de pièce (romances et ballades anonymes, date donnée seulement par une fourchette), `year` reste `null` ; le champ technique `sourceYear` (`<= 1930`) atteste alors l'édition source en cache pour le validateur.
   - `tools/apply_years.py <lang>` se lance **après** la chaîne et le calendrier (il ne déplace aucun poème) ; `tools/apply_years.py all --check` doit sortir sans erreur avant toute publication.
3. **Auteur mort au plus tard en 1945 (`authorDeath <= 1945`) dans les six langues** :
   - Plafond uniforme couvrant les régimes à 70 ans *p.m.a.*, 80 ans *p.m.a.* (Espagne, Colombie) et la prorogation russe (+4 ans).
   - Exclusions maintenues : auteurs français *Morts pour la France* en 1939–1945 (+30 ans : Max Jacob, Desnos, Saint-Pol-Roux, Fondane) et auteurs soviétiques réprimés réhabilités à titre posthume (art. 1281 du Code civil russe : Goumilev, Mandelstam, Kliouïev, Harms, Vvedenski, Narbout, Kornilov, Vassiliev).
4. **Œuvres écrites originellement dans la langue du corpus** :
   - Aucune traduction ni imitation directe d'un poème étranger (exclusion du sonnet de Sainte-Beuve *Imité de Wordsworth*, de *A Cigarra e a Formiga* de João de Deus d'après La Fontaine, etc.). Les recréations canoniques autonomes (fables de La Fontaine et de Krylov, *La Loreley* d'Apollinaire dans *Alcools*, *Exegi monumentum* chez Derjavine/Pouchkine) sont admises.

## 2. Collation mécanique obligatoire (zéro reconstruction de mémoire)

- **Interdiction absolue** de reconstruire, compléter après un saut de page, abréger, expurger ou réécrire un poème de mémoire, ou d'appliquer une conjecture non vérifiée sur une édition imprimée.
- `tools/collate_corpus.py` (appelé par `tools/validate_corpus.py`) est un contrôle **grossier** de chaque poème contre son fichier source en cache :
  1. présence effective de la source en cache ;
  2. chaque vers du poème a un vers ressemblant dans la source (ressemblance d'au moins 72 % après pliage orthographique) : cela écarte un vers inventé ou une mauvaise source, **pas un mot remplacé dans un vers** ;
  3. quatre vers ou plus de la source sautés entre deux vers alignés sont signalés ; **les bornes (avant le premier vers, après le dernier) ne sont pas contrôlées ici**.
- `tools/collate_strict.py` produit le **rapport strict**, à relire par un humain avant toute publication : mots qui diffèrent de la source au-delà de la graphie, vers sans équivalent, vers de la source sautés, vers présents dans la source au-dessus du premier ou au-dessous du dernier. Sur défauts plantés (`--selftest`, 22 décembre 2026), il détecte les mots remplacés à 100 % près d'un cas, une dernière strophe ôtée dans 56 à 72 % des cas et un dernier vers ôté dans 79 à 91 % des cas, selon la langue. Il signale aussi les modernisations et émendations voulues : ce n'est pas un verrou de build.
- Toute émendation voulue contre la source (coquille de l'édition) s'appuie sur un second témoin sur pièce, nommé dans la chaîne et dans le `SOURCES.md` de la langue.

## 3. Graphie, Moyen Âge et lisibilité

1. **Moyen Âge (zéro modernisation écrite par le modèle)** :
   - Aucun texte médiéval (Charles d'Orléans, François Villon, Christine de Pizan, cantigas galaïco-portugaises, *Romancero viejo*) ne doit être « modernisé » à la main par un modèle.
   - Utiliser exclusivement **le texte exact d'une édition du domaine public en cache** (édition classique lisible respectant le mètre et les rimes d'origine — `estoye`, `auroye`, `faisoit/doit`, `Lez un brasier`, `n'a point de moquerie` — ou édition modernisée publiée dans le domaine public et mise en cache).
   - En portugais, 4 à 5 *cantigas* médiévales limpides (D. Dinis, Martim Codax, Airas Nunes / Nuno Fernandes Torneol) sont retenues d'après une édition primaire en cache.
2. **Époque moderne (XVIe–XXe s.)** :
   - **Français** : orthographe moderne standard tout en conservant strictement les graphies exigées par le mètre ou la rime (`encor`, `suppli'`/`supply`, `je le tien`, `meurs/fraîcheurs`).
   - **Anglais** : orthographe britannique des éditions sources conservée pour les poètes britanniques/irlandais (**ne jamais appliquer de table `gray → grey`** à des poètes britanniques qui écrivaient `gray` : Tennyson, Shelley, Browning, Hardy, Henley) ; écossais de Burns conservé (`beld`, `snaw`) ; retrait commun d'impression supprimé uniformément sur tout le poème pour éviter que seul le 1er vers soit collé à la marge. (Pour Wilfred Owen et Emily Dickinson, le texte suit fidèlement les éditions pré-1931 du domaine public : 1920 pour Owen, 1890–1896 pour Dickinson.)
   - **Allemand** : orthographe normalisée cohérente (y compris Claudius *Rheinweinlied* et contractions modernes `ins`/`aufs`/`ans`/`durchs`), en préservant strictement le compte syllabique baroque (`Traurt jetzt`, `Ei mein Perle`, `Mußt’ es`) et la grammaire (`aller Schweiß`).
   - **Espagnol** : orthographe moderne RAE, ponctuation `¿… ?` / `¡… !` appariée, apostrophes typographiques `’`.
   - **Portugais** : norme du pays de l'auteur (PT-PT vs PT-BR) tout en préservant les formes exigées par la rime ou voulues par l'auteur (Camões `giolhos` à la rime avec `olhos/molhos`, Mário de Andrade `giolhos`, Sá de Meneses `mi/ti`).
   - **Russe** : orthographe post-1918, restauration du **`ё` soumise à un contrôle mécanique de rime et d'accent métrique** (conservation obligatoire de `е` chaque fois que la rime classique ou le mètre l'exige : `раскаленной/вселенной`, `нейдет/секрет`, `звезда́м`, `звезда́ми`, `лего́к`, `издалека́`), ponctuation russe `«!..»` / `«?..»` et ponctuation moderne uniforme des dialogues chez Krylov.

## 4. Intégralité et longueur

- **Poèmes complets uniquement** : aucun extrait d'anthologie (coupes de Fiedler en allemand, partie I seule de *Chuva Oblíqua*, sonnet II seul d'Unamuno, section finale seule de Laurindo Rabelo, autograph de 8 vers cité dans un essai). Lorsqu'un choix d'épigrammes autonomes est réuni (Logau, Angelus Silesius), le titre l'annonce explicitement (*Neun Sinngedichte*, *Sieben Sprüche aus dem Cherubinischen Wandersmann*).
- **Plafond courant** : `6` à `84` vers ; liste blanche explicite jusqu'à `140` vers pour les sommets du canon, **plus une unique exception monumentale déclarée en espagnol** : les ***Coplas a la muerte de su padre* intégrales de Jorge Manrique (40 coplas, 480 vers)**.
