#!/usr/bin/env python3
"""
Collated critical-edition texts from cached public-domain volumes (Carolina Michaëlis 1910,
Eugénio de Castro 1891/1894, Marquesa de Alorna 1844, Soror Violante do Céu 1733,
António Ferreira 1598/1771, Bocage 1791/1853, Nicolau Tolentino 1801, Maria Amália Vaz de Carvalho 1867,
Narcisa Amália 1872, Tobias Barreto 1881, Laurindo Rabelo 1876, Emílio de Menezes 1901,
Mário de Andrade 1922, Caetano da Costa Alegre 1916, Raul de Leoni 1922, Sousândrade 1857)
plus poem-by-poem philological repairs for every kept poem flagged in docs/audit-2026-12-22/review_pt.md.
"""

import re
from modernize_pt import format_sonnet_4433, regroup_uniform_stanzas

MICHAELIS_URL = "https://archive.org/download/cemmelhorespoesi00vascuoft/cemmelhorespoesi00vascuoft_djvu.txt"
HORAS_URL = "https://archive.org/download/horascas00cast/horascas00cast_djvu.txt"
SILVA_URL = "https://archive.org/download/sylvacast00cast/sylvacast00cast_djvu.txt"
ALORNA_URL = "https://archive.org/download/obraspoeticasde00alorgoog/obraspoeticasde00alorgoog_djvu.txt"
VIOLANTE_URL = "https://archive.org/download/parnasolusitano00conggoog/parnasolusitano00conggoog_djvu.txt"
FERREIRA_URL = "https://archive.org/download/bub_gb_PLsQAAAAIAAJ/bub_gb_PLsQAAAAIAAJ_djvu.txt"
BOCAGE_IA_URL = "https://archive.org/download/poesias00bocagoog/poesias00bocagoog_djvu.txt"
MARIA_AMALIA_URL = "https://archive.org/download/umaprimaveradem00carvgoog/umaprimaveradem00carvgoog_djvu.txt"
NEBULOSAS_URL = "https://archive.org/download/Nebulosas/Nebulosas_djvu.txt"
TOBIAS_URL = "https://archive.org/download/diasenoitespubli00barr/diasenoitespubli00barr_djvu.txt"
MORAES_URL = "https://archive.org/download/poetasbrasileir00moragoog/poetasbrasileir00moragoog_djvu.txt"

# Dict mapping key -> (verbatim collated text, canonical source URL)
CURATED_TEXTS: dict[str, tuple[str, str]] = {
    # -------------------------------------------------------------------------
    # RENAISSANCE & MANNERISM (collated from Carolina Michaëlis 1910 & 1771 ed.)
    # -------------------------------------------------------------------------
    "gv_abel_pastor": (
        """Adorai, montanhas,
O Deus das alturas!
Também as verduras!

Adorai, desertos
E serras floridas,
O Deus dos secretos,
O Senhor das vidas!
Ribeiras crescidas,
Louvai nas alturas
Deus das criaturas!

Louvai, arvoredos
De fruto prezado!
Digam os penedos:
Deus seja louvado!
E louve meu gado
Nestas verduras
O Deus das alturas!""",
        MICHAELIS_URL,
    ),
    "gv_um_amigo": (
        """Um amigo que eu havia
Maçãs d’ouro m’envia,
Garrido amor!

Um amigo que eu amava
Maçãs d’ouro me manda,
Garrido amor!

Maçãs d’ouro m’envia:
A melhor era partida,
Garrido amor!

Maçãs d’ouro me manda:
A melhor era quebrada,
Garrido amor!""",
        "https://www.gutenberg.org/ebooks/28399",
    ),
    "gv_ja_nao_quer": (
        """Já não quer minha senhora
Que lhe fale em apartado.
Ó que mal tão alongado!

Minha senhora me disse
Que me quer falar um dia;
Agora, por meu pecado,
Disse-me que não podia.
Ó que mal tão alongado!

Minha senhora me disse
Que me queria falar;
Agora, por meu pecado,
Não me quer ver nem olhar.
Ó que mal tão alongado!

Agora, por meu pecado,
Disse-me que não podia;
Ir-me-ei triste pelo mundo
Onde me levar a dita.
Ó que mal tão alongado!""",
        "https://www.gutenberg.org/ebooks/28399",
    ),
    "br_pela_ribeira": (
        """Pela ribeira de um rio
Que leva as águas ao mar
Vai o triste de Avalor;
Não sabe se há de tornar.
As águas levam seu bem!
Ele… leva o seu pesar.

Só vai e sem companhia,
Que os seus fora ele deixar;
Que quem não leva descanso,
Descansa em só caminhar.

Descontra onde ia a barca
Se ia o sol abaixar;
Indo-se abaixando o sol,
Escurecia-se o ar;
Tudo se fazia triste
Quanto havia de ficar.

Da barca levantam remos
E ao som do remar
Começaram os remeiros
Dos bancos este cantar:
«Que frias eram as águas!
Quem as haverá de passar?»

Dos outros bancos respondem:
«Quem as haverá de passar,
Senão quem a vontade pôs
Onde a não pode tirar?»

Trá-la barca lhe vão olhos
Quanto o dia dá lugar.
Não durou muito, que o bem
Não pode muito durar.

Vendo o sol posto contr’ele,
Soltou os olhos ao chorar;
Soltou rédeas ao cavalo
Da beira do rio andar.

A noite era calada
Para mais o magoar,
Que ao compasso dos remos
Era o seu suspirar.
Querer contar suas mágoas
Seria areias contar!""",
        MICHAELIS_URL,
    ),
    "cf_olhos_quis": (
        """Não sei para que vos quero,
Pois me d’olhos não servis,
Olhos a que tanto quis!

Para ver me fostes dados,
E vós a chorar vos destes!
E se eu tenho cuidados,
Meus olhos, vós mos fizestes.
Dês que neles me pusestes,
Do descanso me fugis,
Olhos a que tanto quis!

Meus olhos, por muitas vias
Usais comigo cruezas;
Tomais as minhas tristezas
Para vossas alegrias.
Entram noites, entram dias,
Olhos, nunca me dormis,
Olhos a que tanto quis!

Quando vós primeiro vistes,
Que não me era bom sabíeis;
Mas, por gozar do que víeis,
Em meu dano consentistes.
O que então me encobristes,
Agora mo descobris,
Olhos a que tanto quis!

Ando-vos a vós buscando
Cousas que vos deem prazer;
E vós, quanto podeis ver,
Tristezas me andais tornando.
Agora vou-vos cantando,
Vós a mim chorando me is,
Olhos a que tanto quis!""",
        MICHAELIS_URL,
    ),
    "cf_como_dormirao": (
        """Como dormirão meus olhos?
Não sei como dormirão,
Pois que vela o coração.

Toda esta noite passada,
Que eu passei em sentir,
Nunca a eu pude dormir,
De ser muito acordada.
Dos meus olhos foi velada;
Mas como não velarão,
Pois que vela o coração?

As horas dela cuidei
Dormi-las; foram choradas;
Pois tão bem as empreguei,
Dou-as por bem empregadas.
Todas as noites passadas
Neste pensamento vão,
Pois que vela o coração!

Pássaros, que namorados
Pareceis no que cantais,
Não ameis, que, se amais,
De vós sereis desamados.
Em meus olhos agravados
Vereis se tenho razão,
Pois que vela o coração.""",
        MICHAELIS_URL,
    ),
    "dfp_se_alguem_deseja": (
        """Se alguém deseja prazer,
Viva só em no esperar,
Que todo o mais há de achar
Maneira de o perder!

Diga-me: quem alcançou
Bem algum que desejasse,
Se nunca tanto folgou
Que disso se contentasse?

E pois se acaba o prazer
Que se espera, em se alcançar,
Quem esperar de o ter,
Não ouse de o tomar!""",
        MICHAELIS_URL,
    ),
    "sm_dialogo_mocas": (
        """Naquela serra quero ir a morar;
Quem me bem quiser, lá me irá buscar.

Nestes povoados
Tudo são requestas.
Deixai-me os cuidados,
Que eu vos deixo as festas!
Daquelas florestas
Verei longe o mar:
Pôr-me-ei a cuidar.

Sombras e águas frias,
Cantar de aves, bem!
Quando as tardes vêm,
Por cá bradarias!
Vês que pressa os dias
Levam sem cansar!
Nunca hão de voltar!

Não julgue ninguém
Nunca outrem por si!
Mais dum bem que vi,
A vida não tem.
Não deixa este bem
(Onde se ele achar)
Mais que desejar!

Deixa as vaidades!
Que da mão à boca
O sabor se troca;
Trocam-se as vontades.
São essas saudades
Armadas no ar;
Não podem durar.

Naquela espessura
Me hei de ir esconder.
Venha o que vier,
Achar-me-ei segura.
Se tal bem não dura,
Ao seu passar
Tudo há de acabar!""",
        MICHAELIS_URL,
    ),
    "sm_o_sol_e_grande": (
        """O sol é grande, caem co’a calma as aves
Do tempo em tal sazão, que sói ser fria;
Esta água que d’alto cai acordar-me-ia
Do sono não, mas de cuidados graves.

Ó cousas, todas vãs, todas mudaves,
Qual é o coração que em vós confia?
Passando um dia vai, passa outro dia,
Incertos todos mais que ao vento as naves!

Eu vi já por aqui sombras e flores,
Vi águas e vi fontes e vi verdura,
As aves vi cantar todas d’amores.

Mudo e seco é já tudo e de mistura!
Também fazendo-m’eu fui d’outras cores:
E tudo o mais renova, isto é sem cura!""",
        MICHAELIS_URL,
    ),
    "sm_comigo_me_desavim": (
        """Comigo me desavim,
Sou posto em todo perigo;
Não posso viver comigo,
Nem posso fugir de mim.

Com dor, da gente fugia,
Antes que esta assim crescesse;
Agora já fugiria
De mim, se de mim pudesse.
Que meio espero ou que fim
Do vão trabalho que sigo,
Pois que trago a mim comigo,
Tamanho imigo de mim?""",
        MICHAELIS_URL,
    ),
    "sm_entre_temor": (
        """Entre temor e desejo,
Vã esperança e vã dor,
Entre amor e desamor,
Meu triste coração vejo.

Nestes extremos cativo
Ando sem fazer mudança,
E já vivi d’esperança,
E agora de choro vivo.

Contra mim mesmo pelejo:
Vem duma dor outra dor,
E dum desejo maior
Nasce outro maior desejo.""",
        "https://pt.wikisource.org/wiki/Antre_temor_e_desejo",
    ),
    "sm_saudade_minha": (
        """Saudade minha,
Quando vos veria?

Por terra já assim
Tudo, em tal mudança!
Que faz ainda aqui
Minha esperança?
A minha lembrança?
A minha porfia,
Que mais aporfia?

Que faz um desejo
Tão desenganado?
Que faz o sobejo
Deste meu cuidado,
Comigo apartado
Quando anoitecia,
Quando amanhecia?

Saudade e suspeitas
A torto e a direito!
Não sereis desfeitas
Quando eu for desfeito!
Inda frio o peito,
Inda a língua fria,
Por vós bradaria.""",
        MICHAELIS_URL,
    ),
    "dmp_perfeicao": (
        """A perfeição, a graça, o suave jeito,
A primavera cheia de frescura
Que sempre em vós floresce, a quem Ventura
E a Razão entregaram este peito;

Aquele cristalino e puro aspeito
Que em si compreende toda a formosura;
O resplendor dos olhos e a brandura
De que Amor a ninguém quis ter respeito:

Se isto, que em vós se vê, ver desejais
Como digno de ser visto somente,
Por mais que vós de amor vos isentais,

Traduzido o vereis tão fielmente
No meio deste peito onde estais,
Que, vendo-vos, sintais o que ele sente.""",
        MICHAELIS_URL,
    ),
    "fsm_rio_leca": (
        """Ó rio de Leça,
Como corres manso!
Se eu tiver descanso,
Em ti se começa!

Sempre sossegados
Vão teus movimentos;
Não te alteram ventos,
Nem tempos mudados.

Corres por areias
E bosques sombrios;
Não te turvam rios
Nem fontes alheias.

Nasces de um penedo
Tosco e descomposto;
A ti mostra o rosto
A manhã mui ledo.

Olmos abraçados
Tenhas sempre de hera;
Sempre a Primavera
Alegre teus prados!

Logrem teus salgueiros
Mil tempos serenos!
Nunca sejam menos
Os teus amieiros!

Por ti cantam aves,
Sem temerem quedas,
Mil cantigas ledas
E versos suaves.

Ó rio de Leça,
Frutos em janeiro
Nascerão primeiro
Que de ti me esqueça!

Primeiro em agosto
Nevará com calma
Que o tempo desta alma
Aparte teu rosto!

Algum tempo manso
Deus o ordene a mim,
Em que torne a ti
Com algum descanso!""",
        MICHAELIS_URL,
    ),
    "af_aos_bons_engenhos": (
        """A vós só canto, espritos bem-nascidos,
A vós e às Musas ofereço a lira;
Ao Amor meus ais e meus gemidos,
Compostos do seu fogo e da sua ira.

Em vossos peitos sãos, limpos ouvidos
Caiam meus versos quais me Febo inspira!
Eu desta glória só fico contente:
Que a minha terra amei e a minha gente!""",
        MICHAELIS_URL,
    ),
    "af_aquelle_claro_sol": (
        """Aquele claro sol que me mostrava
O caminho do céu mais chão, mais certo,
E com seu novo raio ao longe e ao perto
Toda a sombra mortal m’afugentava,

Deixou a prisão triste em que cá estava:
Eu fiquei cego e só, com passo incerto,
Perdido peregrino no deserto
A que faltou a guia que o levava.

Assim co’o esprito triste, o juízo escuro,
Suas santas pisadas vou buscando
Por vales e por campos e por montes.

Em toda a parte a vejo e a figuro:
Ela me toma a mão e vai guiando,
E meus olhos a seguem, feitos fontes.""",
        MICHAELIS_URL,
    ),
    "af_cabelos_ouro": (
        """Ó cabelos d’Amor rico tesouro,
De que s’arma, guerreia, vence e mata,
Cabelos com que Amor os que vence ata,
E triunfando vai com palma e louro;

Ó cabelos com que seu arco d’ouro
O Amor encordoa e desbarata
Quanto acha diante, e se o vento os desata
Dá nova vida ao mundo, e eu arço e mouro:

Cabelos em que Amor nasceu e se cria,
De que mil redes tece, laços mil,
E almas mil em cada laço prende;

Cabelos que o ouro fazem baixo e vil,
Com que inda o sol mais clara luz daria,
De cada um de vós minh’alma pende.""",
        FERREIRA_URL,
    ),
    "pac_nao_podem_dormir": (
        """Não podem dormir meus olhos,
Não podem dormir.

Se o sentido e fantasia
Convosco estão noite e dia,
Os olhos sem alegria
Como poderão dormir?

Ou vos veja ou vos não veja,
Sempre o amor ver-vos deseja;
E o esprito, co’a dor sobeja,
Não deixa os olhos dormir.

A vida vai-se acabando,
De tristeza a alma cansando;
Eles, sem vos ver, chorando,
Assim mal podem dormir.""",
        MICHAELIS_URL,
    ),
    "pac_endechas": (
        """Vai-se a vida e foge,
Voa o dia e hora;
Quanto via inda hoje,
Que não vejo agora!

Da manhã à tarde
Quanto traz o dia!
O sol já não arde
Qu’inda agora ardia.

Um contentamento
Com que m’enganei,
Foi-se como vento:
Quando o alcançarei?

Não há mal que canse,
Não há bem que dure,
Nada que descanse,
Nada que segure.

Leves fundamentos
Têm leves mudanças;
Vão-se após os ventos
As vãs esperanças.

O prazer é leve,
Mais que o vento corre;
E após bem tão breve
Toda a vida morre.""",
        MICHAELIS_URL,
    ),
    "db_horas_breves": (
        """Horas breves de meu contentamento,
Nunca me pareceu, quando vos tinha,
Que vos visse tornadas tão asinha
Em tão compridos dias de tormento.

Aquelas torres que fundei no vento,
O vento mas levou, que as sostinha;
Do mal que me ficou a culpa é minha,
Pois sobre cousas vãs fiz fundamento.

Amor com brandas mostras aparece,
Tudo possível faz, tudo assegura,
Mas logo no melhor desaparece.

Ó cegueira tamanha! ó desventura!
Por um pequeno bem que desfalece
Aventurar um bem que sempre dura!""",
        MICHAELIS_URL,
    ),
    "db_ja_do_mondego": (
        """Já do Mondego as águas aparecem
A meus olhos — não meus, antes alheios,
Que d’outras diferentes vindo cheios,
Na sua branda vista inda mais crescem.

Parece que também forçadas descem,
Segundo se detêm em seus rodeios.
Triste! por quantos modos, quantos meios
As minhas saudades me entristecem!

Vida de tantos males salteada,
Amor a põe em termos que duvida
De poder ver o fim desta jornada.

Antes se dá de todo por perdida,
Vendo que não vai d’alma acompanhada,
Que se deixou ficar onde tem vida.""",
        MICHAELIS_URL,
    ),
    "cam_um_mover_dolhos": (
        """Um mover d’olhos, brando e piedoso,
Sem ver de quê; um riso brando e honesto,
Quase forçado; um doce e humilde gesto,
De qualquer alegria duvidoso;

Um despejo quieto e vergonhoso;
Um repouso gravíssimo e modesto;
Uma pura bondade, manifesto
Indício da alma, limpo e gracioso;

Um encolhido ousar; uma brandura;
Um medo sem ter culpa; um ar sereno;
Um longo e obediente sofrimento:

Esta foi a celeste formosura
Da minha Circe, e o mágico veneno
Que pôde transformar meu pensamento.""",
        MICHAELIS_URL,
    ),
    "cam_esta_o_lascivo": (
        """Está o lascivo e doce passarinho
Com o biquinho as penas ordenando,
O verso sem medida, alegre e brando,
Despedindo no rústico raminho.

O cruel caçador, que do caminho
Se vem calado e manso desviando,
Com pronta vista a seta endireitando,
Lhe dá no estígio lago eterno ninho.

Dest’arte o coração que livre andava
(Posto que já de longe destinado),
Onde menos temia foi ferido.

Porque o frecheiro cego me esperava,
Para que me tomasse descuidado,
Em vossos claros olhos escondido.""",
        MICHAELIS_URL,
    ),
    "frl_formoso_tejo": (
        """Formoso Tejo meu, quão diferente
Te vejo e vi, me vês agora e viste:
Turvo te vejo a ti, tu a mim triste,
Claro te vi eu já, tu a mim contente.

A ti foi-te trocando a grossa enchente
A quem teu largo campo não resiste;
A mim trocou-me a vista em que consiste
O meu viver contente ou descontente!

Já que somos no mal participantes,
Sejamo-lo no bem. Oh quem me dera
Que fôssemos em tudo semelhantes!

Lá virá então a fresca primavera:
Tu tornarás a ser quem eras dantes,
Eu não sei se serei quem dantes era.""",
        MICHAELIS_URL,
    ),
    "frl_descalca_fonte": (
        """Descalça vai para a fonte
Leonor pela verdura;
Vai formosa, e não segura.

A talha leva pedrada,
Pucarinho de feição,
Saia de cor de limão,
Beatilha soqueixada.
Cantando de madrugada,
Pisa as flores na verdura:
Vai formosa, e não segura.

Leva na mão a rodilha,
Feita da sua toalha;
Com uma sustenta a talha,
Ergue com outra a fraldilha.
Mostra os pés por maravilha,
Que a neve deixam escura:
Vai formosa, e não segura.

As flores por onde passa,
Se o pé lhe acerta de pôr,
Ficam de inveja sem cor
E de vergonha com graça.
Qualquer pegada que faça
Faz florescer a verdura:
Vai formosa, e não segura.

Não na ver o sol lhe val
Por não ter novo inimigo;
Mas ela corre perigo
Se na fonte se vê tal.
Descuidada deste mal,
Se vai ver na fonte pura:
Vai formosa, e não segura!""",
        MICHAELIS_URL,
    ),
    # -------------------------------------------------------------------------
    # BAROQUE & ARCADISM
    # -------------------------------------------------------------------------
    "fmm_apologo_morte": (
        """Vi eu um dia a Morte andar folgando
Por um campo de vivos que a não viam;
Os velhos, sem saber o que faziam,
A cada passo nela iam topando.

Na mocidade os moços confiando,
Ignorantes da morte, a não temiam:
Todos cegos, nenhuns se lhe desviam;
Ela a todos com o dedo os vai contando.

Então quis disparar, e os olhos cerra;
Tirou, e errou. Eu, vendo seus empregos
Tão sem ordem, bradei: «Tem-te, homicida!»

Voltou-se e respondeu: «Tal vai de guerra:
Se vós todos andais comigo cegos,
Que esperais que convosco ande advertida?»""",
        MICHAELIS_URL,
    ),
    "fmm_prisao": (
        """Casinha desprezível, mal forrada;
Furna lá dentro mais que inferno escura;
Fresta pequena, grade bem segura;
Porta só para entrar, logo fechada;

Cama que é potro; mesa destroncada;
Pulga que por picar faz matadura;
Cão só para agourar; rato que fura;
Candeia nem co’os dedos atiçada;

Grilhão que vos assusta eternamente;
Negro boçal, e mais boçal ratinho,
Que mais vos leva que vos traz da praça;

Sem amor, sem amigo, sem parente;
Quem mais se dói de vós diz: «Coitadinho!»
Tal vida levo. — Santa prol me faça!""",
        MICHAELIS_URL,
    ),
    "fcl_que_devo": (
        """Que devo ao monte e ao campo que floresce,
Se para todos suas flores cria?
Que devo a me dar água a fonte fria,
Se para todos da alta serra desce?

O sol, que para todos amanhece,
Pouco lhe devo que me faça dia;
Se para todos sai, cheia ou vazia,
Que devo à lua quando míngua ou cresce?

Divina Lises: campo em formosura,
Em graça fonte, monte em mor alteza,
Sol em beleza, e em mudanças lua:

Não faças tão comum essa luz pura,
Essa graça, essa flor, essa beleza,
Que eu fujo por comum, sigo por tua.""",
        MICHAELIS_URL,
    ),
    "svc_aqui_jaz": (
        """Aqui jaz o exemplar da formosura,
A esfera superior do entendimento,
Que se atreveu às partes de um portento
A sacrílega mão da Parca dura.

Aqui jaz uma luz que, estando escura,
Te mostra por motivo de escarmento
Que o grande do maior merecimento
Cabe enfim na mais breve sepultura.

Mas, porque se termine o duvidoso,
Aqui jaz, ó confuso caminhante,
Dos Castros um luzeiro portentoso:

Que, por nascer com luz mais rutilante
No melhor Oriente Sol formoso,
Neste Ocidente jaz Lua minguante.""",
        VIOLANTE_URL,
    ),
    "svc_o_tu_que_com_enganos": (
        """Ó tu, que com enganos divertida
Vives do que hás de ser tão descuidada,
Aprende aqui lições de escarmentada,
Ostentarás ações de prevenida.

Considera que, em terra convertida,
Jaz aqui a beleza mais louvada,
E que tudo o da vida é pó, é nada,
E que menos que nada a tua vida.

Considera que a morte rigorosa
Não respeita beleza nem juízo,
E que, sendo tão certa, é duvidosa:

Admite deste túmulo o aviso,
E vive do teu fim mais cuidadosa,
Pois sabes que o teu fim é tão preciso.""",
        VIOLANTE_URL,
    ),
    "cg_cantata_dido": (
        """Já no roxo oriente branqueando
As prenhes velas da troiana frota
Entre as vagas azuis do mar dourado
Sobre as asas dos ventos se escondiam.
A misérrima Dido
Pelos paços reais vaga ululando,
Co’os turvos olhos inda em vão procura
O fugitivo Eneias.
Só ermas ruas, só desertas praças
A recente Cartago lhe apresenta;
Com medonho fragor na praia nua
Fremem de noite as solitárias ondas,
E nas douradas grimpas
Das cúpulas soberbas
Piam noturnas agoureiras aves.
Do marmóreo sepulcro
Atónita imagina
Que mil vezes ouvia as frias cinzas
Do defunto Siqueu com débeis vozes
Suspirando chamar: «Elisa! Elisa!»

D’Orco aos tremendos Numes
Sacrifícios prepara;
Mas viu esmorecida
Em torno dos turícremos altares
Negra escuma ferver nas ricas taças,
E o derramado vinho
Em pélagos de sangue converter-se.
Frenética delira;
Pálido o rosto lindo,
A madeixa subtil desentrançada,
Já com trémulo pé entra sem tino
No ditoso aposento
Onde do infido amante
Ouviu enternecida
Magoados suspiros, brandas queixas.
Ali as cruéis Parcas lhe mostraram
As ilíacas roupas, que pendentes
Do tálamo dourado descobriam
O lustroso pavês, a teucra espada.
Com a convulsa mão súbito arranca
A lâmina fulgente da bainha,
E sobre o duro ferro penetrante
Arroja o tenro, cristalino peito;
E em borbotões de espuma murmurando
O quente sangue da ferida salta;
De roxas espadanas rociadas
Tremem da sala as dóricas colunas.

Três vezes tenta erguer-se,
Três vezes desmaiada sobre o leito
O corpo revolvendo, ao céu levanta
Os macerados olhos.
Depois, atenta na lustrosa malha
Do profano pavês, estas palavras,
Em solução desfeita, diz chorando:
«Doces despojos,
Tão bem logrados
Dos olhos meus,
Enquanto os Fados,
Enquanto Deus
O consentiam,
Da triste Dido
A alma aceitai,
Destes cuidados
Me libertai!
Dido infelice
Assaz viveu;
Erguida os muros
Da sua Cartago
Agora deixa;
Agora a sombra
Já desce ao lago
De onde se queixa
O meu Siqueu.»""",
        MICHAELIS_URL,
    ),
    "nt_toucados_altos": (
        """Chaves na mão, melena desgrenhada,
Batendo o pé na casa, a mãe ordena
Que o furtado colchão, fofo e de pena,
A filha o ponha ali, ou a criada.

A filha, moça esbelta e aperaltada,
Lhe diz co’a doce voz que o ar serena:
«Sumiu-se-lhe um colchão: é forte pena!
Olhe não fique a casa arruinada!»

«Tu respondes-me assim? Tu zombas disto?
Tu cuidas que, por ter pai embarcado,
Já a mãe não tem mãos?» E, dizendo isto,

Arremete-lhe à cara e ao penteado;
Eis senão quando — caso nunca visto! —
Sai-lhe o colchão de dentro do toucado!""",
        MICHAELIS_URL,
    ),
    "nt_cavalo_margem": (
        """Vai, mísero cavalo lazarento,
Pastar longas campinas livremente!
Não percas tempo enquanto to consente
De magros cães faminto ajuntamento!

Esta sela, teu único ornamento,
Para sinal de minha dor veemente,
De torto prego ficará pendente —
Despojo inútil do inconstante vento.

Morre em paz! que em havendo algum dinheiro
Hei de mandar, em honra de teu nome,
Abrir em negra pedra este letreiro:

«Aqui piedoso entulho os ossos come
Do mais fiel, mais rápido sendeiro,
Que fora eterno… a não morrer de fome.»""",
        MICHAELIS_URL,
    ),
    "nt_olhos_meus": (
        """Olhos meus, cansados olhos,
O vosso ofício é chorar.

Nas Caldas, nas tristes Caldas
Alegria vim buscar;
Quis de noite ver o sol,
Quis achar fogo no mar.
Olhos meus, cansados olhos,
O vosso ofício é chorar.

Que importa mudar de terra
E baldados passos dar,
Se a toda a parte a que os volto
Vai comigo o meu pesar?
Olhos meus, cansados olhos,
O vosso ofício é chorar.

Vejo pálidos doentes
Pela Copa passear,
Oiço de antigas moléstias
Tristes efeitos contar.
Olhos meus, cansados olhos,
O vosso ofício é chorar.

Vejo nas férvidas águas
Mirrados corpos banhar,
E debalde aos surdos céus
Convulsos braços alçar.
Olhos meus, cansados olhos,
O vosso ofício é chorar.

Fartai-vos, pois, olhos meus,
De lágrimas derramar;
Vós nascestes para tristes,
E escolhestes o lugar.
Olhos meus, cansados olhos,
O vosso ofício é chorar.""",
        "https://www.gutenberg.org/ebooks/16385",
    ),
    "alorna_fresca_relva": (
        """Deitei-me sobre a fresca relva um dia,
E, dando a um sono leve alguns instantes,
Co’os prazeres sonhei que lá distantes
Debuxava a estragada fantasia.

Saturno vagaroso me trazia
Um diadema de lúcidos diamantes,
Enramado de mirtos odorantes,
O qual Cípria na fronte me cingia.

A Fortuna risonha se mostrava;
Mas, no disco da roda vacilando,
Voltando-a, me levou quanto eu sonhava.

Já Délio para os mares ia olhando,
E Bóreas, que raivoso murmurava,
Me acordou, como dantes, suspirando.""",
        ALORNA_URL,
    ),
    "alorna_que_me_falta": (
        """Que me falta? A vida me sobeja;
Obséquios da Fortuna não espero;
Nem riquezas, nem gostos eu já quero,
Nem quanto pelo mundo se deseja.

Vive o homem feliz, não tenho inveja;
Se desgraçado, não me desespero,
E, em quanto neste mundo considero,
Sempre indiferente estou, seja ou não seja.

De glórias e paixões o peito isento,
Não sinto nem prazer, nem pena intensa,
Que mais tarde ou mais cedo as leva o vento.

Nem disto quero outra recompensa
Que o conservar-me o Céu o pobre alento,
Pois com ele conservo esta indiferença.""",
        ALORNA_URL,
    ),
    "alorna_fresca_manha": (
        """Vai a fresca manhã alvorecendo,
Vão nos bosques as aves acordando,
Vai-se o Sol mansamente levantando,
E o mundo à vista dele renascendo.

Veio a noite os objetos desfazendo,
E nas sombras foi todos sepultando;
Eu desperta, o meu fado lamentando,
Fui co’a ausência da luz esmorecendo.

Neste espaço, em que dorme a natureza,
Por que vigio assim tão cruelmente?
Por que me abafa o peso da tristeza?

Ah! que as mágoas que sofre o descontente,
As mais delas, são falta de firmeza:
Torna a alentar-me, ó Sol resplandecente!""",
        ALORNA_URL,
    ),
    "alorna_fantasia": (
        """Da minha alma ditosa faculdade,
Meu tesouro, adorada Fantasia!
Que, animada das graças da alegria,
Tiras da mão as armas à saudade:

És tu quem de meus danos tem piedade;
Tu me pagas de noite o horror do dia;
Tu me levas a ver Sintra sombria,
Dando-me em sonhos doce liberdade.

Igualmente me entregas à ventura,
Ou quando da harmonia a lira empregas,
Ou quando os pincéis roubas à Pintura;

Mas só de todo os males meus sossegas
Mostrando-me a lindíssima figura
Com que de amor meus ternos olhos cegas.""",
        ALORNA_URL,
    ),
    "alorna_saudade": (
        """Altas serras, que a vista frouxa alcança,
Onde o Caos antigo inda hoje mora,
Nunca o tempo co’a esponja apagadora
Lavará da minh’alma a lembrança.

Nenhuns traços alegres da esperança!
Nenhuns sítios que afague a mão cultora!
Tudo da vida a luz ativa ignora,
Tudo na morte tácito descansa!

As palavras expiram-me na boca;
Quer desatar-me quase da existência
Um etéreo ambiente que sufoca:

Tal da saudade a aspérrima violência
Uma Tempe ditosa em horror troca,
De tais cores a tinge a triste ausência.""",
        ALORNA_URL,
    ),
    "bocage_meu_ser_evaporei": (
        """Meu ser evaporei na lida insana
Do tropel de paixões, que me arrastava.
Ah! cego eu cria, ah! mísero eu sonhava
Em mim quase imortal a essência humana!

De que inúmeros sóis a mente ufana
Existência falaz me não dourava!
Mas eis sucumbe Natureza escrava
Ao mal que a vida em sua origem dana.

Prazeres, sócios meus e meus tiranos!
Esta alma, que sedenta em si não coube,
No abismo vos sumiu dos desenganos.

Deus, ó Deus!… Quando a morte à luz me roube,
Ganhe um momento o que perderam anos,
Saiba morrer o que viver não soube!""",
        MICHAELIS_URL,
    ),
    "bocage_camoes": (
        """Camões, grande Camões, quão semelhante
Acho teu fado ao meu, quando os cotejo!
Igual causa nos fez, perdendo o Tejo,
Arrostar co’o sacrílego gigante:

Como tu, junto ao Ganges sussurrante,
Da penúria cruel no horror me vejo;
Como tu, gostos vãos, que em vão desejo,
Também carpindo estou, saudoso amante.

Ludíbrio, como tu, da sorte dura,
Meu fim demando ao Céu, pela certeza
De que só terei paz na sepultura.

Modelo meu tu és… Mas, ó tristeza!…
Se te imito nos trances da ventura,
Não te imito nos dons da Natureza!""",
        MICHAELIS_URL,
    ),
    "bocage_importuna_razao": (
        """Importuna Razão, não me persigas;
Cesse a ríspida voz que em vão murmura,
Se a lei de Amor, se a força da ternura
Nem domas, nem contrastas, nem mitigas:

Se acusas os mortais e os não abrigas,
Se, conhecendo o mal, não dás a cura,
Deixa-me apreciar minha loucura;
Importuna Razão, não me persigas.

É teu fim, teu projeto encher de pejo
Esta alma, frágil vítima daquela
Que, injusta e vária, noutros laços vejo:

Queres que fuja de Marília bela,
Que a maldiga, a desdenhe; e o meu desejo
É carpir, delirar, morrer por ela.""",
        BOCAGE_IA_URL,
    ),
    "bocage_constancia_sabio": (
        """Em sórdida masmorra aferrolhado,
De cadeias aspérrimas cingido,
Por ferozes contrários perseguido,
Por línguas impostoras criminado;

Os membros quase nus, o aspeto honrado
Por vil boca e vil mão roto e cuspido,
Sem ver um só mortal compadecido
De seu funesto, rigoroso estado;

O penetrante e bárbaro instrumento
De atroz, violenta, inevitável morte
Olhando já na mão do algoz cruento:

Inda assim não maldiz a iníqua sorte,
Inda assim tem prazer, sossego, alento
O sábio verdadeiro, o justo, o forte.""",
        MICHAELIS_URL,
    ),
    "bocage_retrato_proprio": (
        """Magro, de olhos azuis, carão moreno,
Bem servido de pés, meão na altura,
Triste de facha, o mesmo de figura,
Nariz alto no meio, e não pequeno;

Incapaz de assistir num só terreno,
Mais propenso ao furor do que à ternura,
Bebendo em níveas mãos por taça escura
De zelos infernais letal veneno;

Devoto incensador de mil deidades
(Digo, de moças mil) num só momento,
E somente no altar amando os frades:

Eis Bocage, em quem luz algum talento;
Saíram dele mesmo estas verdades
Num dia em que se achou mais pachorrento.""",
        MICHAELIS_URL,
    ),
    "bocage_ode_anacreontica": (
        """Em torno d’áurea colmeia
Amor adejava um dia;
E, a mãozinha introduzindo,
Húmidos favos colhia.

Abelha, mais forte que eu,
Porque de Amor não tem medo,
Eis do guloso menino
Castiga o furto num dedo.

Chupando o tenro dedinho,
Entra Cupido a chorar;
E, ao colo da mãe voando,
Do inseto se vai queixar.

Vénus carinhosa e bela
Diz, amimando-o no peito:
«Desculpa o que te fizeram,
Recordando o que tens feito.

O ténue ferrão da abelha
Dói menos que teus farpões;
O que ela te fez no dedo
Fazes tu nos corações.»""",
        MICHAELIS_URL,
    ),
    # -------------------------------------------------------------------------
    # ROMANTICISM (Laurindo Rabelo, Sousândrade, Tobias Barreto, Narcisa Amália)
    # -------------------------------------------------------------------------
    "laurindo_adeus_ao_mundo": (
        """Já sinto da geada dos sepulcros
O pavoroso frio enregelar-me…
A campa vejo aberta, e lá do fundo
Um esqueleto em pé vejo a acenar-me…

Entremos. Deve haver nestes lugares
Mudança grave na mundana sorte;
Quem sempre a morte achou no lar da vida,
Deve a vida encontrar no lar da morte.

Vamos. Adeus, ó mãe, irmãos e amigos!
Adeus, terra, adeus, mares, adeus, céus!…
Adeus, que vou viagem de finados…
Adeus… adeus… adeus!

Adeus, ó sol, que amigo iluminaste
Meu pobre berço com os raios teus…
Ilumina-me agora a sepultura: —
Adeus, meu sol, adeus!

Florezinhas, que quando era menino
Tanto servistes aos brinquedos meus,
Vegetai, vegetai-me sobre a campa: —
Adeus, flores, adeus!

Vós, cujo canto tanto me encantava,
Da madrugada alígeros Orfeus,
Uma nênia cantai-me ao pôr da tarde: —
Passarinhos, adeus!

Vamos. Adeus, ó mãe, irmãos e amigos!
Adeus, terra, adeus, mares, adeus, céus!…
Adeus, que vou viagem de finados!…
Adeus!… adeus!… adeus!""",
        MORAES_URL,
    ),
    "sousandrade_desesperanca": (
        """Ó tarde dos meus dias!
Ó noite da minha alma!…
A vida era tão calma
Aqui na solidão!
Ó rio, que corrias,
Tuas águas vão secar…
À flor no seu murchar,
Que importa a viração?

Ó sol da minha infância,
Que valem-me os teus raios?
A lua em seus desmaios
Um túmulo embranquece.
E tu, que na distância
Me deste a vida e a dor…
Eu sinto a esp’rança, o amor,
Meu peito não aquece.

E eu que sonhei tanto!
E eu que tanto via,
No longe d’algum dia,
A vida aparecer…
No rio do meu pranto,
Meus anos vão passando:
Assento-me, esperando
O meu triste morrer.

Assim, rápidas flores,
Donzelas da manhã,
Sem terdes amanhã,
Nas límpidas capelas,
Passais; vão-se os amores,
E o hino da beleza:
Nem deu-me a natureza
Um dia assim como elas.

Divago os olhos lentos
Do plano ao monte, aos céus:
Eu lá vejo um só Deus,
Em Deus somente o amor;
Aqui… levam-me os ventos…
Eu nada tenho… sorte!
No cume eu vejo a morte,
Nos vales morta a flor.""",
        "https://pt.wikisource.org/wiki/Harpas_Selvagens",
    ),
    "sousandrade_um_dia": (
        """Nasce a menina, e suspensa
Como um fruto matinal
Dorme nos seios da mãe,
Bela serpente do mal.

Já desperta no outro dia,
Branca rosa abrindo amor,
Se cobre de pejo e graças,
Como os mistérios da flor.

E foi virgem só num dia,
E no outro dia é donzela,
Esposa e mãe já mais tarde,
Também cria a prole bela.

Quando não foi prostituta
E n’alva a estrela apagou,
Nem foi a fria velhice
Que sob os pés a calcou…

Quando no crime e nos vícios
Não afoga o coração,
Quando maldita não some
Debaixo da perdição.

E é sempre a mesma cena
Que repete, ilude o mundo,
Como a página dos anos,
Como o sol no céu profundo.""",
        "https://pt.wikisource.org/wiki/Harpas_Selvagens",
    ),
    "tobias_pressentimento": (
        """Meu Deus!… não mais este laurel de espinho,
Não mais a dor, que o coração devasta;
Minha alma é farta de martírios… basta!
Deixai esta ave procurar seu ninho.
No meu sepulcro não terei as rosas,
As doces preces que os felizes têm;
Pobres ervinhas brotarão viçosas,
E o esquecimento brotará também.

Tudo conspira para o meu tormento;
Sofrendo, aos poucos minha fé se apaga:
Morte!… é a frase que soluça a vaga,
Triste notícia que me traz o vento…
Nem sobre a campa colherei saudosas
Gotas de pranto que derrame alguém;
Pobres ervinhas brotarão viçosas,
E o esquecimento brotará também.

Estranha nuvem denegriu-me a sorte,
Do mar da vida revoltou-me as águas;
As ondas batem sobre as minhas mágoas,
E as brisas falam sobre a minha morte.
No chão dos túmulos expressões penosas
Por mim dizê-las não virá ninguém;
Pobres ervinhas brotarão viçosas,
E o esquecimento brotará também.

Meu Deus!… não posso caminhar sozinho
Por entre as sombras que esta vida encerra;
Minha alma ansiosa quer voar da terra:
Deixai esta ave procurar seu ninho.
No pó que habito não terei as rosas,
As doces preces que os felizes têm;
Pobres ervinhas brotarão viçosas,
E o esquecimento brotará também.""",
        TOBIAS_URL,
    ),
    "tobias_leocadia": (
        """Livro de luz, em que o Senhor medita,
E às mãos dos anjos não é dado abrir,
Onde as estrelas aprenderam juntas
Com as rosas puras a chorar e a rir;
Alma que dá-se em alimento às flores,
De cuja essência a criação trescala,
Ingênua e cândida, escutando em sonhos
A voz da santa, que do céu vos fala…

Vós sois na terra a encarnação brilhante
Do sacro amor que a vossos pais adita,
Rútila estrofe de um poema d’ouro,
Livro de luz em que o Senhor medita…
Lágrima d’alva, que no seio cálido
Da nuvem rubra vos deixou cair,
Página alvíssima em que Deus escreve,
E às mãos dos anjos não é dado abrir.

Virgem serena, a cujos olhos tímidos
A lua gosta de fazer perguntas,
Bíblia celeste de mistérios castos,
Onde as estrelas aprenderam juntas,
Com as brisas tênues, a dizer as queixas
D’alguma dor que só Deus pode ouvir,
Com as ondas cérulas, co’as auroras pálidas,
Com as rosas puras a chorar e a rir;

Fronte em que passam doutro mundo as cismas,
Rosto banhado em matinais albores,
Peito onde arquejam do infinito as vagas,
Alma que dá-se em alimento às flores;
Mimo do sol, que vos atrai os raios
E as vossas graças pelo céu propala,
Vós sois a alvura dos eternos lírios,
De cuja essência a criação trescala.

E quão piedosas não serão as preces
Dos vossos lábios divinais, risonhos!
Tranças esparsas, ajoelhada, extática,
Ingênua e cândida, escutando em sonhos,
Por entre os cantos das esferas lúcidas,
E os ais sentidos que o universo exala,
E os sons melífluos do saltério angélico,
A voz da santa, que do céu vos fala!""",
        MORAES_URL,
    ),
    "tobias_beija_flor": (
        """Era uma moça franzina,
Bela visão matutina
Daquelas que é raro ver,
Corpo esbelto, colo erguido,
Molhando o branco vestido
No orvalho do amanhecer.

Vede-a lá: tímida, esquiva…
Que boca!… é a flor mais viva
Que agora está no jardim;
Mordendo a polpa do lábio,
Como quem suga o ressábio
Dos beijos de um querubim!…

Nem viu que as auras gemeram,
E os ramos estremeceram
Quando um pouco ali se ergueu…
Nos alvos dentes, viçosa,
Parte o talo de uma rosa
Que docemente colheu.

E a fresca rosa orvalhada,
Que contrasta descorada
De seu rosto a nívea tez,
Beijando as mãozinhas suas,
Parece que diz: «Nós duas!…»
E a brisa emenda: «Nós três!…»

Vai nesse andar descuidoso,
Quando um beija-flor teimoso
Brincar entre os galhos vem;
Sente o aroma da donzela,
Peneira na face dela,
E quer-lhe os lábios também.

Treme a virgem de surpresa,
Leva do braço em defesa,
Vai com o braço a flor da mão;
Nas asas d’ave mimosa
Quebra-se a flor melindrosa,
Que rola esparsa no chão.

Não sei o que a virgem fala,
Que abre o peito e mais trescala,
Do trescalar de uma flor:
Voa em cima o passarinho…
Vai já tocando o biquinho
Nos beiços de rubra cor.

Forte luta, luta incrível
Por um beijo! É impossível
Dizer tudo o que se deu.
Tanta cousa que se esquece
Na vida! Mas me parece
Que o passarinho venceu!…

Conheço a moça franzina
Que a fronte cândida inclina
Ao sopro de casto amor:
Seu rosto fica mais lindo
Quando ela conta sorrindo
A história do beija-flor.""",
        TOBIAS_URL,
    ),
    "julio_dinis_trigueira": (
        """Trigueira! que tem? Mais feia
Com essa cor te imaginas?
Feia! tu, que assim fascinas
Com um só olhar dos teus!
Que ciúmes tens da alvura
Desses semblantes de neve?
Ai, pobre cabeça leve!
Que te não castigue Deus!

Trigueira! Se tu soubesses
O que é ser assim trigueira!
Dessa ardilosa maneira
Por que tu o sabes ser!
Não virias lamentar-te,
Toda sentida e chorosa,
Tendo inveja à cor da rosa,
Sem motivos para a ter.

Trigueira! Porque és trigueira,
É que eu assim te quis tanto;
Daí provém todo o encanto
Em que me traz este amor.
E suspiras e murmuras?
Que mais desejavas inda?
Pois serias tu mais linda,
Se tivesses outra cor?

Trigueira! Onde mais realça
O brilhar duns olhos pretos,
Sempre húmidos, sempre inquietos,
Do que numa cor assim?
E o correr duma lágrima
Que encantos não apresenta!
E um sorriso, um só, nos lábios,
Como me tentou a mim!

Trigueira! Vamos, esconde-me
Esse choro de criança.
Ai, que falta de confiança!
Que graciosa timidez!
Enxuga os bonitos olhos!
Então, não chores, trigueira,
E nunca dessa maneira
Te lamentes outra vez!""",
        MICHAELIS_URL,
    ),
    "simoes_dias_roca": (
        """Quando te vejo, à noitinha,
Nessa cadeira sentada,
O xaile posto nos ombros,
Na cinta a roca enfeitada,

Os olhos postos na estriga,
Volvendo o fuso nos dedos,
Os lábios contando ao fio
Da tua boca os segredos,

Eu digo sempre baixinho,
Pondo os olhos na tua roca:
«Se eu pudesse ser estriga,
Beijaria aquela boca!»

Eu nunca te vi fiando
Sem invejar os desvelos
Com que desfias do linho
Os brancos, finos cabelos.

E aquela fita de seda
Que se enleia no fiado?
Eu nunca vejo essa fita
Que me não sinta enleado.

Parece aquilo um abraço
Dum amor que é todo nosso,
A trança do teu cabelo
Em volta do meu pescoço.

Penso que fias nos dedos
Os dias da minha vida:
Ao pé de ti, sempre curta,
Ao longe, sempre comprida.

Pareces-me um ramilhete
Sentada nessa cadeira,
E a fita da tua roca
A silva de uma roseira.

Meu amor, quando acabares
De espiar a tua estriga,
E ouvires por alta noite
Em voz baixa uma cantiga,

Sou eu que estou a lembrar-me
Dos beijos de tua boca,
E penso que em mim são dados
Os beijos que dás na roca.""",
        MICHAELIS_URL,
    ),
    "franklin_doria_ilhoa": (
        """Que cabelos tão lustrosos!
Que tornozelos mimosos!
Que negligência de andar!
Que singelinha! que ilhoa!
Como ela passeia à toa
Pelas areias do mar!

Pelas areias de prata,
Que seu vestido arrebata
Ao sopro da viração;
Pelas areias tão finas,
Que conchinhas purpurinas
Esmaltam como um festão.

Diante da sombra sua
A onda, que vem, recua,
Mais carregada de anil;
E ela, de agradecida,
Da flor no campo colhida
Folhas lhe atira gentil.

O sol da tarde fagueiro
Doira-lhe o rosto trigueiro,
Que nunca o pranto ofendeu;
Agora vai apressada…
Ai dela! caiu! coitada!
Mirando as nuvens no céu.""",
        MORAES_URL,
    ),
    "narcisa_no_ermo": (
        """Um dia, da quimera no regaço,
Adormeci sorrindo;
E os astros, lá do empíreo debruçados,
Verteram brilho infindo…

Como a flux da onda egeia um divo canto
De Homero, o bardo cego,
Resvalei da paixão nas vagas fúlgidas,
De esplendores num pego!…

Mas depois… densa nuvem desenhou-se
Na safira do céu,
E a ledice infantil fugiu tremendo
Ao futuro escarcéu!

Por que deixas, ó Deus, que o gelo queime
Minh’alma, planta fria?!…
Cedo descansarei (que importa?) os membros
Na penumbra sombria,

Onde a roxa saudade funerária
Enlaça-se ao cipreste;
Onde a lua, chorosa peregrina,
Derrama a luz celeste!

A vós, lendas de amor, sombras queridas
Dos devaneios meus;
A vós, que me embalastes a adolescência,
Meu pranto e eterno adeus!…""",
        NEBULOSAS_URL,
    ),
    "narcisa_fragmentos": (
        """Minh’alma é como a rola gemedora
Que delira, palpita, arqueja e chora,
Na folhagem sombria da mangueira;
Como um cisne gentil de argênteas plumas,
Que falece de amor sobre as espumas
A soluçar a queixa derradeira.

Meu coração é o lótus do Oriente,
Que desmaia aos langores do ocidente,
Implorando do orvalho as lácteas pérolas;
E na penumbra pálida se inclina,
E murmura rolando na campina:
— Ó brisa, me transporta às plagas cérulas.

Ai, quero nos jardins da adolescência
Esquecer-me das urzes da existência,
Nectarizar o fel de acerbas dores!
Depois… remontarei ao paraíso,
Nos lábios tendo os lírios do sorriso,
Sobre as asas dos místicos amores.""",
        "https://www.gutenberg.org/ebooks/70764",
    ),
    "narcisa_resignacao": (
        """No silêncio das noites perfumosas,
Quando a vaga chorando beija a praia,
Aos trêmulos rútilos das estrelas,
Inclino a triste fronte que desmaia.

E vejo perpassar as sombras castas
Dos delírios da leda mocidade;
Comprimo o coração despedaçado
Pela garra cruenta da saudade.

Como é doce a lembrança desse tempo
Em que o chão da existência era de flores,
Quando entoava, ao múrmur das esferas,
A copla tentadora dos amores!

E voava feliz nos ínvios serros
Em pós das borboletas matizadas…
Era tão pura a abóbada do elísio
Pendida sobre as veigas rociadas!…

Hoje escalda-me os lábios riso insano,
É febre o brilho ardente de meus olhos;
Minha voz só retumba em ai plangente,
Só juncam minha senda agros abrolhos.

Mas que importa esta dor que me acabrunha,
Que separa-me dos cânticos ruidosos,
Se nas asas gentis da poesia
Elevo-me a outros mundos mais formosos?!…

Do céu azul, da flor, da névoa errante,
De fantásticos seres, de perfumes,
Criou-me regiões cheias de encanto,
Que a lua doura de suaves lumes!

No silêncio das noites perfumosas,
Quando a vaga chorando beija a praia,
Ela ensina-me a orar tímida e crente,
Aquece-me a esperança que desmaia.

Oh! bendita esta dor que me acabrunha,
Que separa-me dos cânticos ruidosos:
De longe vejo as turbas que deliram,
E perdem-se em desvios tortuosos!…""",
        NEBULOSAS_URL,
    ),
    # -------------------------------------------------------------------------
    # REALISM & PARNASSIANISM (Maria Amália, Crespo, Costa Alegre, Emílio de Menezes)
    # -------------------------------------------------------------------------
    "mavc_dedicatoria": (
        """Ouve-me, Pai, da minha lira tímida
Ouso as primícias a teus pés depor,
E leia nelas o teu vasto espírito
Humilde preito de infinito amor!

C’roa singela de nevados lírios,
Por mim tecida com suave enleio!
Vagas cadências amorosas, lânguidas,
Que a primavera me verteu no seio!

Centelhas soltas d’uma chama etérea…
Místicos sonhos que eu soletro só…
Que são?… que valem, para o mundo frívolo
Todo envolvido em seu doirado pó?

Só tu, meu Pai, acolherás solícito
A minha incerta e juvenil canção!
Tu, que de amores me doiraste a infância!…
Me és prémio à lira, e ao mal, se o fiz, perdão!

Oh! se num sonho fugitivo, rápido,
Vira da glória a divinal miragem…
Se em magas horas de fugaz delírio
Me endoidecera essa risonha imagem…

Se o eco ao longe dos aplausos férvidos
Desse a minh’alma embriaguez febril,
E se os lauréis d’entre inspirados êxtases
Me florejassem num perpétuo abril!

Sabes o prémio que antevira, esplêndido,
E a recompensa que eu sonhara então?
Fora em teus lábios um sorrir de júbilo,
Fora uma bênção da tua nobre mão!""",
        MARIA_AMALIA_URL,
    ),
    "crespo_mater_dolorosa": (
        """Quando se fez ao largo a nave escura,
Na praia essa mulher ficou chorando,
No doloroso aspeto figurando
A lacrimosa estátua da amargura.

Dos céus a curva era tranquila e pura;
Dos gementes alcíones o bando
Via-se ao longe, em círculo, voando
Dos mares sobre a cérula planura.

Nas ondas se atufara o sol radioso,
E a lua sucedera, astro mavioso,
De alvor banhando os alcantis das fragas…

E aquela pobre mãe, não dando conta
Que o sol morrera, e que o luar desponta,
A vista embebe na amplidão das vagas…""",
        MICHAELIS_URL,
    ),
    "crespo_alguem": (
        """Para alguém sou o lírio entre os abrolhos,
E tenho as formas ideais do Cristo;
Para alguém sou a vida e a luz dos olhos,
E, se na terra existe, é porque existo.

Esse alguém, que prefere ao namorado
Cantar das aves minha rude voz,
Não és tu, anjo meu idolatrado!
Nem, meus amigos, é nenhum de vós!

Quando alta noite me reclino e deito,
Melancólico, triste e fatigado,
Esse alguém abre as asas no meu leito —
E o meu sono desliza perfumado.

Chovam bênçãos de Deus sobre a que chora
Por mim além dos mares! Esse alguém
É de meus dias a esplendente aurora:
És tu, doce velhinha, ó minha Mãe!""",
        MICHAELIS_URL,
    ),
    "costa_alegre_a_negra": (
        """Negra gentil, carvão mimoso e lindo,
Donde o diamante sai,
Filha do sol, estrela requeimada
Pelo calor do Pai,
Encosta o rosto, cândido e formoso,
Aqui no peito meu;
Dorme, donzela, rola abandonada,
Porque te velo eu.

Não chores mais, criança, enxuga o pranto,
Sorri-te para mim;
Deixa-me ver as pérolas brilhantes,
Os dentes de marfim.

No teu divino seio existe oculta
Mal sabes quanta luz,
Que absorve a tua escurecida pele,
Que tanto me seduz.

Eu gosto de te ver a negra e meiga
E acetinada cor,
Porque me lembro, ó Pomba, que és queimada
Pelas chamas do amor;

Que outrora foste neve e amaste o lírio,
Pálida flor do val;
Fugiu-te o lírio: um triste amor queimou-te
O seio virginal.

Não chores mais, criança, a quem eu amo,
Ó lindo querubim;
O amor é como a rosa, porque vive
No campo ou no jardim.

Tu tens o meu amor ardente, e basta
Para seres feliz;
Ama a violeta, que a violeta adora-te,
Esquece a flor-de-lis.""",
        "https://pt.wikisource.org/wiki/Autor:Caetano_da_Costa_Alegre",
    ),
    "costa_alegre_visao": (
        """Vi-te passar, longe de mim, distante,
Como uma estátua de ébano ambulante;
Ias de luto, doce toutinegra,
E o teu aspeto pesaroso e triste
Prendeu minha alma, sedutora negra.

Depois, cativa de invisível laço
(O teu encanto, a que ninguém resiste),
Foi-te seguindo o pequenino passo,
Até que o vulto gracioso e lindo
Desapareceu, longe de mim, distante,
Como uma estátua de ébano ambulante.""",
        "https://pt.wikisource.org/wiki/Autor:Caetano_da_Costa_Alegre",
    ),
    "costa_alegre_aurora": (
        """Tu tens horror de mim, bem sei, Aurora:
Tu és o dia, eu sou a noite espessa,
Onde eu acabo é que o teu ser começa;
Não amas!… flor, que esta minha alma adora.

És a luz, eu a sombra pavorosa,
Eu sou a tua antítese frisante;
Mas não estranhes que te aspire, formosa:
Do carvão sai o brilho do diamante.

Olha que esta paixão cruel, ardente,
Na resistência cresce, qual torrente;
É a paixão fatal que vem da sorte,

É a paixão selvática de fera,
É a paixão do peito da pantera,
Que me obriga a dizer-te: «Amor ou morte!»""",
        "https://pt.wikisource.org/wiki/Autor:Caetano_da_Costa_Alegre",
    ),
    "emilio_anunciacao": (
        """Entre gente modesta e existência prosaica,
Longe do grande luxo e vivendo distante
Do fausto babilônio e da pompa caldaica,
Sem nada a lhe turvar o angélico semblante,

Diz uma tradição de santa lenda arcaica
— Cuja veracidade a Escritura garante —
Floresce a melhor flor da família judaica,
Como um lótus ideal de aroma penetrante.

Vive calma e feliz. Todo o seu bem resume
Em ter pelo seu Deus e seu supremo guia
Tudo o que a dor lhe acalme e os sonhos lhe perfume.

«Mãe do Senhor serás» — o arcanjo lhe anuncia,
E Ela acende no olhar do espanto o estranho lume!
— Era o primeiro olhar dos olhos de Maria!…""",
        MORAES_URL,
    ),
    "emilio_ascensao": (
        """Sinto-te, enfim, Senhor! Sei quem és Tu, meu Filho,
Que de Teu Pai trouxeste aos algozes da terra
O roteiro que mostra o verdadeiro trilho
Que vai de bosque em bosque e vai de serra em serra.

Agora sinto, enfim, que todo o estranho brilho
Que nos meus olhos vês e nos Teus olhos erra,
No humano coração não encontra empecilho,
Todo o rancor acalma e acalma toda a guerra!

É assim que a Virgem-Mãe entre preces murmura,
Vendo, entre nuvens de ouro e rara pedraria,
A ascensão de Jesus para a infinita altura!…

Que era o Filho de Deus, tudo ali lhe dizia…
E em seus olhos brilhava a suprema ventura!…
— Era o terceiro olhar dos olhos de Maria!…""",
        MORAES_URL,
    ),
    "emilio_paixao": (
        """Messias anunciado, e do Céu predileto!
Tu que és Filho de Deus, e Rei do mundo todo,
— Filho da minha crença e meu primeiro afeto —,
Sofres dos maus, assim, o repelente apodo?

Tens o Teu coração de bondade repleto,
De perdões e de fé, de audácias e denodo;
E eu vejo assim na terra o Teu divino aspecto
Maculado de sangue e coberto de lodo!…

Será possível, Deus! Pai da suprema graça!
Que assim deixes passar pela dura agonia
Por que meu Filho, o Teu, por entre os homens passa?!

E nisto a Virgem-Mãe, cujo olhar irradia,
Tem nos olhos a dor e a dúvida a traspassa!…
— Era o segundo olhar dos olhos de Maria!…""",
        MORAES_URL,
    ),
    # -------------------------------------------------------------------------
    # SYMBOLISM & DECADENTISM (Nobre, Eugénio de Castro, Raul de Leoni)
    # -------------------------------------------------------------------------
    "nobre_ao_cair_das_folhas": (
        """Pudessem suas mãos cobrir meu rosto,
Fechar-me os olhos e compor-me o leito,
Quando, sequinho, as mãos em cruz no peito,
Eu me for viajar para o Sol-posto.

De modo que me faça bom encosto,
O travesseiro comporá com jeito.
E eu tão feliz! — Por não estar afeito,
Hei de sorrir, Senhor, quase com gosto.

Até com gosto, sim! Que faz quem vive
Órfão de mimos, viúvo de esperanças,
Solteiro de venturas que não tive?

Assim irei dormir com as crianças,
Quase como elas, quase sem pecados…
E acabarão enfim os meus cuidados.""",
        MICHAELIS_URL,
    ),
    "eugenio_maos": (
        """Mãos de veludo, mãos de mártir e de santa,
O vosso gesto é como um baloiçar de palma;
O vosso gesto chora, o vosso gesto geme, o vosso gesto canta!
Mãos de veludo, mãos de mártir e de santa,
Rolas à roda da velha torre da minh’alma…

Pálidas mãos que sois como dois lírios doentes,
Caridosas Irmãs do hospício da minh’alma,
O vosso gesto é como um baloiçar de palma,
Pálidas mãos que sois como dois lírios doentes…

Mãos afiladas, mãos de insigne formosura,
Mãos de pérola, mãos cor de velho marfim,
Sois dois lenços, ao longe, acenando por mim,
Duas velas à flor duma baía escura.

Mimo de carne, mãos magrinhas e graciosas,
Cujo contacto é como uma geada d’arminhos,
Divinas mãos que me heis coroado de espinhos,
Mas que depois me haveis coroado de rosas!

Afilhadas do luar, mãos de rainha,
Perpétuo amanhecer,
Alegrai, como dois netinhos, o viver
Da minha alma, velha avó entrevadinha.""",
        SILVA_URL,
    ),
    "eugenio_vilancete": (
        """Embora, Senhora, andeis
De finas telas vestida,
Por meus olhos sois despida.

De clara holanda vestis
Vosso corpo, linda Infanta;
Belo rocal de rubis
Vela-me a vossa garganta;
Trazeis manto de veludo,
Garbosa saia comprida,
Mas, apesar disso tudo,
Por meus olhos sois despida.

Através das ricas vestes
Que vos vestem, linda Infanta,
Adivinho os dons celestes
Do vosso corpo de santa;
Vossas vestes de cetim,
Vestes com que andais vestida,
De vidro são para mim:
Por meus olhos sois despida.

Vejo-vos só mãos e cara,
Mas não preciso ver mais
Para calcular a rara
Graça do que me ocultais…
Para quê rendas e folhos,
Senhora da minha vida,
Se por estes tristes olhos,
Por meus olhos sois despida?""",
        SILVA_URL,
    ),
    "eugenio_enxuga": (
        """Vendo-me obscuro, vendo-me ignorado,
Toda te magoas, toda te amofinas:
Teu rosto macerado
É como uma estrada de lágrimas finas.

Teu luto em alegria se transforme!
Enche de luar teus olhos amenos!
— As labaredas duram menos
Que a fulva brasa que nas cinzas dorme…

Minha velhinha de vinte anos! adormece
A tua dor precoce:
— O burburinho da quermesse
Apaga a música mais doce…

Vem aquecer-te, friorenta, ao lume
Do meu orgulho abrasador:
— Há uma estranha, misteriosa flor
Que só de noite tem perfume…

Que a Esperança estrangule os Desenganos!
— Há estrelas cuja luz, flor que vives a vê-las,
Para chegar à terra, gasta anos:
Meus versos são irmãos dessas estrelas!""",
        SILVA_URL,
    ),
    "eugenio_pelas_landes": (
        """Pelas landes e pelas dunas
Andam os magros como pregos,
Os lobos magros como pregos,
Pelas landes e pelas dunas.

Olhos de fósforo, esfaimados,
Numa pavorosa alcateia,
Andam, andam buscando ceia,
Olhos de fósforo, esfaimados.

Nas landes grandes, junto às dunas,
Um menino perdido anda,
Anda perdido, a chorar anda,
Nas landes, junto às brunas dunas.

Senhor Deus de Misericórdia,
Protegei o róseo menino,
Protegei o róseo menino,
Senhor Deus de Misericórdia,

Porque nas landes e nas dunas
Andam os magros como pregos,
Os lobos magros como pregos,
Nas grandes landes e nas dunas.""",
        HORAS_URL,
    ),
    "eugenio_cisterna_fiel": (
        """Às horas vesperais, em musicais teorias,
Tranças floridas com aromáticas ervas,
Rindo com bocas que eram harpas e peónias,
Vinham chegando lentamente as lindas Servas,
Às horas vesperais, em musicais teorias.

Às horas vesperais, entre o nevoeiro lácteo,
Vinham chegando em grácil ritmo lento e nobre;
E, a sorrir e a cantar, na cisterna do pátio
Enchiam gracilmente as ânforas de cobre,
Às horas vesperais, entre o nevoeiro lácteo.

Para que enchiam suas ânforas as Servas?
Assim que as ânforas esguias eram cheias,
Logo as despejavam e enchiam, e, entre as ervas,
A água da cisterna ia formando cheias…
Para que enchiam suas ânforas as Servas?

De mil constelações à luz discreta e flava,
Musselinas de névoa erravam pelas áleas…
Riam as Servas e cantavam… e soava
No mármore do chão o coiro das sandálias…
De mil constelações à luz discreta e flava.

Doce, branca e fiel Rainha das Amadas,
Que afagaste com mãos d’arminho a minha Mágoa,
O mármore do chão é gasto das passadas,
Mas a cisterna tem ainda muita água,
Doce, branca e fiel Rainha das Amadas!""",
        HORAS_URL,
    ),
    "eugenio_balada": (
        """Um hospício de velhas alienadas,
Sem cerca, sem Irmãs, sem enfermeiras;
Mortas de fome, as pobres desvairadas
Eram tão brancas como as travesseiras;
As jarras sobre o altar ermas de flores,
Ia já longe a última novena,
Crescia a erva pelos corredores…
Mas Tu vieste sororal e amena.

Ninguém tratava as velhas doidas presas:
Uma planeava rútilas viagens;
Outra, doida por luxos e riquezas,
Julgava ter castelo, manto e pajens;
Outra fantasiava sensuais
Requintes de luxúria; e a mais serena
Sonhava amores fiéis, espirituais…
Mas Tu vieste sororal e amena.

Um incêndio auroral como um poente
O hospício destruiu em fúria flava,
E das velhinhas escapou somente
A que em amores só leais pensava.
Mas em seu corpo quanta queimadela!
Queimados os cabelos, dava pena
Vê-la em meio das ruínas, pobre dela!
Mas Tu vieste sororal e amena.

Princesa, a ti meus versos! Se, alva e esguia,
Não afrontasses, branca, as de verbena
Chamas, a pobre louca morreria…
Mas Tu vieste sororal e amena.""",
        HORAS_URL,
    ),
    "eugenio_baile_mascaras": (
        """Meu semblante é alegre
Como uma ceia de rapazes;
Meus olhos saltam de contentes
Quando veem olhos amigos;
E, até para os indiferentes,
A minha boca é cheia de risos…
Mas a minh’alma é triste
Como a filha dum condenado à morte.

Sou como uma criada alegre e sadia,
Levando a passear, num carrinho de mão,
Uma criança paralítica…""",
        SILVA_URL,
    ),
    "eugenio_semper_eadem": (
        """Cansadas de fazer, vãmente, apelos vãos,
Adormeceram no meu jardim as tocadoras de harpa
(A aranha fez um tear de cada harpa…),
E as harpas de marfim caíram-lhes das mãos…

Os lagos do jardim tornaram-se em pauis,
Os repuxos leais calaram-se nos lagos,
Cantando, os cisnes afogaram-se nos lagos;
Sardas de outono, as folhas secas navegaram nos pauis…

Partiram, ao som das violas, as Comungantes virgens,
E voltaram, depois, vestidas de viúvas…
Esverdeado, um halo, anunciador de chuvas,
Nimbou a Lua, mãe das Comungantes virgens…

Desdoirou-se a tiara astral da que não veio,
O temporal despedaçou a cristalina estufa;
Um lírio de veludo preto, entre as ruínas da estufa,
Nasceu com sete espadas a martirizar-lhe o seio…

E a Donzela, que aguardava a vinda flava das estrelas,
Cegou… A noite desceu das escarpas…
Cessaram no ar silente as angústias das harpas…
E nunca mais houve estrelas…""",
        SILVA_URL,
    ),
    "leoni_legenda_dos_dias": (
        """O Homem desperta e sai cada alvorada
Para o acaso das cousas… e, à saída,
Leva uma crença vaga, indefinida,
De achar o Ideal nalguma encruzilhada…

As horas morrem sobre as horas… Nada!
E ao Poente, o Homem, com a sombra recolhida,
Volta, pensando: «Se o Ideal da Vida
Não veio hoje, virá na outra jornada…»

Ontem, hoje, amanhã, depois, e, assim,
Mais ele avança, mais distante é o fim,
Mais se afasta o horizonte pela esfera;

E a Vida passa… efêmera e vazia:
Um adiamento eterno que se espera,
Numa eterna esperança que se adia…""",
        "https://pt.wikisource.org/wiki/Autor:Raul_de_Leoni",
    ),
    "leoni_ingratidao": (
        """Nunca mais me esqueci!… Eu era criança
E em meu velho quintal, ao sol-nascente,
Plantei, com a minha mão ingênua e mansa,
Uma linda amendoeira adolescente.

Era a mais rútila e íntima esperança…
Cresceu… cresceu… e aos poucos, suavemente,
Pendeu os ramos sobre um muro em frente
E foi frutificar na vizinhança…

Daí por diante, pela vida inteira,
Todas as grandes árvores que em minhas
Terras, num sonho esplêndido, semeio,

Como aquela magnífica amendoeira,
Florescem nas chácaras vizinhas
E vão dar frutos no pomar alheio…""",
        "https://pt.wikisource.org/wiki/Autor:Raul_de_Leoni",
    ),
    "leoni_historia_antiga": (
        """No meu grande otimismo de inocente,
Eu nunca soube por que foi… um dia,
Ela me olhou indiferentemente;
Perguntei-lhe por que era… Não sabia…

Desde então, transformou-se, de repente,
A nossa intimidade correntia
Em saudações de simples cortesia,
E a vida foi andando para frente…

Nunca mais nos falamos… vai distante…
Mas, quando a vejo, há sempre um vago instante
Em que seu mudo olhar no meu repousa,

E eu sinto, sem no entanto compreendê-la,
Que ela tenta dizer-me qualquer cousa,
Mas que é tarde demais para dizê-la…""",
        "https://pt.wikisource.org/wiki/Autor:Raul_de_Leoni",
    ),
    # -------------------------------------------------------------------------
    # MODERNISM (Mário de Andrade — Paulicéia Desvairada, 1922 ProofreadPage scans)
    # -------------------------------------------------------------------------
    "mario_inspiracao": (
        """São Paulo! comoção de minha vida…
Os meus amores são flores feitas de original…
Arlequinal!… Traje de losangos… Cinza e ouro…
Luz e bruma… Forno e inverno morno…
Elegâncias sutis sem escândalos, sem ciúmes…
Perfumes de Paris… Arys!
Bofetadas líricas no Trianon… Algodoal!…

São Paulo! comoção de minha vida…
Galicismo a berrar nos desertos da América!""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/Inspira%C3%A7%C3%A3o",
    ),
    "mario_o_trovador": (
        """Sentimentos em mim do asperamente
dos homens das primeiras eras…
As primaveras de sarcasmo
intermitentemente no meu coração arlequinal…
Intermitentemente…
Outras vezes é um doente, um frio
na minha alma doente como um longo som redondo…
Cantabona! Cantabona!
Dlorom…

Sou um tupi tangendo um alaúde!""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/O_Trovador",
    ),
    "mario_os_cortejos": (
        """Monotonias das minhas retinas…
Serpentinas de entes frementes a se desenrolar…
Todos os sempres das minhas visões! «Bon giorno, caro.»

Horríveis as cidades!
Vaidades e mais vaidades…
Nada de asas! Nada de poesia! Nada de alegria!
Oh! os tumultuários das ausências!
Pauliceia — a grande boca de mil dentes;
e os jorros dentre a língua trissulca
de pus e de mais pus de distinção…

Giram homens fracos, baixos, magros…
Serpentinas de entes frementes a se desenrolar…

Estes homens de São Paulo,
todos iguais e desiguais,
quando vivem dentro dos meus olhos tão ricos,
parecem-me uns macacos, uns macacos.""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/Os_Cortejos",
    ),
    "mario_rua_sao_bento": (
        """Triângulo.

Há navios de vela para os meus naufrágios!
E os cantares da uiara rua de São Bento…

Entre estas duas ondas plúmbeas de casas plúmbeas,
as minhas delícias das asfixias da alma!
Há leilão. Há feira de carnes brancas. Pobres arrozais!
Pobres brisas sem pelúcias lisas a alisar!
A cainçalha… A Bolsa… As jogatinas…

Não tenho navios de vela para mais naufrágios!
Faltam-me as forças! Falta-me o ar!
Mas qual! Não há sequer um porto morto!
«Can you dance the tarantella?» — «Ach! ja.»
São as califórnias duma vida milionária
numa cidade arlequinal…

O Clube Comercial… A Padaria Espiritual…
Mas a desilusão dos sombrais amorosos
põe majoration temporaire, 100%!…

Minha Loucura, acalma-te!
Veste o water-proof dos tambéns!
Nem chegarás tão cedo
à fábrica de tecidos dos teus êxtases;
telefone: Além, 3991…
Entre estas duas ondas plúmbeas de casas plúmbeas,
vê, lá nos muito-ao-longes do horizonte,
a sua chaminé de céu azul!""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/Rua_de_S%C3%A3o_Bento",
    ),
    "mario_paisagem_1": (
        """Minha Londres das neblinas finas!
Pleno verão. Os dez mil milhões de rosas paulistanas.
Há neve de perfumes no ar.
Faz frio, muito frio…
E a ironia das pernas das costureirinhas
parecidas com bailarinas…
O vento é como uma navalha
nas mãos dum espanhol. Arlequinal!…
Há duas horas queimou Sol.
Daqui a duas horas queima Sol.

Passa um São Bobo, cantando, sob os plátanos,
um tralalálá… A guarda-cívica! Prisão!
Necessidade a prisão
para que haja civilização?
Meu coração sente-se muito triste…
Enquanto o cinzento das ruas arrepiadas
dialoga um lamento com o vento…

Meu coração sente-se muito alegre!
Este friozinho arrebitado
dá uma vontade de sorrir!

E sigo. E vou sentindo,
à inquieta alacridade da invernia,
como um gosto de lágrimas na boca…""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/Paisagem_n._1",
    ),
    "mario_ode_ao_burgues": (
        """Eu insulto o burguês! O burguês-níquel,
o burguês-burguês!
A digestão bem-feita de São Paulo!
O homem-curva! o homem-nádegas!
O homem que sendo francês, brasileiro, italiano,
é sempre um cauteloso pouco-a-pouco!

Eu insulto as aristocracias cautelosas!
Os barões lampiões! os condes Joões! os duques zurros!
que vivem dentro de muros sem pulos;
e gemem sangues de alguns mil-réis fracos
para dizerem que as filhas da senhora falam o francês
e tocam o «Printemps» com as unhas!

Eu insulto o burguês-funesto!
O indigesto feijão com toucinho, dono das tradições!
Fora os que algarismam os amanhãs!
Olha a vida dos nossos setembros!
Fará Sol? Choverá? Arlequinal!
Mas à chuva dos rosais
o êxtase fará sempre Sol!

Morte à gordura!
Morte às adiposidades cerebrais!
Morte ao burguês-mensal!
ao burguês-cinema! ao burguês-tílburi!
Padaria Suíça! Morte viva ao Adriano!
«— Ai, filha, que te darei pelos teus anos?
— Um colar… — Conto e quinhentos!!!
Mas nós morremos de fome!»

Come! Come-te a ti mesmo, oh! gelatina pasma!
Oh! purée de batatas morais!
Oh! cabelos nas ventas! oh! carecas!
Ódio aos temperamentos regulares!
Ódio aos relógios musculares! Morte e infâmia!
Ódio à soma! Ódio aos secos e molhados!
Ódio aos sem desfalecimentos nem arrependimentos,
sempiternamente as mesmices convencionais!
De mãos nas costas! Marco eu o compasso! Eia!
Dois a dois! Primeira posição! Marcha!
Todos para a Central do meu rancor inebriante!

Ódio e insulto! Ódio e raiva! Ódio e mais ódio!
Morte ao burguês de joelhos,
cheirando religião e que não crê em Deus!
Ódio vermelho! Ódio fecundo! Ódio cíclico!
Ódio fundamento, sem perdão!

Fora! Fu! Fora o bom burguês!""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/Ode_ao_Burgu%C3%AAs",
    ),
    "mario_tristura": (
        """Profundo. Imundo meu coração…
Olha o edifício: Matadouros da Continental.
Os vícios viciaram-me na bajulação sem sacrifícios…
Minha alma corcunda como a avenida São João…

E dizem que os polichinelos são alegres!
Eu nunca em guisos nos meus interiores arlequinais!…

Pauliceia, minha noiva… Há matrimônios assim…
Ninguém os assistirá nos jamais!
As permanências de ser um na febre!

Nunca nos encontramos…
Mas há rendez-vous na meia-noite do Armenonville…

E tivemos uma filha, uma só…
Batismos do snr. cura Bruma;
água-benta das garoas monótonas…
Registei-a no cartório da Consolação…
Chamei-a Solitude das Plebes…

Pobres cabelos cortados da nossa monja!""",
        "https://pt.wikisource.org/wiki/Paulicea_Desvairada/Tristura",
    ),
    "angelo_ninive": (
        """— Além foi — a Nínive da Piedade,
A Cidade do Luto Singular
E a Sepultura da Semi-Rami…
— E hoje… ’stá por ali, vaga, a Saudade…
— E anda no Céu Supremo a Eterna Istar…
— E… passa, às vezes, a Serpente… — ali!…""",
        "https://www.gutenberg.org/ebooks/23621",
    ),
}


def apply_philological_repairs(author: str, title: str, text: str) -> str:
    """
    Exact poem-level textual repairs for every kept poem flagged in review_pt.md.
    Called BEFORE modernize_poem_text so word/stanza fixes compose seamlessly with modern orthography.
    """
    # 1. Missing opening lines restored
    if author == "Almeida Garrett" and title == "Não Te Amo":
        s = text.lstrip(": \n")
        if s.startswith("A calma"):
            text = (
                "Não te amo, quero-te: o amar vem d’alma.\n"
                "E eu n’alma — tenho a calma,\n"
                + text
            )

    elif author == "João Roiz de Castelo Branco":
        text = re.sub(r"\bd[’']\s+esperar\b", "d’esperar", text)
        lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
        text = "\n".join(lines)

    elif author == "João de Deus":
        if title == "Beijo na Face":
            if text.lstrip().startswith("Pede-se"):
                text = "Beijo na face\n" + text.lstrip()
        elif "A Cigarra e a Formiga" in title:
            text = re.sub(r'[«"]?Mas,\s*\(pergunta-lhe a formiga,?\)', "— Mas (pergunta-lhe a formiga)", text)
            text = re.sub(r'(?m)^[«"]?Ah!\s*cantar\?', "— Ah! cantar?", text)

    # 2. Bernardim Ribeiro
    elif author == "Bernardim Ribeiro":
        if "Ontem pôs-se o sol" in title:
            text = text.replace("pos-se a sol", "pôs-se o sol")
            text = text.replace("tudo toma, toma o sol", "tudo torna, torna o sol")
            text = text.replace("para não tomar co tempo", "para não tornar co’o tempo")
            text = text.replace("ora a tomo a pôr", "ora a torno a pôr")
            text = text.replace("debaxo", "debaixo").replace("milhor", "melhor").replace("Todalas", "Todas as").replace("per ", "por ")
            text = re.sub(r"\bem quanto\b", "enquanto", text, flags=re.IGNORECASE)
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
            text = regroup_uniform_stanzas(text, 6)
        elif "Uns esperam a quaresma" in title:
            text = re.sub(r"\bpera\b", "para", text)
            text = re.sub(r"\beu m[’']ei\b", "eu m’hei", text)
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)

    # 3. Francisco de Sá de Miranda
    elif author == "Francisco de Sá de Miranda":
        if "Ledo em minha tristura" in title:
            text = text.replace("me defendo.\na vida", "me defendo.\n\nA vida")
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
        elif "Que remédio tomarei" in title:
            text = text.replace("matar-m'aa", "matar-me-á").replace("matar-m'ey", "matar-me-ei").replace("com vosco", "convosco")
            text = re.sub(r"\bsem vos\b", "sem vós", text)
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
        elif "Cerra a serpente os ouvidos" in title:
            text = re.sub(r"\bd[’']\s+ouvir\b", "d’ouvir", text)
            text = re.sub(r"\bminh[’']\s+alma\b", "minh’alma", text)
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
        elif "Aquela fé" in title:
            text = text.replace("em fogo a fragoa", "em fogo e frágoa").replace("enteira", "inteira").replace("ó longe e ó perto", "ao longe e ao perto")
        elif "Quando eu, Senhora" in title:
            text = text.replace("recolhe se", "recolhe-se").replace("em vos ", "em vós ").replace("ante vos,", "ante vós,")

    # 4. Francisco de Sá de Meneses — Já não posso ser contente
    elif author == "Francisco de Sá de Meneses":
        text = re.sub(r"(?m)^\s*(?:Mote|Glosa)\.?\s*$", "", text)
        text = text.replace("JA não", "Já não").replace("crecida", "crescida")
        text = regroup_uniform_stanzas(text, [4, 8, 8, 8, 8])

    # 5. Luís de Camões (all poems unified in a single branch)
    elif author == "Luís de Camões":
        if title == "Descalça vai pela neve":
            text = re.sub(r"(?m)^\s*Voltas\.?\s*$", "", text)
            if text.lstrip().startswith("Assi"):
                text = "Descalça vai pela neve:\n" + text.lstrip()
        elif "Menina dos olhos verdes" in title:
            text = re.sub(r"(?m)^\s*Voltas\.?\s*$", "", text)
        elif "Doces e claras águas" in title:
            text = text.replace("mais me achego\n", "mais me achego.\n")
            text = re.sub(r"aparto,\s*si;", "aparto, sim;", text)
        elif "Aquela triste e leda madrugada" in title:
            text = text.replace("apartada\n", "apartada;\n").replace("largo rio\n", "largo rio;\n")
            text = re.sub(r"(?m)^Em quanto\b", "Enquanto", text)
        elif "Enquanto quis Fortuna" in title:
            text = re.sub(r"(?m)^Em quanto\s+qui[sz]\s+fortuna\b", "Enquanto quis Fortuna", text)
        elif "Erros meus" in title:
            text = text.replace("ma Fortuna", "má Fortuna")
            text = text.replace("que passarão", "que passaram").replace("me ensinarão", "me ensinaram")
        elif "Sete anos de pastor Jacob servia" in title:
            text = re.sub(r"contentando-se com vel+a:", "contentando-se com vê-la:", text)
            text = re.sub(r"Mais serv[ií]ra,\s*senão f[oô]ra", "Mais servira, se não fora", text)
        elif "Busque Amor novas artes" in title:
            text = re.sub(r"Mas com quanto\b", "Mas conquanto", text)
            text = re.sub(r"na alma me t(?:ẽe|em|êm) posto", "na alma me tem posto", text)
            text = re.sub(r"Um não sei que,", "Um não sei quê,", text).replace("Hum não sei que,", "Um não sei quê,")
            text = re.sub(r"e d(?:oe|ói) não sei porque\.", "e dói não sei porquê.", text)

    # 6. Gregório de Matos
    elif author == "Gregório de Matos":
        if "Pequei, Senhor" in title:
            text = text.replace("Pequei senhor; mas não, porque", "Pequei, Senhor; mas não porque")
            text = text.replace("alia piedade", "alta piedade").replace("senhor, ovelha", "Senhor, ovelha")
        elif "Buscando a Cristo" in title:
            text = text.replace("e lágrimas abertos,", "e lágrimas cobertos,")
            text = text.replace("p'ra chamar-me\n", "p’ra chamar-me,\n")
        elif "Neste mundo é mais rico" in title:
            text = text.replace("vazio a tripa", "vazo a tripa")
        elif "À Margem de uma Fonte" in title:
            text = re.sub(r"(?m)^A uma dama dormindo[^\n]*\n+", "", text)
            text = text.replace("e rio não se ouvia,", "e o rio não se ouvia.")
            text = text.replace("tudo adora\n", "tudo adora:\n")
        elif "Anjo no nome" in title:
            text = (
                "Anjo no nome, Angélica na cara,\n"
                "Isso é ser flor, e Anjo juntamente:\n"
                "Ser Angélica flor, e Anjo florente,\n"
                "Em quem, senão em vós, se uniformara?\n\n"
                "Quem veria uma flor que a não cortara\n"
                "De verde pé, de rama florescente?\n"
                "E quem um Anjo vira tão luzente,\n"
                "Que por seu Deus o não idolatrara?\n\n"
                "Se como Anjo sois dos meus altares,\n"
                "Fôreis o meu custódio e minha guarda,\n"
                "Livrara eu de diabólicos azares.\n\n"
                "Mas vejo que, tão bela e tão galharda,\n"
                "Posto que os Anjos nunca dão pesares,\n"
                "Sois Anjo, que me tenta, e não me guarda."
            )

    # 7. Manuel Botelho de Oliveira
    elif author == "Manuel Botelho de Oliveira" and "Anarda Chorando" in title:
        text = text.replace("Em um mar leite navego", "Em um mar de leite navego")

    # 8. Cláudio Manuel da Costa & Alvarenga Peixoto & Gonzaga & Bocage
    elif author == "Cláudio Manuel da Costa":
        text = text.replace("De ver nos outra vez", "De ver-vos outra vez").replace("(eu vos peco)", "(eu vos peço)")
        text = text.replace("Achar te ", "Achar-te ").replace("encontrar te ", "encontrar-te ").replace("mostrai me ", "mostrai-me ")
        text = text.replace("entre vos,", "entre vós,").replace("destino.\n", "destino,\n")
        text = text.replace("vence os tigre por empresa", "vence os tigres, por empresa")
    elif author == "Alvarenga Peixoto":
        text = text.replace("Não lh’o mostres o rosto", "Não lho mostre o rosto").replace("Não lho mostres o rosto", "Não lho mostre o rosto")
    elif author == "Tomás António Gonzaga":
        text = text.replace("couta mão da Providência", "oculta mão da Providência")
        text = text.replace("aos que vêm pergunta", "aos que veem pergunta")
        text = text.replace("Quem te ensina, e morre", "Quem te estima, e morre")
        text = text.replace("Mal meus olhos te riam", "Mal meus olhos te viram")
        text = text.replace("Bem que a Paris não peitasse", "Bem que a Páris não peitasse")
    elif author == "Manuel Maria Barbosa du Bocage" and "Convite a Marília" in title:
        text = text.replace("afestou", "afastou").replace("Afértil", "A fértil").replace("sutilnordeste", "subtil nordeste")
        text = text.replace("campos a beleza\n", "campos a beleza,\n")

    # 9. Almeida Garrett, Alexandre Herculano, João de Lemos, Soares de Passos
    elif author == "Almeida Garrett":
        if "Gozo e Dor" in title:
            text = text.replace("Dói-me alma, sim", "Dói-me a alma, sim")
        elif "Cascais" in title:
            text = text.replace("a trapos largos", "a tragos largos")
    elif author == "Alexandre Herculano":
        if "A Rosa" in title:
            text = text.replace("innocencia.\n", "inocência,\n")
        elif "A Felicidade" in title:
            text = text.replace("harpa acordar\n", "harpa acordar.\n")
            text = text.replace("mudo suspiro,\n", "mudo suspiro.\n")
            text = re.sub(r"ao Senhor:\s*(?:[-–—\u2015]{1,2})\s*tu m[’']a d[eé]ste:", "ao Senhor: «Tu m’a deste:", text)
    elif author == "João de Lemos" and "A Lua de Londres" in title:
        text = text.replace("veceja", "viceja").replace("Temes a mesma saudade", "Temos a mesma saudade")
        text = text.replace("Foi na terra tua amada.", "Foi na terra tua amada,")
        text = text.replace("Tu vens ó lua,", "Tu vens, ó lua,")
    elif author == "Soares de Passos":
        if "Saudade" in title:
            text = re.sub(r"Mais pallida que a tua\.\.\.\s*\n+\s*Astro saudoso;", "Mais pálida que a tua… Astro saudoso;", text)
            text = text.replace("meu animo indeciso", "meu ânimo indeciso")
        elif "O Noivado do Sepulcro" in title:
            text = text.replace("sem vingança ter!\n", "sem vingança ter!»\n")
            text = text.replace("no céo a lua?\n", "no céu a lua?»\n").replace("no céu a lua?\n", "no céu a lua?»\n")
            text = text.replace("recordação fatal!\n", "recordação fatal!»\n")
    elif author == "José da Silva Maia Ferreira":
        if "Amo o Silêncio da Noite" in title:
            text = text.replace("meiga poesia:»", "meiga poesia!»").replace('meiga poesia:"', 'meiga poesia!"')
            text = regroup_uniform_stanzas(text, 8)
        elif "Benguelinha!" in title:
            text = text.replace("Na tua prisão\n\nAi! tem compaixão", "Na tua prisão,\nAi! tem compaixão,")
            text = re.sub(r"Ouvi[ou] a sorrir\s*[-–—\u2015]+", "Ouviu a sorrir:", text)
            text = re.sub(r"Que d[’']alma senti[ou]!\s*[-–—\u2015]+\s*$", "Que d’alma sentiu!", text.strip())
        elif "Uma Noite de Natal" in title:
            text = re.sub(
                r"Clamando\s*[-–—\u2015]+\s*Jesus!\s*[-–—\u2015]+\s*Virgem San[ct]a Maria!\s*[-–—\u2015]+",
                "Clamando: «Jesus! Virgem Santa Maria!»",
                text,
            )
            text = regroup_uniform_stanzas(text, [11, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4])

    elif author == "Maria Firmina dos Reis" and "Uma Tarde no Cumã" in title:
        text = text.replace("destas praias nuas\n", "destas praias nuas;\n")
        text = text.replace("dessas fases tuas.", "dessas frases tuas.")

    elif author == "Bernardo Guimarães" and "Aqui neste arvoredo" in title:
        text = re.sub(r"Nos v[êe]e?m\.", "Nos veem.", text)

    elif author == "Junqueira Freire" and title == "Pedido":
        text = text.replace("olhos dalma", "olhos d’alma")

    # 10. Gonçalves Dias
    elif author == "Gonçalves Dias":
        if "Canção do Exílio" in title:
            text = re.sub(r"v[aá]rzeas tem mais", "várzeas têm mais", text)
            text = text.replace("bosques tem mais", "bosques têm mais")
        elif "A Noite" in title:
            text = text.replace("ollios", "olhos")
        elif "Inocência" in title:
            text = text.replace("\ncomo a rosa,", "\nComo a rosa,")
        elif "Recordação" in title:
            text = text.replace("\npor que de os ver", "\nPorque de os ver")
        elif "Leito de Folhas Verdes" in title:
            text = re.sub(r"(?m)^Porque tardas,\s*Jat[yi]r", "Por que tardas, Jatir", text)
            text = text.replace("cobri zeloza.", "cobri zelosa").replace("respira-sc", "respira-se")
            text = text.replace("nunca virão,", "nunca viram,").replace("Não sentirão meus", "Não sentiram meus")
            text = text.replace("me apertarão", "me apertaram.").replace("bogarî", "bogari").replace("arasoya", "arasoia").replace("Jatyr", "Jatir").replace("Tupan", "Tupã")
        elif "O Canto do Índio" in title:
            text = text.replace("Porque cu te visse", "Porque eu te visse").replace("scos ", "seus ").replace("sco ", "seu ")
            text = text.replace("os teos,", "os teus,")
        elif "O Canto do Guerreiro" in title:
            text = text.replace("Quem la que me", "Quem há que me").replace("A frexa implumada.", "A frecha emplumada,")
            text = text.replace("canta seos feitos.", "canta seus feitos").replace("viverão,", "viveram,").replace("strújo", "estrujo")
            text = text.replace("uma preza", "uma presa")
            text = text.replace("Com mais valentia,\n\nQuem golpes daria", "Com mais valentia,\nQuem golpes daria")
            text = text.replace("affronte?!\n\nA onça raivosa", "afronte?!\nA onça raivosa")
            text = text.replace("D’uma ave a cantar.\n\nSão elles", "D’uma ave a cantar:\nSão eles")
            if not text.lstrip().startswith("I."):
                text = "I.\n" + text.lstrip()
            text = re.sub(r"(?m)^([IVX]+)\.\n", r"\1\n\n", text)

    # 11. Luís Gama, Álvares de Azevedo, Casimiro de Abreu, Fagundes Varela, Castro Alves
    elif author == "Luís Gama":
        if "A Cativa" in title:
            text = text.replace("Não te afastes lhe supplico", "Não te afastes, lhe suplico").replace("treine a flor", "treme a flor").replace("Dulios", "Dúlios").replace("assetinado", "acetinado")
        elif "O Coleirinho" in title:
            text = re.sub(r"^Assim o escravo[^\n]*\n+\s*Tibulo\.?\s*\n+", "", text.strip())
            text = text.replace("Colleirinho", "Coleirinho").replace("ferròs", "ferros").replace("dulia", "dúlia")
            text = regroup_uniform_stanzas(text, 8)
        elif "Lá Vai Verso!" in title:
            text = text.replace("a vidos", "ávidos").replace("A’ s", "Às").replace("d’altas cayumbas", "d’altas caiumbas")
            text = re.sub(r"(?m)^[’']?Obscuro poder", "O obscuro poder", text)
            text = text.replace("que presa a ", "que preza a ")
            text = regroup_uniform_stanzas(text, 8)

    elif author == "Álvares de Azevedo":
        if title == "Cantiga":
            text = text.replace("santinha,\n\nQue não sonha", "santinha,\nQue não sonha")
            if not text.lstrip().startswith("I\n"):
                text = "I\n\n" + text.lstrip()
        elif "Namoro a Cavalo" in title:
            text = text.replace("vida maldada", "vida malfadada")
            text = text.replace("A minha namorada na janela", "À minha namorada na janela")
            text = regroup_uniform_stanzas(text, 4)
        elif "Se Eu Morresse Amanhã" in title:
            text = regroup_uniform_stanzas(text, 4)
        elif "Lembrança de Morrer" in title:
            text = text.replace("— e dessas sombras", "— é dessas sombras").replace("Protejei", "Protegei")
            text = text.replace("na vida. -", "na vida.")
            text = regroup_uniform_stanzas(text, 4)
        elif "Pálida, à luz" in title:
            text = text.replace("Pálida, a luz", "Pálida, à luz").replace("maré das água ", "maré das águas ")
        elif "Já da morte o palor" in title:
            text = text.replace("na escuridade,", "na escuridade.")
            text = format_sonnet_4433(text)
        elif "Meu Sonho" in title:
            text = text.replace("debruças no dorso...\n\nE galopas", "debruças no dorso…\nE galopas")
        elif "Meu Anjo" in title:
            text = text.replace("minuto,...", "minuto…")

    elif author == "Casimiro de Abreu":
        if "Primaveras" in title:
            text = text.replace("intumesce o seio\n", "intumesce o seio.\n")
            text = text.replace("\nII\n", "\nII\n\n")
            if not text.lstrip().startswith("I\n"):
                text = "I\n\n" + text.lstrip()
        elif "Juriti" in title:
            text = re.sub(r"f[eé]rvido lamento", "férvido lamento", text)
        elif "Se eu tenho de morrer" in title or "Canção do Exílio" in title:
            if text.rstrip().endswith("não seja já"):
                text = re.sub(r"não seja já(\s*\n[^\n]+\n[^\n]+)$", r"não seja já!\1", text.rstrip())
            text = text.replace("não seja já\nEu quero", "não seja já!\nEu quero")
        elif "Na Rede" in title:
            text = text.replace("das roupa ", "das roupas ").replace("sonho de amores.", "sonho de amores,")
        elif "Amor e Medo" in title:
            text = re.sub(r"trah?[ií]-me no fatal", "traí-me no fatal", text)
            if not text.lstrip().startswith("I\n"):
                text = "I\n\n" + text.lstrip()

    elif author == "Fagundes Varela":
        if "O Sabiá" in title and not text.rstrip().endswith((".", "!", "?", "…")):
            text = text.rstrip() + "."
        elif "O Vagalume" in title:
            text = text.replace("hastea", "haste").replace("clicia", "clícia")
        elif "Tristeza" in title:
            text = text.replace("coroada a fronte\n", "coroada a fronte;\n")

    elif author == "Castro Alves":
        if "As Duas Flores" in title:
            text = regroup_uniform_stanzas(text, 6)
        elif "O Gondoleiro do Amor" in title:
            text = re.sub(r"^BARCAROLA\s*\n+—\s*DAMA NEGRA\s*—\s*\n+", "", text.strip())
            text = text.replace("no langor.", "no langor,").replace("na tréva é um astro.", "na treva é um astro,")
        elif "Teresa" in title:
            text = text.replace("Era a a pallida", "Era a pálida").replace("murmurou-me: Adeus!", "murmurou-me: — Adeus!")
            text = re.sub(r"s[eé]c[’'′]los de del[ií]rio(?:\.{3}|…)?", "séc’los de delírio…", text)
            text = regroup_uniform_stanzas(text, 6)
        elif "Mocidade e Morte" in title:
            text = text.replace("lhe lamenta.\n\nAi! morrer", "lhe lamenta.\nAi! morrer")
            text = text.replace("Asphaltita", "Asfaltita").replace("Tantalo", "Tântalo")
        elif "A Canção do Africano" in title:
            text = text.replace('"0 sol', '"O sol').replace("0 sol", "O sol")
            text = re.sub(r"\n+(O escravo então foi deitar-se)", r"\n\n\1", text)
        elif "Vozes d’África" in title:
            text = re.sub(r"(?m)^(?:O[’']\s*)?Ganges amoroso", "O Ganges amoroso", text)
            text = re.sub(r"(?m)^(?:O[’']\s*)?Universo ap[oó]s e", "O Universo após e", text)
            text = re.sub(r"(?m)^talvez", "Talvez", text)
            text = re.sub(r"Que desce de E(?:ph|f)raim\.?\s*$", "Que desce de Efraim.", text, flags=re.MULTILINE)
            text = re.sub(r'([«"])C(?:ham|ão)!', r"\1Cam!", text)
        elif "O Laço de Fita" in title:
            text = text.replace("c′ròa", "c’roa").replace("c’ròa", "c’roa")
            text = regroup_uniform_stanzas(text, 5)

    # 12. Machado de Assis, Antero, Gomes Leal, Crespo, Cesário, Alberto de Oliveira, Raimundo Correia, Bilac, Vicente de Carvalho, Francisca Júlia
    elif author == "Machado de Assis":
        if "A Mosca Azul" in title:
            text = text.replace("Então elle, estende a mão", "Então ele, estendendo a mão")
            text = text.replace("todo o amor que tem lhe dão", "todo o amor que têm lhe dão")
            text = text.replace("nayras", "nairas").replace("ethiopes", "etíopes").replace("Vischnu", "Visnu")
            text = regroup_uniform_stanzas(text, 4)
        elif "Mundo Interior" in title:
            text = text.replace("e o gesto que intimida\n", "e o gesto que intimida:\n")
        elif "Quando Ela Fala" in title:
            text = re.sub(r"^She speaks[\s\S]*?Shakesp\.?\s*\n+", "", text.strip())
            text = text.replace("Pudeste eu eternamente", "Pudesse eu eternamente")
            text = text.replace("semi-morta.", "semimorta,").replace("semimorta.", "semimorta,")
            text = regroup_uniform_stanzas(text, 4)

    elif author == "Antero de Quental":
        if "Redenção" in title:
            lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
            if len(lines) == 28:
                text = format_sonnet_4433("\n".join(lines[:14]))
        elif "Hino à Razão" in title:
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
        elif "Noturno" in title:
            text = text.replace("Buscando. entre visões", "Buscando, entre visões")
        elif "Tormento do Ideal" in title:
            text = text.replace("Tropéço", "Tropeço").replace("palido", "pálido")

    elif author == "Gomes Leal":
        if "À Pomba que Voou" in title:
            text = text.replace("Comtemplando", "Contemplando").replace("trístes", "tristes").replace("raizes", "raízes")
            text = text.replace("Foste-te luz", "Foste-te, ó luz")
        elif "Palácios Antigos" in title:
            text = re.sub(r"^A Anthero[^\n]*\n+", "", text.strip())
            text = text.replace("castellãs as gothicas", "castelãs, às góticas").replace("corredôres", "corredores").replace("noute", "noite")

    elif author == "Gonçalves Crespo":
        if "O Velhinho" in title:
            text = re.sub(r"^A J\.\s*Cesar Machado\s*\n+", "", text.strip())
            text = text.replace("juncaes do brejo.", "juncais do brejo,").replace("extende", "estende")
        elif "Ad Agros" in title:
            text = text.replace("arômas", "aromas").replace("Seguir-nos-hão", "Seguir-nos-ão")
        elif "Olhos de Judia" in title:
            text = re.sub(r"Nos teus olhos,?\s*por[eé]m,?\s*venusta semi-?deia,?", "Nos teus olhos, porém, venusta semideia,", text)

    elif author == "Guerra Junqueiro" and "Eiras ao Luar" in title:
        text = text.replace("Vem lá de campos maninhos", "Vêm lá de campos maninhos")

    elif author == "Cesário Verde":
        if "Contrariedades" in title:
            text = text.replace("Não lhes convêm", "Não lhes convém")
            text = text.replace("Todas as minhas obras\n", "Todas as minhas obras.\n")
        elif "Manhãs Brumosas" in title:
            text = re.sub(r"[eé]poca e banhos", "época de banhos", text)
        elif "Esplêndida" in title:
            text = text.replace("ficariam ofuscadas\n", "ficariam ofuscadas.\n")
            text = text.replace("apunhalou,\n", "apunhalou\n")
            text = text.replace("com reseta", "com roseta").replace("Desejado o lugar", "Desejando o lugar")

    elif author == "Alberto de Oliveira":
        if "A Janela e o Sol" in title:
            text = text.replace("E, fechando mais,", "E, fechando-se mais,")
        elif "Aspiração" in title:
            text = text.replace("\ne estranho sentimento", "\nE estranho sentimento")
            text = text.replace("velo lá em cima eu só\n", "velo lá em cima eu só,\n")
            text = text.replace("borrascas tremedas", "borrascas tremendas")

    elif author == "Raimundo Correia":
        if "Banzo" in title:
            text = text.replace("estrelada das árvores", "estralada das árvores")
        elif "Plenilúnio" in title:
            text = text.replace("Astros dos loucos", "Astro dos loucos").replace("lua cheia.", "lua cheia,")
            text = text.replace("— Caçoilas de ópio, de embriaguez\n— Evaporaram", "— Caçoilas de ópio, de embriaguez —\nEvaporaram")
            text = regroup_uniform_stanzas(text, [5, 4, 5, 4, 5, 4, 5, 4, 5, 4, 5, 4])

    elif author == "Olavo Bilac":
        if "Profissão de Fé" in title:
            text = text.replace("Blasfemo>", "Blasfemo,").replace("o escudo>", "o escudo,")
        elif "Língua Portuguesa" in title:
            text = text.replace("Ultima flor", "Última flor")
        elif "Música Brasileira" in title:
            text = text.replace("Tens, as vezes,", "Tens, às vezes,")
        elif "A um Poeta" in title:
            text = text.replace("gemea", "gêmea").replace("na fabrica ", "na fábrica ")
        elif "Beijo Eterno" in title:
            text = text.replace('"Que beijo, irmã! Pudesses ver com que ardor', '"Que beijo, irmã!\nPudesses ver com que ardor')
            text = regroup_uniform_stanzas(text, 8)

    elif author == "Vicente de Carvalho":
        if "Olhos Verdes" in title:
            text = text.replace("Afia a brisa", "Afla a brisa").replace("côr do mar\n", "cor do mar,\n")

    elif author == "Francisca Júlia" and "Musa Impassível" in title:
        text = text.replace("hemistichio", "hemistíquio")

    # 13. Symbolists (Cruz e Sousa, António Nobre, Camilo Pessanha, Alphonsus, Auta, Augusto dos Anjos, Ronald)
    elif author == "Cruz e Sousa":
        if "Assim Seja!" in title:
            text = text.replace("do Sever cumprido", "do Dever cumprido")
        elif "Triunfo Supremo" in title:
            text = text.replace("trágicoa flagelos", "trágicos flagelos")
        elif "Vida Obscura" in title:
            text = text.replace("NinguémTe viu", "Ninguém te viu")
        elif "Cárcere das Almas" in title:
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
        elif "Lésbia" in title:
            text = text.replace("arômas", "aromas")
        elif "Antífona" in title:
            text = text.replace("Indeffiniveis", "Indefiníveis").replace("diluidos", "diluídos").replace("alacres", "álacres")
        elif "Acrobata da Dor" in title:
            text = text.replace("gavrochc", "gavroche").replace("musculos", "músculos")
            if not text.rstrip().endswith(("!", ".")):
                text = text.rstrip() + "!"
        elif "Cristais" in title:
            text = text.replace("Éra", "Era").replace("éram", "eram")

    elif author == "António Nobre":
        if "À Luz da Lua" in title:
            text = text.replace("Iamos", "Íamos")
        elif "Paz!" in title:
            text = text.replace("suspportar-se", "suportar-se")
        elif "Poveiro" in title:
            text = text.replace(", si o barco", ", se o barco")
        elif "Balada do Caixão" in title:
            text = text.replace("Ponteia e coze", "Ponteia e cose")
            text = re.sub(r"debruados de vell?udo\n", "debruados de veludo,\n", text)
        elif "Menino e Moço" in title:
            text = text.replace("S.ta} Aguia", "Santa Águia").replace("vizão", "visão").replace("aguias", "águias")
        elif "Enterro de Ofélia" in title:
            text = text.replace("Morreu, Vae", "Morreu. Vai")
            text = re.sub(r"\bn[’'′]?esse habito\b", "nesse hábito", text)
        elif "Os Figos Pretos" in title:
            text = text.replace("Ninguem nos quer, vos ama", "Ninguém vos quer, vos ama")
            text = text.replace("No sitio onde", "No sítio onde").replace("vinde de hi ver-nos", "vinde daí ver-nos")
            text = text.replace("darà", "dará").replace("là ", "lá ").replace("màs ", "más ").replace("Serà", "Será")
            text = text.replace("vos dao nada", "vos dão nada").replace("Vos daes", "Vós dais")
            text = text.replace("leito da bodas", "leito de bodas").replace("traz de vós", "trás de vós")
            if text.rstrip().endswith("depois"):
                text = text.replace("E os berços, depois\n", "E os berços, depois.\n")
            text = text.replace("E os berços, depois\n", "E os berços, depois.\n")
        elif "Memória" in title:
            text = text.replace("jà", "já").replace("cà ", "cá ").replace("là ", "lá ").replace("quem ve o sol", "quem vê o sol")
            text = text.replace("idas magoas", "idas mágoas")
            text = format_sonnet_4433(text)

    elif author == "Camilo Pessanha":
        if "Floriram por engano" in title:
            text = text.replace("Prescrutaram", "Perscrutaram")
        elif "Fonógrafo" in title:
            text = text.replace("Vivido e agro", "Vívido e agro")
        elif "Ao longe os barcos de flores" in title:
            text = regroup_uniform_stanzas(text, [4, 4, 3, 2])

    elif author == "Alphonsus de Guimaraens":
        if "Ismália" in title:
            text = text.replace("Ysmalia", "Ismália")
        elif "Sempre vivi" in title:
            text = text.replace("fi castes", "ficastes")
        elif "Minh’alma é a torre de uma igreja" in title:
            text = text.replace("que não conheço.)", "que não conheço)")
        elif "Hão de chorar por ela" in title:
            text = text.replace("Porque não vieram juntos?", "Por que não vieram juntos?")
        elif "Cisnes Brancos" in title:
            text = text.replace("Porque viestes,", "Por que viestes,")

    elif author == "Auta de Souza":
        if title == "Natal":
            text = re.sub(r"^A['’]s moças da Serra\s*\n+", "", text.strip())
        elif "Ao Cair da Noite" in title:
            text = re.sub(r"^AO CAHIR DA NOITE\s*\n+", "", text.strip())
            text = re.sub(r"^A Maria Emilia Loureiro\s*\n+", "", text.strip())
            text = text.replace("na seio", "no seio").replace("contricta", "contrita").replace("A duvida ", "A dúvida ")
        elif "À Alma de Minha Mãe" in title:
            text = text.replace("Aí! se eu", "Ai! se eu")

    elif author == "Augusto dos Anjos":
        if "Budismo Moderno" in title:
            text = re.sub(r"tesoura,\s*e\.\s+córte", "tesoura, e… corte", text)
        elif "Vandalismo" in title:
            text = re.sub(r"cathedraes immensas\n|catedrais imensas\n", "catedrais imensas,\n", text)
        elif "Psicologia de um Vencido" in title:
            text = text.replace("A influencia má", "A influência má")
        elif "Solitário" in title:
            text = re.sub(r"E eu sah?i,", "E eu saí,", text)

    elif author == "Eduardo Guimaraens" and "Sob os Teus Olhos" in title:
        text = text.replace("duvida infantil", "dúvida infantil")

    elif author == "Ronald de Carvalho":
        if "Lâmpada Noturna" in title:
            text = text.replace("mím", "mim")
        elif "Sentido" in title:
            text = text.replace("naufrágo", "naufrago")
        lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
        text = "\n".join(lines)

    # 14. Modernists (Pessoa, Caeiro, Reis, Campos, Sá-Carneiro, Florbela, Mário de Andrade)
    elif author == "Fernando Pessoa":
        if title == "Abdicação":
            text = text.replace("\nque voluntariamente", "\nQue voluntariamente")
            text = text.replace("feitos em pedaços\n", "feitos em pedaços.\n")
        elif "Ela canta, pobre ceifeira" in title:
            text = text.replace("incerteza voz", "incerta voz")
            text = text.replace("Derrama o meu coração", "Derrama no meu coração")
            text = regroup_uniform_stanzas(text, 8)
        elif "O Menino da Sua Mãe" in title:
            text = text.replace("Raia-lhe a farda o sangue\n", "Raia-lhe a farda o sangue.\n")
            text = re.sub(
                r"Dera-lh[ea] a mãe\.\s*Está inteira\s*\n[EÉ] boa a cigarreira[,.;]?",
                "Dera-lha a mãe. Está inteira\nE boa a cigarreira.",
                text,
            )
        elif title == "Mar Português":
            text = text.replace("resaram", "rezaram")

    elif author == "Alberto Caeiro":
        if "A espantosa realidade" in title:
            text = text.replace("muitos mais. naturalmente.", "muitos mais, naturalmente.")
        elif "Quando vier a Primavera" in title:
            text = text.replace("importância nenhuma\n", "importância nenhuma.\n")
            if text.rstrip().endswith("importância nenhuma"):
                text = text.rstrip() + "."
        elif "Guardador de Rebanhos, X" in title:
            text = text.replace("«Que é, vento,", "«Que é vento,")
        elif "Se eu morrer novo" in title:
            text = text.replace("estava chovendo (E nunca a outra cousa),", "estava chovendo\n(E nunca a outra cousa),")
        elif "Guardador de Rebanhos, I " in title or title.endswith("I («Eu nunca guardei rebanhos»)"):
            text = text.replace("desejos\n", "desejos.\n").replace("ambição minha\n", "ambição minha.\n")
        elif "Guardador de Rebanhos, IX" in title:
            text = text.replace("gozá-lo tanto.\n", "gozá-lo tanto,\n")

    elif author == "Ricardo Reis":
        if "As rosas amo" in title:
            text = text.replace("volucres", "vólucres")

    elif author == "Álvaro de Campos":
        if "Soneto Já Antigo" in title:
            lines = [ln[0].upper() + ln[1:] if ln and ln[0].islower() else ln for ln in text.split("\n")]
            text = "\n".join(lines)
        elif title == "Aniversário":
            text = text.replace("a.olhar", "a olhar")
        elif "Lisbon Revisited (1926)" in title:
            text = text.replace("aguardam-me naufrago", "aguardam-me náufrago")
            text = text.replace("\nou que palmares", "\nOu que palmares")
            text = text.replace("e a voltar.\nE aqui de novo", "e a voltar,\nE aqui de novo")

    elif author == "Mário de Sá-Carneiro":
        if title == "Álcool":
            text = text.replace("dor genial me eterizo", "dor genial eu me eterizo")
        elif title == "Partida":
            text = text.replace("prostrados em rezar", "prostrados rezar").replace("revôlta", "revolta")

    elif author == "Florbela Espanca":
        if "Fanatismo" in title:
            text = text.replace('"Tudo no mundo é frágil, tudo passa...\n', '«Tudo no mundo é frágil, tudo passa…»\n')
            text = text.replace("«Tudo no mundo é frágil, tudo passa…\n", "«Tudo no mundo é frágil, tudo passa…»\n")
        elif title == "Fumo":
            text = text.replace("ó meu amor pelos espaços,", "ó meu amor, pelos espaços,")

    elif author == "Mário de Andrade":
        if title == "Sambinha":
            text = text.replace("escuta-las", "escutá-las").replace("italo-brasileira", "ítalo-brasileira").replace("africo-brasileira", "áfrico-brasileira")

    return text
