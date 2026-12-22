#!/usr/bin/env python3
"""
Text normaliser and poem-level patch dictionary for the 365-poem Spanish public-domain anthology.

What this file holds, plainly:
- VERBATIM_CURATED_TEXTS: poems keyed in by hand from the cached source (OCR books, pages with broken
  layout). They are not extracted mechanically; tools/collate_strict.py is the check against the cache.
- SPECIFIC_TEXT_PATCHES: per-poem replacements applied to mechanically extracted texts: typography,
  accents, and corrections of slips of the transcription.
- WITNESSED_READINGS: every place where the published text knowingly differs by a word from its declared
  source. Each one names the second witness that carries the adopted reading; the build refuses to run
  if an adopted reading is missing from the built poem. Evidence is kept in tools/corpus/es/witnesses/.
"""

import re

# Verbatim verified texts for newly added canonical Latin American & Golden-Age poems
# from digitized pre-1931 editions (Internet Archive, Cervantes Virtual, Gutenberg #41810/#65880)
# and completely reconstructed texts where Wikisource had heavy OCR / layout corruption.
VERBATIM_CURATED_TEXTS: dict[str, str] = {
    # --- Romancero viejo (Oxford Book of Spanish Verse, 1913, #48, 7 long ballad lines) ---
    "anon_romance_del_prisionero": """\
Por el mes era de mayo, cuando hace la calor,
cuando canta la calandria y responde el ruiseñor,
cuando los enamorados van a servir al amor,
sino yo, triste, cuitado, que vivo en esta prisión,
que ni sé cuándo es de día, ni cuándo las noches son,
sino por una avecilla que me cantaba al albor:
matómela un ballestero; ¡dele Dios mal galardón!""",


    "santillana_lozoyuela": """\
Después que nací,
no ví tal serrana
como esta mañana.

Allá en la vegüela
a Mata'l Espino,
en ese camino
que va a Loçoyuela,
de guissa la vy
que me fizo gana
la fruta tenprana.

Garnacha traía
de oro, presada
con broncha dorada,
que bien parecía.
A ella volví
diziendo: --"Loçana,
¿e soys vos villana?"

--"Sí soy, cavallero;
si por mí lo avedes,
decit ¿qué queredes?,
fablat verdadero."
Yo le dixe assí:
--"Juro por Santana
que no soys villana."
""",

    # --- Juan del Encina (modernised, no rubric 'Fin') ---
    "encina_mas_vale_trocar": """\
Más vale trocar
plazer por dolores
que estar sin amores.

Donde es gradecido
es dulce el morir;
bivir en olvido,
aquél no es bivir;
mejor es sufrir
passión y dolores
que estar sin amores.

Es vida perdida
bivir sin amar
y más es que vida
saberla emplear;
mejor es penar
sufriendo dolores
que estar sin amores.

La muerte es vitoria
do bive afición,
que espera aver gloria
quien sufre passión;
más vale presión
de tales dolores
que estar sin amores.

El ques más penado
más goza de amor,
quel mucho cuydado
le quita el temor;
assí ques mejor
amar con dolores
que estar sin amores.

No teme tormento
quien ama con fe,
si su pensamiento
sin causa no fue;
aviendo por qué
más valen dolores
que estar sin amores.

Amor que no pena
no pida plazer,
pues ya le condena
su poco querer;
mejor es perder
plazer por dolores
que estar sin amores.""",

    # --- Gil Vicente ---
    "vicente_cancion_cuna": """\
Ro, ro, ro,
nuestro Dios y Redentor,
¡no lloréis, que dais dolor
a la Virgen que os parió!
Ro, ro, ro.

Niño, Hijo de Dios Padre,
Padre de todas las cosas,
cesen las lágrimas vuesas;
no llorará vuestra Madre,
pues sin dolor os parió.
Ro, ro, ro,
¡no le deis vos pena, no!

¡Ora, Niño: ro, ro, ro!
Nuestro Dios y Redentor,
¡no lloréis, que dais dolor
a la Virgen que os parió!
Ro, ro, ro.""",

    # --- Santa Teresa de Jesús (authentic 9 lines from her breviary, PG #41810 p. 85) ---
    "teresa_nada_te_turbe": """\
Nada te turbe,
nada te espante,
todo se pasa,
Dios no se muda;
la paciencia
todo lo alcanza;
quien a Dios tiene
nada le falta:
solo Dios basta.""",

    # --- Fernando de Herrera (PG #41810 p. 86) ---
    "herrera_lepanto": """\
Hondo Ponto, que bramas atronado
con tumulto y terror, del turbio seno
saca el rostro, de torpe miedo lleno;
mira tu campo arder ensangrentado,

y junto en este cerco y encontrado
todo el cristiano esfuerzo y sarraceno,
y cubierto de humo y fuego y trueno,
huir temblando el impío quebrantado.

Con profundo murmurio la victoria
mayor celebra que jamás vio el cielo,
y más dudosa y singular hazaña;

y di que solo mereció la gloria
que tanto nombre da a tu sacro suelo
el joven de Austria y el valor de España.""",

    "herrera_sevilla": """\
Reina del grande Océano dichosa,
sin quien a España falta la grandeza,
a quien valor, ingenio y la nobleza
hacen más estimada y generosa,

¿cuál diré que tú seas, luz hermosa
de Europa? Tierra no, que tu riqueza
y gloria no se cierra en su estrecheza;
cielo sí, de virtud maravillosa.

Oye y se espanta y no te cree el que mira
tu poder y abundancia; de tal modo
con la presencia ve menor la fama.

No ciudad, eres orbe; en ti se admira
junto cuanto en las otras se derrama,
parte de España, más mejor que el todo.""",

    # --- Baltasar del Alcázar (PG #41810 p. 131) ---
    "alcazar_el_sueno": """\
No es el sueño cierto lance;
sus caprichos tiene el sueño:
ya lo alcanza presto el dueño,
ya no puede dalle alcance.

Este tan vario accidente
suele a veces dar disgusto;
yo le corrijo y ajusto
con el aviso siguiente:

Cuando el sueño se detiene,
rezo para reposar,
y en comenzando a rezar
en el mismo punto viene.

Si carga más que debía,
pienso en las sumas que debo,
y el sueño huye de nuevo
como la sombra del día.

Ved el áspero y cruel
cuán manso sigue mi indicio,
y con cuán poco artificio
hago lo que quiero de él;

con tanta puntualidad,
que, como galán y dama,
tenemos a mesa y cama
perpetua conformidad.

Revelóme este secreto
una vieja de Antequera,
y desde la vez primera
hizo verdadero efeto.

Y así, por larga experiencia,
he venido a conocer
que con rezar y deber
se repara esta dolencia.""",

    # --- Miguel de Cervantes (PG #41810 pp. 134–135, Don Quijote I, 1605) ---
    "cervantes_marinero_soy": """\
Marinero soy de amor,
y en su piélago profundo
navego sin esperanza
de llegar a puerto alguno.

Siguiendo voy a una estrella
que desde lejos descubro,
más bella y resplandeciente
que cuantas vio Palinuro.

Y no sé adónde me guía,
y así navego confuso,
el alma a mirarla atenta,
cuidadosa y con descuido.

Recatos impertinentes,
honestidad contra el uso,
son nubes que me la encubren
cuando más verla procuro.

¡Oh clara y luciente estrella,
en cuya lumbre me apuro!
Al punto que te me encubras,
será de mi muerte el punto.""",

    "cervantes_almas_dichosas": """\
Almas dichosas que del mortal velo
libres y exentas, por el bien que obrastes,
desde la baja tierra os levantastes
a lo más alto y lo mejor del cielo,

y, ardiendo en ira y en honroso celo,
de los cuerpos la fuerza ejercitastes,
que en propia y sangre ajena colorastes
el mar vecino y arenoso suelo;

primero que el valor faltó la vida
en los cansados brazos, que, muriendo,
con ser vencidos llevan la victoria.

Y esta vuestra mortal, triste caída
entre el muro y el hierro os va adquiriendo
fama que el mundo os da, y el cielo gloria.""",

    # --- Pedro Espinosa (PG #41810 p. 156, Flores de poetas ilustres, 1605) ---
    "espinosa_estas_purpureas_rosas": """\
Estas purpúreas rosas que a la Aurora
se le cayeron hoy del blanco seno,
y un vaso de pintadas flores lleno,
¡oh dulces auras!, os ofrezco agora,

si defendéis de mi divina Flora
con vuestras alas el color moreno
del sol, que, ardiente y de piedad ajeno,
su rostro ofende porque el campo dora.

¡Oh hijas de la tierra peregrinas!
Mirad si tiene mayo en su guirnalda
más frescas rosas, más bizarras flores:

llorando les dio el alba perlas finas,
el sol colores, mi afición la falda
de mi hermosa Flora, y ella olores.""",

    # --- Conde de Villamediana (PG #41810 p. 144, Obras, 1629) ---
    "villamediana_el_que_fuere_dichoso": """\
El que fuere dichoso será amado,
y yo en amar no quiero ser dichoso,
teniendo mi desvelo generoso
a dicha ser por vos tan desdichado.

Solo es servir, servir sin ser premiado;
cerca está de grosero el venturoso;
seguir el bien a todos es forzoso:
yo solo sigo el bien sin ser forzado.

No he menester ventura por amaros;
amo de vos lo que de vos entiendo,
no lo que espero, porque nada espero.

Llévame el conoceros a adoraros;
servir más por servir solo pretendo:
de vos no quiero más que lo que os quiero.""",

    # --- Luis de Góngora (Nativity villancico, PG #41810 p. 142 & Varia imaginación) ---
    "gongora_caido_se_le_ha_un_clavel": """\
Caído se le ha un clavel
hoy a la Aurora del seno:
¡qué glorioso que está el heno,
porque ha caído sobre él!

Cuando el silencio tenía
todas las cosas del suelo,
y coronado de hielo
reinaba la noche fría,
en medio la monarquía
de tiniebla tan cruel,
¡caído se le ha un clavel!

De un solo clavel ceñida
la Virgen, Aurora bella,
al mundo le dio, y ella
quedó cual antes florida;
a la púrpura caída
siempre fue el heno fiel:
¡caído se le ha un clavel!

El heno, pues, que fue dino,
a pesar de tantas nieves,
de ver en sus brazos leves
este rosicler divino,
para su lecho fue lino,
oro para su dosel:
¡caído se le ha un clavel!""",

    "gongora_varia_imaginacion": """\
Varia imaginación que, en mil intentos,
a pesar gastas de tu triste dueño
la dulce munición del blando sueño,
alimentando vanos pensamientos,

pues traes los espíritus atentos
solo a representarme el grave ceño
del rostro dulcemente zahareño
(gloriosa suspensión de mis tormentos),

el sueño (autor de representaciones),
en su teatro, sobre el viento armado,
sombras suele vestir de bulto bello.

Síguelo; mostraráte el rostro amado,
y engañarán un rato tus pasiones
dos bienes, que serán dormir y vello.""",

    # --- Lope de Vega (Nativity Canción de la Virgen, PG #41810 p. 147, Pastores de Belén, 1612) ---
    "lope_pues_andais_en_las_palmas": """\
Pues andáis en las palmas,
ángeles santos,
que se duerme mi Niño,
tened los ramos.

Palmas de Belén
que mueven airados
los furiosos vientos
que suenan tanto:
no le hagáis ruido,
corred más paso,
que se duerme mi Niño,
tened los ramos.

El Niño divino,
que está cansado
de llorar en la tierra
por su descanso,
sosegar quiere un poco
del tierno llanto.
Que se duerme mi Niño,
tened los ramos.

Rigurosos hielos
le están cercando;
ya veis que no tengo
con qué guardarlo.
Ángeles divinos
que vais volando,
que se duerme mi Niño,
tened los ramos.""",

    "lope_desmayarse": """\
Desmayarse, atreverse, estar furioso,
áspero, tierno, liberal, esquivo,
alentado, mortal, difunto, vivo,
leal, traidor, cobarde y animoso;

no hallar fuera del bien centro y reposo,
mostrarse alegre, triste, humilde, altivo,
enojado, valiente, fugitivo,
satisfecho, ofendido, receloso;

huir el rostro al claro desengaño,
beber veneno por licor süave,
olvidar el provecho, amar el daño;

creer que el cielo en un infierno cabe,
dar la vida y el alma a un desengaño;
¡esto es amor!, quien lo probó lo sabe.""",

    "quevedo_a_una_nariz": """\
Érase un hombre a una nariz pegado,
érase una nariz superlativa,
érase una nariz sayón y escriba,
érase un peje espada muy barbado.

Era un reloj de sol mal encarado,
érase una alquitara pensativa,
érase un elefante boca arriba,
era Ovidio Nasón más narizado.

Érase un espolón de una galera,
érase una pirámide de Egito,
las doce tribus de narices era.

Érase un naricísimo infinito,
muchísimo nariz, nariz tan fiera
que en la cara de Anás fuera delito.""",

    "rivas_el_alamo_derribado": """\
Gallardo alzaba la pomposa frente
hiedras y antiguas parras tremolando,
el álamo de Alcides, despreciando
la parda nube, y trueno y rayo ardiente;

cuando de la alta sierra de repente
desprendido huracán bajó silbando,
que el ancho tronco por el pie tronchando,
lo arrebató en su rápida corriente.

Ejemplo sea del mortal, que vano
se alza orgulloso hasta tocar la luna,
y se juzga seguro en su altiveza:

cuando esté más soberbio y más ufano
vendrá un contrario soplo de fortuna
y adiós oro, poder, favor, grandeza.""",

    # --- Pedro Calderón de la Barca (El príncipe constante, 1636) ---
    "calderon_a_las_estrellas": """\
Esos rasgos de luz, esas centellas
que cobran con amagos superiores
alimentos del sol en resplandores,
aquello viven que se duele de ellas.

Flores nocturnas son; aunque tan bellas,
efímeras padecen sus ardores,
pues si un día es el siglo de las flores,
una noche es la edad de las estrellas.

De esa, pues, primavera fugitiva
ya nuestro mal, ya nuestro bien se infiere:
registro es nuestro, o muera el sol o viva.

¿Qué duración habrá que el hombre espere,
o qué mudanza habrá que no reciba
de astro que cada noche nace y muere?""",

    # --- Samaniego & Iriarte (4 modernised fables) ---
    "iriarte_burro_flautista": """\
Esta fabulilla,
salga bien o mal,
me ha ocurrido ahora
por casualidad.

Cerca de unos prados
que hay en mi lugar,
pasaba un borrico
por casualidad.

Una flauta en ellos
halló, que un zagal
se dejó olvidada
por casualidad.

Acercóse a olerla
el dicho animal,
y dio un resoplido
por casualidad.

En la flauta el aire
se hubo de colar,
y sonó la flauta
por casualidad.

—«¡Oh! —dijo el borrico—,
¡qué bien sé tocar!
¡Y dirán que es mala
la música asnal!»

Sin reglas del arte,
borriquitos hay
que una vez aciertan
por casualidad.""",

    "iriarte_oso_mona_cerdo": """\
Un oso con que la vida
ganaba un piamontés,
la no muy bien aprendida
danza ensayaba en dos pies.

Queriendo hacer de persona,
dijo a una mona: —«¿Qué tal?»
Era perita la mona,
y respondióle: —«Muy mal.»

—«Yo creo —replicó el oso—
que me haces poco favor.
¿Pues qué?, ¿mi aire no es garboso?
¿No hago el paso con primor?»

Estaba el cerdo presente,
y dijo: —«¡Bravo! ¡Bien va!
Bailarín más excelente
no se ha visto ni verá.»

Echó el oso, al oír esto,
sus cuentas allá entre sí,
y con ademán modesto
hubo de exclamar así:

—«Cuando me desaprobaba
la mona, llegué a dudar;
mas, ya que el cerdo me alaba,
muy mal debo de bailar.»

Guarde para su regalo
esta sentencia un autor:
si el sabio no aprueba, ¡malo!
Si el necio aplaude, ¡peor!""",

    "samaniego_cigarra_hormiga": """\
Cantando la cigarra
pasó el verano entero,
sin hacer provisiones
allá para el invierno.
Los fríos la obligaron
a guardar el silencio
y a acogerse al abrigo
de su estrecho aposento.
Viose desproveída
del preciso sustento,
sin mosca, sin gusano,
sin trigo, sin centeno.

Habitaba la hormiga
allí tabique en medio,
y con mil expresiones
de atención y respeto
la dijo: —«Doña Hormiga,
pues que en vuestros graneros
sobran las provisiones
para vuestro alimento,
prestad alguna cosa
con que viva este invierno
esta triste cigarra
que, alegre en otro tiempo,
nunca conoció el daño,
nunca supo temerlo.
No dudéis en prestarme,
que fielmente prometo
pagaros con ganancias,
por el nombre que tengo.»

La codiciosa hormiga
respondió con denuedo,
ocultando a la espalda
las llaves del granero:
—«¡Yo prestar lo que gano
con un trabajo inmenso!
Dime, pues, holgazana,
¿qué has hecho en el buen tiempo?»
—«Yo —dijo la cigarra—
a todo pasajero
cantaba alegremente,
sin cesar ni un momento.»
—«¡Hola! ¿Conque cantabas
cuando yo andaba al remo?
Pues ahora, que yo como,
baila, pese a tu cuerpo.»""",

    "samaniego_la_lechera": """\
Llevaba en la cabeza
una lechera el cántaro al mercado
con aquella presteza,
aquel aire sencillo, aquel agrado,
que va diciendo a todo el que lo advierte:
«¡Yo sí que estoy contenta con mi suerte!»

Porque no apetecía
más compañía que su pensamiento,
que alegre le ofrecía
inocentes ideas de contento,
marchaba sola la feliz lechera,
y decía entre sí de esta manera:

«Esta leche vendida,
en limpio me dará tanto dinero,
y con esta partida
un canasto de huevos comprar quiero,
para sacar cien pollos, que al estío
me rodeen cantando el pío, pío.

Del importe logrado
de tanto pollo mercaré un cochino;
con bellota, salvado,
berza, castaña engordará sin tino,
tanto que puede ser que yo consiga
ver cómo se le arrastra la barriga.

Llevarélo al mercado;
sacaré de él sin duda buen dinero;
compraré de contado
una robusta vaca y un ternero,
que salte y corra toda la campaña,
hasta el monte cercano a la cabaña.»

Con este pensamiento
enajenada, brinca de manera
que a su salto violento
el cántaro cayó. ¡Pobre lechera!
¡Qué compasión! Adiós leche, dinero,
huevos, pollos, lechón, vaca y ternero.

¡Oh loca fantasía,
qué palacios fabricas en el viento!
Modera tu alegría,
no sea que, saltando de contento,
al contemplar dichosa tu mudanza,
quiebre tu cantarilla la esperanza.

No seas ambiciosa
de mejor o más próspera fortuna,
que vivirás ansiosa
sin que pueda saciarte cosa alguna.
No anheles impaciente el bien futuro:
mira que ni el presente está seguro.""",

    # --- José de Espronceda (Canción del pirata with full refrains) ---
    "espronceda_cancion_del_pirata": """\
Con diez cañones por banda,
viento en popa, a toda vela,
no corta el mar, sino vuela
un velero bergantín:
bajel pirata que llaman,
por su bravura, el Temido,
en todo mar conocido
del uno al otro confín.

La luna en el mar riela,
en la lona gime el viento,
y alza en blando movimiento
olas de plata y azul;
y ve el capitán pirata,
cantando alegre en la popa,
Asia a un lado, al otro Europa,
y allá a su frente Estambul:

«Navega, velero mío,
sin temor,
que ni enemigo navío,
ni tormenta, ni bonanza
tu rumbo a torcer alcanza,
ni a sujetar tu valor.

Veinte presas
hemos hecho
a despecho
del inglés,
y han rendido
sus pendones
cien naciones
a mis pies.

Que es mi barco mi tesoro,
que es mi dios la libertad,
mi ley, la fuerza y el viento,
mi única patria, la mar.

Allá muevan feroz guerra
ciegos reyes
por un palmo más de tierra;
que yo tengo aquí por mío
cuanto abarca el mar bravío,
a quien nadie impuso leyes.

Y no hay playa,
sea cualquiera,
ni bandera
de esplendor,
que no sienta
mi derecho
y dé pecho
a mi valor.

Que es mi barco mi tesoro,
que es mi dios la libertad,
mi ley, la fuerza y el viento,
mi única patria, la mar.

A la voz de “¡barco viene!”
es de ver
cómo vira y se previene
a todo trapo a escapar;
que yo soy el rey del mar,
y mi furia es de temer.

En las presas
yo divido
lo cogido
por igual;
solo quiero
por riqueza
la belleza
sin rival.

Que es mi barco mi tesoro,
que es mi dios la libertad,
mi ley, la fuerza y el viento,
mi única patria, la mar.

¡Sentenciado estoy a muerte!
Yo me río;
no me abandone la suerte,
y al mismo que me condena,
colgaré de alguna entena,
quizá en su propio navío.

Y si caigo,
¿qué es la vida?
Por perdida
ya la di,
cuando el yugo
del esclavo,
como un bravo,
sacudí.

Que es mi barco mi tesoro,
que es mi dios la libertad,
mi ley, la fuerza y el viento,
mi única patria, la mar.

Son mi música mejor
aquilones,
el estrépito y temblor
de los cables sacudidos,
del negro mar los bramidos
y el rugir de mis cañones.

Y del trueno
al son violento,
y del viento
al rebramar,
yo me duermo
sosegado,
arrullado
por el mar.

Que es mi barco mi tesoro,
que es mi dios la libertad,
mi ley, la fuerza y el viento,
mi única patria, la mar.»""",

    # --- Salomé Ureña (Dominican Republic, Poesías, 1880) ---
    "urena_el_ave_y_el_nido": """\
¿Por qué te asustas, ave sencilla?
¿Por qué tus ojos fijas en mí?
Yo no pretendo, pobre avecilla,
llevar tu nido lejos de aquí.

Aquí, en el hueco de piedra dura,
tranquila y sola te vi al pasar,
y traigo flores de la llanura
para que adornes tu libre hogar.

Pero me miras y te estremeces,
y el ala bates con inquietud,
y te adelantas, resuelta, a veces,
con amorosa solicitud.

Porque no sabes hasta qué grado
yo la inocencia sé respetar,
que es, para el alma tierna, sagrado
de tus amores el libre hogar.

¡Pobre avecilla! Vuelve a tu nido
mientras del prado me alejo yo;
en él mi mano lecho mullido
de hojas y flores te preparó.

Mas si tu tierna prole futura
en duro lecho miro al pasar,
con flores y hojas de la llanura
deja que adorne tu libre hogar.""",

    # --- Mercedes Matamoros & Juana Borrero (Cuba, Las cien mejores poesías cubanas, 1922, pp. 255 & 305) ---
    "matamoros_anhelos": """\
¡Quiero aromar tus rizos abundosos
con perfume embriagante de verbenas,
y tu cuello enlazar con las cadenas
ardientes de mis brazos amorosos!

¡Quiero encender con besos fervorosos
la sangre que circula por tus venas,
y trocar en fogosas las serenas
miradas de tus ojos luminosos!

Porque siempre han de ser, en mis amores,
venenosas las más fragantes flores,
borrascosos las noches y los días,

y así no olvidará sus horas bellas;
¡que siempre dejan en el mundo huellas
las tempestades locas y sombrías!""",

    "borrero_ultima_rima": """\
Yo he soñado en mis lúgubres noches,
en mis noches tristes de penas y lágrimas,
con un beso de amor imposible,
sin sed y sin fuego, sin fiebre y sin ansias.

Yo no quiero el deleite que enerva,
el deleite jadeante que abrasa,
y me causan hastío infinito
los labios sensuales que besan y manchan.

¡Oh mi amado, mi amado imposible,
mi novio soñado de dulce mirada,
cuando tú con tus labios me beses,
bésame sin fuego, sin fiebre y sin ansias!

¡Dame el beso soñado en mis noches,
en mis noches tristes de penas y lágrimas,
que me deje una estrella en los labios
y un tenue perfume de nardo en el alma!""",

    # --- Julián del Casal (Cuba, Hojas al viento 1890, Nieve 1892, Bustos y rimas 1893) ---
    "casal_elena": """\
Luz fosfórica entreabre claras brechas
en la celeste inmensidad, y alumbra
del foso en la fatídica penumbra
cuerpos hendidos por doradas flechas.

Cual humo frío de homicidas mechas
en la atmósfera densa se vislumbra
vapor disuelto que la brisa encumbra
a las torres de Ilión, escombros hechas.

Envuelta en veste de opalina gasa,
recamada de oro, desde el monte
de ruinas hacinadas en el llano,

indiferente a lo que en torno pasa,
mira Elena hacia el lívido horizonte,
irguiendo un lirio en la rosada mano.""",

    "casal_nostalgias": """\
Suspiro por las regiones
donde vuelan los alciones
sobre el mar,
y el soplo helado del viento
parece en su movimiento
sollozar;
donde la nieve que baja
del firmamento, amortaja
el verdor
de los campos olorosos
y de ríos caudalosos
el rumor;
donde ostenta siempre el cielo,
a través de aéreo velo,
color gris;
es más hermosa la luna
y cada estrella más que una
flor de lis.

Otras veces solo ansío
bogar en firme navío
y existir
en algún país remoto,
sin pensar en el ignoto
porvenir.
Ver otro cielo, otro monte,
otra playa, otro horizonte,
otro mar,
otros pueblos, otras gentes
de maneras diferentes
de pensar.
¡Ah!, si yo un día pudiera,
con qué júbilo partiera
para Argel,
donde tiene la hermosura
el color y la frescura
de un clavel.
Después fuera en caravana
por la llanura africana
bajo el sol
que, con sus vivos destellos,
pone un tinte a los camellos
tornasol.
Y cuando el día expirara,
mi árabe tienda plantara
en mitad
de la llanura ardorosa,
inundada de radiosa
claridad.
Cambiando de rumbo luego,
dejara el país del fuego
para ir
hasta el imperio florido
en que el opio da el olvido
del vivir.
Vegetara allí contento
de alto bambú corpulento
junto al pie,
o aspirando en rica estancia
la embriagadora fragancia
que da el té.
De la luna al claro brillo
iría al Río Amarillo
a esperar
la hora en que, el botón roto,
comienza la flor del loto
a brillar.
O mi vista deslumbrara
tanta maravilla rara
que el buril
de artista, ignorado y pobre,
graba en sándalo o en cobre
o en marfil.
Cuando tornara el hastío
en el espíritu mío
a reinar,
cruzando el inmenso piélago
fuera a taitiano archipiélago
a encallar,
a aquel en que vieja historia
asegura a mi memoria
que se ve
el lago en que un hada peina
los cabellos de la reina
Pomaré.
Así errabundo viviera
sintiendo toda quimera
rauda huir,
y hasta olvidando la hora
incierta y aterradora
de morir.

Mas no parto. Si partiera,
al instante yo quisiera
regresar.
¡Ay! ¿Cuándo querrá el destino
que yo pueda en mi camino
reposar?""",

    # --- José Santos Chocano (Peru, Alma América, 1906, archive.org/details/almaamricapoem00choc) ---
    "chocano_blason": """\
Soy el cantor de América autóctono y salvaje:
mi lira tiene un alma, mi canto un ideal.
Mi verso no se mece colgado de un ramaje
con un vaivén pausado de hamaca tropical…

Cuando me siento inca, le rindo vasallaje
al Sol, que me da el cetro de su poder real;
cuando me siento hispano y evoco el coloniaje,
parecen mis estrofas trompetas de cristal.

Mi fantasía viene de un abolengo moro:
los Andes son de plata, pero el león, de oro,
y las dos castas fundo con épico fragor.

La sangre es española e incaico es el latido;
¡y de no ser Poeta, quizás yo hubiese sido
un blanco aventurero o un indio emperador!""",

    "chocano_la_magnolia": """\
En el bosque, de aromas y de músicas lleno,
la magnolia florece delicada y ligera,
cual vellón que en las zarzas enredado estuviera
o cual copo de espuma sobre lago sereno.

Es un ánfora digna de un artífice heleno,
un marmóreo prodigio de la Clásica Era;
y destaca su fina redondez a manera
de una dama que luce descotado su seno.

No se sabe si es perla, ni se sabe si es llanto.
Hay entre ella y la luna cierta historia de encanto,
en la que una paloma pierde acaso la vida;

porque es pura y es blanca y es graciosa y es leve,
como un rayo de luna que se cuaja en la nieve
o como una paloma que se queda dormida…""",

    # --- Ricardo Jaimes Freyre (Bolivia, Castalia bárbara, 1899, archive.org/details/castaliabrbara00jaim, pp. 49–50 & 121) ---
    "freyre_aeternum_vale": """\
Un Dios misterioso y extraño visita la selva.
Es un Dios silencioso que tiene los brazos abiertos.
Cuando la hija de Nhor espoleaba su negro caballo,
le vio erguirse, de pronto, a la sombra de un añoso fresno.
Y sintió que se helaba su sangre
ante el Dios silencioso que tiene los brazos abiertos.

De la fuente de Imér, en los bordes sagrados, más tarde,
la Noche a los Dioses absortos reveló el secreto;
el Águila negra y los Cuervos de Odín escuchaban,
y los Cisnes que esperan la hora del canto postrero;
y a los Dioses mordía el espanto
de ese Dios silencioso que tiene los brazos abiertos.

En la selva agitada se oían extrañas salmodias;
mecía la encina y el sauce quejumbroso viento;
el bisonte y el alce rompían las ramas espesas,
y a través de las ramas espesas huían mugiendo.
En la lengua sagrada de Orga
despertaban del canto divino los divinos versos.

Thor, el rudo, terrible guerrero que blande la maza
—en sus manos es arma la negra montaña de hierro—,
va a aplastar, en la selva, a la sombra del árbol sagrado,
a ese Dios silencioso que tiene los brazos abiertos.
Y los Dioses contemplan la maza rugiente,
que gira en los aires y nubla la lumbre del cielo.

Ya en la selva sagrada no se oyen las viejas salmodias,
ni la voz amorosa de Freya cantando a lo lejos;
agonizan los Dioses que pueblan la selva sagrada,
y en la lengua de Orga se extinguen los divinos versos.
Solo, erguido a la sombra de un árbol,
hay un Dios silencioso que tiene los brazos abiertos.""",

    "freyre_siempre": """\
¡Tú no sabes cuánto sufro! ¡Tú, que has puesto más tinieblas
en mi noche, y amargura más profunda en mi dolor!
Tú has dejado, como el hierro que se deja en una herida,
en mi oído la caricia dolorosa de tu voz.

Palpitante como un beso; voluptuosa como un beso:
voz que halaga y que se queja; voz de ensueño y de dolor…
Como sigue el ritmo oculto de los astros el Océano,
mi ser todo sigue el ritmo misterioso de tu voz.

¡Oh, me llamas y me hieres! Voy a ti como un sonámbulo,
con los brazos extendidos en la sombra y el dolor…
¡Tú no sabes cuánto sufro; cómo aumenta mi martirio,
temblorosa y desolada, la caricia de tu voz!

¡Oh, el olvido! ¡El fondo oscuro de la noche del olvido,
donde guardan los cipreses el sepulcro del Dolor!
Yo he buscado el fondo oscuro de la noche del olvido,
y la noche se poblaba con los ecos de tu voz…""",

    # --- Manuel González Prada (Peru, Minúsculas 1901 / Trozos de vida 1918) ---
    "prada_al_amor": """\
Si eres un bien arrebatado al cielo,
¿por qué las dudas, el gemido, el llanto,
la desconfianza, el torcedor quebranto,
las turbias noches de febril desvelo?

Si eres un mal en el terrestre suelo,
¿por qué los goces, la sonrisa, el canto,
las esperanzas, el glorioso encanto,
las visiones de paz y de consuelo?

Si eres nieve, ¿por qué tus vivas llamas?
Si eres llama, ¿por qué tu hielo inerte?
Si eres sombra, ¿por qué la luz derramas?

¿Por qué la sombra, si eres luz querida?
Si eres vida, ¿por qué me das la muerte?
Si eres muerte, ¿por qué me das la vida?""",

    # --- Luis G. Urbina (Mexico, Puestas de sol, 1910, archive.org/details/puetasdesoll0000luis) ---
    "urbina_metamorfosis": """\
Era un cautivo beso enamorado
de una mano de nieve que tenía
la apariencia de un lirio desmayado
y el palpitar de un ave en agonía.

Y sucedió que un día,
aquella mano suave,
de palidez de cirio,
de languidez de lirio,
de palpitar de ave,
se acercó tanto a la prisión del beso,
que ya no pudo más el pobre preso
y se escapó; mas, con voluble giro,
huyó la mano hasta el confín lejano,
y el beso, que volaba tras la mano,
rompiendo el aire, se volvió suspiro.""",

    # --- Porfirio Barba-Jacob (Colombia, Repertorio Americano, 25 Sep 1926, Tomo XIII, n.º 12, p. 188) ---
    "barbajacob_vida_profunda": """\
Hay días en que somos tan móviles, tan móviles,
como las leves briznas al viento y al azar…
Tal vez bajo otros cielos la gloria nos sonríe…
La vida es clara, undívaga y abierta como el mar.

Y hay días en que somos tan fértiles, tan fértiles,
como en abril el campo, que tiembla de pasión:
bajo el influjo próvido de espirituales lluvias,
el alma está brotando florestas de ilusión…

Y hay días en que somos tan sórdidos, tan sórdidos,
como la entraña oscura de oscuro pedernal:
la noche nos sorprende con sus profusas lámparas,
en rútiles monedas tasando el Bien y el Mal…

Y hay días en que somos tan plácidos, tan plácidos
(¡niñez en el crepúsculo, lagunas de zafir!…),
que un trino, un verso, un monte, un pájaro que cruza
y hasta las propias penas nos hacen sonreír.

Y hay días en que somos tan lúbricos, tan lúbricos,
que nos depara en vano su carne la mujer:
tras de ceñir un talle y acariciar un seno,
la redondez de un fruto nos vuelve a estremecer…

Y hay días en que somos tan lúgubres, tan lúgubres,
como en las noches lúgubres el llanto del pinar:
el alma gime entonces bajo el dolor del Mundo,
y acaso ni Dios mismo nos pueda consolar…

Mas hay también, ¡oh Tierra!, un día, un día, un día,
en que levamos anclas para jamás volver,
un día en que discurren vientos inexorables…
¡un día en que ya nadie nos puede detener!…""",

    # --- María Eugenia Vaz Ferreira (Uruguay, La isla de los cánticos, 1925) ---
    "vaz_ferreira_estrella_misteriosa": """\
Yo no sé dónde está, pero su luz me llama,
¡oh misteriosa estrella de un inmutable sino!…
Me nombra con el eco de un silencio divino
y el luminar oculto de una invisible llama.

Si alguna vez acaso me aparto del camino,
con una fuerza ignota de nuevo me reclama:
gloria, quimera, fénix, fantástico oriflama
o un imposible amor extraño y peregrino…

Y sigo eternamente por la desierta vía
tras la fatal estrella cuya atracción me guía,
¡mas nunca, nunca, nunca a revelarse llega!

Pero su luz me llama, su silencio me nombra,
mientras mis torpes brazos rastrean en la sombra
con la desolación de una esperanza ciega…""",

    "vaz_ferreira_holocausto": """\
Quebrantaré en tu honra mi vieja rebeldía:
si sabe combatirme la ciencia de tu mano,
si tienes la grandeza de un templo soberano,
ofrendaré mi sangre para tu idolatría.

Naufragará en tus brazos la prepotencia mía
si tienes la profunda fruición del océano,
y si sabes el ritmo de un canto sobrehumano
silenciarán mis arpas su eterna melodía.

Me volveré paloma si tu soberbia siente
la garra vencedora del águila potente;
si sabes ser fecundo, seré tu floración,

y brotaré una selva de cósmicas entrañas,
cuyas salvajes frondas románticas y hurañas
conquistará tu imperio si sabes ser león.""",

    "vaz_ferreira_unico_poema": """\
Mar sin nombre y sin orillas,
soñé con un mar inmenso,
que era infinito y arcano
como el espacio y los tiempos.

Daba máquina a sus olas,
vieja madre de la vida,
la muerte, y ellas cesaban
a la vez que renacían.

¡Cuánto nacer y morir
dentro la muerte inmortal!
Jugando a cunas y tumbas
estaba la Soledad…

De pronto un pájaro errante
cruzó la extensión marina;
«chojé… chojé…» repitiendo
su quejosa mancha iba.

Sepultóse en lontananza
goteando «chojé… chojé…»
Desperté y sobre las olas
me eché a volar otra vez.""",

    # --- Antonio Machado (Proverbios y cantares, XXIX, Campos de Castilla, 1912) ---
    "machado_caminante": """\
Caminante, son tus huellas
el camino, y nada más;
caminante, no hay camino,
se hace camino al andar.

Al andar se hace camino,
y al volver la vista atrás
se ve la senda que nunca
se ha de volver a pisar.

Caminante, no hay camino,
sino estelas en la mar.""",

    # --- Manuel Acuña (Poesías, ed. 1894, pp. 231–236) ---
    "acuna_nocturno_a_rosario": """\
¡Pues bien!, yo necesito
decirte que te adoro,
decirte que te quiero
con todo el corazón;
que es mucho lo que sufro,
que es mucho lo que lloro,
que ya no puedo tanto,
y al grito en que te imploro,
te imploro y te hablo en nombre
de mi última ilusión.

Yo quiero que tú sepas
que ya hace muchos días
estoy enfermo y pálido
de tanto no dormir;
que ya se han muerto todas
las esperanzas mías,
que están mis noches negras,
tan negras y sombrías,
que ya no sé ni dónde
se alzaba el porvenir.

De noche, cuando pongo
mis sienes en la almohada
y hacia otro mundo quiero
mi espíritu volver,
camino mucho, mucho,
y al fin de la jornada
las formas de mi madre
se pierden en la nada
y tú de nuevo vuelves
en mi alma a aparecer.

Comprendo que tus besos
jamás han de ser míos,
comprendo que en tus ojos
no me he de ver jamás;
y te amo, y en mis locos
y ardientes desvaríos
bendigo tus desdenes,
adoro tus desvíos,
y en vez de amarte menos
te quiero mucho más.

A veces pienso en darte
mi eterna despedida,
borrarte en mis recuerdos
y hundirte en mi pasión;
mas si es en vano todo
y el alma no te olvida,
¡qué quieres tú que yo haga,
pedazo de mi vida,
qué quieres tú que yo haga
con este corazón!

Y luego que ya estaba
concluido tu santuario,
tu lámpara encendida,
tu velo en el altar;
el sol de la mañana
detrás del campanario,
chispeando las antorchas,
humeando el incensario,
y abierta allá a lo lejos
la puerta del hogar…

¡Qué hermoso hubiera sido
vivir bajo aquel techo,
los dos unidos siempre
y amándonos los dos;
tú siempre enamorada,
yo siempre satisfecho,
los dos una sola alma,
los dos un solo pecho,
y en medio de nosotros
mi madre como un Dios!

¡Figúrate qué hermosas
las horas de esa vida!
¡Qué dulce y bello el viaje
por una tierra así!
Y yo soñaba en eso,
mi santa prometida,
y al delirar en eso
con la alma estremecida,
pensaba yo en ser bueno
por ti, no más por ti.

¡Bien sabe Dios que ese era
mi más hermoso sueño,
mi afán y mi esperanza,
mi dicha y mi placer;
bien sabe Dios que en nada
cifraba yo mi empeño,
sino en amarte mucho
bajo el hogar risueño
que me envolvió en sus besos
cuando me vio nacer!

Esa era mi esperanza…
mas ya que a sus fulgores
se opone el hondo abismo
que existe entre los dos,
¡adiós por la vez última,
amor de mis amores;
la luz de mis tinieblas,
la esencia de mis flores;
mi lira de poeta,
mi juventud, adiós!""",

    # --- Adela Zamudio (Parnaso boliviano, 1918, pp. 13–15) ---
    "zamudio_poeta": """\
En la ruidosa fiesta del trabajo,
de nuestro siglo en la anchurosa escena,
en medio de ese caos que se llama
«Lucha por la existencia»,
un personaje exótico aparece,
extraño a los negocios de la tierra.
Es su porte modesto al par que altivo
y hay en su frente un sello de grandeza;
ni la risa del necio lo confunde,
ni del rico la vana suficiencia.
Al pisar el umbral de los salones,
quizá por vez primera,
ostenta en sus modales
la distinción de incógnita nobleza.

—¿Quién es?
—El mismo que haraposo un día
cruzó las playas de las islas griegas,
cuyos divinos cantos,
fragmentos de un espléndido poema,
arrojados al viento de los siglos
son de su genio la inmortal herencia.
El mismo que en los campos de la Galia,
peregrino, en las noches de tormenta,
cansado y aterido,
del patriarcal hogar llamó a la puerta;
y acogido con franca simpatía
tras de sabrosa cena,
encantó a sus oyentes con tiernísimas
baladas y leyendas,
y ante los muros del feudal castillo,
desafiando la furia de los déspotas,
pulsó el laúd, vibrante y melancólico,
de la oculta beldad junto a la reja;
es el desheredado del destino,
que en su errabunda y singular carrera
va recogiendo lauros —siempre el mismo—
a través de los siglos y las épocas.

En cambio del laúd y de la lira,
por doquier que va, consigo lleva
un álbum —su tesoro— más valioso
que todos los tesoros de la tierra.
Hay en su pecho un fuego misterioso:
—el fuego de la Idea—.
¡La Idea! Sentimiento sublimado
que en el cerebro la razón condensa
y en el claro raudal de la palabra
brota llenando páginas excelsas.
Mas, para que esa llama sacrosanta
en su potente corazón se encienda,
es preciso que apure de la vida
las heces más acerbas;
que conozca del hórrido infortunio
las escabrosas sendas;
que sus riscos y abrojos le lastimen,
que sus choques y obstáculos le hieran:
eso es la Inspiración. Flor misteriosa
que solo exhala su divina esencia
después de las terribles sacudidas
de tempestad violenta…
Eso es la obra del Arte: sacro fuego
que devorando crea;
crepitación de un alma hecha pedazos,
sangre del corazón, —¡eso es la Idea!—

¡Oh bardo del dolor!, llegas a tiempo;
pulsa el laúd. Alza la voz profética:
de las grandezas de la edad presente
muestra la falsedad y la miseria.
Lamenta los secretos angustiosos
de esta infeliz generación decrépita,
que, ahogando el malestar que la devora,
se muestra satisfecha
de los triunfos risibles
de la industria y la ciencia…
También tú, tributario de este siglo,
tienes el alma y la conciencia enfermas:
¡Poeta del dolor!, llegas a tiempo,
cantor de la verdad, ¡pulsa esa cuerda!…""",

    # --- Manuel Gutiérrez Nájera (Poesías, Tomo II, París/México, 1897, pp. 106–108 & 121–123) ---
    "najera_de_blanco": """\
¿Qué cosa más blanca que cándido lirio?
¿Qué cosa más pura que místico cirio?
¿Qué cosa más casta que tierno azahar?
¿Qué cosa más virgen que leve neblina?
¿Qué cosa más santa que el ara divina
de gótico altar?

De blancas palomas el aire se puebla;
con túnica blanca, tejida de niebla,
se envuelve a lo lejos feudal torreón;
erguida en el huerto la trémula acacia
al soplo del viento sacude con gracia
¡su níveo pompón!

¿No ves en el monte la nieve que albea?
La torre muy blanca domina la aldea,
las tiernas ovejas triscando se van;
de cisnes intactos el lago se llena;
columpia su copa la enhiesta azucena
y su ánfora inmensa levanta el volcán.

Entremos al templo: la hostia fulgura;
de nieve parecen las canas del cura,
vestido con alba de lino sutil;
cien niñas hermosas ocupan las bancas,
y todas vestidas con túnicas blancas
en ramos ofrecen las flores de abril.

Subamos al coro: la Virgen propicia
escucha los rezos de casta novicia
y el Cristo de mármol expira en la cruz;
sin mancha se yerguen las velas de cera;
de encaje es la tenue cortina ligera
que ya transparenta del alba la luz.

Bajemos al campo: tumulto de plumas
parece el arroyo de blancas espumas
que quieren, cantando, correr y saltar;
su airosa mantilla de fresca neblina
terció la montaña; la vela latina
de barca ligera se pierde en el mar.

Ya salta del lecho la joven hermosa
y el agua refresca sus hombros de diosa,
sus brazos ebúrneos, su cuello gentil.
Cantando y risueña se ciñe la enagua,
y trémulas brillan las gotas del agua
en su árabe peine de blanco marfil.

¡Oh mármol! ¡Oh nieves! ¡Oh inmensa blancura,
que esparces doquiera tu casta hermosura!
¡Oh tímida virgen! ¡Oh casta vestal!
Tú estás en la estatua de eterna belleza;
de tu hábito blando nació la pureza,
¡al ángel das alas, sudario al mortal!

Tú cubres al niño que llega a la vida,
coronas las sienes de fiel prometida,
al paje revistes de rico tisú.
¡Qué blancos son, reinas, los mantos de armiño!
¡Qué blanca es, ¡oh madres!, la cuna del niño!
¡Qué blanca, mi amada, qué blanca eres tú!

En sueños ufanos de amores contemplo
alzarse muy blancas las torres de un templo,
y oculto entre lirios abrirse un hogar;
y el velo de novia prenderse a tu frente,
cual nube de gasa que cae lentamente
y viene en tus hombros su encaje a posar.""",

    "najera_mariposas": """\
Ora blancas cual copos de nieve,
ora negras, azules o rojas,
en miríadas esmaltan al aire
y en los pétalos frescos retozan.
Leves saltan del cáliz abierto,
como prófugas almas de rosas,
y con gracia gentil se columpian
en sus verdes hamacas de hojas.
Una chispa de luz les da vida
y una gota al caer las ahoga;
aparecen al claro del día,
y ya muertas las halla la sombra.

¿Quién conoce sus nidos ocultos?
¿En qué sitio de noche reposan?
¡Las coquetas no tienen morada!…
¡Las volubles no tienen alcoba!…
Nacen, aman, y brillan y mueren;
en el aire, al morir se transforman,
y se van, sin dejarnos su huella,
cual de tenue llovizna las gotas.
Tal vez unas en flores se truecan,
y llamadas al cielo las otras,
con millones de alitas compactas
el arco iris espléndido forman.
Vagabundas, ¿en dónde está el nido?
Sultanita, ¿qué harén te aprisiona?
¿A qué amante prefieres, coqueta?
¿En qué tumba dormís, mariposas?

¡Así vuelan y pasan y expiran
las quimeras de amor y de gloria,
esas alas brillantes del alma,
ora blancas, azules o rojas!
¿Quién conoce en qué sitio os perdisteis,
ilusiones que sois mariposas?
¡Cuán ligero voló vuestro enjambre
al caer en el alma la sombra!
Tú, la blanca, ¿por qué ya no vienes?
¿No eras fresco azahar de mi novia?
Te formé con un grumo del cirio
que de niño llevé a la parroquia;
eras casta, creyente, sencilla,
y al posarte temblando en mi boca,
murmurabas, heraldo de goces:
«¡Ya está cerca tu noche de bodas!»

¡Ya no viene la blanca, la buena!
¡Ya no viene tampoco la roja,
la que en sangre teñí, beso vivo,
al morder unos labios de rosa!
¡Ni la azul que me dijo: «¡poeta!»!
¡Ni la de oro, promesa de gloria!
¡Ha caído la tarde en el alma!
¡Es de noche… ya no hay mariposas!

Encended ese cirio amarillo…
Ya vendrán en tumulto las otras,
¡las que tienen las alas muy negras
y se acercan en fúnebre ronda!
¡Compañeras, la cera está ardiendo;
compañeras, la pieza está sola!
Si por mi alma os habéis enlutado,
¡venid pronto, venid, mariposas!""",

    "nervo_si_una_espina": """\
Si una espina me hiere, me aparto de la espina,
… ¡pero no la aborrezco! Cuando la mezquindad
envidiosa en mí clava los dardos de su inquina,
esquívase en silencio mi planta, y se encamina
hacia más puro ambiente de amor y caridad.

¿Rencores? ¡De qué sirven! ¿Qué logran los rencores?
Ni restañan heridas, ni corrigen el mal.
Mi rosal tiene apenas tiempo para dar flores,
y no prodiga savias en pinchos punzadores:
si pasa mi enemigo cerca de mi rosal,

se llevará las rosas de más sutil esencia;
y si notare en ellas algún rojo vivaz,
será el de aquella sangre que su malevolencia
de ayer vertió, al herirme con encono y violencia,
¡y que el rosal devuelve, trocado en flor de paz!""",

    "nervo_gratia_plena": """\
Todo en ella encantaba, todo en ella atraía:
su mirada, su gesto, su sonrisa, su andar…
El ingenio de Francia de su boca fluía.
Era llena de gracia, como el Ave María;
¡quien la vio, no la pudo ya jamás olvidar!

Ingenua como el agua, diáfana como el día,
rubia y nevada como margarita sin par,
al influjo de su alma celeste amanecía…
Era llena de gracia, como el Ave María;
¡quien la vio, no la pudo ya jamás olvidar!

Cierta dulce y amable dignidad la investía
de no sé qué prestigio lejano y singular.
Más que muchas princesas, princesa parecía:
era llena de gracia, como el Ave María;
¡quien la vio, no la pudo ya jamás olvidar!

Yo gocé el privilegio de encontrarla en mi vía
dolorosa; por ella tuvo fin mi anhelar,
y cadencias arcanas halló mi poesía.
Era llena de gracia, como el Ave María;
¡quien la vio, no la pudo ya jamás olvidar!

¡Cuánto, cuánto la quise! Por diez años fue mía;
pero flores tan bellas nunca pueden durar.
Era llena de gracia, como el Ave María,
y a la Fuente de gracia, de donde procedía,
se volvió… ¡como gota que se vuelve a la mar!""",

    "nervo_el_dia_que_me_quieras": """\
El día que me quieras tendrá más luz que junio;
la noche que me quieras será de plenilunio,
con notas de Beethoven vibrando en cada rayo
sus inefables cosas,
y habrá juntas más rosas
que en todo el mes de mayo.

Las fuentes cristalinas
irán por las laderas
saltando cantarinas,
el día que me quieras.

El día que me quieras, los sotos escondidos
resonarán arpegios nunca jamás oídos.
Éxtasis de tus ojos, todas las primaveras
que hubo y habrá en el mundo serán cuando me quieras.

Tomadas de la mano, cual rubias hermanitas,
luciendo golas cándidas, irán las margaritas
por montes y praderas,
delante de tus pasos, el día que me quieras…
Y si deshojas una, te dirá su inocente
postrer pétalo blanco: «¡Apasionadamente!»

Al reventar el alba del día que me quieras,
tendrán todos los tréboles cuatro hojas agoreras,
y en el estanque, nido de gérmenes ignotos,
florecerán las místicas corolas de los lotos.

El día que me quieras será cada celaje
ala maravillosa; cada arrebol, miraje
de Las Mil y Una Noches; cada brisa, un cantar,
cada árbol, una lira; cada monte, un altar.

El día que me quieras, para nosotros dos
cabrá en un solo beso la beatitud de Dios.""",

    "lorca_romance_sonambulo": """\
Verde que te quiero verde.
Verde viento. Verdes ramas.
El barco sobre la mar
y el caballo en la montaña.
Con la sombra en la cintura
ella sueña en su baranda,
verde carne, pelo verde,
con los ojos de fría plata.
Verde que te quiero verde.
Bajo la luna gitana,
las cosas la están mirando
y ella no puede mirarlas.

Verde que te quiero verde.
Grandes estrellas de escarcha,
vienen con el pez de sombra
que abre el camino del alba.
La higuera frota su viento
con la lija de sus ramas,
y el monte, gato garduño,
eriza sus pitas agrias.
¿Pero quién vendrá? ¿Y por dónde?…
Ella sigue en su baranda,
verde carne, pelo verde,
soñando en la mar amarga.

—Compadre, quiero cambiar
mi caballo por su casa,
mi montura por su espejo,
mi cuchillo por su manta.
Compadre, vengo sangrando,
desde los puertos de Cabra.
—Si yo pudiera, mocito,
este trato se cerraba.
Pero yo ya no soy yo,
ni mi casa es ya mi casa.
—Compadre, quiero morir
decentemente en mi cama.
De acero, si puede ser,
con las sábanas de holanda.
¿No ves la herida que tengo
desde el pecho a la garganta?
—Trescientas rosas morenas
lleva tu pechera blanca.
Tu sangre rezuma y huele
alrededor de tu faja.
Pero yo ya no soy yo,
ni mi casa es ya mi casa.
—Dejadme subir al menos
hasta las altas barandas;
¡dejadme subir!, dejadme
hasta las verdes barandas.
Barandales de la luna
por donde retumba el agua.

Ya suben los dos compadres
hacia las altas barandas.
Dejando un rastro de sangre.
Dejando un rastro de lágrimas.
Temblaban en los tejados
farolillos de hojalata.
Mil panderos de cristal
herían la madrugada.

Verde que te quiero verde,
verde viento, verdes ramas.
Los dos compadres subieron.
El largo viento dejaba
en la boca un raro gusto
de hiel, de menta y de albahaca.
¡Compadre! ¿Dónde está, dime?,
¿dónde está tu niña amarga?
¡Cuántas veces te esperó!
¡Cuántas veces te esperara,
cara fresca, negro pelo,
en esta verde baranda!

Sobre el rostro del aljibe
se mecía la gitana.
Verde carne, pelo verde,
con ojos de fría plata.
Un carámbano de luna
la sostiene sobre el agua.
La noche se puso íntima
como una pequeña plaza.
Guardias civiles borrachos
en la puerta golpeaban.
Verde que te quiero verde.
Verde viento. Verdes ramas.
El barco sobre la mar.
Y el caballo en la montaña.""",

    "lorca_la_monja_gitana": """\
Silencio de cal y mirto.
Malvas en las hierbas finas.
La monja borda alhelíes
sobre una tela pajiza.
Vuelan en la araña gris,
siete pájaros del prisma.
La iglesia gruñe a lo lejos
como un oso panza arriba.
¡Qué bien borda! ¡Con qué gracia!
Sobre la tela pajiza,
ella quisiera bordar
flores de su fantasía.
¡Qué girasol! ¡Qué magnolia
de lentejuelas y cintas!
¡Qué azafranes y qué lunas,
en el mantel de la misa!
Cinco toronjas se endulzan
en la cercana cocina.
Las cinco llagas de Cristo
cortadas en Almería.
Por los ojos de la monja
galopan dos caballistas.
Un rumor último y sordo
le despega la camisa,
y, al mirar nubes y montes
en las yertas lejanías,
se quiebra su corazón
de azúcar y yerbaluisa.
¡Oh, qué llanura empinada
con veinte soles arriba!
¡Qué ríos puestos de pie
vislumbra su fantasía!
Pero sigue con sus flores,
mientras que de pie, en la brisa,
la luz juega el ajedrez
alto de la celosía.""",

    "lorca_romance_de_la_luna_luna": """\
La luna vino a la fragua
con su polisón de nardos.
El niño la mira, mira.
El niño la está mirando.
En el aire conmovido
mueve la luna sus brazos
y enseña, lúbrica y pura,
sus senos de duro estaño.
—Huye, luna, luna, luna.
Si vinieran los gitanos,
harían con tu corazón
collares y anillos blancos.
—Niño, déjame que baile.
Cuando vengan los gitanos,
te encontrarán sobre el yunque
con los ojillos cerrados.
—Huye, luna, luna, luna,
que ya siento sus caballos.
—Niño, déjame, no pises
mi blancor almidonado.

El jinete se acercaba
tocando el tambor del llano.
Dentro de la fragua el niño,
tiene los ojos cerrados.

Por el olivar venían,
bronce y sueño, los gitanos.
Las cabezas levantadas
y los ojos entornados.

¡Cómo canta la zumaya,
ay, cómo canta en el árbol!
Por el cielo va la luna
con un niño de la mano.

Dentro de la fragua lloran,
dando gritos, los gitanos.
El aire la vela, vela.
El aire la está velando.""",

    "pombo_la_pobre_viejecita": """\
Érase una viejecita
sin nadita que comer
sino carnes, frutas, dulces,
tortas, huevos, pan y pez.

Bebía caldo, chocolate,
leche, vino, té y café,
y la pobre no encontraba
qué comer ni qué beber.

Y esta vieja no tenía
ni un ranchito en que vivir
fuera de una casa grande
con su huerta y su jardín.

Nadie, nadie la cuidaba
sino Andrés y Juan y Gil
y ocho criados y dos pajes
de librea y corbatín.

Nunca tuvo en qué sentarse
sino sillas y sofás
con banquitos y cojines
y resorte al espaldar.

Ni otra cama que una grande
más dorada que un altar,
con colchón de blanda pluma,
mucha seda y mucho olán.

Y esta pobre viejecita
cada año, hasta su fin,
tuvo un año más de vieja
y uno menos que vivir.

Y al mirarse en el espejo
la espantaba siempre allí
otra vieja de antiparras,
papalina y peluquín.

Y esta pobre viejecita
no tenía qué vestir
sino trajes de mil cortes
y de telas mil y mil.

Y a no ser por sus zapatos,
chanclas, botas y escarpín,
descalcita por el suelo
anduviera la infeliz.

Apetito nunca tuvo
acabando de comer,
ni gozó salud completa
cuando no se hallaba bien.

Se murió del mal de arrugas,
ya encorvada como un tres,
y jamás volvió a quejarse
ni de hambre ni de sed.

Y esta pobre viejecita
al morir no dejó más
que onzas, joyas, tierras, casas,
ocho gatos y un turpial.

Duerma en paz, y Dios permita
que logremos disfrutar
las pobrezas de esa pobre
y morir del mismo mal.""",

    "pombo_el_nino_y_la_mariposa": """\
—Mariposa
vagarosa,
rica en tinte y en donaire,
¿qué haces tú de rosa en rosa?,
¿de qué vives en el aire?

—Yo, de flores
y de olores,
y de espumas de la fuente,
y del sol resplandeciente
que me viste de colores.

—¿Me regalas
tus dos alas?
¡Son tan lindas! ¡Te las pido!
Deja que orne mi vestido
con la pompa de tus galas.

—Tú, niñito
tan bonito,
tú que tienes tanto traje,
¿por qué quieres un ropaje
que me ha dado Dios bendito?

¿De qué alitas
necesitas
si no vuelas cual yo vuelo?
¿Qué me resta bajo el cielo
si mi todo me lo quitas?

Días sin cuento
de contento
el Señor a ti te envía;
mas mi vida es un solo día:
no me lo hagas de tormento.

¿Te divierte
dar la muerte
a una pobre mariposa?
¡Ay!, quizás sobre una rosa
me hallarás muy pronto inerte.

Oyó el niño
con cariño
esta queja de amargura,
y una gota de miel pura
le ofreció con dulce guiño.

Ella, ansiosa,
vuela y posa
en su palma sonrosada,
y allí mismo, ya saciada,
y de gozo temblorosa,
expiró la mariposa.""",

    "valle_inclan_rosa_de_melancolia": """\
Era yo otro tiempo un pastor de estrellas,
y la vida, como luminoso canto.
Un símbolo eran las cosas más bellas
para mí: la rosa, la niña, el acanto.

Y era la armoniosa voz del mundo, una
onda azul que rompe en la playa de oro,
cantando el oculto poder de la luna
sobre los destinos del humano coro.

Me daba Epicuro sus ánforas llenas,
un fauno me daba su agreste alegría,
un pastor de Arcadia, miel de sus colmenas.

Pero hacia el ensueño navegando un día,
escuché lejano canto de sirenas
y enfermó mi alma de melancolía.""",

    "unamuno_a_la_esperanza": """\
Esperanza inmortal, genio que aguardas
al eterno Mesías, del que sabes
que nunca llegará, tú la que guardas
a tu hija la fe con siete llaves

y que ante la razón no te acobardas
si no haces a los corazones aves
para volar sobre las nubes pardas
de la fosca verdad, ya en mí no cabes,

¡Esperanza inmortal, ave divina!,
que es mi alma para ti harto mezquina
y te ahogas en ella, y por tal arte

huérfano me he quedado de tu abrigo,
y ahora lucho sin ti por si consigo
luchando así, a las ciegas, olvidarte.

Pero no, tú, inmortal, por siempre duras,
pues vives fuera de nosotros, Santo
Espíritu, de Dios en las honduras,
y has de volver bajo tu eterno manto

a amparar nuestras pobres amarguras,
y a hacer fructificar nuestro quebranto;
solo tú del mortal las penas curas,
solo tú das sentido a nuestro llanto.

Yo te espero, sustancia de la vida;
no he de pasar cual sombra desvaída
en el rondón de la macabra danza,

pues para algo nací; con mi flaqueza
cimientos echaré a tu fortaleza,
¡y viviré esperándote, Esperanza!""",
}


# Readings adopted against the declared source, each with the witness that carries it.
# (title substring, reading of the declared source, adopted reading, witness)
# "cache:" = file already in tools/.cache under that URL; "witnesses/" = extract or search snippet kept in
# tools/corpus/es/witnesses/ (fulltext_search_snippets.tsv lists the archive.org identifiers).
WITNESSED_READINGS: list[tuple[str, str, str, str]] = [
    ("Sinfonía en gris mayor", "pájaros marchan", "pájaros manchan",
     "Prosas profanas y otros poemas, Buenos Aires, 1896 — witnesses/prosasprofanasyo00daro__dario_sinfonia_en_gris_mayor.txt"),
    ("Los maderos de San Juan", "bajo la oscura sierra", "bajo la oscura tierra",
     "Poesías, Barcelona, Maucci — witnesses/poesia00silv__silva_los_maderos_de_san_juan.txt; Repertorio Americano, 17 Nov 1924 (snippet)"),
    ("El niño y la mariposa", "el Señor a ti me envía", "el Señor a ti te envía",
     "Fábulas y verdades, Bogotá, Imprenta Nacional, 1916 — witnesses/fabulasyverdades00pombuoft__pombo_el_nino_y_la_mariposa.txt"),
    ("Nostalgias", "y de los ríos caudalosos", "y de ríos caudalosos",
     "Las cien mejores poesías cubanas, ed. Chacón y Calvo, Madrid, Reus (title page 1921) — "
     "cache: https://archive.org/download/cien-mejores-poesias-cubanas/cien-mejores-poesias-cubanaas_djvu.txt (octosyllable)"),
    ("Entréme donde no supe", "Yo no supe dónde estaba", "Yo no supe dónde entraba",
     "Todas las poesías de San Juan de la Cruz y de Santa Teresa de Jesús, comp. W. Storck, 1854 — "
     "witnesses/todaslaspoesiasd00stor__san_juan_entreme_donde_no_supe.txt"),
    ("Esta tarde", "Tiembla mi boca y mis dedos finos,", "Tiembla mi boca y en mis dedos finos",
     "Languidez, Buenos Aires, Cooperativa Editorial, 1920 — witnesses/languidezversos00storuoft__storni_esta_tarde.txt"),
    ("Esta tarde", "bajando el sol de los montes", "bajando el sol tras de los montes",
     "Languidez, Buenos Aires, Cooperativa Editorial, 1920 — witnesses/languidezversos00storuoft__storni_esta_tarde.txt"),
    ("Gratia plena", "rubia y nevada cual margarita", "rubia y nevada como margarita",
     "Obras completas de Amado Nervo, XII, La amada inmóvil, Madrid, Biblioteca Nueva — "
     "witnesses/obrascompletasde12nervuoft__nervo_gratia_plena.txt"),
    ("El cielo de Leopardi", "Dame la paz en la nada", "Dame paz en la nada",
     "J. D. M. Ford, A Spanish Anthology, 1901 — cache: https://www.gutenberg.org/ebooks/41810 (hendecasyllable)"),
    ("Non omnis moriar", "Tal vez para entonces", "Tal vez entonces",
     "Poesías, 1897 — cache: https://archive.org/details/poesasdemanuelg00njgoog"),
    ("Non omnis moriar", "abiertos de mi alma", "abiertos en mi alma",
     "Poesías, 1897 — cache: https://archive.org/details/poesasdemanuelg00njgoog"),
    ("La duquesa Job", "que lo descarga sobre la sien", "que le descarga sobre la sien",
     "Poesías, 1897 — cache: https://archive.org/details/poesasdemanuelg00njgoog"),
    ("La duquesa Job", "¿Qué vale junto de tanta gracia", "¿Qué valen junto de tanta gracia",
     "Poesías, 1897 — cache: https://archive.org/details/poesasdemanuelg00njgoog"),
    ("El sueño («No es el sueño", "Y lo alcanza presto el dueño", "ya lo alcanza presto el dueño",
     "Böhl de Faber, Floresta de rimas antiguas castellanas, I, 1821 — "
     "cache: https://archive.org/download/florestaderimasa01bohl/florestaderimasa01bohl_djvu.txt"),
    ("Madrigal («Ojos claros", "Si cuando más piadosos", "Si cuanto más piadosos",
     "Ford, A Spanish Anthology, 1901 — cache: https://www.gutenberg.org/ebooks/41810; "
     "The Oxford Book of Spanish Verse, 1913 — cache: https://archive.org/download/dli.ministry.04974/23229.157.E.173_djvu.txt"),
    ("A Lucianela", "¡Cómo late tu seno!", "¡Cómo late su seno!",
     "Obras completas, I, 1884 — cache: https://archive.org/details/obrascompletasde01riva"),
    ("Cual suele en la floresta deliciosa", "de mi faz serena", "de su faz serena",
     "Biblioteca de Autores Españoles, 1957 (snippet, archive.org bibliotecadeauto0100drjo); "
     "the Poesías of 1814 agree with the declared source («mi»)"),
    ("A la esperanza", "vuestro llanto", "nuestro llanto",
     "Obras completas, 1958 (snippet, archive.org obrascompletas13unam); "
     "Rosario de sonetos líricos, 1911, agrees with the declared source («vuestro»)"),
    ("Nocturno («Engarzado", "la cima de la Vida", "la sima de la Vida",
     "Los cálices vacíos, 1913 (snippet, archive.org losclicesvac00agusuoft)"),
    ("Al Nacimiento de Cristo", "que dulcemente riega", "que dulcemente la riega",
     "Inundación castálida (snippet, archive.org A086A273); Obras completas, I, 1955 (snippet)"),
    ("Domingos de provincia", "reflejan dulcemente", "reflejan dulcedumbre",
     "Poesías completas y El minutero, 1963 (snippet, archive.org poesiascompletas0000unse_u4r4)"),
    ("Domingos de provincia", "guardar en los pueblos provincianos", "guardar en pueblos provincianos",
     "Poesías completas y El minutero, 1963 (snippet, archive.org poesiascompletas0000unse_u4r4)"),
    ("Domingos de provincia", "En que frescos rostros", "En que frescos los rostros",
     "Poesías completas y El minutero, 1963 (snippet, archive.org poesiascompletas0000unse_u4r4)"),
    ("El día que me quieras", "nunca antes oídos", "nunca jamás oídos",
     "Obras completas de Amado Nervo (snippet, archive.org obrascompletasde27nervuoft)"),
    ("El día que me quieras", "si deshojan una, te diré inocente", "si deshojas una, te dirá su inocente",
     "Obras completas de Amado Nervo (snippet, archive.org obrascompletasde27nervuoft)"),
    ("El alba en la gallera", "es polvo de oro", "en polvo de oro",
     "Antología de la poesía hispanoamericana contemporánea, 1971 (snippet, archive.org antologiadelapoe0000jose)"),
]


# Word/line-level critical patches keyed by (author, title_substring) or page ref
SPECIFIC_TEXT_PATCHES: list[tuple[str, list[tuple[str, str]]]] = [
    # Herrera y Reissig
    ("El cura", [
        ("crestas silenciarías", "crestas silenciarias"),
        ("El pase del hisopo al zueco y la guadaña", "Él pasa del hisopo al zueco y la guadaña"),
    ]),
    ("El regreso", [
        ("saludo paterno\n", "saludo paterno.\n"),
    ]),
    # Vallejo
    ("Espergesia", [
        ("ferétro", "féretro"),
    ]),
    ("El pan nuestro", [
        ("Húmeda tierral", "Húmeda tierra"),
        ("La mordaz cruzada.\nde una carreta que arrastrar parece\nuna emoción de ayuno encadenada!",
         "¡La mordaz cruzada\nde una carreta que arrastrar parece\nuna emoción de ayuno encadenada!"),
        ("Y saquear a los ricos", "¡Y saquear a los ricos"),
        ("Pestaña matinal, no os levanteis!", "¡Pestaña matinal, no os levantéis!"),
        ("yo talvez los robé!", "¡yo tal vez los robé!"),
        ("y pienso que, si no hubiera nacido,", "¡y pienso que, si no hubiera nacido,"),
        ("A dónde iré!", "¡Adónde iré!"),
        ("quisiera yo tocar todas las puertas,", "¡quisiera yo tocar todas las puertas,"),
        ("aqui, en el horno", "aquí, en el horno"),
    ]),
    ("Heces", [
        ("Porqué no ha de ser?", "¿Por qué no ha de ser?"),
        ('mas fuerte que su "No seas así!"', 'más fuerte que su «¡No seas así!»'),
        ('mas fuerte que su «No seas así!»', 'más fuerte que su «¡No seas así!»'),
        ("este buho", "este búho"),
    ]),
    ("Los dados eternos", [
        ("Para Manuel González Prada, esta emoción\nbravía y selecta, una de las que, con más\nentusiasmo, me ha aplaudido el gran\nmaestro.\n\n", ""),
        ("tú no tienes Marías que se van!", "¡tú no tienes Marías que se van!"),
        ("Y el hombre sí te sufre: el Dios es él!", "¡Y el hombre sí te sufre: el Dios es él!"),
    ]),
    ("Idilio muerto", [
        ("Qué estará haciendo esta hora mi andina y dulce Rita\nde junco y capulí;",
         "¿Qué estará haciendo esta hora mi andina y dulce Rita\nde junco y capulí?"),
        ("Dónde estarán sus manos que en actitud contrita\nplanchaban en las tardes blancuras por venir;",
         "¿Dónde estarán sus manos que en actitud contrita\nplanchaban en las tardes blancuras por venir,"),
        ("las ganas de vivir.", "las ganas de vivir?"),
        ("Qué será de su falda de franela; de sus\nafanes; de su andar;\nde su sabor a cañas de mayo del lugar.",
         "¿Qué será de su falda de franela; de sus\nafanes; de su andar;\nde su sabor a cañas de mayo del lugar?"),
        ("«Qué frío hay… Jesús!»", "«¡Qué frío hay… Jesús!»"),
        ("«Qué frío hay... Jesús!»", "«¡Qué frío hay… Jesús!»"),
    ]),
    ("Ágape", [
        ("Perdóname, Señor: qué poco he muerto!", "¡Perdóname, Señor: qué poco he muerto!"),
        ("Y ño sé qué se olvidan", "Y no sé qué se olvidan"),
        ("Si echan de menos algo, aquí se queda!", "¡Si echan de menos algo, aquí se queda!"),
        ("se toma el alma mía\n", "se toma el alma mía.\n"),
        ("y hoy he muerto qué poco en esta tarde!", "¡y hoy he muerto qué poco en esta tarde!"),
    ]),
    ("Los pasos lejanos", [
        ("huída", "huida"),
        ("si hay algo de él de lejos", "si hay algo en él de lejos"),
    ]),
    ("Trilce, III", [
        ("Aguedita, Nativa, Miguel?", "¿Aguedita, Nativa, Miguel?"),
    ]),
    ("La cena miserable", [
        ("Hasta cuándo estaremos esperando lo que\nno se nos debe.... Y en qué recodo estiraremos\nnuestra pobre rodilla para siempre!",
         "¡Hasta cuándo estaremos esperando lo que\nno se nos debe… Y en qué recodo estiraremos\nnuestra pobre rodilla para siempre!"),
        ("Hasta cuándo estaremos esperando lo que\nno se nos debe… Y en qué recodo estiraremos\nnuestra pobre rodilla para siempre!",
         "¡Hasta cuándo estaremos esperando lo que\nno se nos debe… Y en qué recodo estiraremos\nnuestra pobre rodilla para siempre!"),
        ("Y menos sabe\nese oscuro hasta cuándo la cena durará!,",
         "¡Y menos sabe\nese oscuro hasta cuándo la cena durará!"),
        ("durará!,", "durará!"),
    ]),
    ("Los heraldos negros", [
        ("tan fuertes… Yo no sé!", "tan fuertes… ¡Yo no sé!"),
        ("en el alma… Yo no sé!", "en el alma… ¡Yo no sé!"),
        ("rostro mas fiero y en el lomo mas fuerte", "rostro más fiero y en el lomo más fuerte"),
        ("talvez", "tal vez"),
        ("las caidas hondas", "las caídas hondas"),
        ("Pobre…pobre!", "¡Pobre… pobre!"),
    ]),
    ("A mi hermano Miguel", [
        ("In memoriam\n\n", ""),
        ("en el poyo de la casa.\nDonde nos haces una falta sin fondo!",
         "en el poyo de la casa,\n¡donde nos haces una falta sin fondo!"),
        ("en salir. Bueno?", "en salir. ¿Bueno?"),
    ]),
    # Quevedo
    ("Enseña a morir antes", [
        ("Senor don Juan", "Señor don Juan"),
    ]),
    # Gutierre de Cetina
    ("Madrigal", [
        ("Si cuando más piadosos,", "Si cuanto más piadosos,"),
    ]),
    # Dolores Veintimilla
    ("¡Quejas!", [
        ("¡Y amarle pude…Al sol", "¡Y amarle pude!… Al sol"),
        ("¡Y amarle pude… Al sol", "¡Y amarle pude!… Al sol"),
        ("El, la fascinación", "Él, la fascinación"),
        ("El, ideal", "Él, ideal"),
        ("El, mi primero", "Él, mi primero"),
        ("delirante, loca!!!", "delirante, loca!"),
    ]),
    # Carolina Coronado
    ("A una gota de rocío", [
        ("con sus reflejos dors;", "con sus reflejos dora;"),
        ("el céiro mas leve", "el céfiro más leve"),
        ("correrán mas dulcemente", "correrán más dulcemente"),
        ("Las lagrimas amargas que devoro.\nMas ¿qué fuera una gota de rocio\nPerdida entre el raudal del lento mio...!!!",
         "Las lágrimas amargas que devoro.\n\nMas ¿qué fuera una gota de rocío\nPerdida entre el raudal del llanto mío?"),
        ("Las lagrimas amargas que devoro.\nMas ¿qué fuera una gota de rocio\nPerdida entre el raudal del lento mio…!!!",
         "Las lágrimas amargas que devoro.\n\nMas ¿qué fuera una gota de rocío\nPerdida entre el raudal del llanto mío?"),
    ]),
    ("La rosa blanca", [
        ("sonrosoda lux", "sonrosada luz"),
        ("No moestra al desplegarse mas dulzura", "No muestra al desplegarse más dulzura"),
        ("en el pompose\nRamo", "en el pomposo\nRamo"),
        ("Cuando llevado sobre el manso viento\nA tu argentino cáliz oloroso",
         "Cuando llevado sobre el manso viento\n\nA tu argentino cáliz oloroso"),
    ]),
    # Unamuno
    ("Al Dios de España", [
        ("nnestro destino", "nuestro destino"),
    ]),
    ("El mar de encinas", [
        ("Cuando desuella estío la llanura\n", "Cuando desuella estío la llanura,\n"),
        ("manantial de esperanza eterna eterno.", "manantial de esperanza eterna, eterno."),
        ("En este mar de encinas castellano\nvestido de su pardo verde viejo\nque no deja, del pueblo a que cobija\nmístico espejo.",
         "Es este mar de encinas castellano\nvestido de su pardo verde viejo\nque no deja, del pueblo a que cobija,\nmístico espejo."),
    ]),
    # Bécquer
    ("Rima VII", [
        ('Y una voz, como Lázaro, espera\nQue le diga: "¡Levántate y anda!"',
         'Y una voz, como Lázaro, espera\nQue le diga: «Levántate y anda»!'),
    ]),
    ("Rima I ", [
        ("Calencias", "Cadencias"),
        ("joh hermosa!", "¡oh hermosa!"),
        ("temendo en mis manos", "teniendo en mis manos"),
    ]),
    ("Rima II ", [
        ("ni adóndé", "ni adónde"),
    ]),
    ("Rima X ", [
        ("El ciclo se deshace en rayos de oro;", "El cielo se deshace en rayos de oro;"),
        ("¿Qué sucede\n", "¿Qué sucede?\n"),
    ]),
    ("Rima XI ", [
        ("Yo soy ardiente, yo soy morena,", "—Yo soy ardiente, yo soy morena,"),
        ("—A mí me buscas?—No es a ti; no.", "—¿A mí me buscas? —No es a ti; no."),
        ("¿A mí me llamas?—No; no es a ti.", "—¿A mí me llamas? —No; no es a ti."),
        ("No puedo amarte.—Oh, ven; ven tú!", "No puedo amarte. —¡Oh, ven; ven tú!"),
    ]),
    ("Rima XXXIII", [
        ("la eulpa está", "la culpa está"),
        ("es simplemente orgullo.\n", "es simplemente orgullo,\n"),
    ]),
    ("Rima XLI", [
        ("Tenías que estrellarte o abatirme!...", "¡Tenías que estrellarte o abatirme!…"),
        ("Tenías que estrellarte o abatirme!…", "¡Tenías que estrellarte o abatirme!…"),
    ]),
    ("Rima LII", [
        ("¡Llevadmé con vosotras!", "¡Llevadme con vosotras!"),
    ]),
    ("Rima LIII", [
        ("Però aquellas", "Pero aquellas"),
        ("aun más hermosas", "aún más hermosas"),
        ("Esas... no volverán!", "Esas… ¡no volverán!"),
        ("Esas… no volverán!", "Esas… ¡no volverán!"),
    ]),
    ("Rima LXVI", [
        ("sombrio", "sombrío"),
        ("Melancóliens brumas", "Melancólicas brumas"),
    ]),
    ("Rima LXXIII", [
        ("aun tenía abiertos", "aún tenía abiertos"),
        ("Veiase a intérvalos,\n\nDibujarse rígida\nLa forma del cuerpo.\nDespertaba el día,",
         "Veíase a intervalos\nDibujarse rígida\nLa forma del cuerpo.\n\nDespertaba el día,"),
        ('"Dios mío, qué solos\nSe quedan los muertos!"', '«¡Dios mío, qué solos\nSe quedan los muertos!»'),
        ('«Dios mío, qué solos\nSe quedan los muertos!»', '«¡Dios mío, qué solos\nSe quedan los muertos!»'),
        ("apiáronle luego,", "Tapiáronle luego,"),
        ("… … … … … … …\n", ""),
        ("... ... ... ... ... ... ...\n", ""),
        ("… … … .\n", ""),
    ]),
    # López Velarde
    ("A la patrona de mi pueblo", [
        ("Y va la diligencia fatigosa.\nSobre la sierra", "Y va la diligencia fatigosa\nSobre la sierra"),
        ("En que, cómo una reina", "En que, como una reina"),
    ]),
    ("Hormigas", [
        ("Más luego mis hormigas", "Mas luego mis hormigas"),
    ]),
    ("Domingos de provincia", [
        ("sus ojos reflejan dulcemente", "sus ojos reflejan dulcedumbre"),
        ("en los pueblos provincianos", "en pueblos provincianos"),
        ("En que frescos rostros", "En que frescos los rostros"),
    ]),
    ("El candil", [
        ("A Alejandro Quijano\n\n", ""),
        ("su cristal savio", "su cristal sabio"),
        ("Oh candil, oh bajel, frente al altar\ncumplimos, en dúo recóndito,\nun solo mandamiento: venerar!",
         "¡Oh candil, oh bajel, frente al altar\ncumplimos, en dúo recóndito,\nun solo mandamiento: venerar!"),
        ("mi jubilo", "mi júbilo"),
        ("mis sueños recalcitrantes enmudecen cual un cero\nen tu cristal marinero,\ninmóviles excelsos y adornantes.",
         "mis sueños recalcitrantes\nenmudecen cual un cero\nen tu cristal marinero,\ninmóviles, excelsos y adorantes."),
    ]),
    ("Mi prima Águeda", [
        ("A Jesús Villalpando\n\n", ""),
    ]),
    ("El retorno maléfico", [
        ("en que bañábase mi sueño crónico\n", "en que bañábase mi sueño crónico;\n"),
        ("será como una argolla;\nempotrada", "será como una argolla\nempotrada"),
    ]),
    # Lorca
    ("Reyerta", [
        ("lloran dos viejas mujeres.\n\nEl toro de la reyerta", "lloran dos viejas mujeres.\nEl toro de la reyerta"),
        ("Angeles", "Ángeles"),
        ("\n\n*\n\n", "\n\n"),
        ("por los olivares viene.\n\nSangre resbalada", "por los olivares viene.\nSangre resbalada"),
        ("aqui pasó", "aquí pasó"),
        ("cinco cartagineses.\n\nLa tarde loca", "cinco cartagineses.\n\nLa tarde loca"),
    ]),
    ("Romance de la pena negra", [
        ("sin compaña y a estas horas?\n\n—Pregunte", "sin compaña y a estas horas?\n—Pregunte"),
        ("la pena negra, brota", "la pena negra brota"),
        ("—¡Qué pena tan grande! Corro\n\nmi casa como una loca,", "—¡Qué pena tan grande! Corro\nmi casa como una loca,"),
        ("\n\n*\n\n", "\n\n"),
        ("volante de cielo y hojas.\n\nCon flores de calabaza", "volante de cielo y hojas.\nCon flores de calabaza"),
    ]),
    ("Muerto de amor", [
        ("¿Que es aquello", "¿Qué es aquello"),
        ("perseguidas por los mil", "perseguida por los mil"),
        ("\n\n*\n\n", "\n\n"),
        ("roto de la media noche.\n\nBueyes y rosas dormían.", "roto de la media noche.\nBueyes y rosas dormían."),
        ("—Madre, cuando yo me muera\n\nque se enteren los señores.", "—Madre, cuando yo me muera,\nque se enteren los señores."),
    ]),
    ("Prendimiento de Antoñito el Camborio", [
        ("cortó limones redondos,\n\ny los fue tirando", "cortó limones redondos\ny los fue tirando"),
        ("cortó limones redondos,\n\ny los fué tirando", "cortó limones redondos\ny los fue tirando"),
        ("\n\n*\n\n", "\n\n"),
        ("ni legitimo Camborio", "ni legítimo Camborio"),
        ("iban por el monto solos!\nestán los viejos cuchillos", "iban por el monte solos!\nEstán los viejos cuchillos"),
        ("Ya las nueve de la noche", "Y a las nueve de la noche"),
    ]),
    ("Muerte de Antoñito el Camborio", [
        ("su corbata carmesí,\n\npero eran cuatro puñales", "su corbata carmesí,\npero eran cuatro puñales"),
        ("rejones al agua gris.\ncuando los erales", "rejones al agua gris,\ncuando los erales"),
        ("cerca del Guadalquivir?\n\n—Mis cuatro primos Heredias", "cerca del Guadalquivir?\n—Mis cuatro primos Heredias"),
        ("Lo que en otros envidiaban,", "Lo que en otros no envidiaban,"),
        ("y ese cutis amasado", "y este cutis amasado"),
        ("—¡Ay, Antoñito Camborio", "—¡Ay, Antoñito el Camborio,"),
        ("\n\n*\n\n", "\n\n"),
    ]),
    ("Agua, ¿dónde vas?", [
        ("Riyendo voy", "—Riyendo voy"),
        ("Río arriba voy", "—Río arriba voy"),
        ("No quiero decirte nada.", "—No quiero decirte nada."),
    ]),
    ("Adelina de paseo", [
        ("Morena, qué luz de fuego.", "Morena, ¡qué luz de fuego!"),
        ("limón.\ntus palabras", "limón.\nTus palabras"),
        ("Ay, amor.\n¡Ni Sevilla tiene amor!", "¡Ay, amor!\n¡Ni Sevilla tiene amor!"),
    ]),
    ("La balada del agua del mar", [
        ("-¿Qué", "—¿Qué"),
        ("-Vendo", "—Vendo"),
        ("-Llevo", "—Llevo"),
        ("-Esas", "—Esas"),
        ("-Lloro", "—Lloro"),
        ("-Corazón", "—Corazón"),
        ("-¡Amarga", "—¡Amarga"),
    ]),
    ("Alba", [
        ("Abril de 1919\n(Granada)\n\n", ""),
    ]),
    ("Canción otoñal", [
        ("Noviembre de 1918\n(Granada)\n\n", ""),
    ]),
    # Góngora
    ("A Córdoba", [
        ("gran rio", "gran río"),
        ("aquella ruinas", "aquellas ruinas"),
    ]),
    ("Menos solicitó veloz saeta", [
        ("agonal carro en la arena muda", "agonal carro por la arena muda"),
    ]),
    # Darío
    ("Caupolicán", [
        ("ES algo formidable", "Es algo formidable"),
        ("Nenrod", "Nemrod"),
    ]),
    ("Sonatina", [
        ("Parlanchína", "Parlanchina"),
        ("quiere ser mariposa.", "quiere ser mariposa,"),
        ("ni el bufón escarlata.", "ni el bufón escarlata,"),
        ("Calla, calla, princesa, —dice el hada madrina—\nEn caballo con alas, hacia acá se encamina,\nEn el cinto la espada y en la mano el azor,\nEl feliz caballero que te adora sin verte,\nY que llega de lejos, vencedor de la Muerte,\nA encenderte los labios con su beso de amor!",
         "—¡Calla, calla, princesa! —dice el hada madrina—:\nEn caballo con alas, hacia acá se encamina,\nEn el cinto la espada y en la mano el azor,\nEl feliz caballero que te adora sin verte,\nY que llega de lejos, vencedor de la Muerte,\n¡A encenderte los labios con su beso de amor!"),
    ]),
    ("A Margarita Debayle", [
        ("tu aliento\nYa que lejos", "tu aliento.\nYa que lejos"),
    ]),
    ("Canción de otoño en primavera", [
        ("Juventud, divino tesoro,\nya te vas para no volver!", "¡Juventud, divino tesoro,\nya te vas para no volver!"),
        ("Juventud, divino tesoro,\nya te vas para no volver...!", "¡Juventud, divino tesoro,\nya te vas para no volver…!"),
        ("Juventud, divino tesoro,\nya te vas para no volver…!", "¡Juventud, divino tesoro,\nya te vas para no volver…!"),
        ("Juventud, divino tesoro,\nte fuiste para no volver!", "¡Juventud, divino tesoro,\nte fuiste para no volver!"),
        ("Cuando quiero llorar, no lloro,\ny a veces lloro sin querer!", "¡Cuando quiero llorar, no lloro,\ny a veces lloro sin querer!"),
        ("En brazos tomó mi ensueño", "En sus brazos tomó mi ensueño"),
        ("Y las demás!", "¡Y las demás!,"),
        ("Ya no hay princesa que cantar!", "¡Ya no hay princesa que cantar!"),
        ("Mas es mía el Alba de oro!", "¡Mas es mía el Alba de oro!"),
    ]),
    ("Sinfonía en gris mayor", [
        # Emendation with witness: es.wikisource (1917 Mundo Latino text) «marchan»; Prosas profanas,
        # Buenos Aires, 1896 (archive.org prosasprofanasyo00daro) «manchan / El fondo bruñido».
        ("Lejanas bandadas de pájaros marchan", "Lejanas bandadas de pájaros manchan"),
        ("sus biceps de atleta", "sus bíceps de atleta"),
        ("El lobo se adureme.", "El lobo se aduerme."),
    ]),
    ("Marcha triunfal", [
        ("Ya viene el cortejo!\nYa viene el cortejo!", "¡Ya viene el cortejo!\n¡Ya viene el cortejo!"),
        ("ya viene, oro y hierro, el cortejo de los paladines!", "¡ya viene, oro y hierro, el cortejo de los paladines!"),
        ("erigen sus largas trompetas,\n\nla gloria solemne", "erigen sus largas trompetas,\nla gloria solemne"),
        ("Tal pasan los fieros guerreros\ndebajo los arcos triunfales!", "¡Tal pasan los fieros guerreros\ndebajo los arcos triunfales!"),
        ("Llegó la victoria!", "¡Llegó la victoria!"),
        ("niño:—", "niño:"),
        ("lauros:—", "lauros:"),
        ("centauros.—", "centauros."),
        ("soldados que muerte encontraron por mano extranjera:\nClarines! Laureles!",
         "soldados que muerte encontraron por mano extranjera!\n¡Clarines! ¡Laureles!"),
        ("—A aquellas antiguas espadas,\na aquellos ilustres aceros,\nque encarnan las glorias pasadas;…\nY al sol",
         "¡A aquellas antiguas espadas,\na aquellos ilustres aceros,\nque encarnan las glorias pasadas…\ny al sol"),
        ("que tocan la marcha triunfal!…", "que tocan la marcha triunfal!"),
    ]),
    ("Letanía de nuestro señor Don Quijote", [
        ("A Navarro Ledesma\n\n", ""),
        ("y, teniendo, a Orfeo, tienes a orfeón!", "y, teniendo a Orfeo, tienes a orfeón!"),
        ("Pro nobis ora , gran señor.", "Pro nobis ora, gran señor."),
        ("el pálido Hamlet te ofrece una flor)", "el pálido Hamlet te ofrece una flor.)"),
        ("¡qué nadie ha podido vencer todavía,\npor la adarga al brazo, toda fantasía,\ny la lanza en ristre, toda corazón!",
         "¡que nadie ha podido vencer todavía,\npor la adarga al brazo, toda fantasía,\ny la lanza en ristre, toda corazón!"),
    ]),
    ("Yo soy aquel que ayer no más decía", [
        ("mi jardin de sueño", "mi jardín de sueño"),
        ("sus rosas aun me dejan su fragancia—", "sus rosas aún me dejan su fragancia,"),
        ("áspera hiél", "áspera hiel"),
        ("Ego sum lux et veritas et vita!", "¡Ego sum lux et veritas et vita!"),
        ("bruma y todo menor- ¡toda la flauta!,\ny Aurora, hija del Sol — ¡toda la lira!",
         "bruma y tono menor —¡toda la flauta!—,\ny Aurora, hija del Sol —¡toda la lira!—."),
        ("y hacia Belén... la caravana pasa!", "¡y hacia Belén… la caravana pasa!"),
        ("y hacia Belén… la caravana pasa!", "¡y hacia Belén… la caravana pasa!"),
    ]),
    ("Salutación del optimista", [
        ("Inclitas", "Ínclitas"),
        ("Híspania", "Hispania"),
        ("reina que habita el sepulcro,\n\nla nación generosa", "reina que habita el sepulcro,\nla nación generosa"),
        ("hacia al lado del alba", "hacia el lado del alba"),
        ("vastagos", "vástagos"),
        ("habrán de cantar nuevos himnos,\n\nLa latina estirpe", "habrán de cantar nuevos himnos.\nLa latina estirpe"),
    ]),
    ("A Roosevelt", [
        ("Es con voz de la Biblia, o verso de Walt Whitman,\nque habría que llegar hasta ti, Cazador!\nPrimitivo y moderno, sencillo y complicado,\ncon un algo de Washington y cuatro de Nemrod!",
         "¡Es con voz de la Biblia, o verso de Walt Whitman,\nque habría que llegar hasta ti, Cazador!\n¡Primitivo y moderno, sencillo y complicado,\ncon un algo de Washington y cuatro de Nemrod!"),
        ("que aun reza a Jesucristo y aun habla", "que aún reza a Jesucristo y aún habla"),
        ("Vive la América española!", "¡Vive la América española!"),
        ("hay mil cachorros sueltos", "Hay mil cachorros sueltos"),
        ("Y, pues contáis con todo, falta una cosa: Dios!", "¡Y, pues contáis con todo, falta una cosa: Dios!"),
    ]),
    ("Los tres Reyes Magos", [
        ("Yo soy Gaspar.", "—Yo soy Gaspar."),
        ("— Yo soy Melchor.", "—Yo soy Melchor."),
        ("Todo lo sé por la divina Estrella!", "¡Todo lo sé por la divina Estrella!"),
        ("Y en el placer hay la melancolía!", "¡Y en el placer hay la melancolía!"),
    ]),
    ("Venus", [
        ("EN la tranquila noche", "En la tranquila noche"),
        ("—díjele,—", " —díjele—,"),
    ]),
    ("De invierno", [
        ("EN invernales horas", "En invernales horas"),
    ]),
    ("El cisne", [
        ("no se cesa de oir", "no se cesa de oír"),
    ]),
    # Gutiérrez Nájera
    ("Non omnis moriar", [
        # Both emendations with witness: Poesías, París-México, Bouret, 1897
        # (archive.org poesasdemanuelg00njgoog, in cache): «Tal vez entonces», «abiertos en mi alma».
        ("Tal vez para entonces por la boca inerme", "Tal vez entonces por la boca inerme"),
        ("con los ojos abiertos de mi alma.", "con los ojos abiertos en mi alma."),
    ]),
    ("La duquesa Job", [
        ('No baila "boston ", y desconoce', "No baila «boston», y desconoce"),
        ('del "five o\'clock".', "del «five o'clock»."),
        ('tan "v" lan ", tan "pschutt",', "tan v'lan, tan pschutt,"),
        ("Hélene Kossut", "Hélène Kossut"),
        ("Si alguien al alcanza", "Si alguien la alcanza"),
        ("que lo descarga sobre la sien.", "que le descarga sobre la sien."),
        ('"esprit" rociado', "«esprit» rociado"),
        ("...iCon qué alegría", "…¡Con qué alegría"),
        ("…iCon qué alegría", "…¡Con qué alegría"),
        ("¿Qué vale junto de tanta gracia", "¿Qué valen junto de tanta gracia"),
        ('"beefsteak"', "«beefsteak»"),
    ]),
    ("Para entonces", [
        ("No escuchar los últimos instantes,", "No escuchar en los últimos instantes,"),
    ]),
    ("De blanco", [
        ("¿Qué cosa mas virgen", "¿Qué cosa más virgen"),
        ("se envuelve a lo lejos del feudal torreón;", "se envuelve a lo lejos feudal torreón;"),
        ("que ya transparente del alba la luz.", "que ya transparenta del alba la luz."),
        ("de hábito blanco nació la pureza,", "de tu hábito blanco nació la pureza,"),
    ]),
    # Nervo
    ("Viejo estribillo", [
        ("-Es un rayo", "—Es un rayo"),
        ("-Es un soplo", "—Es un soplo"),
        ("Dí, quién eres, arcángel", "Di, ¿quién eres, arcángel"),
        ("? -Son las nubes", "? —Son las nubes"),
        ("-Es la imagen", "—Es la imagen"),
        ("¡Se Tú mi último Dueño!", "¡Sé Tú mi último Dueño!"),
        ("-Un poquito", "—Un poquito"),
    ]),
    ("En paz", [
        ("Hallé sin duda largas noches de mis penas;", "Hallé sin duda largas las noches de mis penas;"),
    ]),
    ("Cobardía", [
        ("Pasó con su madre, qué rara belleza,\nqué rubios cabellos de trigo garzul,\nqué ritmo en el paso, que innata realeza\nde porte, qué formas bajo el fino tul.",
         "Pasó con su madre. ¡Qué rara belleza!\n¡Qué rubios cabellos de trigo garzul!\n¡Qué ritmo en el paso! ¡Qué innata realeza\nde porte! ¡Qué formas bajo el fino tul!"),
        ("¡Síguela! gritaron", "«¡Síguela!», gritaron"),
    ]),
    # Machado
    ("He andado muchos caminos", [
        ("preguntan adonde llegan.", "preguntan a dónde llegan."),
        ("a lomos de muía vieja,", "a lomos de mula vieja,"),
    ]),
    ("El limonero lánguido suspende", [
        ("Es una tarde clara.\n\ncasi de primavera;", "Es una tarde clara,\ncasi de primavera;"),
        ("que al hálito de abril cercano lleva;", "que el hálito de abril cercano lleva;"),
        ("ilusión candida", "ilusión cándida"),
        ("tle las fragancias", "de las fragancias"),
    ]),
    ("A orillas del Duero", [
        ("-romero, tomillo, salvia, espliego—.", "—romero, tomillo, salvia, espliego—."),
        ("madrastra es apenas de humildes ganapanes.", "madrastra es hoy apenas de humildes ganapanes."),
    ]),
    ("Yo voy soñando caminos", [
        ("- La tarde cayendo está-.", "—la tarde cayendo está—."),
        ("quién te pudiera sentir\nen el corazón clavada", "¡quién te pudiera sentir\nen el corazón clavada!"),
    ]),
    ("La saeta", [
        ("¿Quién me presta una escalera,\npara subir al madero\npara quitarle los clavos\na Jesús el Nazareno?\nSaeta popular\n\n", ""),
        ("siempre con sangre en las manos\n", "siempre con sangre en las manos,\n"),
    ]),
    ("A José María Palacio", [
        ("Aun las acacias", "Aún las acacias"),
    ]),
    # Sor Juana
    ("Hombres necios que acusáis", [
        ("por qué queréis que obren bien\nsi las incitáis al mal?", "¿por qué queréis que obren bien\nsi las incitáis al mal?"),
        ("para prentendida, Thais,", "para pretendida, Tais,"),
        ("¿Pues como ha de estar templada\nla que vuestro amor pretende?,\n¿si la que es ingrata ofende,\ny la que es fácil enfada?",
         "¿Pues cómo ha de estar templada\nla que vuestro amor pretende,\nsi la que es ingrata ofende\ny la que es fácil enfada?"),
        ("Mas, entre el enfado y la pena", "Mas, entre el enfado y pena"),
    ]),
    ("Feliciano me adora y le aborrezco", [
        ("Si con mi ofensa al uno reconvengo;", "Si con mi ofensa al uno reconvengo,"),
    ]),
    ("Al que ingrato me deja", [
        ("Pero yo, por mejor partido, escojo;", "Pero yo, por mejor partido, escojo"),
    ]),
    ("En perseguirme, Mundo", [
        ("Mundo,  ¿Qué interesas?", "Mundo, ¿qué interesas?"),
        ("Mundo, ¿Qué interesas?", "Mundo, ¿qué interesas?"),
    ]),
    ("A una rosa", [
        ("y luego desmayada y encogida.\n\nDe tu caduco ser das mustias señas!",
         "y luego, desmayada y encogida,\n\nde tu caduco ser das mustias señas!"),
    ]),
    ("Este que ves, engaño colorido", [
        (";\n\nÉste, en quien", ";\n\neste, en quien"),
        (",\n\nEs un vano", ",\n\nes un vano"),
        (":\n\nEs una necia", ":\n\nes una necia"),
    ]),
    ("Nacimiento de Cristo", [
        ("Si es por secundar la rosa,", "Si es por fecundar la rosa,"),
        ("¿Pues a que fin es el llanto,\nque dulcemente riega?", "¿Pues a qué fin es el llanto\nque dulcemente la riega?"),
        ("Mas ay, que la abeja tiene\nTan íntima dependencia\nSiempre con la rosa, que\nDepende su vida de ella;",
         "¡Mas ay!, que la abeja tiene\nTan íntima dependencia\nSiempre con la rosa, que\nDepende su vida de ella;"),
        ("Y ella vuelve a retornarle con\nLo mismo que la engendra.",
         "Y ella vuelve a retornarle\nCon lo mismo que la engendra."),
    ]),
    # San Juan de la Cruz
    ("Qué bien sé yo la fonte", [
        ("que mane y corre", "que mana y corre"),
        ("Sé ser tan caudalosos sus corrientes.", "Sé ser tan caudalosos sus corrientes,"),
    ]),
    ("Entréme donde no supe", [
        ("Entréme donde no supe: y quedéme no sabiendo, toda ciencia trascendiendo.",
         "Entréme donde no supe,\ny quedéme no sabiendo,\ntoda ciencia trascendiendo."),
        ("de un entender no entendiendo.", "de un entender no entendiendo,"),
        # Emendation with witness: es.wikisource «dónde estaba» (same rhyme word two lines below);
        # Todas las poesías de San Juan de la Cruz y de Santa Teresa, ed. Storck, 1854
        # (archive.org todaslaspoesiasd00stor) «donde entraba».
        ("Yo no supe dónde estaba,", "Yo no supe dónde entraba,"),
        ("y Su ciencia tanto crece", "y su ciencia tanto crece"),
    ]),
    ("Noche oscura del alma", [
        ("¡Oh dichosa ventura!,", "¡oh dichosa ventura!,"),
        ("y el ventalle de cedros aire daba\n", "y el ventalle de cedros aire daba.\n"),
    ]),
    ("Llama de amor viva", [
        ("Canciones del alma en la íntima comunicación, de unión de amor de Dios.\n\n", ""),
        ("y toda deuda paga!\nMatando. Muerte en vida la has trocado.",
         "y toda deuda paga!\nMatando, muerte en vida la has trocado."),
    ]),
    # Santa Teresa
    ("Vuestra soy, para Vos nací", [
        ("Sí no, dadme sequedad,", "Si no, dadme sequedad,"),
        ("Sea' viña frutuosa", "Sea viña frutuosa"),
        ("Sólo Vos en mí viví,", "Sólo Vos en mí vivid,"),
        ("Vuestra soy, para Vos nací\n¿Qué mandáis hacer de mí?", "Vuestra soy, para Vos nací,\n¿Qué mandáis hacer de mí?"),
    ]),
    # Fray Luis
    ("En la Ascensión", [
        ("¿Los antes bienhadados,\ny los agora tristes y afligidos,\na tus pechos criados,\nde Ti desposeídos,\na dó convertirán ya sus sentidos?",
         "Los antes bienhadados\ny los agora tristes y afligidos,\na tus pechos criados,\nde Ti desposeídos,\n¿a dó convertirán ya sus sentidos?"),
    ]),
    ("A Felipe Ruiz", [
        ("la Providencia tiene aprisionada.\nPor qué tiembla la tierra,",
         "la Providencia tiene aprisionada.\n\nPor qué tiembla la tierra,"),
    ]),
    ("Noche serena", [
        ("está al amor sagrado", "está el Amor sagrado"),
    ]),
    # Garcilaso & Boscán & Herrera & Santillana & Manrique & Gil Vicente & Escrivá
    ("Escrito está en mi alma vuestro gesto", [
        ("por vos naci,", "por vos nací,"),
        ("escrebir", "escribir"),
    ]),
    ("A Dafne ya los brazos le crecían", [
        ("de ásperas corteza", "de áspera corteza"),
    ]),
    ("Pasando el mar Leandro el animoso", [
        ("un impetu furioso", "un ímpetu furioso"),
    ]),
    ("Dulce soñar y dulce congojarme", [
        ("si un poco más durara el engañarme\n", "si un poco más durara el engañarme;\n"),
    ]),
    ("Ardientes hebras, do se ilustra el oro", [
        ("tanto humildemente os honro más y adoro.", "tanto humilmente os honro más y adoro."),
    ]),
    ("Lejos de vos y cerca de cuidado", [
        ("tene poder", "tiene poder"),
    ]),
    ("Es una muerte escondida", [
        ("\n\nII\n\n", "\n\n"),
    ]),
    ("No tardes, Muerte, que muero", [
        ("\n\nII\n\n", "\n\n"),
    ]),
    ("Del rosal vengo, mi madre", [
        ("vengo del rosal.", "vengo del rosale."),
    ]),
    ("Ven, muerte, tan escondida", [
        ("Sino desde aquí te digo", "Si no, desde aquí te digo"),
    ]),
    # Romancero viejo
    ("Romance de la mañana de San Juan", [
        ("\n-Con tu licencia", "\n—Con tu licencia"),
        ("\n-¡La victoria", "\n—¡La victoria"),
    ]),
    ("Romance de Blanca-niña", [
        ("a mi sola", "a mí sola"),
        ("que aquesta muerte, buen conde\n", "que aquesta muerte, buen conde,\n"),
    ]),
    ("Romance de Abenámar", [
        ("—Yo te agradezco, Abenámar\n", "—Yo te agradezco, Abenámar,\n"),
    ]),
    ("Romance de las almenas de Toro", [
        ("dice: -Si es", "dice: —Si es"),
        ("\n-Vuestra", "\n—Vuestra"),
        ("\n-Si mi hermana", "\n—Si mi hermana"),
        ("\n-Mas aquel", "\n—Mas aquel"),
        ("\n-Ios de mis tiendas", "\n—Idos de mis tiendas"),
        ("\n-Pláceme", "\n—Pláceme"),
    ]),
    ("Romance de doña Alda", [
        ("sino era doña Alda", "si no era doña Alda"),
    ]),
    ("Romance de Gerineldo", [
        ("\n-", "\n—"),
    ]),
    ("Yo me era mora Moraima", [
        ("\n-", "\n—"),
    ]),
    ("Romance de Álora la bien cercada", [
        ("\n-¡ Tregua", "\n—¡Tregua"),
    ]),
    ("Romance de la infantina", [
        ("\n-Note espantes", "\n—No te espantes"),
        ("\n-", "\n—"),
    ]),
    # Golden Age misc
    ("Oda sáfica al Céfiro", [
        ("Temo sus iras.\nAsí los dioses", "Temo sus iras.\n\nAsí los dioses"),
    ]),
    ("Al molino del amor", [
        ("cantan, brinca, bullen, corren", "cantan, brincan, bullen, corren"),
        ("ansí", "así"),
        ("\n-Molinico", "\n—Molinico"),
        ("\n-Porque", "\n—Porque"),
        ("\n-Molinero", "\n—Molinero"),
        ("\n-Sí lo soy", "\n—Sí lo soy"),
    ]),
    ("Agora con la aurora se levanta", [
        ("Ansí digo", "Así digo"),
    ]),
    ("Al faro de Malta", [
        ("¡¡Malta!! ¡¡Malta!!", "¡Malta! ¡Malta!"),
    ]),
    ("¡Quién supiera escribir!", [
        ("\n\nIII\n\nEPÍLOGO\n\n", "\n\n"),
        ("\n\nII\n\n¡Señor Rector, señor Rector! en vano", "\n\n—¡Señor Rector, señor Rector! en vano"),
        ("I\n\n", ""),
        ("Dios mío ¡cuántas cosas le diría", "¡Dios mío, cuántas cosas le diría"),
    ]),
    ("Esta cabeza, cuando viva, tuvo", [
        ("¿donde tan alta presunción vivía\ndesprecian los gusanos aposento?.",
         "¿dónde tan alta presunción vivía\ndesprecian los gusanos aposento?"),
    ]),
    ("Canción a las ruinas de Itálica", [
        ("Cayó Itálica dice, y lastimosa,\nEco reclama Itálica en la hojosa\nSelva que se le opone, resonando\nItálica,",
         "«¡Cayó Itálica!», dice; y lastimosa,\nEco reclama «¡Itálica!» en la hojosa\nSelva que se le opone, resonando\n«¡Itálica!»,"),
        ("Que aun se ve el humo aquí, se ve la llama,\nAun se oyen llantos hoy, hoy ronco acento;",
         "Que aún se ve el humo aquí, se ve la llama,\nAún se oyen llantos hoy, hoy ronco acento;"),
    ]),
    ("Definiendo el amor", [
        ("¡Mirad cual amistad", "¡Mirad cuál amistad"),
    ]),
    ("La cierva", [
        ("Que le escusen los cielos", "Que le excusen los cielos"),
    ]),
    ("Suelta mi manso, mayoral extraño", [
        ("Que aun tienen sal", "Que aún tienen sal"),
    ]),
    ("Cuando era nuevo el mundo y producía", [
        ("Y el canto con que el vulgo los seguía\n", "Y el canto con que el vulgo los seguía,\n"),
        ("ámor", "Amor"),
    ]),
    ("La dulce boca que a gustar convida", [
        ("que después huyen dél que incitan ahora", "que después huyen del que incitan ahora"),
    ]),
    ("A la rosa («Pura, encendida rosa»)", [
        ("Tiendes aun no las alas abrasadas,", "Tiendes aún no las alas abrasadas,"),
    ]),
    ("Mis deseos", [
        ("que tenga un arboleda también quiero,", "que tenga una arboleda también quiero,"),
    ]),
    ("A la victoria de Bailén", [
        ("Perseguid alevosos cazadores,", "Perseguid, alevosos cazadores,"),
    ]),
    ("A él", [
        ("¡Angel de las venganzas!", "¡Ángel de las venganzas!"),
        ("¡Cuan triste libertad", "¡Cuán triste libertad"),
        ("sabe que aun tienes", "sabe que aún tienes"),
    ]),
    ("¡Oh, cuál te adoro!", [
        ("aun te llama exaltada", "aún te llama exaltada"),
    ]),
    ("Inmortalidad", [
        ("Pero ¿qué digo? — Irrevocable suerte", "Pero ¿qué digo? —Irrevocable suerte"),
    ]),
    # 18th & 19th c.
    ("Sobre el poder del tiempo", [
        ("El muda en noche", "Él muda en noche"),
    ]),
    ("A la muerte de Torrijos", [
        ("henchia", "henchía"),
        ("desdichado dia", "desdichado día"),
    ]),
    ("La cautiva", [
        ("insomme", "insomne"),
    ]),
    ("Al partir", [
        ("A Dios, patria feliz! Edén querido!", "¡Adiós, patria feliz, edén querido!"),
        ("Do quier", "Doquier"),
        ("alhagará mi oido", "halagará mi oído"),
        ("Ay! que ya cruje la turgente vela,\nel ancla se alza, el buque estremecido\nlas olas corta y silencioso vuela!",
         "¡Ay, que ya cruje la turgente vela,\nel ancla se alza, el buque estremecido\nlas olas corta y silencioso vuela!"),
    ]),
    ("A las estrellas", [
        ("Reina el silencia", "Reina el silencio"),
        ("Bordais", "bordáis"),
        ("siniesrto", "siniestro"),
        ("si a compasión os mueve la amargura.\n\nDel intenso penar, por que me quejo,\n¿Cómo para aclarar mi noche oscura\nno teneis ¡ay! ni un pálido reflejo?",
         "si a compasión os mueve la amargura\n\ndel intenso penar por que me quejo,\n¿cómo para aclarar mi noche oscura\nno tenéis, ¡ay!, ni un pálido reflejo?"),
    ]),
    ("A Washington", [
        ("¡Mas los pueblos sabrán en su conciencia\nQue el que los rige libres sólo es fuerte;\nQue el que los hace grandes sólo es grande.",
         "¡Mas los pueblos sabrán en su conciencia\nQue el que los rige libres sólo es fuerte,\nQue el que los hace grandes sólo es grande!"),
    ]),
    ("A un cocuyo", [
        ("\n-Ya exhalación", "\n—Ya exhalación"),
        ("esmalta;-", "esmaltas—;"),
        ("esmaltas;-", "esmaltas—;"),
        ("Los sones de mi ¡ira,", "Los sones de mi lira,"),
        ("Simpáticas los llaman\n\n¡Allá do el trono", "Simpáticas los llaman,\n\nAllá do el trono"),
        ("¡Dime, luz misteriosa,", "Dime, luz misteriosa,"),
        ("De todo afán la causa!", "De todo afán la causa."),
    ]),
    ("El álamo derribado", [
        ("la parada nube", "la parda nube"),
        ("y adiós oro, poder, favor, fortuna.", "y adiós oro, poder, favor, grandeza."),
    ]),
    ("Cual suele en la floresta deliciosa", [
        ("de mi faz serena", "de su faz serena"),
        ("más que de fechas,", "más que de flechas,"),
    ]),
    ("A Lucianela", [
        ("¡Cómo late tu seno!", "¡Cómo late su seno!"),
    ]),
    ("Niágara", [
        ("¡Oh! ¡Si una hermosa\nDigna de mí me amase\nY de este abismo al borde turbulento\nMi vago pensamiento\nY mi andar solitario acompañase!",
         "¡Oh, si una hermosa\nDigna de mí me amase,\nY de este abismo al borde turbulento\nMi vago pensamiento\nY mi andar solitario acompañase!"),
        ("¡Cual gozara", "¡Cuál gozara"),
    ]),
    ("En una tempestad", [
        ("¡Cuál desenvuelve\nSu manto aterrador y majestoso...",
         "¡Cuál desenvuelve\nSu manto aterrador y majestoso!…"),
        ("¡Cuál desenvuelve\nSu manto aterrador y majestoso…",
         "¡Cuál desenvuelve\nSu manto aterrador y majestoso!…"),
        ("un oceano", "un océano"),
    ]),
    ("Soneto a mi esposa", [
        ("nos hice el día", "nos luce el día"),
    ]),
    ("Plegaria a Dios", [
        ("¡Sér de inmensa", "¡Ser de inmensa"),
        ("A vos acudo", "¡A vos acudo"),
    ]),
    ("La modestia", [
        ("Yo no puede merecer", "Yo no puedo merecer"),
    ]),
    ("Amar y querer", [
        ("empozoñaba", "emponzoñaba"),
        ("arrecía", "arrecia"),
        ("ni bien conmigo\n", "ni bien conmigo:\n"),
    ]),
    ("El cielo de Leopardi", [
        ("-Dame la nada", "—Dame la nada"),
        ("-repetía-", "—repetía—"),
        # Emendation with witness: es.wikisource «Dame la paz en la nada» (12 syllables);
        # Ford, A Spanish Anthology, 1901 (Gutenberg #41810) «Dame paz en la nada».
        ("Dame la paz en la nada", "Dame paz en la nada"),
        ("-Espera, espera;", "—Espera, espera;"),
    ]),
    ("Las dos grandezas", [
        ("—¡La gloria, capa del crimen;\nCrimen sin capa ¡el poder!",
         "—¡La gloria, capa del crimen;\nCrimen sin capa, el poder!"),
    ]),
    ("A Voltaire", [
        ("Adan", "Adán"),
    ]),
    ("Dicen que no hablan las plantas", [
        ("De mí murmuran y exclaman:\n— Ahí va la loca, soñando",
         "De mí murmuran y exclaman: —«Ahí va la loca, soñando"),
        ("cubre la escarcha el prado.", "cubre la escarcha el prado.»"),
        ("— Hay canas", "—Hay canas"),
    ]),
    ("Hora tras hora, día tras día", [
        ("grabar su armonía", "grabad su armonía"),
    ]),
    ("En su cárcel de espinos y rosas", [
        ("Cuan ", "Cuán "),
        ("cuan hondos los mares,", "cuán hondos los mares,"),
        ("¿Adonde llevaros", "¿Adónde llevaros"),
        ("— ¿Qué has visto allá lejos,\nGolondrina que cruzas los aires?—", "«¿Qué has visto allá lejos,\nGolondrina que cruzas los aires?»"),
        ("¿Por qué quedar, madre, por qué no llevarnos\nDonde hay otro cielo, otro aire, otras gentes? —",
         "¿Por qué quedar, madre, por qué no llevarnos\nDonde hay otro cielo, otro aire, otras gentes?"),
    ]),
    ("De noche", [
        ("con ceguedad.", "son ceguedad."),
        ("más altos que su dueño!", "más altos que su duelo!"),
    ]),
    ("A Gloria", [
        ("¡Mi  razón es a la par", "¡Mi razón es al par"),
        ("¡Mi razón es a la par", "¡Mi razón es al par"),
        ("y Venus nace de la amarga espuma\n", "y Venus nace de la amarga espuma!\n"),
        ("para el combate.", "para el combate!"),
    ]),
    ("El consejo maternal", [
        ("(aún me parece que escucho en el ambiente", "(aún parece que escucho en el ambiente"),
        ("las causa de mis lágrimas", "la causa de mis lágrimas"),
    ]),
    # Modernismo & Gen 98 misc
    ("Versos sencillos, I ", [
        ("-en la reja,\nA la entrada de la viña,-", "—en la reja,\nA la entrada de la viña—,"),
        ("Y no es un suspiro. -es", "Y no es un suspiro, —es"),
        ("llanto, -", "llanto,—"),
    ]),
    ("La niña de Guatemala", [
        ("El volvió", "Él volvió"),
        ("Ella, Por volverlo", "Ella, por volverlo"),
    ]),
    ("Versos sencillos, XXIII", [
        ("Yo soy bueno, y como bueno\nMoriré de cara al Sol!", "¡Yo soy bueno, y como bueno\nMoriré de cara al Sol!"),
    ]),
    ("Versos sencillos, XXXIX", [
        ("En julio como enero,", "En julio como en enero,"),
    ]),
    ("Mi caballero", [
        ("Por los mañanas", "Por las mañanas"),
    ]),
    ("Los maderos de San Juan", [
        # Emendation with witness: es.wikisource «sierra»; Poesías, Barcelona, Maucci
        # (archive.org poesia00silv) and Repertorio Americano 17 Nov 1924 «tierra».
        ("bajo la oscura sierra,", "bajo la oscura tierra,"),
        ("¡Aserrán\n", "¡Aserrán!\n"),
        ("las notas vibrarán!", "¡las notas vibrarán!"),
        ("De aquella voz querida ¡las notas vibrarán!", "¡De aquella voz querida las notas vibrarán!"),
    ]),
    ("Nocturno («Una noche", [
        ("y de música de alas,", "y de músicas de alas,"),
        ("¡Y eran una sola sombra larga!\nEsta noche", "¡Y eran una sola sombra larga!\n\nEsta noche"),
        ("de las ranas…\nSentí frío;", "de las ranas…\n\nSentí frío;"),
        ("¡iba sola por la estepa solitaria!\nY tu sombra esbelta y ágil,", "¡iba sola por la estepa solitaria!\n\nY tu sombra esbelta y ágil,"),
    ]),
    ("Ars", [
        ("El verso es un beso santo. ¡Poned en él tan sólo,", "El verso es vaso santo. ¡Poned en él tan solo"),
        ("y nardos empapados de gotas de rocío\n", "y nardos empapados de gotas de rocío,\n"),
        ("cual de una esencia ignota\n", "cual de una esencia ignota;\n"),
        ("quemándose en el fuego del alma enternecida\n", "quemándose en el fuego del alma enternecida,\n"),
    ]),
    ("Día de difuntos", [
        ("con fúnebre són,", "con fúnebre son,"),
        ("y envuelve en un manto de la ciudad sombría,", "y envuelve en un manto la ciudad sombría,"),
        ("cuando aun en la alcoba,", "cuando aún en la alcoba,"),
        ("Y eso es lo angustioso y lo incierto\nque flota en el sonido\nesa es la nota irónica que vibra en el concierto\nque alzan los bronces al tocar a muerto.\n¡Por todos los que han sido!",
         "¡Y eso es lo angustioso y lo incierto\nque flota en el sonido,\nesa es la nota irónica que vibra en el concierto\nque alzan los bronces al tocar a muerto,\npor todos los que han sido!"),
    ]),
    ("Aún", [
        ("la causa de mi angustia -no extinguida-", "la causa de mi angustia —no extinguida—"),
    ]),
    ("Cuando lejos, muy lejos", [
        ("Que yo, cuando la noche", "¡Que yo, cuando la noche"),
    ]),
    ("Como los bueyes", [
        ("viene a mi, tierno", "viene a mí, tierno"),
    ]),
    ("¡Più avanti!", [
        ("ni aún vencido", "ni aun vencido"),
        ("ni aún esclavo", "ni aun esclavo"),
        ("euya grandeza", "cuya grandeza"),
    ]),
    ("Los camellos", [
        ("Lo triste es así...\nPeter Altenberg.\n\n", ""),
        ("Lo triste es así…\nPeter Altenberg.\n\n", ""),
        ("geroglífico", "jeroglífico"),
        ("al són de las cadenas", "al son de las cadenas"),
        ("i novios de la Palmera casta!", "¡novios de la Palmera casta!"),
        ("Se pierde yá", "Se pierde ya"),
        ("dejándome—camello que cabalgó el Excidio… —", "dejándome —camello que cabalgó el Excidio…—"),
        ("¡Nó! buscaré", "¡No! Buscaré"),
    ]),
    ("El hornero", [
        ("se la habrá puesto bermejo", "se le habrá puesto bermejo"),
        ("cobre la tierra lisa", "sobre la tierra lisa"),
    ]),
    ("Delectación morosa", [
        ("corría sin rumor hacia la muerte", "corría sin rumor hacia la muerte."),
    ]),
    ("Alma venturosa", [
        ("ya sabia", "ya sabía"),
        ("me ilumino al hablarte", "me iluminó al hablarte"),
        ("un jubilo", "un júbilo"),
    ]),
    ("Nocturno («Engarzado en la noche", [
        ("la cima de la Vida en un cielo…\nYo soy el cisne", "la sima de la Vida en un cielo…\n\nYo soy el cisne"),
        ("la cima de la Vida en un cielo...\nYo soy el cisne", "la sima de la Vida en un cielo…\n\nYo soy el cisne"),
    ]),
    ("Las alas", [
        ("como dos siderales\n¡raíces!...", "como dos siderales\nraíces…"),
        ("como dos siderales\n¡raíces!…", "como dos siderales\nraíces…"),
        ("y la ilusión. Dos alas.\nfulmíneas", "y la ilusión. Dos alas\nfulmíneas"),
        ("como tormentas, con calmas", "con tormentas, con calmas"),
        ("ofuscante y divino.\nque adorarán", "ofuscante y divino,\nque adorarán"),
        ("El vuelo ardiente, adorante y único,\nque tanto tiempo", "El vuelo ardiente, devorante y único,\nque largo tiempo"),
        ("incubar más allá pudieron.", "incubar un más allá pudieron."),
        ("desmayados a la tierra,", "desmayada a la tierra,"),
        ("¡Soñe divinas cosas!", "¡Soñé divinas cosas!"),
        ("-Yo las vi", "—Yo las vi"),
    ]),
    ("Lo inefable", [
        ("¿No habeis sentido nunca el extraño dolor?\n\nDe un pensamiento inmenso",
         "¿No habéis sentido nunca el extraño dolor\n\nde un pensamiento inmenso"),
        ("os abrazaba enteros", "os abrasaba enteros"),
        ("¡Cumbre de los martirios!…llevar eterrnamente",
         "¡Cumbre de los martirios!… ¡Llevar eternamente"),
        ("…¡Ah más grande no fuera\ntener entre las manos la cabeza de Dios!…",
         "… ¡Ah, más grande no fuera\ntener entre las manos la cabeza de Dios!…"),
    ]),
    ("El intruso", [
        ("si tu ríes", "si tú ríes"),
    ]),
    ("El alma en los labios", [
        ("Para mi amada\n\n", ""),
        ("dentro de tu pecho amante", "dentro tu pecho amante"),
        ("Lejos de tus pupilas", "lejos de tus pupilas"),
        ("un tesoro.\nlejos de ti", "un tesoro.\nLejos de ti"),
        ("para expresar mi amor solamente me queda\nrasgarme el pecho, Amada, y en tus manos de seda\n¡Dejar mi palpitante corazón que te adora!",
         "¡para expresar mi amor solamente me queda\nrasgarme el pecho, Amada, y en tus manos de seda\ndejar mi palpitante corazón que te adora!"),
    ]),
    ("La niña de la lámpara azul", [
        ("Agil y risueña", "Ágil y risueña"),
    ]),
    ("El alma del suburbio", [
        ("El griego musicante ya desafina", "El gringo musicante ya desafina"),
        ("— famoso —", "—famoso—"),
        ("sentimentales !", "sentimentales!"),
        ("¡Allá vá el gringo! como bestia paciente\nque uncida a un viejo carro de la Harmonía\narrastrase en silencio, pesadamente,\nel alma del suburbio, ruda y sombría!",
         "¡Allá va el gringo!, ¡como bestia paciente\nque uncida a un viejo carro de la Harmonía\narrastrase en silencio, pesadamente,\nel alma del suburbio, ruda y sombría!"),
    ]),
    ("El camino de nuestra casa", [
        ("gusta oir", "gusta oír"),
        ("del bario o de la vida", "del barrio o de la vida"),
        ("¡Ah, los vecinos\n\nque no nos darán más", "¡Ah, los vecinos\nque no nos darán más"),
        ("quien sabe donde", "quién sabe dónde"),
    ]),
    ("En el barrio", [
        ("aun lleva", "aún lleva"),
        ("castigos crüeles\n", "castigos crüeles,\n"),
        ("...Y con la rudeza", "…¡Y con la rudeza"),
        ("…Y con la rudeza", "…¡Y con la rudeza"),
    ]),
    ("Tú me quieres blanca", [
        ("Corola cerrada\n", "Corola cerrada.\n"),
    ]),
    ("Dos palabras", [
        ("— oh qué bella la vida —", "—oh qué bella la vida—"),
    ]),
    ("Palabras a mi madre", [
        ("yo te pregunto, que,\n", "yo te pregunto, que\n"),
    ]),
    ("Se va con algo mío", [
        ("ser suave;—", "ser suave —"),
        ("ser suave;-", "ser suave —"),
    ]),
    ("Arbolé, arbolé", [
        ('con largas capas oscuras.\n\n"Vente a Granada, muchacha."', 'con largas capas oscuras.\n\n"Vente a Córdoba, muchacha."'),
        ('con largas capas oscuras.\n"Vente a Granada, muchacha."', 'con largas capas oscuras.\n"Vente a Córdoba, muchacha."'),
        ("\nArbolé arbolé\n", "\nArbolé, arbolé\n"),
    ]),
    ("Nacer hombre", [
        ("Cuánto trabajo ella pasa", "¡Cuánto trabajo ella pasa"),
        ("( Permitidme que me asombre).", "(Permitidme que me asombre.)"),
        ("(Permitidme que me asombre).", "(Permitidme que me asombre.)"),
        ("Por qué tal suposición", "¿Por qué tal suposición?"),
        ("Porque es hombre!", "¡Porque es hombre!"),
        ("¡Cuánto trabajo ella pasa\nPor corregir la torpeza\nDe su esposo, y en la casa,\n(Permitidme que me asombre.)\nTan inepto como fatuo,\nSigue él siendo la cabeza,\n¡Porque es hombre!",
         "¡Cuánto trabajo ella pasa\nPor corregir la torpeza\nDe su esposo, y en la casa\n(Permitidme que me asombre),\nTan inepto como fatuo,\nSigue él siendo la cabeza,\nPorque es hombre!"),
        ("El se abate y bebe o juega.\nEn un revés de la suerte:", "Él se abate y bebe o juega\nEn un revés de la suerte;"),
        ('"ser fuerte".', '"ser fuerte",'),
        ("Oh, mortal privilegiado,", "¡Oh, mortal privilegiado,"),
    ]),
    ("Alma desnuda", [
        ("Conque la primavera", "Con que la primavera"),
        ("Porque es negando como se entrega.", "Porque es negando como más se entrega."),
        ("oro precieso", "oro precioso"),
    ]),
    ("Esta tarde", [
        ("sonañdo", "soñando"),
        # Emendations with witness: es.wikisource drops two words (10-syllable lines);
        # Languidez, Buenos Aires, 1920 (archive.org languidezversos00storuoft).
        ("Tiembla mi boca y mis dedos finos,", "Tiembla mi boca y en mis dedos finos"),
        ("Ya está bajando el sol de los montes,", "Ya está bajando el sol tras de los montes,"),
    ]),
    ("Hombre pequeñito", [
        ("Yo soy el canario, hombre pequeñito\n", "Yo soy el canario, hombre pequeñito,\n"),
        ("que jaula me dás", "que jaula me das"),
        ("Abreme la jaula", "Ábreme la jaula"),
    ]),
    # New Wikisource poems minor cleanups
    ("A un sabio", [
        ("Dime ioh sabio!", "Dime, ¡oh sabio!,"),
    ]),
    ("El alba en la gallera", [
        ("son grandos de maíz", "son granos de maíz"),
        ("es polvo de oro", "en polvo de oro"),
    ]),
    ("El loro", [
        ("de las vigas aal suelo", "de las vigas al suelo"),
        ("¡En tregua con la cocinera", "En tregua con la cocinera"),
        ("El loro es sólo un gajo de follaje\ncon un poco de sol en la mollera!",
         "¡El loro es solo un gajo de follaje\ncon un poco de sol en la mollera!"),
    ]),
    ("Adónde vas tan hermosa", [
        ("-«Salve", "—«Salve"),
        ("-«Soberana", "—«Soberana"),
        ('te preguntan: —«Soberana\n¿Adónde vas tan hermosa?',
         'te preguntan: —«Soberana,\n¿adónde vas tan hermosa?»'),
        ('te preguntan: -«Soberana\n¿Adónde vas tan hermosa?',
         'te preguntan: —«Soberana,\n¿adónde vas tan hermosa?»'),
    ]),
    ("No me pidas una flor", [
        ("A mí -tu firme cantor-", "A mí —tu firme cantor—"),
    ]),
    ("Tarde en el hospital", []),
    ("Nada (", []),
    ("Entierro de campo", [
        ("cuatro acompañantes viejos…Una voz cansada implora", "cuatro acompañantes viejos…\n\nUna voz cansada implora"),
        ("cuatro acompañantes viejos… Una voz cansada implora", "cuatro acompañantes viejos…\n\nUna voz cansada implora"),
        ("murmura:—Hermanos,", "murmura: —Hermanos,"),
        ("alguno:—Hermano,", "alguno: —Hermano,"),
        ("alguno que amó los campos\n", "alguno que amó los campos,\n"),
    ]),
    ("Nada resta de ti", [
        ("¡¡Darnos", "¡Darnos"),
        ("de la suerte!!", "de la suerte!"),
    ]),
    ("La noche y mi dolor", [
        ("Soy invencible y grandes mis proesas.", "«Soy invencible y grandes mis proezas.»"),
        ("A éste no altera la ambición ni saña\nEl mar no inquieta el reposar de aquel.",
         "A este no altera la ambición ni saña,\nEl mar no inquieta el reposar de aquel."),
        ("talvez", "tal vez"),
    ]),
    ("Hamlet", [
        ("Allá vá", "Allá va"),
        ("sucunbe", "sucumbe"),
    ]),
]


# Stanza grouping rules for poems printed as a single block in Wikisource/Gutenberg
STANZA_REGROUP_BY_TITLE: dict[str, list[int] | int] = {
    "A Margarita Debayle": [8, 10, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 8],
    "A él": 4,                          # 7 quatrains = 28L
    "El mar de encinas": 4,             # 14 Sapphic strophes = 56L
    "Nada resta de ti": 4,              # 3 quatrains = 12L
    "Retrato («Mi infancia": 4,         # 9 quatrains = 36L
    "Anoche cuando dormía": [8, 8, 8, 4],
    "A un olmo seco": [4, 10, 13, 3],
    "Yo voy soñando caminos": [8, 4, 8, 4],
    "Mi caballero": 4,                  # 5 quatrains = 20L
    "Lo fatal": [4, 4, 5],              # 4+4+5 = 13L
    "La saeta": 4,                      # 4x4 quatrains = 16L
    "Arbolé, arbolé": [2, 26, 2],       # refrain + continuous central block + refrain
}


def _replace_straight_quotes(text: str) -> str:
    """Convert straight ASCII double quotes into balanced Spanish guillemets «…»."""
    if '"' not in text:
        return text
    out = []
    open_q = True
    for ch in text:
        if ch == '"':
            out.append("«" if open_q else "»")
            open_q = not open_q
        else:
            out.append(ch)
    return "".join(out)


def strip_pre1959_accents(text: str) -> str:
    """Remove all pre-1959 RAE accents rejected by validate_corpus.py and modernise 18th-c. tokens."""
    repls = [
        (r"\bá\b", "a"),
        (r"\bÁ\b", "A"),
        (r"\bó\b", "o"),
        (r"\bÓ\b", "O"),
        (r"\bú\b", "u"),
        (r"\bÚ\b", "U"),
        (r"\bfué\b", "fue"),
        (r"\bFué\b", "Fue"),
        (r"\bfuí\b", "fui"),
        (r"\bFuí\b", "Fui"),
        (r"\bvió\b", "vio"),
        (r"\bVió\b", "Vio"),
        (r"\bdió\b", "dio"),
        (r"\bDió\b", "Dio"),
        (r"\btí\b", "ti"),
        (r"\bTí\b", "Ti"),
        (r"\bfé\b", "fe"),
        (r"\bFé\b", "Fe"),
        (r"\bDiós\b", "Dios"),
        (r"\bpiés\b", "pies"),
        (r"\bpié\b", "pie"),
        (r"\bsón\b", "son"),
        (r"\bSón\b", "Son"),
        (r"\bvióse\b", "viose"),
        (r"\bVióse\b", "Viose"),
        (r"\bdíme\b", "dime"),
        (r"\bDíme\b", "Dime"),
        (r"\bhai\b", "hay"),
        (r"\bHai\b", "Hay"),
        (r"\bmui\b", "muy"),
        (r"\bMui\b", "Muy"),
    ]
    for pat, rep in repls:
        text = re.sub(pat, rep, text)
    return text


def format_sonnet_4_4_3_3(text: str) -> str:
    """Ensure every 14-line Spanish sonnet is cleanly divided into 4+4+3+3 quatrains and tercets."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) != 14:
        return text
    q1 = "\n".join(lines[0:4])
    q2 = "\n".join(lines[4:8])
    t1 = "\n".join(lines[8:11])
    t2 = "\n".join(lines[11:14])
    return f"{q1}\n\n{q2}\n\n{t1}\n\n{t2}"


def regroup_stanzas(text: str, spec: list[int] | int) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if isinstance(spec, int):
        if len(lines) % spec != 0:
            return text
        chunks = ["\n".join(lines[i : i + spec]) for i in range(0, len(lines), spec)]
        return "\n\n".join(chunks)
    if sum(spec) != len(lines):
        return text
    chunks = []
    pos = 0
    for sz in spec:
        chunks.append("\n".join(lines[pos : pos + sz]))
        pos += sz
    return "\n\n".join(chunks)


def polish_spanish_poem(title: str, style: str, raw_text: str) -> str:
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00ad", "").replace("\ufeff", "").replace("\u200b", "").replace("\u00a0", " ")
    text = text.replace("“", "«").replace("”", "»").replace("_", "")

    # Normalize spaced & multi-dot ellipses into typographic ellipsis '…'
    text = re.sub(r"(?:\.\s+){2,}\.?", "…", text)
    text = re.sub(r"\.{2,}", "…", text)
    text = re.sub(r"…\.", "…", text)
    text = re.sub(r"\.…", "…", text)
    text = re.sub(r"--+", "—", text)

    # Apply poem-specific critical patches first (matching on title substring)
    for key_sub, patch_list in SPECIFIC_TEXT_PATCHES:
        if key_sub in title:
            for old, new in patch_list:
                text = text.replace(old, new)

    # Convert remaining straight ASCII quotes into «…», straight apostrophes into ’, and remove 19th-c. stanza-continuation '»'
    text = _replace_straight_quotes(text)
    text = text.replace("'", "’")
    text = re.sub(r"(\n\n)»(?=[A-ZÁÉÍÓÚÑ¡¿])", r"\1", text)

    # Strip all pre-1959 accents & 18th-c. tokens
    text = strip_pre1959_accents(text)

    # Clean line-level whitespace & spacing around ¡ ¿ , ; . ! ?
    cleaned_lines = []
    for ln in text.split("\n"):
        s = ln.strip()
        if not s:
            cleaned_lines.append("")
            continue
        s = re.sub(r" {2,}", " ", s)
        s = re.sub(r"¡\s+", "¡", s)
        s = re.sub(r"¿\s+", "¿", s)
        s = re.sub(r"\s+([,;:.!?])", r"\1", s)
        s = re.sub(r"(?<!^)\s+…", "…", s)
        s = re.sub(r"…(?=[A-ZÁÉÍÓÚÑa-záéíóúñ¡¿])", "… ", s)
        cleaned_lines.append(s)

    text = "\n".join(cleaned_lines)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    # Apply explicit stanza regrouping for one-block poems
    for key_sub, spec in STANZA_REGROUP_BY_TITLE.items():
        if key_sub in title:
            text = regroup_stanzas(text, spec)

    # Enforce 4+4+3+3 stanzas on every Spanish soneto
    if style == "soneto":
        text = format_sonnet_4_4_3_3(text)

    return text
