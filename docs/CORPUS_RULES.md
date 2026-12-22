# Reader's Poems — Charte éditoriale et technique du corpus (v1.1)

Ce document fixe les règles appliquées aux six anthologies de 365 poèmes (`fr`, `en`, `de`, `es`, `pt`, `ru`) à la suite de l'audit du 22 décembre 2026 (`problemes_critiques.md` et `docs/audit-2026-12-22/review_*.md`).

## 1. Droit d'auteur et périmètre légal

1. **Première publication au plus tard en 1930 (`year <= 1930`)** :
   - Le champ `year` désigne exclusivement **l'année de première publication imprimée** du poème (en revue ou en recueil), jamais une simple année de composition d'un texte resté inédit ou publié à titre posthume après 1930 (sont ainsi exclus les textes posthumes de Pessoa publiés en 1932–1946, *Jubilate Agno* de Smart publié en 1939, *Лебединый стан* et les inédits de Tsvetaïeva publiés après 1930, les brouillons posthumes de Nadson, etc.).
   - Pour les œuvres anonymes anciennes dont l'année d'impression première n'est pas pertinente, `year` peut être `null`.
2. **Auteur mort au plus tard en 1945 (`authorDeath <= 1945`) dans les six langues** :
   - Plafond uniforme couvrant les pays à 70 ans *post mortem auctoris*, les pays à 80 ans *p.m.a.* (Espagne, Colombie), et la prorogation russe de 4 ans (1941–1945).
   - **Exclusions légales particulières maintenues** :
     - *France* : auteurs déclarés **« Morts pour la France »** lors de la Seconde Guerre mondiale (+30 ans : Max Jacob, Robert Desnos, Saint-Pol-Roux, Benjamin Fondane). Les poètes morts pour la France en 1914–1918 (Péguy, Apollinaire) sont entrés dans le domaine public français en 2009–2013 et sont admis.
     - *Russie* : auteurs victimes des répressions soviétiques réhabilités à titre posthume (art. 1281 du Code civil russe : Goumilev, Mandelstam, Kliouïev, Harms, Vvedenski, Narbout, Kornilov, Vassiliev).
3. **Œuvres écrites originellement dans la langue du corpus** :
   - Aucune traduction ni adaptation directe d'un poème étranger (exclusion des traductions de Pétrarque par Wyatt/Surrey, d'Ambroise par Luther, d'Archiloque par Herder, de Tiedge par Joukovski, de Gautier par Gonçalves Crespo, de Catulle par Castillejo, ou des traductions en haut-allemand de poèmes alémaniques de Hebel). Les fables classiques librement recréées (La Fontaine, Krylov) et les imitations libres pleinement naturalisées (Horace *Exegi monumentum* chez Derjavine/Pouchkine) restent admises.

## 2. Sources autorisées et sources bannies

- **Sources bannies** :
  - `poetrydb.org` (agrégateur non relu comportant de nombreuses coquilles et coupures).
  - *Die zehnte Muse* de Maximilian Bern (anthologie de cabaret de 1904 réécrivant, abrégeant et retitrant les poètes anciens).
  - Les recueils scolaires d'extraits abrégés présentés sans mention de coupure.
  - Les transcriptions diplomatiques brutes de fac-similés des XVIe–XVIIe siècles non relues (`ſ` lu `f`, `u/v` et `i/j` confondus, virgules obliques `/`, colophons et mélodies mêlés aux vers).
- **Principe** : privilégier par auteur une édition de référence propre, complète et à graphie modernisée, avec nettoyage intégral du paratexte (dédicaces, épigraphes, dates/lieux de bas de page, numéros de vers, notes d'éditeur, titres répétés, balisage wiki ou Gutenberg) et reconstitution fidèle des strophes par-delà les sauts de page des numérisations.

## 3. Graphie et lisibilité

1. **Graphie modernisée partout** :
   - **Français** : orthographe moderne standard (dissociation `i/j` et `u/v`, accents modernes, apostrophes typographiques `’`, guillemets `« … »`, tirets cadratins `—`, points de suspension `…`), tout en respectant strictement les graphies commandées par la métrique ou la rime (`encor`, `avecque`, `jusques`, *Aliscams* chez Toulet).
   - **Anglais** : orthographe modernisée pour les textes antérieurs à 1700 (élisions métriques et langue écossaise de Burns conservées), norme britannique pour les poètes britanniques/irlandais et américaine pour les poètes américains, tirets `—`, apostrophes `’`. (Pour Emily Dickinson et Wilfred Owen, seules les éditions publiées avant 1931 sont dans le domaine public mondial : ce fait est indiqué explicitement dans `SOURCES.md`.)
   - **Allemand** : orthographe allemande normalisée lisible (`ß` cohérent hors auteurs suisses écrivant en `ss`, suppression de `vnd`/`jhr`/`Grawen`).
   - **Espagnol** : orthographe moderne de la RAE (retrait des accents d'avant 1959 sur `a`, `o`, `e`, `u`, `fue`, `fui`, `vio`, `dio`, `ti` ; ponctuation ouvrante `¿` et `¡` appariée ; tirets de dialogue `—`).
   - **Portugais** : orthographe modernisée selon la norme du pays du poète (norme européenne pour les poètes portugais et africains lusophones, norme brésilienne pour les poètes brésiliens).
   - **Russe** : orthographe moderne d'après 1918, lettre **`ё` rétablie partout après vérification lexicale** (`все` vs `всё` contrôlé en contexte), retrait des accents toniques pédagogiques parasites, guillemets `«…»`, tirets `—` et points de suspension `…`.
2. **Textes médiévaux ou dialectaux opaques** :
   - Sont écartés les textes illisibles sans appareil philologique ou traduction interlinéaire (ancien français du XIIIe siècle de Rutebeuf, moyen-haut-allemand de Walther/Neidhart/Kürenberg, dialectes alémanique et bas-allemand, castillan médiéval non modernisé de Berceo/Hita, cantigas galaïco-portugaises opaques). Les rondeaux/ballades limpides de Charles d'Orléans et François Villon ou du *Romancero viejo* sont retenus dans une graphie lisible et cohérente.

## 4. Intégralité, longueur et contenu

1. **Poèmes complets uniquement** : aucun extrait ni poème tronqué. Quelques courts poèmes en prose canoniques (Baudelaire, Rimbaud, Aloysius Bertrand) sont admis (`"prose": true`).
2. **Longueur adaptée à la lecture quotidienne** :
   - Cible courante : **6 à 84 vers**.
   - Exceptions explicites (**jusqu'à 140 vers**, liste blanche contrôlée par `tools/validate_corpus.py`) réservées aux chefs-d'œuvre absolus du canon (ex. *Elegy Written in a Country Churchyard* de Gray, *Le Bateau ivre*, *Booz endormi*, *La Mort du Loup*, *Le Cor*, *Romance sonámbulo*, *Бородино*).
3. **Ligne éditoriale sur les contenus sensibles** :
   - Retrait de toutes les pièces obscènes, scatologiques, antisémites, xénophobes ou racistes signalées à retirer dans l'audit (Bocage/Gregório scatologiques, Fontane *Cohn*, Malherbe *Sur la mort de son fils*, Banville *Ballade des célébrités*, Berceo *Eya velar*, Soloviov *Панмонголизм*, *Boda negra*, *Preciosa y el aire*, Cullen *Incident*, Mühsam *Mensch sein*, etc.).
   - Maintien assumé des classiques centraux du canon comportant un mot dur d'époque (ex. Verlaine, *Art poétique* ou *Langueur*).

## 5. Calendrier et alternance

1. **Calendrier en deux temps** :
   - **Ancrages fixes et saisonniers** : dates universelles ou culturelles posées à la main (1er janvier, 14 février, printemps/Pâques, Toussaint / 2 novembre, 11 novembre, 24–25 décembre, 31 décembre, anniversaires littéraires majeurs).
   - **Saisons** : accord saisonnier boréal obligatoire pour tout poème nommant un mois ou une saison en `fr`, `en`, `de` et `ru` ; neutralité saisonnière sur les fêtes fixes et absence de contre-emploi calendaire en `es` et `pt` (lus dans les deux hémisphères).
2. **Alternance stricte vérifiée sur la forme réelle** :
   - Étiquettes `era` (période historique du poème, et non étiquette figée par auteur) et `style` (forme réelle : un sonnet a 14 vers en strophes de sonnet, `vers_libre` n'est jamais posé sur des vers réguliers rimés).
   - **Zéro répétition adjacente** d'auteur, d'époque (`era`) ou de forme (`style`) d'un jour au lendemain, y compris entre le 31 décembre et le 1er janvier.
