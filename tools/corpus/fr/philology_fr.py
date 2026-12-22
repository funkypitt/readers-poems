#!/usr/bin/env python3
"""
Typographic normalisation, hand-modernised texts and patches for the 365-poem French anthology
(Reader's Poems).

What this file really does (state of 22 December 2026, after the third audit):
- CURATED_TEXTS holds whole texts that are NOT extracted mechanically. Most are pre-1700 poems whose
  cached source is in old spelling: the modern spelling (and part of the punctuation) was written by hand
  from that source, word for word. Two medieval pieces (Charles d'Orléans, from the archive.org OCR) and
  Malherbe's « Beauté, mon cher souci » were cut out of the cached source by a script.
- TEXT_PATCHES holds targeted replacements applied after extraction: stanza breaks, typography, misprints
  of the transcription, and a few readings taken from a second witness.
- Rule: a WORD may differ from the cached source only when a second public-domain witness held in the
  cache prints it; those cases are listed, with the proving quote, in witnesses_fr.py (checked at build
  time) and in SOURCES.md. Spelling modernisation of pre-1700 texts is not a change of word.
  Punctuation and layout patches have no second witness; SOURCES.md says so.
- tools/collate_corpus.py only checks that each line resembles a line of the source; the word-level
  comparison is the strict collation report, to be re-read by a human before each release.
"""

import re

# ---------------------------------------------------------------------------
# 1. Collated modernised editions for pre-1700 poems & special multi-page poems
#    Key: (author, title)
# ---------------------------------------------------------------------------

CURATED_TEXTS: dict[tuple[str, str], str] = {
    # Exact verbatim public-domain texts for pre-1500 poems stored inside multi-poem cached books
    # (normalizing ONLY typography / Elzevirian u-v, i-j, long-s; ZERO lexical or metrical modernizations!)
    ("Charles d’Orléans", "Hiver, vous n’êtes qu’un vilain"): """\
Yver, vous n’estes qu’un villain,
Esté est plaisant et gentil,
En tesmoing de May et d’Avril
Qui l’acompaignent soir et main.

Esté revest champs, bois et fleurs,
De sa livrée de verdure
Et de maintes autres couleurs,
Par l’ordonnance de Nature.

Mais vous, Yver, trop estes plain
De neige, vent, pluye et grezil ;
On vous deust bannir en exil.
Sans point flater, je parle plain,
Yver, vous n’estes qu’un villain.""",

    # Charles d'Orléans, Rondeau CX — d'Héricault (Flammarion), p. 138-139. Lines cut mechanically out of the
    # cached archive.org OCR (posiescomplt00charuoft), margin specks removed; same wording on the fr.wikisource
    # scan page « Page:Charles d Orléans - Poésies complètes, Flammarion, 1915.djvu/418 » and /419 (cached).
    # The 4 + 4 + 5 division is the one this edition prints for its rondeaux (the OCR lost the blank lines here).
    ("Charles d’Orléans", "Allez-vous-en, allez, allez"): """\
Alez vous en, alez, alez,
Soussy, Soing et Merencolie,
Me cuidez vous toute ma vie
Gouverner, comme fait avez?

Je vous prometz que non ferez,
Raison aura sur vous maistrie.
Alez vous en, alez, alez,
Soussy, Soing et Merencolie.

Se jamais plus vous retournez
Avecques vostre compaignie,
Je pri à Dieu qu’il vous maudie,
Et ce par qui vous revendrez.
Alez vous en, alez, alez.""",

    # François Villon — exact Auguste Longnon edition (Œuvres complètes, Alphonse Lemerre, 1892, p. 120–121)
    ("François Villon", "Ballade des pendus (« Frères humains qui après nous vivez »)"): """\
Frères humains, qui après nous vivez,
N’ayez les cuers contre nous endurcis,
Car, se pitié de nous povres avez,
Dieu en aura plus tost de vous mercis.
Vous nous voiez cy atachez cinq, six :
Quant de la chair, que trop avons nourrie,
Elle est pieça devorée et pourrie,
Et nous, les os, devenons cendre et pouldre.
De nostre mal personne ne s’en rie,
Mais priez Dieu que tous nous vueille absouldre !

Se frères vous clamons, pas n’en devez
Avoir desdaing, quoy que fusmes occis
Par justice. Toutesfois, vous sçavez
Que tous hommes n’ont pas bon sens assis ;
Excusez nous — puis que sommes transsis —
Envers le filz de la Vierge Marie,
Que sa grâce ne soit pour nous tarie,
Nous preservant de l’infernale fouldre.
Nous sommes mors, ame ne nous harie ;
Mais priez Dieu que tous nous vueille absouldre !

La pluye nous a buez et lavez,
Et le soleil desechez et noircis ;
Pies, corbeaulx, nous ont les yeux cavez,
Et arraché la barbe et les sourcilz.
Jamais, nul temps, nous ne sommes assis ;
Puis çà, puis là, comme le vent varie,
À son plaisir sans cesser nous charie,
Plus becquetez d’oiseaulx que dez à couldre.
Ne soiez donc de nostre confrairie,
Mais priez Dieu que tous nous vueille absouldre !

Prince Jhesus, qui sur tous a maistrie,
Garde qu’Enfer n’ait de nous seigneurie :
À luy n’ayons que faire ne que souldre.
Hommes, icy n’a point de moquerie,
Mais priez Dieu que tous nous vueille absouldre !""",

    # François Villon — exact Pierre Jannet edition (Le Grand Testament, Alphonse Lemerre, 1876)
    ("François Villon", "Ballade des dames du temps jadis"): """\
Dictes-moy où, n’en quel pays,
Est Flora, la belle Romaine ;
Archipiada, ne Thaïs,
Qui fut sa cousine germaine ;
Echo, parlant quand bruyt on maine
Dessus rivière ou sus estan,
Qui beauté eut trop plus qu’humaine ?
Mais où sont les neiges d’antan !

Où est la très sage Heloïs,
Pour qui fut chastré et puis moyne
Pierre Esbaillart à Sainct-Denys ?
Pour son amour eut cest essoyne.
Semblablement, où est la royne
Qui commanda que Buridan
Fust jetté en ung sac en Seine ?
Mais où sont les neiges d’antan !

La royne Blanche comme ung lys,
Qui chantoit à voix de sereine ;
Berthe au grand pied, Bietris, Allys ;
Harembourges, qui tint le Mayne,
Et Jehanne, la bonne Lorraine,
Qu’Anglois bruslèrent à Rouen ;
Où sont-ilz, Vierge souveraine ?…
Mais où sont les neiges d’antan !

Prince, n’enquerez de sepmaine
Où elles sont, ne de cest an,
Qu’à ce refrain ne vous remaine :
Mais où sont les neiges d’antan !""",

    ("François Villon", "Ballade pour prier Notre-Dame"): """\
Dame du ciel, regente terrienne,
Emperière des infernaulx palux,
Recevez-moy, vostre humble chrestienne,
Que comprinse soye entre voz esleuz,
Ce non obstant qu’oncques rien ne valuz.
Les biens de vous, ma dame et ma maistresse,
Sont trop plus grans que ne suis pecheresse,
Sans lesquelz biens ame ne peult merir
N’avoir les cieulx, je n’en suis jengleresse.
En ceste foy je vueil vivre et mourir.

À vostre Filz dictes que je suis sienne ;
Que de luy soyent mes pechez aboluz :
Pardonnés moi comme à l’Egyptienne,
Ou comme il feit au clerc Theophilus,
Lequel par vous fut quitte et absoluz,
Combien qu’il eust au diable faict promesse.
Preservez-moy, que je ne face cesse ;
Vierge, pourtant, me vouilliés impartir
Le sacrement qu’on celebre à la messe.
En ceste foy je vueil vivre et mourir.

Femme je suis povrette et ancienne,
Ne riens ne sçay ; oncques lettre ne leuz ;
Au monstier voy dont suis parroissienne
Paradis painct, où sont harpes et luz,
Et ung enfer où damnez sont boulluz :
L’ung me faict paour, l’autre joye et liesse.
La joye avoir fais-moy, haulte Deesse,
À qui pecheurs doivent tous recourir,
Comblez de foy, sans faincte ne paresse.
En ceste foy je vueil vivre et mourir.

Vous portastes, Vierge, digne princesse,
Jesus regnant, qui n’a ne fin ne cesse.
Le Tout-Puissant, prenant nostre foiblesse,
Laissa les cieulx et nous vint secourir ;
Offrist à mort sa très clère jeunesse ;
Nostre Seigneur tel est, tel le confesse.
En ceste foy je vueil vivre et mourir.""",

    # Clément Marot — modernised consistently across all 3 poems while preserving rhymes
    ("Clément Marot", "Ballade de Frère Lubin"): """\
Pour courir en poste à la ville
Vingt fois, cent fois, ne sais combien,
Pour faire quelque chose vile,
Frère Lubin le fera bien ;
Mais d’avoir honnête entretien
Ou mener vie salutaire,
C’est à faire à un bon chrétien :
Frère Lubin ne le peut faire.

Pour mettre, comme un homme habile,
Le bien d’autrui avec le sien,
Et vous laisser sans croix ni pile,
Frère Lubin le fera bien ;
On a beau dire : « Je le tien »,
Et le presser de satisfaire,
Jamais ne vous en rendra rien :
Frère Lubin ne le peut faire.

Pour débaucher par un doux style
Quelque fille de bon maintien,
Point ne faut de vieille subtile,
Frère Lubin le fera bien.
Il prêche en bon théologien ;
Mais pour boire de belle eau claire,
Faites-la boire à votre chien :
Frère Lubin ne le peut faire.

Pour faire plus tôt mal que bien,
Frère Lubin le fera bien ;
Et si c’est quelque bonne affaire,
Frère Lubin ne le peut faire.""",

    # Maurice Scève — 2 canonical dizains of Délie (1544)
    ("Maurice Scève", "Délie, I (« L’Œil trop ardent en mes jeunes erreurs »)"): """\
L’Œil trop ardent en mes jeunes erreurs
Girouettait, mal caut, à l’impourvue :
Voici — ô peur d’agréables terreurs ! —
Mon basilisque avec sa poignant’ vue
Perçant corps, cœur et raison dépourvue,
Vint pénétrer en l’âme de mon âme.
Grand fut le coup, qui sans tranchante lame
Fait que, vivant le corps, l’esprit dévie,
Piteuse hostie au conspect de toi, Dame,
Constituée idole de ma vie.""",

    ("Maurice Scève", "Délie, XXIV (« Quand l’œil aux champs est d’éclairs ébloui »)"): """\
Quand l’œil aux champs est d’éclairs ébloui,
Lui semble nuit quelque part qu’il regarde ;
Puis peu à peu de clarté réjoui,
Des soudains feux du ciel se contregarde.
Mais moi, conduit dessous la sauvegarde
De cette tienne et unique lumière,
Qui m’offusqua ma liesse première
Par tes doux rais aiguëment suivis,
Ne me perds plus en vue coutumière,
Car seulement pour t’adorer je vis.""",

    # Pernette du Guillet — Rymes (1545)
    ("Pernette du Guillet", "La nuit était pour moi si très obscure"): """\
La nuit était pour moi si très obscure
Que terre et ciel elle m’obscurcissait,
Tant qu’à midi de discerner figure
N’avais pouvoir, qui fort me marrissait ;
Mais quand je vis que l’aube apparaissait
En couleurs mille et diverse et sereine,
Je me trouvai de liesse si pleine,
Voyant déjà la clarté à la ronde,
Que commençai louer à voix hautaine
Celui qui fit pour moi ce jour au monde.""",

    # Louise Labé — 6 sonnets (1555), modernised consistently
    ("Louise Labé", "Je vis, je meurs ; je me brûle et me noie"): """\
Je vis, je meurs ; je me brûle et me noie ;
J’ai chaud extrême en endurant froidure ;
La vie m’est et trop molle et trop dure ;
J’ai grands ennuis entremêlés de joie.

Tout à un coup je ris et je larmoie,
Et en plaisir maint grief tourment j’endure ;
Mon bien s’en va, et à jamais il dure ;
Tout en un coup je sèche et je verdoie.

Ainsi Amour inconstamment me mène ;
Et, quand je pense avoir plus de douleur,
Sans y penser je me trouve hors de peine.

Puis, quand je crois ma joie être certaine,
Et être au haut de mon désiré heur,
Il me remet en mon premier malheur.""",

    ("Louise Labé", "Tant que mes yeux pourront larmes épandre"): """\
Tant que mes yeux pourront larmes épandre
À l’heur passé avec toi regretter,
Et qu’aux sanglots et soupirs résister
Pourra ma voix, et un peu faire entendre ;

Tant que ma main pourra les cordes tendre
Du mignard luth, pour tes grâces chanter ;
Tant que l’esprit se voudra contenter
De ne vouloir rien fors que toi comprendre,

Je ne souhaite encore point mourir.
Mais quand mes yeux je sentirai tarir,
Ma voix cassée, et ma main impuissante,

Et mon esprit en ce mortel séjour
Ne pouvant plus montrer signe d’amante,
Pri’rai la Mort noircir mon plus clair jour.""",

    ("Louise Labé", "Baise m’encor, rebaise-moi et baise"): """\
Baise m’encor, rebaise-moi et baise ;
Donne-m’en un de tes plus savoureux,
Donne-m’en un de tes plus amoureux :
Je t’en rendrai quatre plus chauds que braise.

Las, te plains-tu ? Çà, que ce mal j’apaise,
En t’en donnant dix autres doucereux.
Ainsi, mêlant nos baisers tant heureux,
Jouissons-nous l’un de l’autre à notre aise.

Lors double vie à chacun en suivra ;
Chacun en soi et son ami vivra.
Permets, m’amour, penser quelque folie :

Toujours suis mal, vivant discrètement,
Et ne me puis donner contentement,
Si hors de moi ne fais quelque saillie.""",

    ("Louise Labé", "Ô beaux yeux bruns, ô regards détournés"): """\
Ô beaux yeux bruns, ô regards détournés,
Ô chauds soupirs, ô larmes épandues,
Ô noires nuits vainement attendues,
Ô jours luisants vainement retournés !

Ô tristes plaints, ô désirs obstinés,
Ô temps perdu, ô peines dépendues,
Ô mille morts en mille rets tendues,
Ô pires maux contre moi destinés !

Ô ris, ô front, cheveux, bras, mains et doigts !
Ô luth plaintif, viole, archet et voix !
Tant de flambeaux pour ardre une femelle !

De toi me plains, que tant de feux portant,
En tant d’endroits d’iceux mon cœur tâtant,
N’en est sur toi volé quelque étincelle.""",

    ("Louise Labé", "Claire Vénus, qui erres par les cieux"): """\
Claire Vénus, qui erres par les cieux,
Entends ma voix qui en plaints chantera,
Tant que ta face au haut du ciel luira,
Son long travail et souci ennuyeux.

Mon œil veillant s’attendrira bien mieux,
Et plus de pleurs te voyant jettera ;
Mieux mon lit mol de larmes baignera,
De ses travaux voyant témoins tes yeux.

Donc des humains sont les lassés esprits
De doux repos et de sommeil épris.
J’endure mal tant que le soleil luit ;

Et quand je suis quasi toute cassée,
Et que me suis mise en mon lit lassée,
Crier me faut mon mal toute la nuit.""",

    ("Louise Labé", "Ne reprenez, Dames, si j’ai aimé"): """\
Ne reprenez, Dames, si j’ai aimé,
Si j’ai senti mille torches ardentes,
Mille travaux, mille douleurs mordantes,
Si en pleurant j’ai mon temps consumé,

Las ! que mon nom n’en soit par vous blâmé.
Si j’ai failli, les peines sont présentes ;
N’aigrissez point leurs pointes violentes ;
Mais estimez qu’Amour, à point nommé,

Sans votre ardeur d’un Vulcain excuser,
Sans la beauté d’Adonis accuser,
Pourra, s’il veut, plus vous rendre amoureuses,

En ayant moins que moi d’occasion,
Et plus d’étrange et forte passion.
Et gardez-vous d’être plus malheureuses !""",

    # Joachim du Bellay — 11 masterpieces modernised consistently
    ("Joachim du Bellay", "Si notre vie est moins qu’une journée"): """\
Si notre vie est moins qu’une journée
En l’éternel, si l’an qui fait le tour
Chasse nos jours sans espoir de retour,
Si périssable est toute chose née,

Que songes-tu, mon âme emprisonnée ?
Pourquoi te plaît l’obscur de notre jour,
Si pour voler en un plus clair séjour
Tu as au dos l’aile bien empennée ?

Là est le bien que tout esprit désire,
Là le repos où tout le monde aspire,
Là est l’amour, là le plaisir encore.

Là, ô mon âme au plus haut ciel guidée !
Tu y pourras reconnaître l’Idée
De la beauté qu’en ce monde j’adore.""",

    ("Joachim du Bellay", "Heureux qui, comme Ulysse, a fait un beau voyage"): """\
Heureux qui, comme Ulysse, a fait un beau voyage,
Ou comme cestui-là qui conquit la toison,
Et puis est retourné, plein d’usage et raison,
Vivre entre ses parents le reste de son âge !

Quand reverrai-je, hélas ! de mon petit village
Fumer la cheminée, et en quelle saison
Reverrai-je le clos de ma pauvre maison,
Qui m’est une province, et beaucoup davantage ?

Plus me plaît le séjour qu’ont bâti mes aïeux,
Que des palais romains le front audacieux,
Plus que le marbre dur me plaît l’ardoise fine :

Plus mon Loire gaulois, que le Tibre latin,
Plus mon petit Liré, que le mont Palatin,
Et plus que l’air marin la douceur angevine.""",

    ("Joachim du Bellay", "France, mère des arts, des armes et des lois"): """\
France, mère des arts, des armes et des lois,
Tu m’as nourri longtemps du lait de ta mamelle :
Ores, comme un agneau qui sa nourrice appelle,
Je remplis de ton nom les antres et les bois.

Si tu m’as pour enfant avoué quelquefois,
Que ne me réponds-tu maintenant, ô cruelle ?
France, France, réponds à ma triste querelle !
Mais nul, sinon Écho, ne répond à ma voix.

Entre les loups cruels j’erre parmi la plaine,
Je sens venir l’hiver, de qui la froide haleine
D’une tremblante horreur fait hérisser ma peau.

Las ! tes autres agneaux n’ont faute de pâture,
Ils ne craignent le loup, le vent ni la froidure :
Si ne suis-je pourtant le pire du troupeau.""",

    ("Joachim du Bellay", "Las, où est maintenant ce mépris de Fortune ?"): """\
Las ! où est maintenant ce mépris de Fortune ?
Où est ce cœur vainqueur de toute adversité,
Cet honnête désir de l’immortalité,
Et cette honnête flamme au peuple non commune ?

Où sont ces doux plaisirs, qu’au soir sous la nuit brune
Les Muses me donnaient, alors qu’en liberté,
Dessus le vert tapis d’un rivage écarté,
Je les menais danser aux rayons de la lune ?

Maintenant la Fortune est maîtresse de moi,
Et mon cœur, qui soulait être maître de soi,
Est serf de mille maux et regrets qui m’ennuient.

De la postérité je n’ai plus de souci,
Cette divine ardeur, je ne l’ai plus aussi,
Et les Muses de moi, comme étranges, s’enfuient.""",

    ("Joachim du Bellay", "Je ne veux point fouiller au sein de la nature"): """\
Je ne veux point fouiller au sein de la nature,
Je ne veux point chercher l’esprit de l’univers,
Je ne veux point sonder les abîmes couverts,
Ni desseigner du ciel la belle architecture.

Je ne peins mes tableaux de si riche peinture,
Et si hauts arguments ne recherche à mes vers ;
Mais suivant de ce lieu les accidents divers,
Soit de bien, soit de mal, j’écris à l’aventure.

Je me plains à mes vers, si j’ai quelque regret ;
Je me ris avec eux, je leur dis mon secret,
Comme étant de mon cœur les plus sûrs secrétaires.

Aussi ne veux-je tant les peigner et friser,
Et de plus braves noms ne les veux déguiser
Que de papiers journaux ou bien de commentaires.""",

    ("Joachim du Bellay", "Maintenant je pardonne à la douce fureur"): """\
Maintenant je pardonne à la douce fureur
Qui m’a fait consumer le meilleur de mon âge,
Sans tirer autre fruit de mon ingrat ouvrage
Que le vain passe-temps d’une si longue erreur.

Maintenant je pardonne à ce plaisant labeur,
Puisque seul il endort le souci qui m’outrage,
Et puisque seul il fait qu’au milieu de l’orage,
Ainsi qu’auparavant, je ne tremble de peur.

Si les vers ont été l’abus de ma jeunesse,
Les vers seront aussi l’appui de ma vieillesse ;
S’ils furent ma folie, ils seront ma raison,

S’ils furent ma blessure, ils seront mon Achille,
S’ils furent mon venin, le scorpion utile
Qui sera de mon mal la seule guérison.""",

    ("Joachim du Bellay", "Marcher d’un grave pas et d’un grave sourci"): """\
Marcher d’un grave pas et d’un grave sourci,
Et d’un grave souris à chacun faire fête,
Balancer tous ses mots, répondre de la tête,
Avec un Messer non, ou bien un Messer si ;

Entremêler souvent un petit Et cosi,
Et d’un Son servitor’ contrefaire l’honnête,
Et, comme si l’on eût sa part en la conquête,
Discourir sur Florence, et sur Naples aussi ;

Seigneuriser chacun d’un baisement de main,
Et, suivant la façon du courtisan romain,
Cacher sa pauvreté d’une brave apparence :

Voilà de cette Cour la plus grande vertu,
Dont souvent, mal monté, malsain et mal vêtu,
Sans barbe et sans argent on s’en retourne en France.""",

    ("Joachim du Bellay", "Ô qu’heureux est celui qui peut passer son âge"): """\
Ô qu’heureux est celui qui peut passer son âge
Entre pareils à soi, et qui, sans fiction,
Sans crainte, sans envie et sans ambition,
Règne paisiblement en son pauvre ménage !

Le misérable soin d’acquérir davantage
Ne tyrannise point sa libre affection,
Et son plus grand désir, désir sans passion,
Ne s’étend plus avant que son propre héritage.

Il ne s’empêche point des affaires d’autrui,
Son principal espoir ne dépend que de lui,
Il est sa cour, son roi, sa faveur et son maître.

Il ne mange son bien en pays étranger,
Il ne met pour autrui sa personne en danger,
Et plus riche qu’il est ne voudrait jamais être.""",

    ("Joachim du Bellay", "Nouveau venu, qui cherches Rome en Rome"): """\
Nouveau venu, qui cherches Rome en Rome
Et rien de Rome en Rome n’aperçois,
Ces vieux palais, ces vieux arcs que tu vois,
Et ces vieux murs, c’est ce que Rome on nomme.

Vois quel orgueil, quelle ruine, et comme
Celle qui mit le monde sous ses lois,
Pour dompter tout, se dompta quelquefois,
Et devint proie au temps, qui tout consomme.

Rome de Rome est le seul monument,
Et Rome Rome a vaincu seulement.
Le Tibre seul, qui vers la mer s’enfuit,

Reste de Rome. Ô mondaine inconstance !
Ce qui est ferme, est par le temps détruit,
Et ce qui fuit, au temps fait résistance.""",

    ("Joachim du Bellay", "Telle que dans son char la Bérécynthienne"): """\
Telle que dans son char la Bérécynthienne,
Couronnée de tours, et joyeuse d’avoir
Enfanté tant de Dieux, telle se faisait voir
En ses jours plus heureux cette ville ancienne :

Cette ville qui fut plus que la Phrygienne
Foisonnante en enfants, et de qui le pouvoir
Fut le pouvoir du monde, et ne se peut revoir
Pareille à sa grandeur, autre sinon la sienne.

Rome seule pouvait à Rome ressembler,
Rome seule pouvait Rome faire trembler :
Aussi n’avait permis l’ordonnance fatale

Qu’autre pouvoir humain, tant fût audacieux,
Se vantât d’égaler celle qui fit égale
Sa puissance à la terre et son courage aux cieux.""",

    ("Joachim du Bellay", "D’un vanneur de blé, aux vents"): """\
À vous, troupe légère,
Qui d’aile passagère
Par le monde volez,
Et d’un sifflant murmure
L’ombrageuse verdure
Doucement ébranlez,

J’offre ces violettes,
Ces lis et ces fleurettes,
Et ces roses ici,
Ces vermeillettes roses,
Tout fraîchement écloses,
Et ces œillets aussi.

De votre douce haleine
Éventez cette plaine,
Éventez ce séjour,
Cependant que j’ahanne
À mon blé, que je vanne
À la chaleur du jour.""",

    # Pierre de Ronsard — 12 masterpieces modernised consistently
    ("Pierre de Ronsard", "À Cassandre (« Mignonne, allons voir si la rose »)"): """\
Mignonne, allons voir si la rose
Qui ce matin avait déclose
Sa robe de pourpre au soleil,
A point perdu cette vêprée
Les plis de sa robe pourprée,
Et son teint au vôtre pareil.

Las ! voyez comme en peu d’espace,
Mignonne, elle a dessus la place
Las ! las ! ses beautés laissé choir !
Ô vraiment marâtre Nature,
Puisqu’une telle fleur ne dure
Que du matin jusques au soir !

Donc, si vous me croyez, mignonne,
Tandis que votre âge fleuronne
En sa plus verte nouveauté,
Cueillez, cueillez votre jeunesse :
Comme à cette fleur, la vieillesse
Fera ternir votre beauté.""",

    ("Pierre de Ronsard", "Quand vous serez bien vieille, au soir, à la chandelle"): """\
Quand vous serez bien vieille, au soir, à la chandelle,
Assise auprès du feu, dévidant et filant,
Direz, chantant mes vers, en vous émerveillant :
« Ronsard me célébrait du temps que j’étais belle ! »

Lors vous n’aurez servante oyant telle nouvelle,
Déjà sous le labeur à demi sommeillant,
Qui au bruit de mon nom ne s’aille réveillant,
Bénissant votre nom de louange immortelle.

Je serai sous la terre, et, fantôme sans os,
Par les ombres myrteux je prendrai mon repos ;
Vous serez au foyer une vieille accroupie,

Regrettant mon amour et votre fier dédain.
Vivez, si m’en croyez, n’attendez à demain :
Cueillez dès aujourd’hui les roses de la vie.""",

    ("Pierre de Ronsard", "Comme on voit sur la branche au mois de mai la rose"): """\
Comme on voit sur la branche au mois de mai la rose,
En sa belle jeunesse, en sa première fleur,
Rendre le ciel jaloux de sa vive couleur,
Quand l’Aube de ses pleurs au point du jour l’arrose :

La grâce dans sa feuille et l’amour se repose,
Embaumant les jardins et les arbres d’odeur ;
Mais, battue ou de pluie, ou d’excessive ardeur,
Languissante elle meurt, feuille à feuille déclose.

Ainsi en ta première et jeune nouveauté,
Quand la terre et le ciel honoraient ta beauté,
La Parque t’a tuée, et cendre tu reposes.

Pour obsèques reçois mes larmes et mes pleurs,
Ce vase plein de lait, ce panier plein de fleurs,
Afin que vif et mort ton corps ne soit que roses.""",

    ("Pierre de Ronsard", "Je vous envoie un bouquet que ma main"): """\
Je vous envoie un bouquet que ma main
Vient de trier de ces fleurs épanies ;
Qui ne les eût à ce vêpre cueillies,
Chutes à terre elles fussent demain.

Cela vous soit un exemple certain
Que vos beautés, bien qu’elles soient fleuries,
En peu de temps cherront toutes flétries,
Et, comme fleurs, périront tout soudain.

Le temps s’en va, le temps s’en va, ma Dame ;
Las ! le temps non, mais nous nous en allons,
Et tôt serons étendus sous la lame ;

Et des amours desquelles nous parlons,
Quand serons morts, n’en sera plus nouvelle :
Pour ce, aimez-moi, cependant qu’êtes belle.""",

    ("Pierre de Ronsard", "Marie, levez-vous, ma jeune paresseuse"): """\
Marie, levez-vous, ma jeune paresseuse :
Jà la gaie alouette au ciel a fredonné,
Et jà le rossignol doucement jargonné,
Dessus l’épine assis, sa complainte amoureuse.

Sus ! debout ! allons voir l’herbelette perleuse,
Et votre beau rosier de boutons couronné,
Et vos œillets mignons auxquels aviez donné
Hier au soir de l’eau d’une main si soigneuse.

Harsoir, en vous couchant, vous jurâtes vos yeux
D’être plus tôt que moi ce matin éveillée ;
Mais le dormir de l’aube, aux filles gracieux,

Vous tient d’un doux sommeil encor les yeux sillée.
Çà, çà, que je les baise, et votre beau tétin,
Cent fois, pour vous apprendre à vous lever matin.""",

    ("Pierre de Ronsard", "À la fontaine Bellerie (« Ô Fontaine Bellerie »)"): """\
Ô Fontaine Bellerie,
Belle fontaine chérie
De nos Nymphes, quand ton eau
Les cache au creux de ta source,
Fuyantes le Satyreau,
Qui les pourchasse à la course
Jusqu’au bord de ton ruisseau,

Tu es la Nymphe éternelle
De ma terre paternelle :
Pour ce, en ce pré verdelet,
Vois ton poète qui t’orne
D’un petit chevreau de lait,
À qui l’une et l’autre corne
Sortent du front nouvelet.

L’été je dors ou repose
Sur ton herbe, où je compose,
Caché sous tes saules verts,
Je ne sais quoi, qui ta gloire
Enverra par l’univers,
Commandant à la Mémoire
Que tu vives par mes vers.

L’ardeur de la Canicule
Le vert de tes bords ne brûle,
Tellement qu’en toutes parts
Ton ombre est épaisse et drue
Aux pasteurs venant des parcs,
Aux bœufs las de la charrue,
Et au bestial épars.

Iô ! tu seras sans cesse
Des fontaines la princesse,
Moi célébrant le conduit
Du rocher percé, qui darde
Avec un enroué bruit
L’eau de ta source jasarde
Qui trépillante se suit.""",

    ("Pierre de Ronsard", "À la forêt de Gastine"): """\
Couché sous tes ombrages verts,
Gastine, je te chante,
Autant que les Grecs par leurs vers
La forêt d’Érymanthe.

Car, malin, celer je ne puis
À la race future
De combien obligé je suis
À ta belle verdure :

Toi, qui sous l’abri de tes bois
Ravi d’esprit m’amuses ;
Toi, qui fais qu’à toutes les fois
Me répondent les Muses ;

Toi, par qui de ce méchant soin
Tout franc je me délivre,
Lorsqu’en toi je me perds bien loin,
Parlant avec un livre.

Tes bocages soient toujours pleins
D’amoureuses brigades,
De Satyres et de Sylvains,
La crainte des Naïades !

En toi habite désormais
Des Muses le collège,
Et ton bois ne sente jamais
La flamme sacrilège.""",

    ("Pierre de Ronsard", "Contre les bûcherons de la forêt de Gastine"): """\
Quiconque aura, premier, la main embesognée
À te couper, forêt, d’une dure cognée,
Qu’il puisse s’enfermer de son propre bâton,
Et sente en l’estomac la faim d’Érysichthon,
Qui coupa de Cérès le chêne vénérable,
Et qui, gourmand de tout, de tout insatiable,
Les bœufs et les moutons de sa mère engorgea,
Puis, pressé de la faim, soi-même se mangea :
Ainsi puisse engloutir ses rentes et sa terre,
Et se dévore après par les dents de la guerre !

Qu’il puisse, pour venger le sang de nos forêts,
Toujours nouveaux emprunts sur nouveaux intérêts
Devoir à l’usurier, et qu’enfin il consomme
Tout son bien à payer la principale somme !
Que toujours sans repos ne fasse en son cerveau
Que tramer pour néant quelque dessein nouveau,
Porté d’impatience et de fureur diverse,
Et de mauvais conseil qui les hommes renverse !

Écoute, bûcheron, arrête un peu le bras ;
Ce ne sont pas des bois que tu jettes à bas,
Ne vois-tu pas le sang lequel dégoutte à force
Des Nymphes qui vivaient dessous la dure écorce ?
Sacrilège meurtrier, si on pend un voleur
Pour piller un butin de bien peu de valeur,
Combien de feux, de fers, de morts et de détresses
Mérites-tu, méchant, pour tuer nos Déesses ?

Forêt, haute maison des oiseaux bocagers !
Plus le cerf solitaire et les chevreuils légers
Ne paîtront sous ton ombre, et ta verte crinière
Plus du soleil d’été ne rompra la lumière.
Plus l’amoureux pasteur sur un tronc adossé,
Enflant son flageolet à quatre trous percé,
Son mâtin à ses pieds, à son flanc la houlette,
Ne dira plus l’ardeur de sa belle Janette :
Tout deviendra muet, Écho sera sans voix ;
Tu deviendras campagne, et, en lieu de tes bois,
Dont l’ombrage incertain lentement se remue,
Tu sentiras le soc, le coutre et la charrue ;
Tu perdras ton silence, et Satyres et Pans,
Et plus le cerf chez toi ne cachera ses faons.

Adieu, vieille forêt, le jouet de Zéphyre,
Où premier j’accordai les langues de ma lyre,
Où premier j’entendis les flèches résonner
D’Apollon, qui me vint tout le cœur étonner ;
Où premier, admirant la belle Calliope,
Je devins amoureux de sa neuvaine trope,
Quand sa main sur le front cent roses me jeta,
Et de son propre lait Euterpe m’allaita.

Adieu, vieille forêt, adieu, têtes sacrées,
De tableaux et de fleurs en tout temps révérées,
Maintenant le dédain des passants altérés,
Qui, brûlés en l’été des rayons éthérés,
Sans plus trouver le frais de tes douces verdures,
Accusent tes meurtriers et leur disent injures !

Adieu, chênes, couronne aux vaillants citoyens,
Arbres de Jupiter, germes dodonéens,
Qui premiers aux humains donnâtes à repaître ;
Peuples vraiment ingrats, qui n’ont su reconnaître
Les biens reçus de vous, peuples vraiment grossiers,
De massacrer ainsi leurs pères nourriciers !

Que l’homme est malheureux qui au monde se fie !
Dieux, que véritable est la philosophie,
Qui dit que toute chose à la fin périra,
Et qu’en changeant de forme une autre vêtira :
De Tempé la vallée un jour sera montagne,
Et la cime d’Athos une large campagne ;
Neptune quelquefois de blé sera couvert.
La matière demeure, et la forme se perd.""",

    ("Pierre de Ronsard", "Comme un chevreuil, quand le printemps détruit"): """\
Comme un chevreuil, quand le printemps détruit
Du froid hiver la poignante gelée,
Pour mieux brouter la feuille emmiellée,
Hors de son bois avec l’Aube s’enfuit ;

Et seul, et sûr, loin de chiens et de bruit,
Or’ sur un mont, or’ dans une vallée,
Or’ près d’une onde à l’écart recelée,
Libre, folâtre où son pied le conduit ;

De rets ni d’arc sa liberté n’a crainte,
Sinon alors que sa vie est atteinte
D’un trait meurtrier empourpré de son sang :

Ainsi j’allais sans espoir de dommage,
Le jour qu’un œil sur l’avril de mon âge
Tira d’un coup mille traits en mon flanc.""",

    ("Pierre de Ronsard", "Ciel, air et vents, plains et monts découverts"): """\
Ciel, air et vents, plains et monts découverts,
Tertres vineux et forêts verdoyantes,
Rivages tors et sources ondoyantes,
Taillis rasés et vous, bocages verts ;

Antres moussus à demi-front ouverts,
Prés, boutons, fleurs et herbes rousoyantes,
Coteaux vineux et plages blondoyantes,
Et vous, rochers, écoliers de mes vers ;

Puisqu’au partir, rongé de soin et d’ire,
À ce bel œil adieu je n’ai su dire,
Qui près et loin me détient en émoi,

Je vous suppli’, ciel, air, vents, monts et plaines,
Taillis, forêts, rivages et fontaines,
Antres, prés, fleurs, dites-le-lui pour moi.""",

    ("Pierre de Ronsard", "Te regardant assise auprès de ta cousine"): """\
Te regardant assise auprès de ta cousine,
Belle comme une Aurore, et toi comme un Soleil,
Je pensai voir deux fleurs d’un même teint pareil,
Croissantes en beauté, l’une à l’autre voisine.

La chaste, sainte, belle et unique Angevine,
Vite comme un éclair, sur moi jeta son œil ;
Toi, comme paresseuse et pleine de sommeil,
D’un seul petit regard tu ne m’estimas digne.

Tu t’entretenais seule au visage abaissé,
Pensive toute à toi, n’aimant rien que toi-même,
Dédaignant un chacun d’un sourcil ramassé,

Comme une qui ne veut qu’on la cherche ou qu’on l’aime.
J’eus peur de ton silence, et m’en allai tout blême,
Craignant que mon salut n’eût ton œil offensé.""",

    ("Pierre de Ronsard", "Je n’ai plus que les os, un squelette je semble"): """\
Je n’ai plus que les os, un squelette je semble,
Décharné, dénervé, démusclé, dépoulpé,
Que le trait de la Mort sans pardon a frappé ;
Je n’ose voir mes bras que de peur je ne tremble.

Apollon et son fils, deux grands maîtres ensemble,
Ne me sauraient guérir, leur métier m’a trompé.
Adieu, plaisant soleil ! mon œil est étoupé,
Mon corps s’en va descendre où tout se désassemble.

Quel ami me voyant en ce point dépouillé
Ne remporte au logis un œil triste et mouillé,
Me consolant au lit et me baisant la face,

En essuyant mes yeux par la Mort endormis ?
Adieu, chers compagnons, adieu, mes chers amis !
Je m’en vais le premier vous préparer la place.""",

    # Remy Belleau — Avril (13 sizains = 78 lines)
    ("Remy Belleau", "Avril"): """\
Avril, l’honneur et des bois
Et des mois ;
Avril, la douce espérance
Des fruits qui, sous le coton
Du bouton,
Nourrissent leur jeune enfance ;

Avril, l’honneur des prés verts,
Jaunes, pers,
Qui, d’une humeur bigarrée,
Émaillent de mille fleurs
De couleurs
Leur parure diaprée ;

Avril, l’honneur des soupirs
Des Zéphyrs,
Qui, sous le vent de leur aile,
Dressent encor ès forêts
Des doux rets
Pour ravir Flore la belle ;

Avril, c’est ta douce main
Qui, du sein
De la nature, desserre
Une moisson de senteurs
Et de fleurs,
Embaumant l’air et la terre ;

Avril, l’honneur verdissant,
Florissant
Sur les tresses blondelettes
De ma Dame, et de son sein
Toujours plein
De mille et mille fleurettes ;

Avril, la grâce et le ris
De Cypris,
Le flair et la douce haleine ;
Avril, le parfum des Dieux,
Qui, des cieux,
Sentent l’odeur de la plaine ;

C’est toi, courtois et gentil,
Qui d’exil
Retires ces passagères,
Ces arondelles qui vont,
Et qui sont
Du printemps les messagères.

L’aubépine et l’églantin,
Et le thym,
L’œillet, le lis et les roses,
En cette belle saison,
À foison,
Montrent leurs robes écloses.

Le gentil rossignolet,
Doucelet,
Découpe dessous l’ombrage
Mille fredons babillards,
Frétillards,
Au doux chant de son ramage.

C’est à ton heureux retour
Que l’amour
Souffle, à doucettes haleines,
Un feu croupi et couvert,
Que l’hiver
Recélait dedans nos veines.

Tu vois, en ce temps nouveau,
L’essaim beau
De ces pillardes avettes
Voleter de fleur en fleur
Pour l’odeur
Qu’ils mussent en leurs cuissettes.

Mai vantera ses fraîcheurs,
Ses fruits meurs,
Et sa féconde rosée,
La manne et le sucre doux,
Le miel roux
Dont sa grâce est arrosée.

Mais moi, je donne ma voix
À ce mois
Qui prend le surnom de celle
Qui de l’écumeuse mer
Vit germer
Sa naissance maternelle.""",

    # Jean Passerat — 2 masterpieces
    ("Jean Passerat", "Villanelle (« J’ai perdu ma tourterelle »)"): """\
J’ai perdu ma tourterelle :
Est-ce point celle que j’oi ?
Je veux aller après elle.

Tu regrettes ta femelle ?
Hélas ! aussi fais-je, moi :
J’ai perdu ma tourterelle.

Si ton amour est fidèle,
Aussi est ferme ma foi :
Je veux aller après elle.

Ta plainte se renouvelle ?
Toujours plaindre je me dois :
J’ai perdu ma tourterelle.

En ne voyant plus la belle,
Plus rien de beau je ne vois :
Je veux aller après elle.

Mort, que tant de fois j’appelle,
Prends ce qui se donne à toi :
J’ai perdu ma tourterelle,
Je veux aller après elle.""",

    ("Jean Passerat", "Ode du premier jour de mai"): """\
Laissons le lit et le sommeil
Cette journée :
Pour nous l’Aurore au front vermeil
Est déjà née.
Or que le ciel est le plus gai,
En ce gracieux mois de mai,
Aimons, mignonne ;
Contentons notre ardent désir :
En ce monde n’a du plaisir
Qui ne s’en donne.

Viens, belle, viens te promener
Dans ce bocage ;
Entends les oiseaux jargonner
De leur ramage.
Mais écoute comme sur tous
Le rossignol est le plus doux,
Sans qu’il se lasse.
Oublions tout deuil, tout ennui,
Pour nous réjouir comme lui :
Le temps se passe.

Ce vieillard, contraire aux amants,
Des ailes porte,
Et, en fuyant, nos meilleurs ans
Bien loin emporte.
Quand ridée un jour tu seras,
Mélancolique, tu diras :
« J’étais peu sage,
Qui n’usais point de la beauté
Que si tôt le temps a ôté
De mon visage. »

Laissons ce regret et ce pleur
À la vieillesse ;
Jeunes, il faut cueillir la fleur
De la jeunesse.
Or que le ciel est le plus gai,
En ce gracieux mois de mai,
Aimons, mignonne ;
Contentons notre ardent désir :
En ce monde n’a de plaisir
Qui ne s’en donne.""",

    # Philippe Desportes — Icare & Villanelle (Rozette)
    ("Philippe Desportes", "Icare (« Icare est chut ici, le jeune audacieux »)"): """\
Icare est chut ici, le jeune audacieux,
Qui pour voler au ciel eut assez de courage :
Ici tomba son corps dégarni de plumage,
Laissant tous braves cœurs de sa chute envieux.

Ô bienheureux travail d’un esprit glorieux,
Qui tire un si grand gain d’un si petit dommage !
Ô bienheureux malheur plein de tant d’avantage
Qu’il rende le vaincu des ans victorieux !

Un chemin si nouveau n’étonna sa jeunesse,
Le pouvoir lui faillit, mais non la hardiesse ;
Il eut pour le brûler des astres le plus beau ;

Il mourut poursuivant une haute aventure ;
Le ciel fut son désir, la mer sa sépulture :
Est-il plus beau dessein, ou plus riche tombeau ?""",

    ("Philippe Desportes", "Villanelle (« Rozette, pour un peu d’absence »)"): """\
Rozette, pour un peu d’absence,
Votre cœur vous avez changé,
Et moi, sachant cette inconstance,
Le mien autre part j’ai rangé ;
Jamais plus beauté si légère
Sur moi tant de pouvoir n’aura :
Nous verrons, volage bergère,
Qui premier s’en repentira.

Tandis qu’en pleurs je me consume,
Maudissant cet éloignement,
Vous, qui n’aimez que par coutume,
Caressiez un nouvel amant.
Jamais légère girouette
Au vent si tôt ne se vira :
Nous verrons, bergère Rozette,
Qui premier s’en repentira.

Où sont tant de promesses saintes,
Tant de pleurs versés en partant ?
Est-il vrai que ces tristes plaintes
Sortissent d’un cœur inconstant ?
Dieux ! que vous êtes mensongère !
Maudit soit qui plus vous croira !
Nous verrons, volage bergère,
Qui premier s’en repentira.

Celui qui a gagné ma place
Ne vous peut aimer tant que moi ;
Et celle que j’aime vous passe
De beauté, d’amour et de foi.
Gardez bien votre amitié neuve,
La mienne plus ne variera,
Et puis nous verrons à l’épreuve
Qui premier s’en repentira.""",

    # Jean de Sponde — Sonnets sur la mort, II & XII (1597)
    ("Jean de Sponde", "Sonnets sur la mort, II (« Mais si faut-il mourir, et la vie orgueilleuse »)"): """\
Mais si faut-il mourir ! et la vie orgueilleuse,
Qui brave de la mort, sentira ses fureurs ;
Les soleils hâleront ces journalières fleurs,
Et le temps crèvera cette ampoule venteuse.

Ce beau flambeau qui lance une flamme fumeuse,
Sur le vert de la cire éteindra ses ardeurs ;
L’huile de ce tableau ternira ses couleurs,
Et ses flots se rompront à la rive écumeuse.

J’ai vu ces clairs éclairs passer devant mes yeux,
Et le tonnerre encor qui gronde dans les cieux,
Où d’une ou d’autre part éclatera l’orage.

J’ai vu fondre la neige et ces torrents tarir,
Ces lions rugissants, je les ai vus sans rage :
Vivez, hommes, vivez, mais si faut-il mourir.""",

    ("Jean de Sponde", "Sonnets sur la mort, XII (« Tout s’enfle contre moi, tout m’assaut, tout me tente »)"): """\
Tout s’enfle contre moi, tout m’assaut, tout me tente,
Et le Monde, et la Chair, et l’Ange révolté,
Dont l’onde, dont l’effort, dont le charme inventé
Et m’abîme, Seigneur, et m’ébranle, et m’enchante.

Quelle nef, quel appui, quelle oreille dormante,
Sans péril, sans tomber, et sans être enchanté,
Me donras-tu ton Temple où vit ta Sainteté,
Ton invincible main et ta voix si constante ?

Et quoi ? mon Dieu, je sens combattre maintes fois
Encor avec ton Temple, et ta main, et ta voix,
Cet Ange révolté, cette Chair et ce Monde.

Mais ton Temple pourtant, ta main, ta voix sera
La nef, l’appui, l’oreille, où ce charme perdra,
Où mourra cet effort, où se perdra cette onde.""",

    # Agrippa d'Aubigné — Le Printemps (1874 posthumous print)
    ("Agrippa d’Aubigné", "Sonnet (« Ce doux hiver qui égale ses jours »)"): """\
Ce doux hiver qui égale ses jours
À un printemps, tant il est amiable,
Bien qu’il soit beau, ne m’est pas agréable :
J’en crains la queue et le succès toujours.

J’ai bien appris que les chaudes amours
Qui au premier vous servent une table
Pleine de sucre et de mets délectable
Gardent au fruit leur amer et leurs tours.

Je vois déjà les arbres qui boutonnent
En mille nœuds, et ces beautés m’étonnent :
En une nuit ce printemps est glacé ;

Ainsi l’amour qui trop serein s’avance
Nous rit, nous ouvre une belle apparence,
Est né bientôt et bientôt effacé.""",

    # François de Malherbe — complete 21-quatrain Consolation (84 lines!) & Beauté, mon cher souci
    ("François de Malherbe", "Consolation à M. du Périer"): """\
Ta douleur, Du Périer, sera donc éternelle,
 Et les tristes discours
Que te met en l’esprit l’amitié paternelle
 L’augmenteront toujours ?

Le malheur de ta fille au tombeau descendue
 Par un commun trépas,
Est-ce quelque dédale où ta raison perdue
 Ne se retrouve pas ?

Je sais de quels appas son enfance était pleine,
 Et n’ai pas entrepris,
Injurieux ami, de soulager ta peine
 Avecque son mépris.

Mais elle était du monde, où les plus belles choses
 Ont le pire destin,
Et, rose, elle a vécu ce que vivent les roses,
 L’espace d’un matin.

Puis quand ainsi serait que, selon ta prière,
 Elle aurait obtenu
D’avoir en cheveux blancs terminé sa carrière,
 Qu’en fût-il advenu ?

Penses-tu que, plus vieille, en la maison céleste
 Elle eût eu plus d’accueil,
Ou qu’elle eût moins senti la poussière funeste
 Et les vers du cercueil ?

Non, non, mon Du Périer, aussitôt que la Parque
 Ôte l’âme du corps,
L’âge s’évanouit au deçà de la barque,
 Et ne suit point les morts.

Tithon n’a plus les ans qui le firent cigale,
 Et Pluton aujourd’hui,
Sans égard du passé, les mérites égale
 D’Archémore et de lui.

Ne te lasse donc plus d’inutiles complaintes,
 Mais, sage à l’avenir,
Aime une ombre comme ombre, et des cendres éteintes
 Éteins le souvenir.

C’est bien, je le confesse, une juste coutume,
 Que le cœur affligé,
Par le canal des yeux vidant son amertume,
 Cherche d’être allégé.

Même quand il advient que la tombe sépare
 Ce que nature a joint,
Celui qui ne s’émeut a l’âme d’un barbare,
 Ou n’en a du tout point.

Mais d’être inconsolable, et dedans sa mémoire
 Enfermer un ennui,
N’est-ce pas se haïr pour acquérir la gloire
 De bien aimer autrui ?

Priam, qui vit ses fils abattus par Achille,
 Dénué de support
Et hors de tout espoir du salut de sa ville,
 Reçut du réconfort.

François, quand la Castille, inégale à ses armes,
 Lui vola son Dauphin,
Sembla d’un si grand coup devoir jeter des larmes
 Qui n’eussent point de fin.

Il les sécha pourtant, et, comme un autre Alcide,
 Contre fortune instruit,
Fit qu’à ses ennemis d’un acte si perfide
 La honte fut le fruit.

Leur camp, qui la Durance avait presque tarie
 De bataillons épais,
Entendant sa constance, eut peur de sa furie,
 Et demanda la paix.

De moi, déjà deux fois d’une pareille foudre
 Je me suis vu perclus,
Et deux fois la raison m’a si bien fait résoudre
 Qu’il ne m’en souvient plus.

Non qu’il ne me soit grief que la tombe possède
 Ce qui me fut si cher ;
Mais en un accident qui n’a point de remède,
 Il n’en faut point chercher.

La Mort a des rigueurs à nulle autre pareilles ;
 On a beau la prier,
La cruelle qu’elle est se bouche les oreilles,
 Et nous laisse crier.

Le pauvre en sa cabane, où le chaume le couvre,
 Est sujet à ses lois ;
Et la garde qui veille aux barrières du Louvre
 N’en défend point nos rois.

De murmurer contre elle et perdre patience,
 Il est mal à propos ;
Vouloir ce que Dieu veut est la seule science
 Qui nous met en repos.""",

    # Lines copied mechanically from the cached Wikisource page (Poésies de François Malherbe, 1842);
    # only « avois » → « avais » is normalised (TEXT_PATCHES).
    ("François de Malherbe", "Dessein de quitter une dame qui ne le contentait que de promesse"): """\
Beauté, mon cher souci, de qui l’âme incertaine
A, comme l’Océan, son flux et son reflux,
Pensez de vous résoudre à soulager ma peine,
Ou je me résoudrai à ne la souffrir plus.

Vos yeux ont des appas que j’aime et que je prise,
Et qui peuvent beaucoup dessus ma liberté,
Mais pour me retenir, s’ils font cas de ma prise,
Il leur faut de l’amour autant que de beauté.

Quand je pense être au point que cela s’accomplisse,
Quelque excuse toujours en empêche l’effet ;
C’est la toile sans fin de la femme d’Ulysse,
Dont l’ouvrage du soir au matin se défait.

Madame, avisez-y, vous perdez votre gloire
De me l’avoir promis et vous rire de moi.
S’il ne vous en souvient, vous manquez de mémoire ;
Ou s’il vous en souvient, vous n’avez point de foi.

J’avois toujours fait compte, aimant chose si haute,
De ne m’en séparer qu’avecque le trépas ;
S’il arrive autrement, ce sera votre faute,
De faire des serments et ne les tenir pas.""",

    # Mathurin Régnier — Épitaphe (6 lines, modernised)
    ("Mathurin Régnier", "Épitaphe de Régnier (« J’ai vécu sans nul pensement »)"): """\
J’ai vécu sans nul pensement,
Me laissant aller doucement
À la bonne loi naturelle,
Et si m’étonne fort pourquoi
La mort osa songer à moi,
Qui ne songeai jamais à elle.""",

    # Théophile de Viau — complete 16-quatrain Le Matin (64 lines, modernised)
    ("Théophile de Viau", "Le Matin"): """\
L’aurore sur le front du jour
Sème l’azur, l’or et l’ivoire,
Et le soleil, lassé de boire,
Commence son oblique tour.

Ses chevaux, au sortir de l’onde,
De flamme et de clarté couverts,
La bouche et les naseaux ouverts,
Ronflent la lumière du monde.

La lune fuit devant nos yeux ;
La nuit a retiré ses voiles ;
Peu à peu le front des étoiles
S’unit à la couleur des cieux.

Déjà la diligente avette
Boit la marjolaine et le thym,
Et revient riche du butin
Qu’elle a pris sur le mont Hymette.

Je vois le généreux lion
Qui sort de sa demeure creuse,
Hérissant sa perruque affreuse
Qui fait fuir Endymion.

Sa dame, entrant dans les bocages,
Compte les sangliers qu’elle a pris,
Ou dévale chez les esprits
Errant aux sombres marécages.

Je vois les agneaux bondissants
Sur ces blés qui ne font que naître ;
Cloris, chantant, les mène paître
Parmi ces coteaux verdissants.

Les oiseaux, d’un joyeux ramage,
En chantant semblent adorer
La lumière qui vient dorer
Leur cabinet et leur plumage.

La charrue écorche la plaine ;
Le bouvier, qui suit les sillons,
Presse de voix et d’aiguillons
Le couple de bœufs qui l’entraîne.

Alix apprête son fuseau ;
Sa mère, qui lui fait la tâche,
Presse le chanvre qu’elle attache
À sa quenouille de roseau.

Une confuse violence
Trouble le calme de la nuit,
Et la lumière, avec le bruit,
Dissipe l’ombre et le silence.

Alidor cherche à son réveil
L’ombre d’Iris qu’il a baisée,
Et pleure en son âme abusée
La fuite d’un si doux sommeil.

Les bêtes sont dans leur tanière,
Qui tremblent de voir le soleil ;
L’homme, remis par le sommeil,
Reprend son œuvre coutumière.

Le forgeron est au fourneau :
Ois comme le charbon s’allume !
Le fer rouge, dessus l’enclume,
Étincelle sous le marteau.

Cette chandelle semble morte,
Le jour la fait évanouir ;
Le soleil vient nous éblouir :
Vois qu’il passe au travers la porte !

Il est jour, levons-nous, Philis :
Allons à notre jardinage
Voir s’il est, comme ton visage,
Semé de roses et de lis.""",

    # Saint-Amant — L'Hiver des Alpes (modernised consistently with his other 3 sonnets)
    ("Marc-Antoine Girard de Saint-Amant", "L’Hiver des Alpes"): """\
Ces atomes de feu qui sur la neige brillent,
Ces étincelles d’or, d’azur et de cristal
Dont l’hiver, au soleil, d’un lustre oriental
Pare ses cheveux blancs que les vents éparpillent ;

Ce beau coton du ciel de quoi les monts s’habillent,
Ce pavé transparent fait du second métal,
Et cet air net et sain, propre à l’esprit vital,
Sont si doux à mes yeux que d’aise ils en pétillent.

Cette saison me plaît, j’en aime la froideur ;
Sa robe d’innocence et de pure candeur
Couvre en quelque façon les crimes de la terre.

Aussi l’Olympien la voit d’un front humain ;
Sa colère l’épargne, et jamais le tonnerre
Pour désoler ses jours ne partit de sa main.""",

    # Tristan L'Hermite — La Belle en deuil (sonnet, modernised)
    ("Tristan L’Hermite", "La Belle en deuil"): """\
Que vous avez d’appas, belle nuit animée !
Que vous nous apportez de merveille et d’amour !
Il faut bien confesser que vous êtes formée
Pour donner de l’envie et de la honte au jour.

La flamme éclate moins à travers la fumée
Que ne font vos beaux yeux sous le funeste atour,
Et de tous les mortels, en ce sacré séjour,
Comme un céleste objet vous êtes réclamée.

Mais ce n’est point ainsi que ces divinités
Qui n’ont plus ni de vœux ni de solennités,
Et dont l’autel glacé ne reçoit point de presse ;

Car, vous voyant si belle, on pense à votre abord
Que, par quelque gageure où Vénus s’intéresse,
L’Amour s’est déguisé sous l’habit de la Mort.""",

    # Corneille — Stances à Marquise & Épitaphe d'Élisabeth Ranquet (modernised, paratext stripped)
    ("Pierre Corneille", "Stances à Marquise (« Marquise, si mon visage »)"): """\
Marquise, si mon visage
A quelques traits un peu vieux,
Souvenez-vous qu’à mon âge
Vous ne vaudrez guère mieux.

Le temps aux plus belles choses
Se plaît à faire un affront,
Et saura faner vos roses
Comme il a ridé mon front.

Le même cours des planètes
Règle nos jours et nos nuits :
On m’a vu ce que vous êtes ;
Vous serez ce que je suis.

Cependant j’ai quelques charmes
Qui sont assez éclatants
Pour n’avoir pas trop d’alarmes
De ces ravages du temps.

Vous en avez qu’on adore ;
Mais ceux que vous méprisez
Pourraient bien durer encore
Quand ceux-là seront usés.

Ils pourront sauver la gloire
Des yeux qui me semblent doux,
Et dans mille ans faire croire
Ce qu’il me plaira de vous.

Chez cette race nouvelle
Où j’aurai quelque crédit,
Vous ne passerez pour belle
Qu’autant que je l’aurai dit.

Pensez-y, belle Marquise :
Quoiqu’un grison fasse effroi,
Il vaut bien qu’on le courtise,
Quand il est fait comme moi.""",

    ("Pierre Corneille", "Épitaphe d’Élisabeth Ranquet"): """\
Ne verse point de pleurs sur cette sépulture,
Passant : ce lit funèbre est un lit précieux
Où gît d’un corps tout pur la cendre toute pure ;
Mais le zèle du cœur vit encore en ces lieux.

Avant que de payer le droit à la nature,
Son âme, s’élevant au delà de ses yeux,
Avait au Créateur uni la créature ;
Et, marchant sur la terre, elle était dans les cieux.

Les pauvres bien mieux qu’elle ont senti sa richesse :
L’humilité, la peine étaient son allégresse ;
Et son dernier soupir fut un soupir d’amour.

Passant, qu’à son exemple un beau feu te transporte,
Et, loin de la pleurer d’avoir perdu le jour,
Crois qu’on ne meurt jamais quand on meurt de la sorte.""",

    # Nicolas Boileau — Stances à M. Molière & Sonnet sur la mort d'une parente
    ("Nicolas Boileau", "Stances à M. Molière"): """\
En vain mille jaloux esprits,
Molière, osent avec mépris
Censurer ton plus bel ouvrage :
Sa charmante naïveté
S’en va pour jamais d’âge en âge
Divertir la postérité.

Que tu ris agréablement !
Que tu badines savamment !
Celui qui sut vaincre Numance,
Qui mit Carthage sous sa loi,
Jadis, sous le nom de Térence,
Sut-il mieux badiner que toi ?

Ta muse avec utilité
Dit plaisamment la vérité ;
Chacun profite à ton école :
Tout en est beau, tout en est bon ;
Et ta plus burlesque parole
Est souvent un docte sermon.

Laisse gronder tes envieux :
Ils ont beau crier en tous lieux
Qu’en vain tu charmes le vulgaire,
Que tes vers n’ont rien de plaisant ;
Si tu savais un peu moins plaire,
Tu ne leur déplairais pas tant.""",

    ("Nicolas Boileau", "Sonnet sur la mort d’une parente"): """\
Parmi les doux transports d’une amitié fidèle,
Je voyais près d’Iris couler mes heureux jours ;
Iris, que j’aime encore et que j’aimai toujours,
Brûlait des mêmes feux dont je brûlais pour elle :

Quand, par l’ordre du ciel, une fièvre cruelle
M’enleva cet objet de mes tendres amours,
Et, de tous mes plaisirs interrompant le cours,
Me laissa de regrets une suite éternelle.

Ah ! qu’un si rude coup étonna mes esprits !
Que je versai de pleurs ! que je poussai de cris !
De combien de douleurs ma douleur fut suivie !

Iris, tu fus alors moins à plaindre que moi :
Et, bien qu’un triste sort t’ait fait perdre la vie,
Hélas ! en te perdant j’ai perdu plus que toi.""",

    # Antoinette Deshoulières — Les Moutons (continuous rimes mêlées, cleaned)
    ("Antoinette Deshoulières", "Les Moutons"): """\
Hélas ! petits moutons, que vous êtes heureux !
Vous paissez dans nos champs sans souci, sans alarmes,
 Aussitôt aimés qu’amoureux !
On ne vous force point à répandre des larmes ;
Vous ne formez jamais d’inutiles désirs.
Dans vos tranquilles cœurs l’amour suit la nature ;
Sans ressentir ses maux, vous avez ses plaisirs.
L’ambition, l’honneur, l’intérêt, l’imposture,
Qui font tant de maux parmi nous,
Ne se rencontrent point chez vous.
Cependant nous avons la raison pour partage,
 Et vous en ignorez l’usage.
Innocents animaux, n’en soyez point jaloux :
 Ce n’est pas un grand avantage.
Cette fière raison, dont on fait tant de bruit,
Contre les passions n’est pas un sûr remède :
Un peu de vin la trouble, un enfant la séduit ;
Et déchirer un cœur qui l’appelle à son aide
Est tout l’effet qu’elle produit.
 Toujours impuissante et sévère,
Elle s’oppose à tout, et ne surmonte rien.
 Sous la garde de votre chien,
Vous devez beaucoup moins redouter la colère
 Des loups cruels et ravissants,
Que, sous l’autorité d’une telle chimère,
 Nous ne devons craindre nos sens.
Ne vaudrait-il pas mieux vivre comme vous faites,
 Dans une douce oisiveté ?
Ne vaudrait-il pas mieux être comme vous êtes,
 Dans une heureuse obscurité,
 Que d’avoir, sans tranquillité,
 Des richesses, de la naissance,
 De l’esprit et de la beauté ?
Ces prétendus trésors, dont on fait vanité,
 Valent moins que votre indolence.
Ils nous livrent sans cesse à des soins criminels ;
 Par eux plus d’un remords nous ronge ;
 Nous voulons les rendre éternels,
Sans songer qu’eux et nous passerons comme un songe.
 Il n’est dans ce vaste univers
 Rien d’assuré, rien de solide :
Des choses d’ici-bas la fortune décide
 Selon ses caprices divers.
Tout l’effort de notre prudence
Ne peut nous dérober au moindre de ses coups.
Paissez, moutons, paissez sans règle et sans science :
 Malgré la trompeuse apparence,
Vous êtes plus heureux et plus sages que nous.""",

    # Jean Racine — Cantique spirituel IV (6 unbroken dizains = 60 lines)
    ("Jean Racine", "Cantique spirituel IV (« Sur les vaines occupations des gens du siècle »)"): """\
Quel charme vainqueur du monde
Vers Dieu m’élève aujourd’hui ?
Malheureux l’homme qui fonde
Sur les hommes son appui !
Leur gloire fuit et s’efface
En moins de temps que la trace
Du vaisseau qui fend les mers,
Ou de la flèche rapide
Qui, loin de l’œil qui la guide,
Cherche l’oiseau dans les airs.

De la Sagesse immortelle
La voix tonne et nous instruit :
« Enfants des hommes, dit-elle,
De vos soins quel est le fruit ?
Par quelle erreur, âmes vaines,
Du plus pur sang de vos veines
Achetez-vous si souvent,
Non un pain qui vous repaisse,
Mais une ombre qui vous laisse
Plus affamés que devant ?

Le pain que je vous propose
Sert aux anges d’aliment :
Dieu lui-même le compose
De la fleur de son froment.
C’est ce pain si délectable
Que ne sert point à sa table
Le monde que vous suivez.
Je l’offre à qui veut me suivre.
Approchez. Voulez-vous vivre ?
Prenez, mangez, et vivez. »

Ô Sagesse ! ta parole
Fit éclore l’univers,
Posa sur un double pôle
La terre au milieu des airs.
Tu dis, et les cieux parurent,
Et tous les astres coururent
Dans leur ordre se placer.
Avant les siècles tu règnes ;
Et qui suis-je, que tu daignes
Jusqu’à moi te rabaisser ?

Le Verbe, image du Père,
Laissa son trône éternel,
Et d’une mortelle mère
Voulut naître homme et mortel.
Comme l’orgueil fut le crime
Dont il naissait la victime,
Il dépouilla sa splendeur,
Et vint, pauvre et misérable,
Apprendre à l’homme coupable
Sa véritable grandeur.

L’âme heureusement captive
Sous ton joug trouve la paix,
Et s’abreuve d’une eau vive
Qui ne s’épuise jamais.
Chacun peut boire en cette onde ;
Elle invite tout le monde ;
Mais nous courons follement
Chercher des sources bourbeuses
Ou des citernes trompeuses
D’où l’eau fuit à tout moment.""",

    # Voltaire — À Madame du Châtelet (exact 8-stanza text from cached Correspondance 1741 / Lettre 1457)
    ("Voltaire", "À Madame du Châtelet (« Si vous voulez que j’aime encore »)"): """\
Si vous voulez que j’aime encore,
Rendez-moi l’âge des amours ;
Au crépuscule de mes jours
Rejoignez, s’il se peut, l’aurore.

Des beaux lieux où le dieu du vin
Avec l’Amour tient son empire,
Le Temps, qui me prend par la main,
M’avertit que je me retire.

Quoi ! pour toujours vous me fuyez,
Tendresse, illusion, folie,
Dons du ciel, qui me consoliez
Des amertumes de la vie !

Que le matin touche à la nuit !
Je n’eus qu’une heure ; elle est finie.
Nous passons ; la race qui suit
Déjà par une autre est suivie.

On meurt deux fois, je le vois bien ;
Cesser d’aimer et d’être aimable,
C’est une mort insupportable ;
Cesser de vivre, ce n’est rien.

Ainsi je déplorais la perte
Des erreurs de mes premiers ans ;
Et mon âme, aux désirs ouverte,
Regrettait ses égarements.

Du ciel alors daignant descendre,
L’Amitié vint à mon secours ;
Elle est plus égale, aussi tendre,
Et moins vive que les Amours.

Touché de sa beauté nouvelle,
Et de sa lumière éclairé,
Je la suivis ; mais je pleurai
De ne pouvoir plus suivre qu’elle.""",

    ("Voltaire", "Les Vous et les Tu (« Philis, qu’est devenu ce temps »)"): """\
Philis, qu’est devenu ce temps
Où, dans un fiacre promenée,
Sans laquais, sans ajustements,
De tes grâces seules ornée,
Contente d’un mauvais soupé
Que tu changeais en ambroisie,
Tu te livrais, dans ta folie,
À l’amant heureux et trompé
Qui t’avait consacré sa vie ?

Le ciel ne te donnait alors,
Pour tout rang et pour tous trésors,
Que les agréments de ton âge,
Un cœur tendre, un esprit volage,
Un sein d’albâtre, et de beaux yeux.
Avec tant d’attraits précieux,
Hélas ! qui n’eût été friponne ?
Tu le fus, objet gracieux ;
Et — que l’Amour me le pardonne ! —
Tu sais que je t’en aimais mieux.

Ah ! madame ! que votre vie,
D’honneurs aujourd’hui si remplie,
Diffère de ces doux instants !
Ce large suisse à cheveux blancs,
Qui ment sans cesse à votre porte,
Philis, est l’image du Temps :
On dirait qu’il chasse l’escorte
Des tendres Amours et des Ris ;
Sous vos magnifiques lambris
Ces enfants tremblent de paraître.
Hélas ! je les ai vus jadis
Entrer chez toi par la fenêtre,
Et se jouer dans ton taudis.

Non, madame, tous ces tapis
Qu’a tissus la Savonnerie,
Ceux que les Persans ont ourdis,
Et toute votre orfèvrerie,
Et ces plats si chers que Germain
A gravés de sa main divine,
Et ces cabinets où Martin
A surpassé l’art de la Chine ;
Vos vases japonais et blancs,
Toutes ces fragiles merveilles ;
Ces deux lustres de diamants
Qui pendent à vos deux oreilles ;
Ces riches carcans, ces colliers,
Et cette pompe enchanteresse,
Ne valent pas un des baisers
Que tu donnais dans ta jeunesse.""",

    # Charles-Hubert Millevoye — La Chute des feuilles (complete 45-line revised edition, Pongerville 1837)
    ("Charles-Hubert Millevoye", "La Chute des feuilles"): """\
De la dépouille de nos bois
L’automne avait jonché la terre ;
Et dans le vallon solitaire
Le rossignol était sans voix.
Triste, et mourant à son aurore,
Un jeune homme, seul, à pas lents,
Parcourait une fois encore
Le bois cher à ses premiers ans :

« Bois que j’aime, adieu… je succombe.
Ton deuil m’avertit de mon sort,
Et dans chaque feuille qui tombe
Je vois un présage de mort.
Fatal oracle d’Épidaure,
Tu m’as dit : Les feuilles des bois
À tes yeux jauniront encore,
Et c’est pour la dernière fois.
La nuit du trépas t’environne ;
Plus pâle qu’une fleur d’automne,
Tu t’inclines vers le tombeau.
Ta jeunesse sera flétrie
Avant l’herbe de la prairie,
Avant le pampre du coteau.

Et je meurs ! De la vie à peine
J’avais compté quelques instants ;
Et j’ai vu comme une ombre vaine
S’évanouir mon beau printemps.

Tombe, tombe, feuille éphémère !
Et, couvrant ce triste chemin,
Cache au désespoir de ma mère
La place où je serai demain.
Mais si mon amante voilée
Aux détours de la sombre allée
Venait pleurer quand le jour fuit,
Éveille par un faible bruit
Mon ombre un instant consolée. »

Il dit, s’éloigne… et sans retour
Sa dernière heure fut prochaine :
Vers la fin du troisième jour,
On l’inhuma sous le vieux chêne.
Sa mère (peu de temps, hélas !)
Visita la pierre isolée ;
Mais son amante ne vint pas :
Et le pâtre de la vallée
Troubla seul du bruit de ses pas
Le silence du mausolée.""",

    # Henry Spiess — Les Mains (Le Silence des heures, 1904)
    ("Henry Spiess", "Les Mains (« Les mains que je vois en rêve »)"): """\
Les mains que je vois en rêve
faire signe à mon destin,
m’ont promis des roses brèves
 et des lys lointains.

Les mains que je voudrais miennes
pour leurs gestes inconnus
ont des bagues anciennes
 à leurs doigts menus.

Les mains qu’il faudrait aux fièvres
de ma bouche et de mes yeux,
sont plus douces que des lèvres
 et caressent mieux.

Quand j’ai cru les reconnaître
ma vie a toujours douté :
hélas ! elles n’ont peut-être
 jamais existé.""",
}


# ---------------------------------------------------------------------------
# 2. Targeted philological patches for Wikisource DjVu / OCR errors
#    Key: (author, title) -> list of (old_substring, new_substring)
# ---------------------------------------------------------------------------

TEXT_PATCHES: dict[tuple[str, str], list[tuple[str, str]]] = {
    # Pre-1500 stanza-break / block-indent cleanup ONLY (zero word or spelling alterations!)
    ("Charles d’Orléans", "Le temps a laissié son manteau"): [
        ("cler et beau.\nIl n’y a beste", "cler et beau.\n\nIl n’y a beste"),
        ("et de pluye.\nRiviere, fontaine", "et de pluye.\n\nRiviere, fontaine"),
    ],
    ("Charles d’Orléans", "En regardant vers le pays de France"): [
        ("\n\u2003", "\n"),
        ("mon cueur amer doit.\nJe m’avisay", "mon cueur amer doit.\n\nJe m’avisay"),
        ("mon cueur amer doit.\nAlors chargay", "mon cueur amer doit.\n\nAlors chargay"),
    ],
    ("François Villon", "Ballade du concours de Blois (« Je meurs de soif auprès de la fontaine »)"): [
        ("debouté de chascun.\nPrince clement", "debouté de chascun.\n\nPrince clement"),
    ],
    ("François de Malherbe", "Dessein de quitter une dame qui ne le contentait que de promesse"): [
        ("J’avois toujours", "J’avais toujours"),
    ],
    # Malherbe — Chanson ("Ils s'en vont, ces rois de ma vie")
    ("François de Malherbe", "Chanson (« Ils s’en vont, ces rois de ma vie »)"): [
        ("ont eu leurs peines", "ont en leurs peines"),
    ],
    # Saint-Amant
    ("Marc-Antoine Girard de Saint-Amant", "Le Paresseux"): [
        ("fagotté", "fagoté"),
        ("les yeux entr’ouverts.\nUne main", "les yeux entr’ouverts,\nUne main"),
    ],
    ("Marc-Antoine Girard de Saint-Amant", "L’Automne des Canaries"): [
        ("les mois ou peut voir", "les mois on peut voir"),
    ],
    # Voiture
    ("Vincent Voiture", "Sonnet d’Uranie (« Il faut finir mes jours en l’amour d’Uranie »)"): [
        ("M’invite a la révolte", "M’invite à la révolte"),
    ],
    # Racan — La Venue du Printemps
    ("Honorat de Bueil de Racan", "La Venue du Printemps"): [
        ("Le Temps de sa faux moissonne.\nEt sans respecter personne,", "Le Temps de sa faux moissonne,\nEt sans respecter personne,"),
        ("saphyrs", "saphirs"),
    ],
    # Tristan L’Hermite
    ("Tristan L’Hermite", "Sonnet (« Mon âme, éveille-toi du dangereux sommeil »)"): [
        ("Il connait", "Il connaît"),
    ],
    # La Fontaine
    ("Jean de La Fontaine", "La Cigale et la Fourmi"): [
        ("cette emprunteuse. —\nNuit et jour", "cette emprunteuse.\n— Nuit et jour"),
        ("ne vous déplaise. —\nVous chantiez", "ne vous déplaise.\n— Vous chantiez"),
    ],
    ("Jean de La Fontaine", "La Grenouille qui se veut faire aussi grosse que le Bœuf"): [
        (
            "Est-ce assez ? dites-moi ; n’y suis-je point encore ? —\nNenni. — M’y voici donc ? — Point du tout. — M’y voilà ? —\nVous n’en approchez point.",
            "Est-ce assez ? dites-moi ; n’y suis-je point encore ?\n— Nenni. — M’y voici donc ? — Point du tout. — M’y voilà ?\n— Vous n’en approchez point.",
        ),
    ],
    ("Jean de La Fontaine", "Le Loup et l’Agneau"): [
        (
            "Reprit l’agneau : je tette encor ma mère. —\nSi ce n’est toi, c’est donc ton frère. —\nJe n’en ai point.",
            "Reprit l’agneau : je tette encor ma mère.\n— Si ce n’est toi, c’est donc ton frère.\n— Je n’en ai point.",
        ),
    ],
    ("Jean de La Fontaine", "La Mort et le Bûcheron"): [
        ("bucheron", "bûcheron"),
    ],
    ("Jean de La Fontaine", "Les Deux Pigeons"): [
        ("d’amour tendre\nL’un d’eux", "d’amour tendre.\nL’un d’eux"),
        ("vautour, à la serre cruelle\n", "vautour, à la serre cruelle,\n"),
        ("que réseaux, Hélas !", "que réseaux. Hélas !"),
    ],
    ("Jean de La Fontaine", "La Laitière et le Pot au lait"): [
        ("il n’est rien de plus doux\nUne flatteuse erreur", "il n’est rien de plus doux :\nUne flatteuse erreur"),
        ("il n’est rien de plus doux\nUn flatteur", "il n’est rien de plus doux.\nUn flatteur"),
        ("il n’est rien de plus doux\nLorsque", "il n’est rien de plus doux.\nLorsque"),
    ],
    ("Jean de La Fontaine", "Le Savetier et le Financier"): [
        ("Que gagnez-vous par an ? Par an ! ma foi, monsieur", "Que gagnez-vous par an ? — Par an ! ma foi, monsieur,"),
        ("Chaque jour amène son pain. —\nEh bien !", "Chaque jour amène son pain.\n— Eh bien !"),
        ("depuis plus de cent ans,\nProduit", "depuis plus de cent ans\nProduit"),
    ],
    # Gilbert
    ("Nicolas Gilbert", "Ode imitée de plusieurs psaumes (« J’ai révélé mon cœur au Dieu de l’innocence »)"): [
        ("D’être foible", "D’être faible"),
        ("que j’aimois", "que j’aimais"),
        ("long-temps", "longtemps"),
    ],
    # Florian — L'Aveugle et le Paralytique (woodcut drop-cap repair)
    ("Jean-Pierre Claris de Florian", "L’Aveugle et le Paralytique"): [
        (
            "Aidons-nous mutuellement,\nLa charge des malheurs en sera\nplus légère,\nLa charge des malheurs en seraLe bien que l’on fait à son frère",
            "Aidons-nous mutuellement,\nLa charge des malheurs en sera plus légère ;\nLe bien que l’on fait à son frère",
        ),
        (
            "Aidons-nous mutuellement,\nLa charge des malheurs en sera\n\u2003plus légère,\n\u2003La charge des malheurs en sera\u2003Le bien que l’on fait à son frère",
            "Aidons-nous mutuellement,\nLa charge des malheurs en sera plus légère ;\nLe bien que l’on fait à son frère",
        ),
    ],
    # Chénier
    ("André Chénier", "La Jeune Captive"): [
        ("De sa bouche aimable et naïve.\nCes chants, de ma prison", "De sa bouche aimable et naïve.\n\nCes chants, de ma prison"),
    ],
    ("André Chénier", "La Flûte (« Toujours ce souvenir m’attendrit et me touche »)"): [
        ("déjà son vainqueur.\nIl façonnait", "déjà son vainqueur,\nIl façonnait"),
        ("mes jeunes doigts.\nLes levaient", "mes jeunes doigts,\nLes levaient"),
    ],
    # Béranger
    ("Pierre-Jean de Béranger", "Les Hirondelles"): [
        ("par-tout", "partout"),
    ],
    # Desbordes-Valmore
    ("Marceline Desbordes-Valmore", "Les Séparés (« N’écris pas ! Je suis triste, et je voudrais m’éteindre »)"): [
        ("à nous même.", "à nous-mêmes."),
        ("à nous-même.", "à nous-mêmes."),
    ],
    ("Marceline Desbordes-Valmore", "La Couronne effeuillée"): [
        ("Non, d’avoir rien vendu", "Non d’avoir rien vendu"),
    ],
    ("Marceline Desbordes-Valmore", "Renoncement"): [
        ("le sel est pour la femme\n", "le sel est pour la femme.\n"),
        ("l’âme est prête à jaillir ;", "l’âme est prête à jaillir,"),
    ],
    ("Marceline Desbordes-Valmore", "Le Mal du pays"): [
        ("sans bonheur.\nOn tourne", "sans bonheur,\nOn tourne"),
        ("sur tes traces.\nQui pleurait", "sur tes traces,\nQui pleurait"),
    ],
    ("Marceline Desbordes-Valmore", "Rêve intermittent d’une nuit triste"): [
        ("Votre nom tinta prophète souvenir,", "Votre nom tinta, prophète souvenir,"),
    ],
    # Lamartine
    ("Alphonse de Lamartine", "Le Lac"): [
        ("Dans la nuit éternelle emporté sans retour", "Dans la nuit éternelle emportés sans retour"),
        ("Le flot plus attentif, et la voix qui m’est chère", "Le flot fut attentif, et la voix qui m’est chère"),
        ("Ô lacs ! rochers muets !", "Ô lac ! rochers muets !"),
    ],
    ("Alphonse de Lamartine", "Souvenir"): [
        ("Le souffle glace des autans", "Le souffle glacé des autans"),
        ("La, tu m’apparais", "Là, tu m’apparais"),
        ("Qui plaît, le plus à mes regards", "Qui plaît le plus à mes regards"),
    ],
    ("Alphonse de Lamartine", "Le Soir"): [
        ("Je crois me sentir plus près d’eux ?", "Je crois me sentir plus près d’eux !"),
    ],
    ("Alphonse de Lamartine", "Le Vallon"): [
        ("l’astre du mystère.\nGlisse", "l’astre du mystère,\nGlisse"),
    ],
    # Vigny
    ("Alfred de Vigny", "La Neige"): [
        ("se balance.\nComme la girouette", "se balance,\nComme la girouette"),
        ("s’environne.\nEt porte", "s’environne,\nEt porte"),
        ("l’ample velours.\nL’empereur", "l’ample velours,\nL’empereur"),
        ("tresse noire.\nEt la joue", "tresse noire,\nEt la joue"),
        ("alléger la peine.\nEt gémit", "alléger la peine,\nEt gémit"),
        ("sur la pierre.\nL’un pour l’autre", "sur la pierre,\nL’un pour l’autre"),
        ("chevelure blonde.\nAvec un lent effort", "chevelure blonde,\nAvec un lent effort"),
        ("sont noires.\nQuand la neige", "sont noires,\nQuand la neige"),
        ("au bout du long clocher !\nIls sont petits", "au bout du long clocher !\n\nIls sont petits"),
        ("lourds manteaux dorés.\nTous posent", "lourds manteaux dorés.\n\nTous posent"),
        ("il dit : Bénissez-les.\nQu’il est doux", "il dit : Bénissez-les.\n\nQu’il est doux"),
    ],
    ("Alfred de Vigny", "Le Bain d’une dame romaine"): [
        ("couronnes de fleurs.\nD’une hâtive main", "couronnes de fleurs,\nD’une hâtive main"),
        ("la lyre d’or.\nPense au jeune Consul", "la lyre d’or,\nPense au jeune Consul"),
    ],
    ("Alfred de Vigny", "Moïse"): [
        ("touft’u", "touffu"),
        ("Ephraïm", "Éphraïm"),
        ("Où si tombe, il le sait", "Où sa tombe, il le sait"),
        ("le soir a pâli.\nCouronné", "le soir a pâli,\nCouronné"),
        ("des érables.\nProphète", "des érables,\nProphète"),
        ("Et cependant. Seigneur", "Et cependant, Seigneur"),
        ("le berger.\nLes hommes", "le berger,\nLes hommes"),
        ("tremblent tous.\nEt, quand", "tremblent tous,\nEt, quand"),
        ("les regards.\nEnchaînait", "les regards,\nEnchaînait"),
        ("d’y voir plus que mon âme,", "d’y voir plus que mon âme."),
        ("et craignaient de mourir,", "et craignaient de mourir."),
        ("et ma bouche est muette.\nSitôt que votre souffle a rempli le berger", "et ma bouche est muette.\n\nSitôt que votre souffle a rempli le berger"),
    ],
    ("Alfred de Vigny", "Le Cor"): [
        ("Tous tes Pairs sont couches", "Tous tes Pairs sont couchés"),
        ("Oui marchait revêtu", "Qui marchait revêtu"),
        ("au fond des bois.\nSoit qu’il chante", "au fond des bois,\nSoit qu’il chante"),
        ("la biche aux abois.", "la biche aux abois,"),
        ("lorsque l’air est sans bruit.", "lorsque l’air est sans bruit,"),
        ("au lieu de se cacher.", "au lieu de se cacher,"),
        ("au sommet du rocher.", "au sommet du rocher,"),
        ("dans une chute immense.", "dans une chute immense,"),
        ("comme un géant s’élance.", "comme un géant s’élance,"),
        ("par leurs eaux signalées.", "par leurs eaux signalées,"),
        ("se jetant en arrière.", "se jetant en arrière,"),
        ("tandis qu’il y songe.", "tandis qu’il y songe,"),
        ("torrents des Pyrénées ;\nMonts gelés", "torrents des Pyrénées ;\n\nMonts gelés"),
        ("rouleront entraînées. »\n— « Rends-toi", "rouleront entraînées. »\n\n— « Rends-toi"),
        ("se montraient les vallées.\nL’armée applaudissait.", "se montraient les vallées.\n\nL’armée applaudissait."),
        ("renaît et se prolonge.\n« Malheur !", "renaît et se prolonge.\n\n« Malheur !"),
    ],
    # Hugo
    ("Victor Hugo", "Premier mai"): [
        ("\nfont des taches partout", "\nFont des taches partout"),
    ],
    ("Victor Hugo", "Veni, vidi, vixi"): [
        ("Ô seigneur !", "Ô Seigneur !"),
    ],
    ("Victor Hugo", "Vieille chanson du jeune temps"): [
        ("l’air morose.\nElle vingt", "l’air morose ;\nElle, vingt"),
    ],
    ("Victor Hugo", "Booz endormi"): [
        ("sans doute obscurément.\nCar on voyait", "sans doute obscurément,\nCar on voyait"),
        ("sur moi le soir tombe.\nEt je courbe", "sur moi le soir tombe,\nEt je courbe"),
    ],
    ("Victor Hugo", "Les Djinns"): [
        ("Et port.\nAsile", "Et port,\nAsile"),
        ("qui passe.\nEt tourbillonne", "qui passe,\nEt tourbillonne"),
    ],
    # Sainte-Beuve
    ("Charles-Augustin Sainte-Beuve", "Rêverie (« Il est soir : la lune s’élance »)"): [
        ("Puisque la nuit est sans nuage.\nJe veux rêver", "Puisque la nuit est sans nuage,\nJe veux rêver"),
    ],
    # Félix Arvers
    ("Félix Arvers", "Sonnet d’Arvers (« Mon âme a son secret, ma vie a son mystère »)"): [
        ("A l’austère devoir pieusement fidèle\n", "À l’austère devoir pieusement fidèle,\n"),
        ("À l’austère devoir pieusement fidèle\n", "À l’austère devoir pieusement fidèle,\n"),
    ],
    # Juste Olivier
    ("Juste Olivier", "Le Temps s’en va"): [
        ("Au bord du roic,", "Au bord du toit,"),
        ("sonnent le déparc.", "sonnent le départ."),
        ("Oui dans le vide assemblas", "Qui dans le vide assemblas"),
        ("l’Eternité", "l’Éternité"),
    ],
    # Hégésippe Moreau
    ("Hégésippe Moreau", "La Voulzie"): [
        ("est bordée de tombeaux", "est bordé de tombeaux"),
    ],
    # Nerval
    ("Gérard de Nerval", "Delfica"): [
        ("le myrthe", "le myrte"),
    ],
    ("Gérard de Nerval", "Une allée du Luxembourg"): [
        ("la jeune fille.\nVive et preste", "la jeune fille,\nVive et preste"),
    ],
    # Musset
    ("Alfred de Musset", "Venise (« Dans Venise la rouge »)"): [
        ("Couvre son front, qui passe", "Couvre son front qui passe"),
    ],
    ("Alfred de Musset", "Lucie"): [
        ("\n\u2003\u2003\u2003", "\n"),
        ("\n\n…\n", "\n\n…\n\n"),
        ("\njeunesse de visage", "\nJeunesse de visage"),
    ],
    ("Alfred de Musset", "Ballade à la lune"): [
        ("Quel âge\nÀ leur éternité ?", "Quel âge\nA leur éternité ?"),
    ],
    # Crémazie
    ("Octave Crémazie", "Le Chant des voyageurs"): [
        ("les sapins dont l’ombrage,\nNous rafraîchit", "les sapins dont l’ombrage\nNous rafraîchit"),
    ],
    # Gautier
    ("Théophile Gautier", "Ce que disent les hirondelles"): [
        ("Je ferai halte.\nCar l’âge", "Je ferai halte,\nCar l’âge"),
        ("la place exacte.\nDans le pschent", "la place exacte,\nDans le pschent"),
        ("avec elles.\nAu soleil d’or", "avec elles,\nAu soleil d’or"),
    ],
    # Louise Ackermann
    ("Louise Ackermann", "Le Nuage"): [
        ("tout puissant", "tout-puissant"),
    ],
    # Leconte de Lisle
    ("Leconte de Lisle", "Le Manchy"): [
        ("alertement tintait\n", "alertement tintait ;\n"),
        ("brouillards marins\n", "brouillards marins.\n"),
    ],
    ("Leconte de Lisle", "Les Éléphants"): [
        ("lents et rudes\n", "lents et rudes,\n"),
        ("ronge et mine\n", "ronge et mine ;\n"),
    ],
    ("Leconte de Lisle", "La Vérandah"): [
        ("leurs roucoulements doux.\nTandis que", "leurs roucoulements doux,\nTandis que"),
    ],
    ("Leconte de Lisle", "La Fille aux cheveux de lin"): [
        ("Avec l’alouette a chanté.\nTa bouche", "Avec l’alouette a chanté.\n\nTa bouche"),
    ],
    # Sully Prudhomme
    ("Sully Prudhomme", "Un songe"): [
        ("A côté des derniers venus.", "À côté des derniers venus."),
    ],
    # Alice de Chambrier
    ("Alice de Chambrier", "L’Automne"): [
        ("tristement effeuillées\n", "tristement effeuillées,\n"),
    ],
    # Banville
    ("Théodore de Banville", "Le Saut du tremplin"): [
        ("il eût franchi,\nLes escaliers", "il eût franchi\nLes escaliers"),
    ],
    # Dierx
    ("Léon Dierx", "Soir d’octobre"): [
        ("Ame", "Âme"),
        ("Oh ! L’angelus", "Oh ! l’angélus"),
    ],
    # Heredia
    ("José-Maria de Heredia", "Fuite de Centaures"): [
        ("se retourne, regarde.\nEt rejoint", "se retourne, regarde,\nEt rejoint"),
    ],
    # Charles Cros
    ("Charles Cros", "Le Hareng saur"): [
        (
            "Un peloton de ficelle — gros, gros, gros.\nAlors il monte à l’échelle",
            "Un peloton de ficelle — gros, gros, gros.\n\nAlors il monte à l’échelle",
        ),
    ],
    # Mallarmé
    ("Stéphane Mallarmé", "L’Azur"): [
        ("méchamment les oiseaux\n", "méchamment les oiseaux.\n"),
    ],
    # Verlaine
    ("Paul Verlaine", "Nevermore"): [
        ("« Quel fut ton plus beau jour ! »", "« Quel fut ton plus beau jour ? »"),
    ],
    # Verlaine
    ("Paul Verlaine", "Après trois ans"): [
        ("au bout de l’avenue.\n— Grêle", "au bout de l’avenue,\n— Grêle"),
    ],
    ("Paul Verlaine", "Green"): [
        ("Toute sonore encore de vos derniers baisers", "Toute sonore encor de vos derniers baisers"),
    ],
    ("Paul Verlaine", "Le ciel est, par-dessus le toit"): [
        ("Un arbre, par-dessus le toit\n", "Un arbre, par-dessus le toit,\n"),
    ],
    ("Paul Verlaine", "Colloque sentimental"): [
        ("\nQu’il était bleu, le ciel, et grand l’espoir !", "\n— Qu’il était bleu, le ciel, et grand, l’espoir !"),
        ("— Qu’il était bleu, le ciel, et grand l’espoir !", "— Qu’il était bleu, le ciel, et grand, l’espoir !"),
    ],
    ("Paul Verlaine", "Écoutez la chanson bien douce"): [
        ("Elle dit, la voix reconnue.\nQue la bonté c’est notre vie.", "Elle dit, la voix reconnue,\nQue la bonté c’est notre vie,"),
    ],
    # Corbière
    ("Tristan Corbière", "Le Crapaud"): [
        (". . . . . . . . . . . . . . . . . . . . Bonsoir", "…\nBonsoir"),
        ("… Bonsoir", "…\nBonsoir"),
    ],
    ("Tristan Corbière", "Rondel (« Il fait noir, enfant, voleur d’étincelles ! »)"): [
        ("Dors : Il pèse peu", "Dors : il pèse peu"),
    ],
    # Germain Nouveau
    ("Germain Nouveau", "Les Mains"): [
        ("fondant leur pâleurs mates", "fondant leurs pâleurs mates"),
        ("Celle de l’humble vieille", "Celles de l’humble vieille"),
        ("Ce sont-vos mains", "Ce sont vos mains"),
        ("ta rêverie aux anges,\n\nLe cœur gonflé", "ta rêverie aux anges,\nLe cœur gonflé"),
    ],
    # Rimbaud
    # Base text: Poésies complètes, Vanier, 1895 (cached). Every emendation below is a reading printed in a
    # second public-domain witness now in the cache:
    #   [PM1904] Verlaine, Œuvres complètes, t. IV (Les Poètes maudits), Vanier-Messein, 1904
    #            = fr.wikisource « Les Poètes maudits/Arthur Rimbaud »
    #   [B1912]  P. Berrichon, Jean-Arthur Rimbaud le poète, Mercure de France, 1912
    #            = fr.wikisource « Page:Berrichon - Jean-Arthur Rimbaud, 1912.djvu/118 » à 121, 164
    # Two unwitnessed v1.1.1 retouches were withdrawn (« démarrées » without comma, « braises ! »).
    ("Arthur Rimbaud", "Le Bateau ivre"): [
        ("et latescent,", "et lactescent,"),                    # [B1912] p. 118
        ("le muffle aux Océans", "le mufle aux Océans"),        # [PM1904]
        ("mers avec lenteur,", "mers avec lenteurs,"),          # [PM1904] (rime : chanteurs)
        ("Presqu’île", "Presque île"),                          # [PM1904]
        ("Plante folle,", "Planche folle,"),                    # [PM1904], [B1912] p. 120
        ("plein de tristesse,", "plein de tristesses,"),        # [PM1904]
    ],
    ("Arthur Rimbaud", "Voyelles"): [
        ("Qui bombillent", "Qui bombinent"),                    # [B1912] p. 164
    ],
    # Witness: the autograph itself, BnF NAF 14123 f. 24 (facsimile + transcription on fr.wikisource,
    # « Page:Rimbaud - Les Illuminations, ms, NAF 14123.djvu/54 », image kept in witnesses/); the word
    # is missing from the 1886 La Vogue printing followed for the rest of the text.
    ("Arthur Rimbaud", "Aube"): [
        ("Je ris au wasserfall qui", "Je ris au wasserfall blond qui"),
    ],
    ("Arthur Rimbaud", "Chanson de la plus haute tour"): [
        ("A tout asservie,", "À tout asservie,"),
    ],
    ("Arthur Rimbaud", "L’Éternité"): [
        ("Quoi ? - L’Éternité.", "Quoi ? — L’Éternité."),
    ],
    # Rodenbach
    ("Georges Rodenbach", "La langueur du dimanche et son morose ennui"): [
        ("— Ah ! Les bonheurs", "— Ah ! les bonheurs"),
    ],
    # Verhaeren
    ("Émile Verhaeren", "Les Heures claires (« Ô la splendeur de notre joie »)"): [
        ("Plânant", "Planant"),
        ("Planant, ainsi que des présages,\n\nDans le ciel clair du paysage.", "Planant, ainsi que des présages,\nDans le ciel clair du paysage."),
        ("Ni ce jardin, où le ciel trame\n\nCe climat cher à nos deux âmes.", "Ni ce jardin, où le ciel trame\nCe climat cher à nos deux âmes."),
    ],
    ("Émile Verhaeren", "Un matin"): [
        ("et s’exalter les roses.", "et s’exalter les roses ?"),
    ],
    ("Émile Verhaeren", "Le Port"): [
        ("les doigs ouverts", "les doigts ouverts"),
        ("d’airain de marbre et de basalte.", "d’airain, de marbre et de basalte."),
        (
            "À l’heure où l’ombre emplit les soirs océaniques.\nToute la mer va vers la ville !",
            "À l’heure où l’ombre emplit les soirs océaniques.\n\nToute la mer va vers la ville !",
        ),
        (
            "Dardent les réseaux noirs des vipères mortelles.\nSon port est fabuleux",
            "Dardent les réseaux noirs des vipères mortelles.\n\nSon port est fabuleux",
        ),
    ],
    ("Émile Verhaeren", "Le Vent"): [
        ("Sur la bruyère longue infiniment.", "Sur la bruyère longue infiniment,"),
        ("Voici le vent.\nLe vent sauvage", "Voici le vent,\nLe vent sauvage"),
        ("Les sceaux de fer", "Les seaux de fer"),
        ("Les sceaux et les poulies", "Les seaux et les poulies"),
        ("leurs loques falote", "leurs loques falotes"),
    ],
    # Marie Krysinska
    ("Marie Krysinska", "Villanelle (« Vous êtes la grâce jeune des matins »)"): [
        ("Rosés fanées !", "Roses fanées !"),
    ],
    ("Marie Krysinska", "Marie"): [
        ("Et lui dit « Salut, Marie,", "Et lui dit : « Salut, Marie,"),
    ],
    # Albert Samain
    ("Albert Samain", "Keepsake"): [
        ("qui rêve au fond des bois,\nLa mer Tyrrhénienne", "qui rêve au fond des bois.\nLa mer Tyrrhénienne"),
    ],
    # Jules Laforgue
    ("Jules Laforgue", "Complainte du Roi de Thulé"): [
        ("un certain Voile.\nDe vive toile", "un certain Voile,\nDe vive toile"),
    ],
    ("Jules Laforgue", "Complainte de l’oubli des morts"): [
        ("Vous dont la mère est morte.", "Vous dont la mère est morte,"),
    ],
    ("Jules Laforgue", "Complainte des pianos qu’on entend dans les quartiers aisés"): [
        ("« — Seul oreiller !", "— « Seul oreiller !"),
    ],
    ("Jules Laforgue", "Dimanches (« C’est l’automne, l’automne, l’automne »)"): [
        ("Ô merveille.\nReste cachée", "Ô merveille,\nReste cachée"),
    ],
    # Louis Duchosal
    ("Louis Duchosal", "Lied (« C’est le temps d’hiver, pauvre cœur »)"): [
        ("stridentes et brèves.\nDes voix graves", "stridentes et brèves,\nDes voix graves"),
        ("comme en une tombe.\nGît,", "comme en une tombe,\nGît,"),
    ],
    # Henri de Régnier
    ("Henri de Régnier", "Odelette (« Si j’ai parlé de mon amour »)"): [
        ("tes mains fraîches.\nEt c’est ton ombre", "tes mains fraîches,\nEt c’est ton ombre"),
    ],
    # Francis Jammes
    ("Francis Jammes", "Avec ton parapluie bleu et tes brebis sales"): [
        ("L’esprit de Dieu", "l’esprit de Dieu"),
    ],
    ("Francis Jammes", "La Salle à manger"): [
        ("— comment allez-vous, monsieur Jammes ?", "— Comment allez-vous, monsieur Jammes ?"),
    ],
    # Paul Valéry
    ("Paul Valéry", "Le Vin perdu"): [
        ("Songeant au sang, versant le vin,", "Songeant au sang, versant le vin ?"),
    ],
    ("Paul Valéry", "Féerie"): [
        ("Est-ce vivre ?… O désert de volupté pâmée,", "Est-ce vivre ?… Ô désert de volupté pâmée,"),
    ],
    # Lucie Delarue-Mardrus
    ("Lucie Delarue-Mardrus", "De retour (« Sur les quais de Rouen dont la masse s’allège »)"): [
        ("loin du large où l’on tangue.\nHeureuse,", "loin du large où l’on tangue,\nHeureuse,"),
    ],
    # O. V. de L. Milosz
    ("Oscar Vladislas de Lubicz-Milosz", "Tous les morts sont ivres"): [
        ("aux morts de Lofoten,", "aux morts de Lofoten."),
    ],
    ("Oscar Vladislas de Lubicz-Milosz", "La Charrette"): [
        ("sous la pluie. Plus tard.\nDans le terrible", "sous la pluie. Plus tard,\nDans le terrible"),
        ("hennissement si pur.\nSi clair !", "hennissement si pur,\nSi clair !"),
    ],
    # Émile Nelligan
    ("Émile Nelligan", "Soir d’hiver"): [
        ("où-vis-je ? où vais-je ?", "Où vis-je ? où vais-je ?"),
        ("que j’ai, que j’ai.", "que j’ai, que j’ai !"),
    ],
    ("Émile Nelligan", "Clair de lune intellectuel"): [
        ("au soupir de fontaines", "au soupir des fontaines"),
    ],
    ("Émile Nelligan", "La Romance du vin"): [
        ("éclat de gaîté verte\nÔ le beau soir", "éclat de gaîté verte.\nÔ le beau soir"),
    ],
    # Guillaume Apollinaire — Les Colchiques, Automne malade, La Jolie Rousse
    ("Guillaume Apollinaire", "Les Colchiques"): [
        (
            "couleur de tes paupières\n\nQui battent comme les fleurs battent au vent dément",
            "couleur de tes paupières\nQui battent comme les fleurs battent au vent dément",
        ),
    ],
    ("Guillaume Apollinaire", "Automne malade"): [
        (
            "Toutes leurs larmes en automne feuille à feuille\nLes feuilles\nQu’on foule",
            "Toutes leurs larmes en automne feuille à feuille\n\nLes feuilles\nQu’on foule",
        ),
    ],
    ("Guillaume Apollinaire", "La Jolie Rousse"): [
        (
            "Me voici devant tous un homme plein de sens\n\nConnaissant la vie",
            "Me voici devant tous un homme plein de sens\nConnaissant la vie",
        ),
        (
            "Entre nous et pour nous mes amis\n\nJe juge cette longue querelle",
            "Entre nous et pour nous mes amis\nJe juge cette longue querelle",
        ),
        (
            "De l’Ordre et de l’Aventure\nVous dont la bouche est faite",
            "De l’Ordre et de l’Aventure\n\nVous dont la bouche est faite",
        ),
        (
            "Nous ne sommes pas vos ennemis\n\nNous voulons vous donner",
            "Nous ne sommes pas vos ennemis\nNous voulons vous donner",
        ),
    ],
    # Paul-Jean Toulet
    ("Paul-Jean Toulet", "Dans Arle, où sont les Aliscams"): [
        ("a. Dans Arle", "Dans Arle"),
    ],
    # Cécile Sauvage
    ("Cécile Sauvage", "Ô fruit sauvage et vert…"): [
        ("moëlleux", "moelleux"),
    ],
}


# Explicit continuous single-block verse poems (no blank lines inside!)
SINGLE_BLOCK_POEMS: set[tuple[str, str]] = {
    ("Victor Hugo", "La Conscience"),
    ("Victor Hugo", "Après la bataille"),
    ("Stéphane Mallarmé", "Apparition"),
    ("Stéphane Mallarmé", "Brise marine"),
    ("Paul Verlaine", "Soleils couchants"),
    ("Leconte de Lisle", "Le Rêve du jaguar"),
    ("Alphonse de Lamartine", "Le Papillon"),
    ("Renée Vivien", "Épitaphe (« Doucement tu passas du sommeil à la mort »)"),
    ("Hégésippe Moreau", "La Voulzie"),
    ("Léon Dierx", "Soir d’octobre"),
}

# Explicit uniform stanza sizes (in lines) for poems where Wikisource DjVu pages had erratic breaks
UNIFORM_STANZA_SIZES: dict[tuple[str, str], int] = {
    ("Victor Hugo", "Booz endormi"): 4,
    ("Victor Hugo", "Oceano Nox"): 6,
    ("Victor Hugo", "Extase"): 6,
    ("Paul Valéry", "Palme"): 10,
    ("Arthur Rimbaud", "Chanson de la plus haute tour"): 6,
    ("Tristan L’Hermite", "La Comédie des fleurs"): 6,
    ("Alfred de Vigny", "L’Esprit pur"): 7,
    ("Alphonse de Lamartine", "Le Lac"): 4,
    ("Gérard de Nerval", "Fantaisie"): 4,
    ("Alfred de Musset", "Adieux à Suzon"): 9,
    ("Pierre-Jean de Béranger", "Le Roi d’Yvetot"): 10,
    ("Pierre-Jean de Béranger", "Les Hirondelles"): 8,
    ("Catherine Pozzi", "Ave"): 5,
    ("François de Malherbe", "Chanson (« Ils s’en vont, ces rois de ma vie »)"): 8,
    ("Alice de Chambrier", "L’Automne"): 4,
    ("Alice de Chambrier", "Confiance"): 4,
    ("Marie Krysinska", "Villanelle (« Vous êtes la grâce jeune des matins »)"): 3,
    ("Guillaume Apollinaire", "Crépuscule"): 4,
    ("Albert Samain", "Mon âme est une infante en robe de parade"): 4,
}


def normalize_french_typography_and_orthography(text: str, is_prose: bool = False, medieval_edition: bool = False) -> str:
    """Apply consistent French typographic normalization (and 19th-century orthography normalization on modern texts)."""
    # 1. Characters, apostrophes, dashes, ellipses
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"[\u00ad\ufeff\u200b\u200c\u200d\u200e\u200f]", "", t)
    t = t.replace("ſ", "s")
    t = t.replace("'", "’").replace("ʼ", "’")
    t = t.replace("―", "—").replace("–", "—")
    t = re.sub(r"—{2,}", "—", t)
    t = re.sub(r"(?<!\S)-(?=\s)", "—", t)
    t = t.replace(" - ", " — ")
    # Convert spaced dot-leader lines (e.g. ". . . . . . . .") to a single ellipsis line "…"
    t = re.sub(r"(?m)^[ \t]*(?:\.\s*){4,}[ \t]*$", "…", t)
    t = re.sub(r"(?:\.\s+){3,}\.", "… ", t)
    t = re.sub(r"\.{2,}", "…", t)
    t = re.sub(r"…{2,}", "…", t)
    t = re.sub(r"\s*&\s*", " et ", t)

    # 2. Ligatures & common 1830s spellings (NEVER applied to pre-1500 Middle French editions!)
    if not medieval_edition:
        lig_words = [
            (r"\bcoeur(s?)\b", r"cœur\1"), (r"\bCoeur(s?)\b", r"Cœur\1"),
            (r"\bsoeur(s?)\b", r"sœur\1"), (r"\bSoeur(s?)\b", r"Sœur\1"),
            (r"\bchoeur(s?)\b", r"chœur\1"), (r"\bChoeur(s?)\b", r"Chœur\1"),
            (r"\bboeuf(s?)\b", r"bœuf\1"), (r"\bBoeuf(s?)\b", r"Bœuf\1"),
            (r"\bvoeu(x?)\b", r"vœu\1"), (r"\bVoeu(x?)\b", r"Vœu\1"),
            (r"\boeuvre(s?)\b", r"œuvre\1"), (r"\bOeuvre(s?)\b", r"Œuvre\1"),
            (r"\boeil\b", "œil"), (r"\bOeil\b", "Œil"),
            (r"\bpoëte(s?)\b", r"poète\1"), (r"\bPoëte(s?)\b", r"Poète\1"),
            (r"\bpoëme(s?)\b", r"poème\1"), (r"\bPoëme(s?)\b", r"Poème\1"),
            (r"\bpoësie(s?)\b", r"poésie\1"), (r"\bPoësie(s?)\b", r"Poésie\1"),
            (r"\blong-temps\b", "longtemps"), (r"\bLong-temps\b", "Longtemps"),
            (r"\btrès-(?=[a-zà-öø-ÿœ])", "très "), (r"\bTrès-(?=[a-zà-öø-ÿœ])", "Très "),
            (r"\bcortége\b", "cortège"), (r"\bséve\b", "sève"),
            (r"\bsèché\b", "séché"),
            (r"\benfans\b", "enfants"), (r"\bEnfans\b", "Enfants"),
            (r"\bcharmans\b", "charmants"), (r"\bCharmans\b", "Charmants"),
            (r"\béclatans\b", "éclatants"), (r"\bÉclatans\b", "Éclatants"),
            (r"\bpleurans\b", "pleurants"), (r"\bPleurans\b", "Pleurants"),
            (r"\bvêtemens\b", "vêtements"), (r"\bmomens\b", "moments"),
            (r"\bsurveillans\b", "surveillants"),
            (r"\bame(s?)\b", r"âme\1"), (r"\bAme(s?)\b", r"Âme\1"),
            (r"\bconnait\b", "connaît"), (r"\bConnait\b", "Connaît"),
        ]
        for pat, rep in lig_words:
            t = re.sub(pat, rep, t)

        # 3. Uppercase vocative Ô at start of line or after punctuation/dash
        t = re.sub(r"(^|[\n«—]\s*)O\s+(?=[a-zà-öø-ÿœA-ZÀ-ÖØ-ÞŒ])", r"\1Ô ", t)

    # 4. Strip archaic continuation guillemets `» ` (including after `— `) at the beginning of verses (but never closing `»`)
    cleaned_lines = []
    for ln in t.split("\n"):
        # e.g. "\u2003» Suspendez votre cours !" or "— » J’y vois deux chevaliers" -> "— J’y vois deux chevaliers"
        ln = re.sub(r"^(\u2003*(?:—\s*)?)\s*»\s+(?=[A-ZÀ-ÖØ-ÞŒa-zà-öø-ÿœ—])", r"\1", ln)
        # Collapse multiple spaces inside line (preserving leading \u2003 indentation)
        m_ind = re.match(r"^(\u2003*)(.*)$", ln)
        lead, body = m_ind.group(1), m_ind.group(2).strip()
        body = re.sub(r"[ \t]{2,}", " ", body)
        # French spacing before high punctuation: ensure a single space before ! ? ; : (even if unspaced like 'hélas!')
        body = re.sub(r"(?<=[A-Za-zÀ-ÖØ-öø-ÿœŒ»)])([!?;:])", r" \1", body)
        body = re.sub(r"\s+([!?;:])", r" \1", body)
        body = re.sub(r"«\s*", "« ", body)
        body = re.sub(r"\s*»", " »", body)
        cleaned_lines.append((lead + body) if body else "")

    # Strip Wikisource DjVu drop-cap / block-centering artifact where line 0 has no \u2003 while >=85% of lines 1..N share \u2003+
    non_empty_idx = [idx for idx, l in enumerate(cleaned_lines) if l]
    if len(non_empty_idx) >= 4 and not cleaned_lines[non_empty_idx[0]].startswith("\u2003"):
        rest = [cleaned_lines[idx] for idx in non_empty_idx[1:]]
        indented_rest = [l for l in rest if l.startswith("\u2003")]
        if len(indented_rest) >= 0.85 * len(rest):
            min_em = min(len(re.match(r"^(\u2003+)", l).group(1)) for l in indented_rest)
            cleaned_lines = [l[min_em:] if l.startswith("\u2003" * min_em) else l for l in cleaned_lines]

    t = "\n".join(cleaned_lines)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t


def apply_philological_edition(
    author: str,
    title: str,
    extracted: str | None,
    style: str = "",
    is_prose: bool = False,
    medieval_edition: bool = False,
) -> str | None:
    key = (author, title)
    if key in CURATED_TEXTS:
        t = CURATED_TEXTS[key]
    else:
        if not extracted:
            return None
        t = extracted

    t = normalize_french_typography_and_orthography(t, is_prose=is_prose, medieval_edition=medieval_edition)

    # Apply targeted poem patches
    if key in TEXT_PATCHES:
        for old_s, new_s in TEXT_PATCHES[key]:
            t = t.replace(old_s, new_s)

    # Remove standalone ENVOI / ENVOY lines while keeping stanza separation
    lines = t.split("\n")
    filtered = []
    for ln in lines:
        if re.match(r"^(?:ENVOI\.?|ENVOY\.?|FIN\.?)$", ln.strip(), re.IGNORECASE):
            if filtered and filtered[-1].strip():
                filtered.append("")
            continue
        filtered.append(ln)
    t = "\n".join(filtered)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()

    # Enforce single-block continuous poems where authorial
    if key in SINGLE_BLOCK_POEMS:
        v_lines = [ln for ln in t.split("\n") if ln.strip()]
        t = "\n".join(v_lines)

    # Enforce uniform stanza sizes where specified (only if total non-Roman lines divides cleanly)
    if key in UNIFORM_STANZA_SIZES and key != ("Albert Samain", "Mon âme est une infante en robe de parade"):
        sz = UNIFORM_STANZA_SIZES[key]
        v_lines = [ln for ln in t.split("\n") if ln.strip() and ln.strip() != "*"]
        if len(v_lines) % sz == 0:
            chunks = ["\n".join(v_lines[i: i + sz]) for i in range(0, len(v_lines), sz)]
            t = "\n\n".join(chunks)

    # Enforce 4+4+3+3 on 14-line French sonnets if unsplit [14] or mis-split (unless already valid [4,4,3,3] or [4,4,6])
    if style == "sonnet" and not is_prose:
        stanzas = [st for st in t.split("\n\n") if st.strip()]
        st_sizes = [len([l for l in st.split("\n") if l.strip()]) for st in stanzas]
        v_lines = [ln for ln in t.split("\n") if ln.strip()]
        if len(v_lines) == 14 and st_sizes not in ([4, 4, 3, 3], [4, 4, 6]):
            t = "\n\n".join([
                "\n".join(v_lines[0:4]),
                "\n".join(v_lines[4:8]),
                "\n".join(v_lines[8:11]),
                "\n".join(v_lines[11:14]),
            ])

    return t
