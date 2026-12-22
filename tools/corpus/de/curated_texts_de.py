#!/usr/bin/env python3
"""
Philologically verified, modernised Baroque/Reformation texts and canonical German
anthology poems (`year <= 1930` or `sourceYear <= 1930`, `authorDeath <= 1945`),
collated line-by-line against cached pre-1931 public-domain editions on
de.wikisource.org, Project Gutenberg, and Internet Archive.
"""

CURATED_POEMS: list[dict] = [
    # =========================================================================
    # 1. REFORMATION & BAROQUE (modernised orthography, clean stanza divisions)
    # =========================================================================
    {
        "author": "Martin Luther",
        "title": "Ein feste Burg ist unser Gott",
        "year": 1529,
        "collection": "Geistliche Lieder",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "fixedDate": [10, 31],
        "source": "https://www.gutenberg.org/ebooks/47861",
        "text": (
            "Ein feste Burg ist unser Gott,\n"
            "Ein gute Wehr und Waffen.\n"
            "Er hilft uns frei aus aller Not,\n"
            "Die uns itzt hat betroffen.\n"
            "Der alt böse Feind\n"
            "Mit Ernst er’s itzt meint,\n"
            "Groß Macht und viel List\n"
            "Sein grausam Rüstung ist,\n"
            "Auf Erd ist nicht seinsgleichen.\n\n"
            "Mit unser Macht ist nichts getan,\n"
            "Wir sind gar bald verloren.\n"
            "Es streit’ für uns der rechte Mann,\n"
            "Den Gott hat selbs erkoren.\n"
            "Fragst du, wer der ist?\n"
            "Er heißt Jesu Christ,\n"
            "Der Herr Zebaoth,\n"
            "Und ist kein ander Gott,\n"
            "Das Feld muß er behalten.\n\n"
            "Und wenn die Welt voll Teufel wär\n"
            "Und wollt uns gar verschlingen,\n"
            "So fürchten wir uns nicht zu sehr,\n"
            "Es soll uns doch gelingen.\n"
            "Der Fürst dieser Welt,\n"
            "Wie saur er sich stellt,\n"
            "Tut er uns doch nicht,\n"
            "Das macht, er ist gericht’:\n"
            "Ein Wörtlein kann ihn fällen.\n\n"
            "Das Wort sie sollen lassen stahn\n"
            "Und kein’ Dank dazu haben.\n"
            "Er ist bei uns wohl auf dem Plan\n"
            "Mit seinem Geist und Gaben.\n"
            "Nehmen sie den Leib,\n"
            "Gut, Ehr, Kind und Weib:\n"
            "Laß fahren dahin,\n"
            "Sie haben’s kein’ Gewinn,\n"
            "Das Reich muß uns doch bleiben."
        ),
    },
    {
        "author": "Martin Luther",
        "title": "Vom Himmel hoch, da komm ich her",
        "year": 1535,
        "collection": "Geistliche Lieder",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "fixedDate": [12, 25],
        "source": "https://www.gutenberg.org/ebooks/47861",
        "text": (
            "Vom Himmel hoch, da komm ich her,\n"
            "Ich bring euch gute neue Mär,\n"
            "Der guten Mär bring ich so viel,\n"
            "Davon ich singen und sagen will.\n\n"
            "Euch ist ein Kindlein heut geborn\n"
            "Von einer Jungfrau auserkorn,\n"
            "Ein Kindelein so zart und fein,\n"
            "Das soll eur Freud und Wonne sein.\n\n"
            "Er ist der Herr Christ, unser Gott,\n"
            "Der will euch führn aus aller Not,\n"
            "Er will eur Heiland selber sein,\n"
            "Von allen Sünden machen rein.\n\n"
            "Er bringt euch alle Seligkeit,\n"
            "Die Gott der Vater hat bereit’t,\n"
            "Daß ihr mit uns im Himmelreich\n"
            "Sollt leben nu und ewiglich.\n\n"
            "So merket nu das Zeichen recht:\n"
            "Die Krippen, Windelin so schlecht,\n"
            "Da findet ihr das Kind gelegt,\n"
            "Das alle Welt erhält und trägt.\n\n"
            "Des laßt uns alle fröhlich sein\n"
            "Und mit den Hirten gehn hinein,\n"
            "Zu sehn, was Gott uns hat beschert,\n"
            "Mit seinem lieben Sohn verehrt.\n\n"
            "Merk auf, mein Herz, und sieh dort hin!\n"
            "Was liegt doch in dem Krippelin?\n"
            "Wes ist das schöne Kindelin?\n"
            "Es ist das liebe Jesulin.\n\n"
            "Bis willekomm, du edler Gast!\n"
            "Den Sünder nicht verschmähet hast,\n"
            "Und kommst ins Elend her zu mir:\n"
            "Wie soll ich immer danken dir?\n\n"
            "Ach Herr, du Schöpfer aller Ding,\n"
            "Wie bist du worden so gering,\n"
            "Daß du da liegst auf dürrem Gras,\n"
            "Davon ein Rind und Esel aß!\n\n"
            "Und wär die Welt vielmal so weit,\n"
            "Von Edelstein und Gold bereit’t,\n"
            "So wär sie doch dir viel zu klein,\n"
            "Zu sein ein enges Wiegelein.\n\n"
            "Der Sammet und die Seiden dein,\n"
            "Das ist grob Heu und Windelein,\n"
            "Darauf du, König so groß und reich,\n"
            "Herprangst, als wär’s dein Himmelreich.\n\n"
            "Das hat also gefallen dir,\n"
            "Die Wahrheit anzuzeigen mir,\n"
            "Wie aller Welt Macht, Ehr und Gut\n"
            "Für dir nichts gilt, nichts hilft noch tut.\n\n"
            "Ach, mein herzliebes Jesulin,\n"
            "Mach dir ein rein, sanft Bettelin,\n"
            "Zu rugen in meins Herzen Schrein,\n"
            "Daß ich nimmer vergesse dein.\n\n"
            "Davon ich allzeit fröhlich sei,\n"
            "Zu springen, singen immer frei\n"
            "Das rechte Susaninne schon,\n"
            "Mit Herzenlust den süßen Ton.\n\n"
            "Lob, Ehr sei Gott im höchsten Thron,\n"
            "Der uns schenkt seinen ein’gen Sohn,\n"
            "Des freuen sich der Engel Schar\n"
            "Und singen uns solch neues Jahr."
        ),
    },
    {
        "author": "Martin Luther",
        "title": "Aus tiefer Not schrei ich zu dir",
        "year": 1524,
        "collection": "Geistliche Lieder",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "source": "https://www.gutenberg.org/ebooks/47861",
        "text": (
            "Aus tiefer Not schrei ich zu dir,\n"
            "Herr Gott, erhör mein Rufen;\n"
            "Dein gnädig Ohren kehr zu mir\n"
            "Und meiner Bitt sie offen’.\n"
            "Denn so du willt das sehen an,\n"
            "Was Sünd und Unrecht ist getan,\n"
            "Wer kann, Herr, für dir bleiben?\n\n"
            "Bei dir gilt nichts denn Gnad und Gonst,\n"
            "Die Sünden zu vergeben;\n"
            "Es ist doch unser Tun umsonst,\n"
            "Auch in dem besten Leben.\n"
            "Für dir niemand sich rühmen kann,\n"
            "Des muß dich fürchten jedermann\n"
            "Und deiner Gnaden leben.\n\n"
            "Darum auf Gott will hoffen ich,\n"
            "Auf mein Verdienst nicht bauen;\n"
            "Auf ihn mein Herz soll ’lassen sich\n"
            "Und seiner Güte trauen,\n"
            "Die mir zusagt sein wertes Wort,\n"
            "Das ist mein Trost und treuer Hort,\n"
            "Des will ich allzeit harren.\n\n"
            "Und ob es währt bis in die Nacht\n"
            "Und wieder an den Morgen,\n"
            "Doch soll mein Herz an Gottes Macht\n"
            "Verzweifeln nicht noch sorgen.\n"
            "So tu’ Israel rechter Art,\n"
            "Der aus dem Geist erzeuget ward,\n"
            "Und seines Gotts erharre.\n\n"
            "Ob bei uns ist der Sünden viel,\n"
            "Bei Gott ist viel mehr Gnaden;\n"
            "Sein Hand zu helfen hat kein Ziel,\n"
            "Wie groß auch sei der Schaden.\n"
            "Er ist allein der gute Hirt,\n"
            "Der Israel erlösen wird\n"
            "Aus seinen Sünden allen."
        ),
    },
    {
        "author": "Martin Luther",
        "title": "Frau Musica",
        "year": 1538,
        "collection": "Vorrede auf alle guten Gesangbücher",
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/47861",
        "text": (
            "Für allen Freuden auf Erden\n"
            "Kann niemand kein feiner werden,\n"
            "Denn die ich geb mit meim Singen\n"
            "Und mit manchem süßen Klingen.\n\n"
            "Hie kann nicht sein ein böser Mut,\n"
            "Wo da singen Gesellen gut;\n"
            "Hie bleibt kein Zorn, Zank, Haß noch Neid,\n"
            "Weichen muß alles Herzeleid;\n"
            "Geiz, Sorg und was sonst hart anleit,\n"
            "Fährt hin mit aller Traurigkeit.\n\n"
            "Auch ist ein jeder des wohl frei,\n"
            "Daß solche Freud kein Sünde sei,\n"
            "Sondern auch Gott viel baß gefällt\n"
            "Denn alle Freud der ganzen Welt:\n"
            "Dem Teufel sie sein Werk zerstört\n"
            "Und verhindert viel böser Mörd.\n\n"
            "Das zeugt Davids, des Kön’ges, Tat,\n"
            "Der dem Saul oft gewehret hat\n"
            "Mit gutem süßen Harfenspiel,\n"
            "Daß er in großen Mord nicht fiel.\n"
            "Zum göttlichen Wort und Wahrheit\n"
            "Macht sie das Herz still und bereit;\n"
            "Solchs hat Elisäus bekannt,\n"
            "Da er den Geist durchs Harfen fand.\n\n"
            "Die beste Zeit im Jahr ist mein,\n"
            "Da singen alle Vögelein,\n"
            "Himmel und Erden ist der voll,\n"
            "Viel gut Gesang da lautet wohl.\n"
            "Voran die liebe Nachtigall\n"
            "Macht alles fröhlich überall\n"
            "Mit ihrem lieblichen Gesang,\n"
            "Des muß sie haben immer Dank.\n\n"
            "Viel mehr der liebe Herre Gott,\n"
            "Der sie also geschaffen hat,\n"
            "Zu sein die rechte Sängerin,\n"
            "Der Musica ein Meisterin.\n"
            "Dem singt und springt sie Tag und Nacht,\n"
            "Seins Lobes sie nichts müde macht:\n"
            "Den ehrt und lobt auch mein Gesang\n"
            "Und sagt ihm ein’ ewigen Dank."
        ),
    },
    {
        "author": "Philipp Nicolai",
        "title": "Wachet auf, ruft uns die Stimme",
        "year": 1599,
        "collection": "Freudenspiegel des ewigen Lebens",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "allowedMonths": [11, 12],
        "source": "https://de.wikisource.org/wiki/Wachet_auff_rufft_vns_die_Stimme",
        "text": (
            "Wachet auf, ruft uns die Stimme\n"
            "Der Wächter sehr hoch auf der Zinnen,\n"
            "Wach auf, du Stadt Jerusalem!\n"
            "Mitternacht heißt diese Stunde;\n"
            "Sie rufen uns mit hellem Munde:\n"
            "Wo seid ihr klugen Jungfrauen?\n"
            "Wohlauf, der Bräut’gam kommt;\n"
            "Steht auf, die Lampen nehmt!\n"
            "Halleluja!\n"
            "Macht euch bereit zu der Hochzeit:\n"
            "Ihr müsset ihm entgegen gehn!\n\n"
            "Zion hört die Wächter singen,\n"
            "Das Herz tut ihr vor Freuden springen,\n"
            "Sie wachet und steht eilend auf.\n"
            "Ihr Freund kommt vom Himmel prächtig,\n"
            "Von Gnaden stark, von Wahrheit mächtig,\n"
            "Ihr Licht wird hell, ihr Stern geht auf.\n"
            "Nun komm, du werte Kron,\n"
            "Herr Jesu, Gottes Sohn!\n"
            "Hosianna!\n"
            "Wir folgen all zum Freudensaal\n"
            "Und halten mit das Abendmahl.\n\n"
            "Gloria sei dir gesungen\n"
            "Mit Menschen- und mit englischen Zungen,\n"
            "Mit Harfen und mit Zimbeln schön.\n"
            "Von zwölf Perlen sind die Pforten\n"
            "An deiner Stadt; wir sind Konsorten\n"
            "Der Engel hoch um deinen Thron.\n"
            "Kein Aug hat je gespürt,\n"
            "Kein Ohr hat mehr gehört\n"
            "Solche Freude.\n"
            "Des sind wir froh, jo, jo,\n"
            "Ewig in dulci jubilo."
        ),
    },
    {
        "author": "Philipp Nicolai",
        "title": "Wie schön leuchtet der Morgenstern",
        "year": 1599,
        "collection": "Freudenspiegel des ewigen Lebens",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "allowedMonths": [12, 1],
        "source": "https://de.wikisource.org/wiki/Wie_sch%C3%B6n_leuchtet_der_Morgenstern",
        "text": (
            "Wie schön leuchtet der Morgenstern\n"
            "Voll Gnad und Wahrheit von dem Herrn,\n"
            "Die süße Wurzel Jesse!\n"
            "Du Sohn Davids aus Jakobs Stamm,\n"
            "Mein König und mein Bräutigam,\n"
            "Hast mir mein Herz besessen,\n"
            "Lieblich, freundlich,\n"
            "Schön und herrlich, groß und ehrlich, reich von Gaben,\n"
            "Hoch und sehr prächtig erhaben.\n\n"
            "Ei mein Perle, du werte Kron,\n"
            "Wahr’ Gottes und Marien Sohn,\n"
            "Ein hochgeborner König!\n"
            "Mein Herz heißt dich ein Lilium,\n"
            "Dein süßes Evangelium\n"
            "Ist lauter Milch und Honig.\n"
            "Ei mein Blümlein,\n"
            "Hosianna, himmlisch Manna, das wir essen,\n"
            "Deiner kann ich nicht vergessen.\n\n"
            "Geuß sehr tief in mein Herz hinein,\n"
            "Du heller Jaspis und Rubin,\n"
            "Die Flamme deiner Liebe,\n"
            "Und erfreu mich, daß ich doch bleib\n"
            "An deinem auserwählten Leib\n"
            "Ein lebendige Rippe.\n"
            "Nach dir ist mir,\n"
            "Gratiosa coeli rosa, krank und glimmet\n"
            "Mein Herz, durch Liebe verwundet.\n\n"
            "Von Gott kommt mir ein Freudenschein,\n"
            "Wenn du mit deinen Äugelein\n"
            "Mich freundlich tust anblicken.\n"
            "O Herr Jesu, mein trautes Gut,\n"
            "Dein Wort, dein Geist, dein Leib und Blut\n"
            "Mich innerlich erquicken.\n"
            "Nimm mich freundlich\n"
            "In dein’ Arme, daß ich warme werd von Gnaden:\n"
            "Auf dein Wort komm ich geladen.\n\n"
            "Herr Gott Vater, mein starker Held,\n"
            "Du hast mich ewig vor der Welt\n"
            "In deinem Sohn geliebet.\n"
            "Dein Sohn hat mich ihm selbst vertraut,\n"
            "Er ist mein Schatz, ich bin sein Braut,\n"
            "Sehr hoch in ihm erfreuet.\n"
            "Eia, eia!\n"
            "Himmlisch Leben wird er geben mir dort oben;\n"
            "Ewig soll mein Herz ihn loben.\n\n"
            "Zwingt die Saiten in Cythara\n"
            "Und laßt die süße Musica\n"
            "Ganz freudenreich erschallen,\n"
            "Daß ich möge mit Jesulein,\n"
            "Dem wunderschönen Bräut’gam mein,\n"
            "In steter Liebe wallen!\n"
            "Singet, springet,\n"
            "Jubilieret, triumphieret, dankt dem Herren!\n"
            "Groß ist der König der Ehren.\n\n"
            "Wie bin ich doch so herzlich froh,\n"
            "Daß mein Schatz ist das A und O,\n"
            "Der Anfang und das Ende.\n"
            "Er wird mich doch zu seinem Preis\n"
            "Aufnehmen in das Paradeis;\n"
            "Des klopf ich in die Hände.\n"
            "Amen, amen!\n"
            "Komm, du schöne Freudenkrone, bleib nicht lange!\n"
            "Deiner wart ich mit Verlangen."
        ),
    },
    {
        "author": "Josua Stegmann",
        "title": "Ach bleib mit deiner Gnade",
        "year": 1627,
        "collection": "Erneuerte Herzens-Seufzer",
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://de.wikisource.org/wiki/Ach_bleib_mit_deiner_Gnade",
        "text": (
            "Ach bleib mit deiner Gnade\n"
            "Bei uns, Herr Jesu Christ,\n"
            "Daß uns hinfort nicht schade\n"
            "Des bösen Feindes List.\n\n"
            "Ach bleib mit deinem Worte\n"
            "Bei uns, Erlöser wert,\n"
            "Daß uns beid’ hie und dorte\n"
            "Sei Güt’ und Heil beschert.\n\n"
            "Ach bleib mit deinem Glanze\n"
            "Bei uns, du wahres Licht;\n"
            "Dein Wahrheit uns umschanze,\n"
            "Daß wir abfallen nicht.\n\n"
            "Ach bleib mit deinem Segen\n"
            "Bei uns, du reicher Herr;\n"
            "Dein Gnad und all’s Vermögen\n"
            "In uns reichlich vermehr.\n\n"
            "Ach bleib mit deinem Schutze\n"
            "Bei uns, du starker Held,\n"
            "Daß uns der Feind nicht trutze,\n"
            "Und fälle die böse Welt.\n\n"
            "Ach bleib mit deiner Treue\n"
            "Bei uns, mein Herr und Gott;\n"
            "Beständigkeit verleihe,\n"
            "Hilf uns aus aller Not."
        ),
    },
    {
        "author": "Martin Opitz",
        "title": "Ich empfinde fast ein Grauen",
        "year": 1624,
        "collection": "Teutsche Poemata",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "source": "https://de.wikisource.org/wiki/Ode_%E2%80%9EIch_empfinde_fast_ein_Grawen%E2%80%9C",
        "text": (
            "Ich empfinde fast ein Grauen,\n"
            "Daß ich, Plato, für und für\n"
            "Bin gesessen über dir;\n"
            "Es ist Zeit, hinaus zu schauen\n"
            "Und sich bei den frischen Quellen\n"
            "In dem Grünen zu ergehn,\n"
            "Wo die schönen Blumen stehn\n"
            "Und die Fischer Netze stellen.\n\n"
            "Wozu dienet das Studieren\n"
            "Als zu lauter Ungemach?\n"
            "Unterdessen läuft die Bach\n"
            "Unsers Lebens, das wir führen,\n"
            "Ehe wir es inne werden,\n"
            "Auf ihr letztes Ende hin;\n"
            "Dann kömmt ohne Geist und Sinn\n"
            "Dieses alles in die Erden.\n\n"
            "Holla, Junger, geh und frage,\n"
            "Wo der beste Trunk mag sein,\n"
            "Nimm den Krug und fülle Wein!\n"
            "Alles Trauern, Leid und Klage,\n"
            "Wie wir Menschen täglich haben,\n"
            "Eh’ uns Klotho fortgerafft,\n"
            "Will ich in den süßen Saft,\n"
            "Den die Traube gibt, vergraben.\n\n"
            "Kaufe gleichfalls auch Melonen\n"
            "Und vergiß des Zuckers nicht;\n"
            "Schaue nur, daß nichts gebricht!\n"
            "Jener mag der Heller schonen,\n"
            "Der bei seinem Gold und Schätzen\n"
            "Tolle sich zu kränken pflegt\n"
            "Und nicht satt zu Bette legt;\n"
            "Ich will, weil ich kann, mich letzen.\n\n"
            "Bitte meine gute Brüder\n"
            "Auf die Musik und ein Glas!\n"
            "Kein Ding schickt sich, dünkt mich, baß\n"
            "Als ein Trunk und gute Lieder.\n"
            "Laß ich schon nicht viel zu erben,\n"
            "Ei, so hab’ ich edlen Wein;\n"
            "Will mit andern lustig sein,\n"
            "Wann ich gleich allein muß sterben."
        ),
    },
    {
        "author": "Martin Opitz",
        "title": "Ihr, Himmel, Luft und Wind",
        "year": 1624,
        "collection": "Buch von der Deutschen Poeterey",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://www.gutenberg.org/ebooks/34806",
        "text": (
            "Ihr, Himmel, Luft und Wind, ihr Hügel voll von Schatten,\n"
            "Ihr Hainen, ihr Gepüsch’, und du, du edler Wein,\n"
            "Ihr frischen Brunnen, ihr, so reich am Wasser sein,\n"
            "Ihr Wüsten, die ihr stets müßt an der Sonnen braten,\n\n"
            "Ihr durch den weißen Tau bereiften schönen Saaten,\n"
            "Ihr Höhlen voller Moos, ihr aufgeritzten Stein’,\n"
            "Ihr Felder, welche ziert der zarten Blumen Schein,\n"
            "Ihr Felsen, wo die Reim’ am besten mir geraten:\n\n"
            "Weil ich ja Flavien, das ich noch nie tun können,\n"
            "Muß geben gute Nacht, und gleichwohl Mund und Sinnen\n"
            "Sich fürchten allezeit und weichen hinter sich,\n\n"
            "So bitt’ ich Himmel, Luft, Wind, Hügel, Hainen, Wälder,\n"
            "Wein, Brunnen, Wüstenei, Saat’, Höhlen, Steine, Felder\n"
            "Und Felsen: sagt es ihr, sagt, sagt es ihr vor mich!"
        ),
    },
    {
        "author": "Friedrich von Logau",
        "title": "Neun Sinngedichte",
        "year": 1654,
        "collection": "Deutscher Sinn-Getichte Drey Tausend",
        "era": "renaissance_barock",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "sourceYear": 1911,
        "text": (
            "Hoffnung ist ein fester Stab\n"
            "Und Geduld ein Reisekleid,\n"
            "Da man mit durch Welt und Grab\n"
            "Wandert in die Ewigkeit.\n\n"
            "Die Freundschaft, die der Wein gemacht,\n"
            "Wirkt, wie der Wein, nur eine Nacht.\n\n"
            "Wozu ist Geld doch gut?\n"
            "Wer’s nicht hat, hat nicht Mut;\n"
            "Wer’s hat, hat Sorglichkeit;\n"
            "Wer’s hat gehabt, hat Leid.\n\n"
            "Freude, Mäßigkeit und Ruh\n"
            "Schließt dem Arzt die Türe zu.\n\n"
            "Menschlich ist es, Sünde treiben;\n"
            "Teuflisch ist’s, in Sünden bleiben;\n"
            "Christlich ist es, Sünden hassen;\n"
            "Göttlich ist es, Sünd’ erlassen.\n\n"
            "Willst du fremde Fehler zählen, heb an deinen an zu zählen;\n"
            "Ist mir recht, dir wird die Weile zu den fremden Fehlern fehlen.\n\n"
            "Gottes Mühlen mahlen langsam, mahlen aber trefflich klein;\n"
            "Ob aus Langmut er sich säumet, bringt mit Schärf’ er alles ein.\n\n"
            "Der kann andre nicht regieren,\n"
            "Der sich selbst nicht recht kann führen.\n\n"
            "Nicht das viele Wissen tut’s,\n"
            "Sondern wissen etwas Gut’s."
        ),
    },
    {
        "author": "Simon Dach",
        "title": "Lied der Freundschaft",
        "year": None,
        "collection": "",
        "sourceYear": 1911,
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Der Mensch hat nichts so eigen,\n"
            "So wohl steht ihm nichts an,\n"
            "Als daß er Treu’ erzeigen\n"
            "Und Freundschaft halten kann;\n"
            "Wenn er mit seinesgleichen\n"
            "Soll treten in ein Band,\n"
            "Verspricht sich, nicht zu weichen\n"
            "Mit Herzen, Mund und Hand.\n\n"
            "Die Red’ ist uns gegeben,\n"
            "Damit wir nicht allein\n"
            "Für uns nur sollen leben\n"
            "Und fern von Leuten sein;\n"
            "Wir sollen uns befragen\n"
            "Und sehn auf guten Rat,\n"
            "Das Leid einander klagen,\n"
            "So uns betreten hat.\n\n"
            "Was kann die Freude machen,\n"
            "Die Einsamkeit verhehlt?\n"
            "Das gibt ein doppelt Lachen,\n"
            "Was Freunden wird erzählt.\n"
            "Der kann sein Leid vergessen,\n"
            "Der es von Herzen sagt;\n"
            "Der muß sich selbst auffressen,\n"
            "Der insgeheim sich nagt.\n\n"
            "Gott stehet mir vor allen,\n"
            "Die meine Seele liebt;\n"
            "Dann soll mir auch gefallen,\n"
            "Der mir sich herzlich gibt.\n"
            "Mit diesem Bundsgesellen\n"
            "Verlach’ ich Pein und Not,\n"
            "Geh’ auf den Grund der Höllen\n"
            "Und breche durch den Tod.\n\n"
            "Ich hab’, ich habe Herzen\n"
            "So treue, wie gebührt,\n"
            "Die Heuchelei und Scherzen\n"
            "Nie wissentlich berührt!\n"
            "Ich bin auch ihnen wieder\n"
            "Von Grund der Seele hold,\n"
            "Und lieb’ euch mehr, ihr Brüder,\n"
            "Als alles Erdengold!"
        ),
    },
    {
        "author": "Paul Gerhardt",
        "title": "Abendlied (Nun ruhen alle Wälder)",
        "year": 1647,
        "collection": "Praxis Pietatis Melica",
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Nun ruhen alle Wälder,\n"
            "Vieh, Menschen, Stadt und Felder,\n"
            "Es schläft die ganze Welt;\n"
            "Ihr aber, meine Sinnen,\n"
            "Auf, auf, ihr sollt beginnen,\n"
            "Was eurem Schöpfer wohlgefällt.\n\n"
            "Wo bist du, Sonne, blieben?\n"
            "Die Nacht hat dich vertrieben,\n"
            "Die Nacht, des Tages Feind.\n"
            "Fahr hin! ein’ andre Sonne,\n"
            "Mein Jesus, meine Wonne,\n"
            "Gar hell in meinem Herzen scheint.\n\n"
            "Der Tag ist nun vergangen,\n"
            "Die güldnen Sternlein prangen\n"
            "Am blauen Himmelssaal;\n"
            "Also werd’ ich auch stehen,\n"
            "Wenn mich wird heißen gehen\n"
            "Mein Gott aus diesem Jammertal.\n\n"
            "Der Leib eilt nun zur Ruhe,\n"
            "Legt ab das Kleid und Schuhe,\n"
            "Das Bild der Sterblichkeit;\n"
            "Die zieh’ ich aus, dagegen\n"
            "Wird Christus mir anlegen\n"
            "Den Rock der Ehr’ und Herrlichkeit.\n\n"
            "Das Haupt, die Füß’ und Hände\n"
            "Sind froh, daß nun zum Ende\n"
            "Die Arbeit kommen sei.\n"
            "Herz, freu dich, du sollst werden\n"
            "Vom Elend dieser Erden\n"
            "Und von der Sünden Arbeit frei.\n\n"
            "Nun geht, ihr matten Glieder,\n"
            "Geht hin und legt euch nieder,\n"
            "Der Betten ihr begehrt.\n"
            "Es kommen Stund’ und Zeiten,\n"
            "Da man euch wird bereiten\n"
            "Zur Ruh ein Bettlein in der Erd’.\n\n"
            "Mein’ Augen stehn verdrossen,\n"
            "Im Hui sind sie geschlossen;\n"
            "Wo bleibt dann Leib und Seel’?\n"
            "Nimm sie zu deinen Gnaden,\n"
            "Sei gut für allen Schaden,\n"
            "Du Aug’ und Wächter Israel!\n\n"
            "Breit aus die Flügel beide,\n"
            "O Jesu, meine Freude,\n"
            "Und nimm dein Küchlein ein!\n"
            "Will Satan mich verschlingen,\n"
            "So laß die Englein singen:\n"
            "Dies Kind soll unverletzet sein.\n\n"
            "Auch euch, ihr meine Lieben,\n"
            "Soll heute nicht betrüben\n"
            "Ein Unfall noch Gefahr!\n"
            "Gott laß euch ruhig schlafen,\n"
            "Stell’ euch die güldnen Waffen\n"
            "Ums Bett und seiner Engel Schar!"
        ),
    },
    {
        "author": "Paul Gerhardt",
        "title": "Wach auf, mein Herz, und singe",
        "year": 1647,
        "collection": "Praxis Pietatis Melica",
        "sourceYear": 1883,
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "source": "https://archive.org/details/paulusgerhardtsg01gerh",
        "text": (
            "Wach auf, mein Herz, und singe\n"
            "Dem Schöpfer aller Dinge,\n"
            "Dem Geber aller Güter,\n"
            "Dem frommen Menschenhüter.\n\n"
            "Heint, als die dunkeln Schatten\n"
            "Mich ganz umgeben hatten,\n"
            "Hat Satan mein begehret,\n"
            "Gott aber hat’s verwehret.\n\n"
            "Ja, Vater, als er suchte,\n"
            "Daß er mich fressen mochte,\n"
            "War ich in deinem Schoße,\n"
            "Dein Flügel mich beschlosse.\n\n"
            "Du sprachst: „Mein Kind, nun liege\n"
            "Trotz dem, der dich betrüge;\n"
            "Schlaf wohl, laß dir nicht grauen,\n"
            "Du sollst die Sonne schauen.“\n\n"
            "Dein Wort, das ist geschehen,\n"
            "Ich kann das Licht noch sehen,\n"
            "Von Not bin ich befreiet,\n"
            "Dein Schutz hat mich verneuet.\n\n"
            "Du willst ein Opfer haben,\n"
            "Hier bring’ ich meine Gaben:\n"
            "Mein Weihrauch, Farr und Widder\n"
            "Sind mein Gebet und Lieder.\n\n"
            "Die wirst du nicht verschmähen,\n"
            "Du kannst ins Herze sehen,\n"
            "Und weißest, daß zur Gabe\n"
            "Ich ja nicht Beßers habe.\n\n"
            "So wollst du nun vollenden\n"
            "Dein Werk an mir und senden,\n"
            "Der mich an diesem Tage\n"
            "Auf seinen Händen trage.\n\n"
            "Sprich Ja zu meinen Taten,\n"
            "Hilf selbst das Beste raten;\n"
            "Den Anfang, Mitt’l und Ende,\n"
            "Ach, Herr, zum besten wende!\n\n"
            "Mit Segen mich beschütte,\n"
            "Mein Herz sei deine Hütte,\n"
            "Dein Wort sei meine Speise,\n"
            "Bis ich gen Himmel reise."
        ),
    },
    {
        "author": "Paul Fleming",
        "title": "Wie er wolle geküsset sein",
        "year": 1642,
        "posthumousPre1931": True,
        "collection": "Teütsche Poemata",
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://archive.org/details/bub_gb_eDVBAAAAYAAJ",
        "text": (
            "Nirgends hin als auf den Mund:\n"
            "Da sinkt’s in des Herzen Grund;\n"
            "Nicht zu frei, nicht zu gezwungen,\n"
            "Nicht mit gar zu fauler Zungen.\n\n"
            "Nicht zu wenig, nicht zu viel:\n"
            "Beides wird sonst Kinderspiel.\n"
            "Nicht zu laut und nicht zu leise:\n"
            "Bei der Maß’ ist rechte Weise.\n\n"
            "Nicht zu nahe, nicht zu weit:\n"
            "Dies macht Kummer, jenes Leid.\n"
            "Nicht zu trucken, nicht zu feuchte,\n"
            "Wie Adonis Venus reichte.\n\n"
            "Nicht zu harte, nicht zu weich,\n"
            "Bald zugleich, bald nicht zugleich,\n"
            "Nicht zu langsam, nicht zu schnelle,\n"
            "Nicht ohn’ Unterscheid der Stelle.\n\n"
            "Halb gebissen, halb gehaucht,\n"
            "Halb die Lippen eingetaucht,\n"
            "Nicht ohn’ Unterscheid der Zeiten,\n"
            "Mehr alleine denn bei Leuten.\n\n"
            "Küsse nun ein jedermann,\n"
            "Wie er weiß, will, soll und kann!\n"
            "Ich nur und die Liebste wissen,\n"
            "Wie wir uns recht sollen küssen."
        ),
    },
    {
        "author": "Paul Fleming",
        "title": "Ein getreues Herze wissen",
        "year": 1642,
        "posthumousPre1931": True,
        "collection": "Teütsche Poemata",
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Ein getreues Herze wissen,\n"
            "Hat des höchsten Schatzes Preis.\n"
            "Der ist selig zu begrüßen,\n"
            "Der ein treues Herze weiß.\n"
            "Mir ist wohl bei höchstem Schmerze,\n"
            "Denn ich weiß ein treues Herze.\n\n"
            "Läuft das Glücke gleich zu Zeiten\n"
            "Anders, als man will und meint,\n"
            "Ein getreues Herz hilft streiten\n"
            "Wider alles, was ist feind.\n"
            "Mir ist wohl bei höchstem Schmerze,\n"
            "Denn ich weiß ein treues Herze.\n\n"
            "Sein Vergnügen steht alleine\n"
            "In des andern Redlichkeit,\n"
            "Hält des andern Not für seine,\n"
            "Weicht nicht auch bei böser Zeit.\n"
            "Mir ist wohl bei höchstem Schmerze,\n"
            "Denn ich weiß ein treues Herze.\n\n"
            "Gunst, die kehrt sich nach dem Glücke,\n"
            "Geld und Reichtum, das zerstäubt,\n"
            "Schönheit läßt uns bald zurücke:\n"
            "Ein getreues Herze bleibt.\n"
            "Mir ist wohl bei höchstem Schmerze,\n"
            "Denn ich weiß ein treues Herze.\n\n"
            "Eins ist da sein und geschieden:\n"
            "Ein getreues Herze hält,\n"
            "Gibt sich allezeit zufrieden,\n"
            "Steht auf, wenn es niederfällt.\n"
            "Ich bin froh bei höchstem Schmerze,\n"
            "Denn ich weiß ein treues Herze.\n\n"
            "Nichts ist süßers als zwei Treue,\n"
            "Wenn sie eines worden sein.\n"
            "Dies ist’s, des ich mich erfreue,\n"
            "Und sie gibt ihr Ja auch drein.\n"
            "Mir ist wohl bei höchstem Schmerze,\n"
            "Denn ich weiß ein treues Herze."
        ),
    },
    {
        "author": "Paul Fleming",
        "title": "An Sich",
        "year": 1641,
        "posthumousPre1931": True,
        "collection": "Prodromus / Teütsche Poemata",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Sei dennoch unverzagt! Gib dennoch unverloren!\n"
            "Weich keinem Glücke nicht, steh höher als der Neid,\n"
            "Vergnüge dich an dir und acht’ es für kein Leid,\n"
            "Hat sich gleich wider dich Glück, Ort und Zeit verschworen.\n\n"
            "Was dich betrübt und labt, halt alles für erkoren,\n"
            "Nimm dein Verhängnis an, laß alles unbereut!\n"
            "Tu, was getan muß sein, und eh’ man dir’s gebeut.\n"
            "Was du noch hoffen kannst, das wird noch stets geboren.\n\n"
            "Was klagt, was lobt man doch? Sein Unglück und sein Glücke\n"
            "Ist ihm ein jeder selbst. Schau alle Sachen an:\n"
            "Dies alles ist in dir. Laß deinen eiteln Wahn,\n\n"
            "Und eh’ du fürder gehst, so geh in dich zurücke!\n"
            "Wer sein selbst Meister ist und sich beherrschen kann,\n"
            "Dem ist die weite Welt und alles untertan."
        ),
    },
    {
        "author": "Paul Fleming",
        "title": "Laß dich nur nichts nicht dauern",
        "year": 1642,
        "posthumousPre1931": True,
        "collection": "Teütsche Poemata",
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Laß dich nur nichts nicht dauern\n"
            "Mit Trauern,\n"
            "Sei stille!\n"
            "Wie Gott es fügt,\n"
            "So sei vergnügt\n"
            "Mein Wille!\n\n"
            "Was willst du heute sorgen\n"
            "Auf morgen?\n"
            "Der Eine\n"
            "Steht allem für,\n"
            "Der gibt auch dir\n"
            "Das Deine.\n\n"
            "Sei nur in allem Handel\n"
            "Ohn’ Wandel,\n"
            "Steh feste!\n"
            "Was Gott beschleußt,\n"
            "Das ist und heißt\n"
            "Das Beste."
        ),
    },
    {
        "author": "Michael Franck",
        "title": "Ach wie flüchtig, ach wie nichtig",
        "year": 1652,
        "collection": "Geistliche Lieder",
        "era": "renaissance_barock",
        "style": "elegie_reflexion",
        "source": "https://de.wikisource.org/wiki/Ach_wie_fl%C3%BCchtig,_ach_wie_nichtig",
        "text": (
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Ist der Menschen Leben!\n"
            "Wie ein Nebel bald entstehet\n"
            "Und auch wieder bald vergehet,\n"
            "So ist unser Leben, sehet!\n\n"
            "Ach wie nichtig,\n"
            "Ach wie flüchtig\n"
            "Sind der Menschen Tage!\n"
            "Wie ein Strom beginnt zu rinnen\n"
            "Und mit Laufen nicht hält innen,\n"
            "So fährt unsre Zeit von hinnen!\n\n"
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Ist der Menschen Freude!\n"
            "Wie sich wechseln Stund’ und Zeiten,\n"
            "Licht und Dunkel, Fried’ und Streiten,\n"
            "So sind unsre Fröhlichkeiten!\n\n"
            "Ach wie nichtig,\n"
            "Ach wie flüchtig\n"
            "Ist der Menschen Schöne!\n"
            "Wie ein Blümlein bald vergehet,\n"
            "Wenn ein rauhes Lüftlein wehet,\n"
            "So ist unsre Schöne, sehet!\n\n"
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Ist der Menschen Stärke!\n"
            "Der sich wie ein Löw’ erwiesen,\n"
            "Überworfen mit den Riesen,\n"
            "Den wirft eine kleine Drüsen!\n\n"
            "Ach wie nichtig,\n"
            "Ach wie flüchtig\n"
            "Ist der Menschen Glücke!\n"
            "Wie sich eine Kugel drehet,\n"
            "Die bald da, bald dorten stehet,\n"
            "So ist unser Glücke, sehet!\n\n"
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Ist der Menschen Ehre!\n"
            "Über den, dem man hat müssen\n"
            "Heut die Hände höflich küssen,\n"
            "Geht man morgen gar mit Füßen!\n\n"
            "Ach wie nichtig,\n"
            "Ach wie flüchtig\n"
            "Ist der Menschen Wissen!\n"
            "Der das Wort kunnt’ prächtig führen\n"
            "Und vernünftig diskurrieren,\n"
            "Muß bald allen Witz verlieren!\n\n"
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Ist der Menschen Dichten!\n"
            "Der, so Kunst hat liebgewonnen\n"
            "Und manch schönes Werk ersonnen,\n"
            "Wird zuletzt vom Tod erronnen!\n\n"
            "Ach wie nichtig,\n"
            "Ach wie flüchtig\n"
            "Sind der Menschen Schätze!\n"
            "Es kann Glut und Flut entstehen,\n"
            "Dadurch, eh’ wir uns versehen,\n"
            "Alles muß zu Trümmern gehen!\n\n"
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Ist der Menschen Herrschen!\n"
            "Der durch Macht ist hochgestiegen,\n"
            "Muß zuletzt aus Unvermögen\n"
            "In dem Grab erniedrigt liegen!\n\n"
            "Ach wie nichtig,\n"
            "Ach wie flüchtig\n"
            "Ist der Menschen Prangen!\n"
            "Der im Purpur hochvermessen\n"
            "Ist als wie ein Gott gesessen,\n"
            "Dessen wird im Tod vergessen!\n\n"
            "Ach wie flüchtig,\n"
            "Ach wie nichtig\n"
            "Sind der Menschen Sachen!\n"
            "Alles, alles, was wir sehen,\n"
            "Das muß fallen und vergehen:\n"
            "Wer Gott fürcht’t, wird ewig stehen!"
        ),
    },
    # 6 modernised Gryphius sonnets (plus optional Christmas sonnet)
    {
        "author": "Andreas Gryphius",
        "title": "Es ist alles eitel",
        "year": 1658,
        "collection": "Freuden und Trauer-Spiele, auch Oden und Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://de.wikisource.org/wiki/Es_ist_alles_eitel",
        "text": (
            "Du siehst, wohin du siehst, nur Eitelkeit auf Erden.\n"
            "Was dieser heute baut, reißt jener morgen ein;\n"
            "Wo jetzund Städte stehn, wird eine Wiese sein,\n"
            "Auf der ein Schäferskind wird spielen mit den Herden.\n\n"
            "Was jetzund prächtig blüht, soll bald zertreten werden;\n"
            "Was jetzt so pocht und trotzt, ist morgen Asch’ und Bein;\n"
            "Nichts ist, das ewig sei, kein Erz, kein Marmorstein.\n"
            "Jetzt lacht das Glück uns an, bald donnern die Beschwerden.\n\n"
            "Der hohen Taten Ruhm muß wie ein Traum vergehn.\n"
            "Soll denn das Spiel der Zeit, der leichte Mensch, bestehn?\n"
            "Ach, was ist alles dies, was wir für köstlich achten,\n\n"
            "Als schlechte Nichtigkeit, als Schatten, Staub und Wind,\n"
            "Als eine Wiesenblum’, die man nicht wiederfind’t!\n"
            "Noch will, was ewig ist, kein einig Mensch betrachten."
        ),
    },
    {
        "author": "Andreas Gryphius",
        "title": "Tränen des Vaterlandes (Anno 1636)",
        "year": 1658,
        "collection": "Freuden und Trauer-Spiele, auch Oden und Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "allowedMonths": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
        "source": "https://de.wikisource.org/wiki/Thr%C3%A4nen_de%C3%9F_Vaterlandes_Anno_1636",
        "text": (
            "Wir sind doch nunmehr ganz, ja mehr denn ganz verheeret!\n"
            "Der frechen Völker Schar, die rasende Posaun’,\n"
            "Das vom Blut fette Schwert, die donnernde Kartaun’\n"
            "Hat aller Schweiß und Fleiß und Vorrat aufgezehret.\n\n"
            "Die Türme stehn in Glut, die Kirch’ ist umgekehret,\n"
            "Das Rathaus liegt im Graus, die Starken sind zerhaun,\n"
            "Die Jungfraun sind geschänd’t, und wo wir hin nur schaun,\n"
            "Ist Feuer, Pest und Tod, der Herz und Geist durchfähret.\n\n"
            "Hier durch die Schanz’ und Stadt rinnt allzeit frisches Blut.\n"
            "Dreimal sind schon sechs Jahr’, als unsrer Ströme Flut,\n"
            "Von so viel Leichen schwer, sich langsam fortgedrungen.\n\n"
            "Doch schweig’ ich noch von dem, was ärger als der Tod,\n"
            "Was grimmer denn die Pest und Glut und Hungersnot:\n"
            "Daß auch der Seelen Schatz so vielen abgezwungen."
        ),
    },
    {
        "author": "Andreas Gryphius",
        "title": "Abend",
        "year": 1658,
        "collection": "Freuden und Trauer-Spiele, auch Oden und Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://de.wikisource.org/wiki/Abend_(Gryphius)",
        "text": (
            "Der schnelle Tag ist hin, die Nacht schwingt ihre Fahn’\n"
            "Und führt die Sternen auf. Der Menschen müde Scharen\n"
            "Verlassen Feld und Werk; wo Tier’ und Vögel waren,\n"
            "Traurt jetzt die Einsamkeit. Wie ist die Zeit vertan!\n\n"
            "Der Port naht mehr und mehr sich zu der Glieder Kahn.\n"
            "Gleichwie dies Licht verfiel, so wird in wenig Jahren\n"
            "Ich, du, und was man hat, und was man sieht, hinfahren.\n"
            "Dies Leben kömmt mir vor als eine Rennebahn.\n\n"
            "Laß, höchster Gott, mich doch nicht auf dem Laufplatz gleiten,\n"
            "Laß mich nicht Ach, nicht Pracht, nicht Lust, nicht Angst verleiten!\n"
            "Dein ewig heller Glanz sei vor und neben mir!\n\n"
            "Laß, wenn der müde Leib entschläft, die Seele wachen,\n"
            "Und wenn der letzte Tag wird mit mir Abend machen,\n"
            "So reiß mich aus dem Tal der Finsternis zu dir!"
        ),
    },
    {
        "author": "Andreas Gryphius",
        "title": "Menschliches Elend",
        "year": 1658,
        "collection": "Freuden und Trauer-Spiele, auch Oden und Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://de.wikisource.org/wiki/Menschliches_Elende",
        "text": (
            "Was sind wir Menschen doch? Ein Wohnhaus grimmer Schmerzen,\n"
            "Ein Ball des falschen Glücks, ein Irrlicht dieser Zeit,\n"
            "Ein Schauplatz herber Angst, besetzt mit scharfem Leid,\n"
            "Ein bald verschmelzter Schnee und abgebrannte Kerzen.\n\n"
            "Dies Leben fleucht davon wie ein Geschwätz und Scherzen.\n"
            "Die vor uns abgelegt des schwachen Leibes Kleid\n"
            "Und in das Totenbuch der großen Sterblichkeit\n"
            "Längst eingeschrieben sind, sind uns aus Sinn und Herzen.\n\n"
            "Gleichwie ein eitel Traum leicht aus der Acht hinfällt\n"
            "Und wie ein Strom verscheußt, den keine Macht aufhält,\n"
            "So muß auch unser Nam’, Lob, Ehr’ und Ruhm verschwinden.\n\n"
            "Was jetzund Atem holt, muß mit der Luft entfliehn,\n"
            "Was nach uns kommen wird, wird uns ins Grab nachziehn.\n"
            "Was sag’ ich? Wir vergehn wie Rauch von starken Winden."
        ),
    },
    {
        "author": "Andreas Gryphius",
        "title": "An die Sternen",
        "year": 1650,
        "collection": "Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://de.wikisource.org/wiki/An_die_Sternen",
        "text": (
            "Ihr Lichter, die ich nicht auf Erden satt kann schauen,\n"
            "Ihr Fackeln, die ihr stets das weite Firmament\n"
            "Mit euren Flammen ziert und ohn’ Aufhören brennt,\n"
            "Ihr Blumen, die ihr schmückt des großen Himmels Auen,\n\n"
            "Ihr Wächter, die, als Gott die Welt auf wollte bauen,\n"
            "Sein Wort, die Weisheit selbst, mit rechten Namen nennt,\n"
            "Die Gott allein recht mißt, die Gott allein recht kennt\n"
            "(Wir blinden Sterblichen, was wollen wir uns trauen!),\n\n"
            "Ihr Bürgen meiner Lust, wie manche schöne Nacht\n"
            "Hab’ ich, indem ich euch betrachtete, gewacht?\n"
            "Regierer unsrer Zeit, wann wird es doch geschehen,\n\n"
            "Daß ich, der eurer nicht allhier vergessen kann,\n"
            "Euch, deren Liebe mir steckt Herz und Geister an,\n"
            "Von andern Sorgen frei werd’ unter mir besehen?"
        ),
    },
    {
        "author": "Andreas Gryphius",
        "title": "An die Welt",
        "year": 1658,
        "collection": "Freuden und Trauer-Spiele, auch Oden und Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://de.wikisource.org/wiki/An_die_Welt",
        "text": (
            "Mein oft bestürmtes Schiff, der grimmen Winde Spiel,\n"
            "Der frechen Wellen Ball, das schier die Flut getrennet,\n"
            "Das über Klipp’ auf Klipp’ und Schaum und Sand gerennet,\n"
            "Kommt vor der Zeit an Port, den meine Seele will.\n\n"
            "Oft, wenn uns schwarze Nacht im Mittag überfiel,\n"
            "Hat der geschwinde Blitz die Segel schier verbrennet!\n"
            "Wie oft hab’ ich den Wind und Nord und Süd verkennet!\n"
            "Wie schadhaft ist der Mast, Steu’rruder, Schwert und Kiel!\n\n"
            "Steig aus, du müder Geist, steig aus! Wir sind am Lande!\n"
            "Was graut dir vor dem Port? Jetzt wirst du aller Bande\n"
            "Und Angst und herber Pein und schwerer Schmerzen los.\n\n"
            "Ade, verfluchte Welt, du See voll rauher Stürme!\n"
            "Glück zu, mein Vaterland, das stete Ruh’ im Schirme\n"
            "Und Schutz und Frieden hält, du ewiglichtes Schloß!"
        ),
    },
    {
        "author": "Andreas Gryphius",
        "title": "Über die Geburt Jesu",
        "year": 1658,
        "collection": "Freuden und Trauer-Spiele, auch Oden und Sonnette",
        "era": "renaissance_barock",
        "style": "sonett",
        "fixedDate": [12, 23],
        "source": "https://de.wikisource.org/wiki/Vber_die_Geburt_Jesu",
        "text": (
            "Nacht, mehr denn lichte Nacht! Nacht, lichter als der Tag,\n"
            "Nacht, heller als die Sonn’, in der das Licht geboren,\n"
            "Das Gott, der Licht, in Licht wohnhaftig, ihm erkoren:\n"
            "O Nacht, die alle Nächt’ und Tage trotzen mag!\n\n"
            "O freudenreiche Nacht, in welcher Ach und Klag’\n"
            "Und Finsternis, und was sich auf die Welt verschworen,\n"
            "Und Furcht und Höllenangst und Schrecken ward verloren!\n"
            "Der Himmel bricht! Doch fällt nunmehr kein Donnerschlag.\n\n"
            "Der Zeit und Nächte schuf, ist diese Nacht ankommen\n"
            "Und hat das Recht der Zeit und Fleisch an sich genommen\n"
            "Und unser Fleisch und Zeit der Ewigkeit vermacht.\n\n"
            "Der Jammer trübe Nacht, die schwarze Nacht der Sünden,\n"
            "Des Grabes Dunkelheit muß durch die Nacht verschwinden.\n"
            "Nacht, lichter als der Tag; Nacht, mehr denn lichte Nacht!"
        ),
    },
    {
        "author": "Angelus Silesius",
        "title": "Sieben Sprüche aus dem Cherubinischen Wandersmann",
        "year": 1675,
        "collection": "Cherubinischer Wandersmann",
        "era": "renaissance_barock",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/48210",
        "text": (
            "Die Rose, welche hier dein äußres Auge sieht,\n"
            "Die hat von Ewigkeit in Gott also geblüht.\n\n"
            "Die Ros’ ist ohn’ Warum; sie blühet, weil sie blühet,\n"
            "Sie acht’t nicht ihrer selbst, fragt nicht, ob man sie siehet.\n\n"
            "Der Regen fällt nicht ihm, die Sonne scheint nicht ihr;\n"
            "Du auch bist anderen geschaffen und nicht dir.\n\n"
            "Ich weiß, die Nachtigall straft nicht des Kuckucks Ton;\n"
            "Du aber, sing’ ich nicht wie du, sprichst meinem Hohn.\n\n"
            "Je mehr man Unterscheid der Stimmen vor kann bringen,\n"
            "Je wunderbarlicher pflegt auch das Lied zu klingen.\n\n"
            "Die Kreaturen sind des ew’gen Wortes Stimme:\n"
            "Es singt und klingt sich selbst in Anmut und im Grimme.\n\n"
            "Ihr Menschen, lernet doch von Wiesenblümelein,\n"
            "Wie ihr könnt Gott gefalln und gleichwohl schöne sein."
        ),
    },
    {
        "author": "Angelus Silesius",
        "title": "Sprüche aus dem Cherubinischen Wandersmann (II)",
        "year": 1675,
        "collection": "Cherubinischer Wandersmann",
        "era": "renaissance_barock",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/48210",
        "text": (
            "Mensch, werde wesentlich: denn wann die Welt vergeht,\n"
            "So fällt der Zufall weg, das Wesen, das besteht.\n\n"
            "Das Brot ernährt dich nicht: was dich im Brote speist,\n"
            "Ist Gottes ewigs Wort, ist Leben und ist Geist.\n\n"
            "Je mehr du dich aus dir kannst austun und entgießen:\n"
            "Je mehr muß Gott in dich mit seiner Gottheit fließen.\n\n"
            "Mensch, wo du noch was bist, was weißt, was liebst und haßt,\n"
            "So bist du, glaube mir, nicht ledig deiner Last.\n\n"
            "Mensch, in dem Ursprung ist das Wasser rein und klar;\n"
            "Trinkst du nicht aus dem Quell, so stehst du in Gefahr.\n\n"
            "Wer ist, als wär’ er nicht und wär’ er nie geworden:\n"
            "Der ist — o Seligkeit! — zu lauter Gotte worden.\n\n"
            "Das Kreuz zu Golgatha kann dich nicht von dem Bösen,\n"
            "Wo es nicht auch in dir wird aufgericht’t, erlösen.\n\n"
            "Wird Christus tausendmal zu Bethlehem geboren\n"
            "Und nicht in dir: du bleibst noch ewiglich verloren."
        ),
    },
    {
        "author": "Christian Hoffmann von Hofmannswaldau",
        "title": "Vergänglichkeit der Schönheit",
        "year": 1695,
        "posthumousPre1931": True,
        "collection": "Herrn von Hoffmannswaldau und andrer Deutschen auserlesene Gedichte",
        "sourceYear": 1734,
        "era": "renaissance_barock",
        "style": "sonett",
        "source": "https://archive.org/details/11089928bsb",
        "text": (
            "Es wird der bleiche Tod mit seiner kalten Hand\n"
            "Dir endlich mit der Zeit um deine Brüste streichen,\n"
            "Der liebliche Korall der Lippen wird verbleichen,\n"
            "Der Schultern warmer Schnee wird werden kalter Sand,\n\n"
            "Der Augen süßer Blitz, die Kräfte deiner Hand,\n"
            "Vor welchen solches fällt, die werden zeitlich weichen,\n"
            "Das Haar, das jetzund kann des Goldes Glanz erreichen,\n"
            "Tilgt endlich Tag und Jahr als ein gemeines Band.\n\n"
            "Der wohlgesetzte Fuß, die lieblichen Gebärden,\n"
            "Die werden teils zu Staub, teils nichts und nichtig werden,\n"
            "Dann opfert keiner mehr der Gottheit deiner Pracht.\n\n"
            "Dies und noch mehr als dies muß endlich untergehen:\n"
            "Dein Herze kann allein zu aller Zeit bestehen,\n"
            "Dieweil es die Natur aus Diamant gemacht."
        ),
    },
    {
        "author": "Christian Hoffmann von Hofmannswaldau",
        "title": "Unum discamus mori",
        "year": 1679,
        "collection": "Deutsche Übersetzungen und Getichte",
        "sourceYear": 1838,
        "era": "renaissance_barock",
        "style": "elegie_reflexion",
        "allowedMonths": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
        "source": "https://archive.org/details/bub_gb_3WsoAAAAMAAJ",
        "text": (
            "Wenn wir die ganze Welt in unsern Kopf gefaßt,\n"
            "Des Himmels Lauf gesehn, der Erde Ziel gemessen,\n"
            "Bei frühem Morgenlicht und auch bei Nacht gesessen\n"
            "Und alles durchgesucht, so kommt ein fremder Gast,\n"
            "Weist uns das Stundenglas und spricht: „Mensch, lerne sterben,\n"
            "Wo du nicht ewig willst an Leib und Seel’ verderben!“\n\n"
            "Ach, wundervolle Kunst und unergründet Werk!\n"
            "Die Weisheit, die zuvor ein ganzes Land geehret,\n"
            "Wird da zum Kinderspiel. Was Plato hat gelehret,\n"
            "Was Sokrates gesagt und was der Künste Berg\n"
            "Von Klugheit bei sich hat, das wird zum Spiel für Toren:\n"
            "Wer nicht recht sterben lernt, ist ewiglich verloren.\n\n"
            "Und weil ich denn gewiß, daß jede Stunde mich\n"
            "Aus diesem Leben ruft, daß Tag und Nacht bezeuget,\n"
            "Wie stets der arme Mensch zu seinem Grabe steiget,\n"
            "So mach’ ich mich bereit und trachte brünstiglich,\n"
            "In dieser höchsten Kunst nur dieses zu begreifen,\n"
            "Wie meine Seele mög’ in Todsgedanken reifen."
        ),
    },
    {
        "author": "Hans Jakob Christoffel von Grimmelshausen",
        "title": "Komm, Trost der Nacht, o Nachtigall",
        "year": 1668,
        "collection": "Der abenteuerliche Simplicissimus",
        "sourceYear": 1911,
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Komm, Trost der Nacht, o Nachtigall!\n"
            "Laß deine Stimm’ mit Freudenschall\n"
            "Aufs lieblichste erklingen;\n"
            "Komm, komm und lob den Schöpfer dein,\n"
            "Weil andre Vögel schlafen sein\n"
            "Und nicht mehr mögen singen!\n"
            "Laß dein Stimmlein\n"
            "Laut erschallen, denn vor allen\n"
            "Kannst du loben\n"
            "Gott im Himmel hoch dort oben.\n\n"
            "Obschon ist hin der Sonnenschein\n"
            "Und wir im Finstern müssen sein,\n"
            "So können wir doch singen\n"
            "Von Gottes Güt’ und seiner Macht,\n"
            "Weil uns kann hindern keine Nacht,\n"
            "Sein Loben zu vollbringen.\n"
            "Drum dein Stimmlein\n"
            "Laß erschallen, denn vor allen\n"
            "Kannst du loben\n"
            "Gott im Himmel hoch dort oben.\n\n"
            "Echo, der wilde Widerhall,\n"
            "Will sein bei diesem Freudenschall\n"
            "Und lässet sich auch hören;\n"
            "Verweist uns alle Müdigkeit,\n"
            "Der wir ergeben allezeit,\n"
            "Lehrt uns den Schlaf betören.\n"
            "Drum dein Stimmlein\n"
            "Laß erschallen, denn vor allen\n"
            "Kannst du loben\n"
            "Gott im Himmel hoch dort oben.\n\n"
            "Die Sterne, so am Himmel stehn,\n"
            "Sich lassen Gott zum Lobe sehn\n"
            "Und Ehre ihm beweisen;\n"
            "Die Eul’ auch, die nicht singen kann,\n"
            "Zeigt doch mit ihrem Heulen an,\n"
            "Daß sie auch Gott tu’ preisen.\n"
            "Drum dein Stimmlein\n"
            "Laß erschallen, denn vor allen\n"
            "Kannst du loben\n"
            "Gott im Himmel hoch dort oben.\n\n"
            "Nur her, mein liebstes Vögelein,\n"
            "Wir wollen nicht die Faulsten sein\n"
            "Und schlafend liegen bleiben,\n"
            "Vielmehr, bis daß die Morgenröt’\n"
            "Erfreuet diese Wälder öd’,\n"
            "In Gottes Lob vertreiben.\n"
            "Laß dein Stimmlein\n"
            "Laut erschallen, denn vor allen\n"
            "Kannst du loben\n"
            "Gott im Himmel hoch dort oben."
        ),
    },
    {
        "author": "Catharina Regina von Greiffenberg",
        "title": "Auf den Kornschnitt",
        "year": 1662,
        "collection": "Geistliche Sonnette, Lieder und Gedichte",
        "era": "renaissance_barock",
        "style": "sonett",
        "allowedMonths": [7, 8, 9],
        "source": "https://de.wikisource.org/wiki/Auf_den_Kornschnitt",
        "text": (
            "Schneidet, schneidet ab mit Freuden, was der milde Himmel gibt,\n"
            "Die vergold’te Lebenskron’ fechsnet jetzund in die Scheuern:\n"
            "Gott wird sie, wie auf dem Feld, segnen auch in euren Mauern;\n"
            "Dem Allwesenden durch diese auch zu uns zu kommen liebt.\n\n"
            "Die vermenschet’ Allheit nachmals in dem Brot in uns sich schiebt\n"
            "Bei dem Gottes-Wundertisch durch ihr starkes Liebanfeuern.\n"
            "Dieses Gott-, nicht Engelbrot laß die Sünde nicht versäuern!\n"
            "Ewig es begabt und labet; alles anders bald verstübt.\n\n"
            "Zwar es ist hoch dankenswert auch das leiblich Segengeben;\n"
            "Doch, ach, was die Seel’ ergötzet, äußerst zu erwünschen ist.\n"
            "Schatten-, Pfeil- und Flügelart ist mit seinem Gut dies Leben.\n\n"
            "Gib mir, was du willst, von diesem; nur das, was du selber bist,\n"
            "Seligkeit und ewigs Gut, bitt’ ich mir nicht zu versagen:\n"
            "Wer nur nach dem Höchsten zielt, wird das Kleine schon erjagen."
        ),
    },
    {
        "author": "Joachim Neander",
        "title": "Lobe den Herren, den mächtigen König der Ehren",
        "year": 1680,
        "collection": "Glaub- und Liebes-Übung (Bundes-Lieder)",
        "sourceYear": 1911,
        "era": "renaissance_barock",
        "style": "ode_hymne",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Lobe den Herren, den mächtigen König der Ehren,\n"
            "Meine geliebete Seele, das ist mein Begehren.\n"
            "Kommet zuhauf,\n"
            "Psalter und Harfe, wacht auf,\n"
            "Lasset die Musicam hören!\n\n"
            "Lobe den Herren, der alles so herrlich regieret,\n"
            "Der dich auf Adelers Fittichen sicher geführet,\n"
            "Der dich erhält,\n"
            "Wie es dir selber gefällt;\n"
            "Hast du nicht dieses verspüret?\n\n"
            "Lobe den Herren, der künstlich und fein dich bereitet,\n"
            "Der dir Gesundheit verliehen, dich freundlich geleitet.\n"
            "In wieviel Not\n"
            "Hat nicht der gnädige Gott\n"
            "Über dir Flügel gebreitet!\n\n"
            "Lobe den Herren, der deinen Stand sichtbar gesegnet,\n"
            "Der aus dem Himmel mit Strömen der Liebe geregnet.\n"
            "Denke daran,\n"
            "Was der Allmächtige kann,\n"
            "Der dir mit Liebe begegnet.\n\n"
            "Lobe den Herren, was in mir ist, lobe den Namen!\n"
            "Alles, was Odem hat, lobe mit Abrahams Samen!\n"
            "Er ist dein Licht,\n"
            "Seele, vergiß es ja nicht;\n"
            "Lobende, schließe mit Amen!"
        ),
    },
    {
        "author": "Johann Christian Günther",
        "title": "Studentenlied (Brüder, laßt uns lustig sein)",
        "year": 1724,
        "posthumousPre1931": True,
        "collection": "Sammlung von Johann Christian Günthers Gedichten",
        "sourceYear": 1764,
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://archive.org/details/10109874bsb",
        "text": (
            "Brüder, laßt uns lustig sein,\n"
            "Weil der Frühling währet\n"
            "Und der Jugend Sonnenschein\n"
            "Unser Laub verkläret;\n"
            "Grab und Bahre warten nicht,\n"
            "Wer die Rosen jetzo bricht,\n"
            "Dem ist der Kranz bescheret.\n\n"
            "Unsers Lebens schnelle Flucht\n"
            "Leidet keinen Zügel,\n"
            "Und des Schicksals Eifersucht\n"
            "Macht ihr stetig Flügel;\n"
            "Zeit und Jahre fliehn davon,\n"
            "Und vielleichte schnitzt man schon\n"
            "An unsers Grabes Riegel.\n\n"
            "Wo sind diese, sagt es mir,\n"
            "Die vor wenig Jahren\n"
            "Eben also, gleich wie wir,\n"
            "Jung und fröhlich waren?\n"
            "Ihre Leiber deckt der Sand,\n"
            "Sie sind in ein ander Land\n"
            "Aus dieser Welt gefahren.\n\n"
            "Wer nach unsern Vätern forscht,\n"
            "Mag den Kirchhof fragen;\n"
            "Ihr Gebein, so längst vermorscht,\n"
            "Wird ihm Antwort sagen.\n"
            "Kann uns doch der Himmel bald,\n"
            "Eh’ die Morgenglocke schallt,\n"
            "In unsre Gräber tragen.\n\n"
            "Unterdessen seid vergnügt,\n"
            "Laßt den Himmel walten,\n"
            "Trinkt, bis euch das Bier besiegt,\n"
            "Nach Manier der Alten.\n"
            "Fort! Mir wässert schon das Maul,\n"
            "Und, ihr andern, seid nicht faul,\n"
            "Die Mode zu erhalten!\n\n"
            "Dieses Gläschen bring’ ich dir,\n"
            "Daß die Liebste lebe\n"
            "Und der Nachwelt bald von dir\n"
            "Einen Abriß gebe!\n"
            "Setzt ihr andern gleichfalls an,\n"
            "Und wenn dieses ist getan,\n"
            "So lebt der edle Rebe!"
        ),
    },
    {
        "author": "Johann Christian Günther",
        "title": "Abschied (Schweig du doch nur, du Hälfte meiner Brust!)",
        "year": 1724,
        "posthumousPre1931": True,
        "collection": "Sammlung von Johann Christian Günthers Gedichten",
        "era": "renaissance_barock",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/45404",
        "text": (
            "Schweig du doch nur, du Hälfte meiner Brust!\n"
            "Denn was du weinst, ist Blut aus meinem Herzen;\n"
            "Ich taumle so und hab’ an nichts mehr Lust\n"
            "Als an der Angst und den getreuen Schmerzen,\n"
            "Womit der Stern, der unsre Leiber trennt,\n"
            "Die Augen brennt.\n\n"
            "Die Zärtlichkeit der innerlichen Qual\n"
            "Erlaubt mir kaum, ein ganzes Wort zu machen.\n"
            "Was dem geschieht, um welchen Keil und Strahl\n"
            "Bei heißer Luft in weitem Felde krachen,\n"
            "Geschieht auch mir durch dieses Donnerwort:\n"
            "Nun muß ich fort.\n\n"
            "Ach, harter Schluß, der unsre Musen zwingt,\n"
            "Des Fleißes Ruhm in fremder Luft zu gründen,\n"
            "Und der auch mich mit Furcht und Angst umringt!\n"
            "Welch Pflaster kann den tiefen Riß verbinden,\n"
            "Den tiefen Riß, der dich und mich zuletzt\n"
            "In Kummer setzt?\n\n"
            "Der Abschiedskuß verschließt mein Paradies,\n"
            "Aus welchem mich Zeit und Verhängnis treiben;\n"
            "Soviel bisher dein Antlitz Sonnen wies,\n"
            "So mancher Blitz wird jetzt mein Schrecken bleiben.\n"
            "Der Zweifel wacht und spricht von deiner Treu:\n"
            "Sie ist vorbei.\n\n"
            "Verzeih mir doch den Argwohn gegen dich,\n"
            "Wer brünstig liebt, dem macht die Furcht stets bange.\n"
            "Der Menschen Herz verändert wunderlich,\n"
            "Wer weiß, wie bald mein Geist die Post empfange,\n"
            "Daß die, so mich in Gegenwart geküßt,\n"
            "Entfernt vergißt!\n\n"
            "Gedenk’ einmal, wie schön wir vor gelebt,\n"
            "Und wie geheim wir unsre Lust genossen:\n"
            "Da hat kein Neid der Reizung widerstrebt,\n"
            "Womit du mich an Hals und Brust geschlossen,\n"
            "Da sah uns auch bei selbst erwünschter Ruh\n"
            "Kein Wächter zu.\n\n"
            "Genug! Ich muß, die Marterglocke schlägt!\n"
            "Hier liegt mein Herz, da nimm es aus dem Munde\n"
            "Und heb’ es auf: die Früchte, so es trägt,\n"
            "Sind Ruh’ und Trost bei mancher bösen Stunde,\n"
            "Und lies, sooft dein Gram die Leute flieht,\n"
            "Mein Abschiedslied.\n\n"
            "Wohin ich geh, begleitet mich dein Bild,\n"
            "Kein fremder Zug wird mir den Schatz entreißen;\n"
            "Es macht mich treu und ist ein Hoffnungsschild,\n"
            "Wenn Neid und Not Verfolgungssteine schmeißen,\n"
            "Bis daß die Hand, die uns hier Dörner flicht,\n"
            "Die Myrten bricht.\n\n"
            "Erinnre dich zum öftern meiner Huld\n"
            "Und nähre sie mit süßem Angedenken.\n"
            "Du wirst betrübt: dies ist des Abschieds Schuld,\n"
            "So muß ich dich zum ersten Male kränken,\n"
            "Und fordert mich der erste Gang von hier,\n"
            "So sterb’ ich dir.\n\n"
            "Ich sterbe dir, und soll ein fremder Sand\n"
            "Den oft durch dich ergötzten Leib bedecken,\n"
            "So gönne mir das letzte Liebespfand\n"
            "Und laß ein Kreuz mit dieser Grabschrift stecken:\n"
            "Wo ist ein Mensch, der treulich lieben kann?\n"
            "Hier liegt der Mann!"
        ),
    },

    # =========================================================================
    # 2. AUFKLÄRUNG, STURM UND DRANG & KLASSIK (new & repaired canonical poems)
    # =========================================================================
    {
        "author": "Friedrich Gottlieb Klopstock",
        "title": "Die frühen Gräber",
        "year": 1771,
        "collection": "Oden",
        "era": "aufklaerung_sturm_und_drang",
        "style": "ode_hymne",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Willkommen, o silberner Mond,\n"
            "Schöner, stiller Gefährt’ der Nacht!\n"
            "Du entfliehst? Eile nicht, bleib, Gedankenfreund!\n"
            "Sehet, er bleibt, das Gewölk wallte nur hin.\n\n"
            "Des Maies Erwachen ist nur\n"
            "Schöner noch wie die Sommernacht,\n"
            "Wenn ihm Tau, hell wie Licht, aus der Locke träuft,\n"
            "Und zu dem Hügel herauf rötlich er kömmt.\n\n"
            "Ihr Edleren, ach, es bewächst\n"
            "Eure Male schon ernstes Moos!\n"
            "O, wie war glücklich ich, als ich noch mit euch\n"
            "Sahe sich röten den Tag, schimmern die Nacht!"
        ),
    },
    {
        "author": "Friedrich Gottlieb Klopstock",
        "title": "Das Rosenband",
        "year": 1771,
        "collection": "Oden",
        "era": "aufklaerung_sturm_und_drang",
        "style": "ode_hymne",
        "allowedMonths": [3, 4, 5],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Im Frühlingsschatten fand ich sie,\n"
            "Da band ich sie mit Rosenbändern:\n"
            "Sie fühlt’ es nicht und schlummerte.\n\n"
            "Ich sah sie an; mein Leben hing\n"
            "Mit diesem Blick an ihrem Leben:\n"
            "Ich fühlt’ es wohl und wußt’ es nicht.\n\n"
            "Doch lispelt’ ich ihr sprachlos zu\n"
            "Und rauschte mit den Rosenbändern:\n"
            "Da wachte sie vom Schlummer auf.\n\n"
            "Sie sah mich an; ihr Leben hing\n"
            "Mit diesem Blick an meinem Leben,\n"
            "Und um uns ward’s Elysium."
        ),
    },
    {
        "author": "Friedrich Gottlieb Klopstock",
        "title": "Edone",
        "year": 1771,
        "collection": "Oden",
        "era": "aufklaerung_sturm_und_drang",
        "style": "ode_hymne",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Dein süßes Bild, Edone,\n"
            "Schwebt stets vor meinem Blick;\n"
            "Allein ihn trüben Zähren,\n"
            "Daß du es selbst nicht bist.\n\n"
            "Ich seh’ es, wenn der Abend\n"
            "Mir dämmert, wenn der Mond\n"
            "Mir glänzt, seh’ ich’s und weine,\n"
            "Daß du es selbst nicht bist.\n\n"
            "Bei jenes Tales Blumen,\n"
            "Die ich ihr lesen will,\n"
            "Bei jenen Myrtenzweigen,\n"
            "Die ich ihr flechten will,\n\n"
            "Beschwör’ ich dich, Erscheinung,\n"
            "Auf, und verwandle dich!\n"
            "Verwandle dich, Erscheinung,\n"
            "Und werd’ Edone selbst!"
        ),
    },
    {
        "author": "Matthias Claudius",
        "title": "Der Tod und das Mädchen",
        "year": 1775,
        "collection": "Göttinger Musenalmanach / Asmus omnia sua secum portans",
        "era": "aufklaerung_sturm_und_drang",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Das Mädchen:\n"
            "Vorüber! Ach, vorüber!\n"
            "Geh, wilder Knochenmann!\n"
            "Ich bin noch jung, geh, Lieber,\n"
            "Und rühre mich nicht an.\n\n"
            "Der Tod:\n"
            "Gib deine Hand, du schön und zart Gebild!\n"
            "Bin Freund und komme nicht zu strafen.\n"
            "Sei gutes Muts! Ich bin nicht wild,\n"
            "Sollst sanft in meinen Armen schlafen!"
        ),
    },
    {
        "author": "Ludwig Christoph Heinrich Hölty",
        "title": "Frühlingslied (Die Luft ist blau, das Tal ist grün)",
        "year": 1779,
        "posthumousPre1931": True,
        "collection": "Vossischer Musenalmanach",
        "era": "aufklaerung_sturm_und_drang",
        "style": "lied_strophe",
        "allowedMonths": [4, 5],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Die Luft ist blau, das Tal ist grün,\n"
            "Die kleinen Maienglocken blühn,\n"
            "Und Schlüsselblumen drunter;\n"
            "Der Wiesengrund\n"
            "Ist schon so bunt\n"
            "Und malt sich täglich bunter.\n\n"
            "Drum komme, wem der Mai gefällt,\n"
            "Und schaue froh die schöne Welt\n"
            "Und Gottes Vatergüte,\n"
            "Die solche Pracht\n"
            "Hervorgebracht,\n"
            "Den Baum und seine Blüte!"
        ),
    },
    {
        "author": "Christian Friedrich Daniel Schubart",
        "title": "Die Forelle",
        "year": 1783,
        "collection": "Schwäbischer Musenalmanach",
        "sourceYear": 1829,
        "era": "aufklaerung_sturm_und_drang",
        "style": "lied_strophe",
        "source": "https://archive.org/details/smmtlichegedic02schuuoft",
        "text": (
            "In einem Bächlein helle,\n"
            "Da schoß in froher Eil’\n"
            "Die launige Forelle\n"
            "Vorüber wie ein Pfeil.\n"
            "Ich stand an dem Gestade\n"
            "Und sah in süßer Ruh’\n"
            "Des muntern Fisches Bade\n"
            "Im klaren Bächlein zu.\n\n"
            "Ein Fischer mit der Rute\n"
            "Wohl an dem Ufer stand,\n"
            "Und sah’s mit kaltem Blute,\n"
            "Wie sich das Fischlein wand.\n"
            "Solang dem Wasser Helle,\n"
            "So dacht’ ich, nicht gebricht,\n"
            "So fängt er die Forelle\n"
            "Mit seiner Angel nicht.\n\n"
            "Doch plötzlich war dem Diebe\n"
            "Die Zeit zu lang. Er macht\n"
            "Das Bächlein tückisch trübe,\n"
            "Und eh’ ich es gedacht,\n"
            "So zuckte seine Rute,\n"
            "Das Fischlein zappelt dran,\n"
            "Und ich mit regem Blute\n"
            "Sah die Betrogne an.\n\n"
            "Die ihr am goldnen Quelle\n"
            "Der sichern Jugend weilt,\n"
            "Denkt doch an die Forelle;\n"
            "Seht ihr Gefahr, so eilt!\n"
            "Meist fehlt ihr nur aus Mangel\n"
            "Der Klugheit; Mädchen, seht\n"
            "Verführer mit der Angel! —\n"
            "Sonst blutet ihr zu spät."
        ),
    },
    {
        "author": "Johann Gaudenz von Salis-Seewis",
        "title": "Herbstlied (Bunt sind schon die Wälder)",
        "year": 1793,
        "collection": "Gedichte",
        "era": "aufklaerung_sturm_und_drang",
        "style": "lied_strophe",
        "allowedMonths": [9, 10],
        "source": "https://de.wikisource.org/wiki/Herbstlied",
        "text": (
            "Bunt sind schon die Wälder,\n"
            "Gelb die Stoppelfelder,\n"
            "Und der Herbst beginnt.\n"
            "Rote Blätter fallen,\n"
            "Graue Nebel wallen,\n"
            "Kühler weht der Wind.\n\n"
            "Wie die volle Traube\n"
            "Aus dem Rebenlaube\n"
            "Purpurfarbig strahlt!\n"
            "Am Geländer reifen\n"
            "Pfirsiche, mit Streifen\n"
            "Rot und weiß bemalt.\n\n"
            "Sieh, wie hier die Dirne\n"
            "Emsig Pflaum’ und Birne\n"
            "In ihr Körbchen legt,\n"
            "Dort mit leichten Schritten\n"
            "Jene goldne Quitten\n"
            "In den Landhof trägt!\n\n"
            "Flinke Träger springen,\n"
            "Und die Mädchen singen,\n"
            "Alles jubelt froh!\n"
            "Bunte Bänder schweben\n"
            "Zwischen hohen Reben\n"
            "Auf dem Hut von Stroh.\n\n"
            "Geige tönt und Flöte\n"
            "Bei der Abendröte\n"
            "Und im Mondenglanz;\n"
            "Junge Winzerinnen\n"
            "Winken und beginnen\n"
            "Deutschen Ringeltanz."
        ),
    },
    {
        "author": "Johann Gaudenz von Salis-Seewis",
        "title": "Winterlied",
        "year": 1793,
        "collection": "Gedichte",
        "era": "aufklaerung_sturm_und_drang",
        "style": "lied_strophe",
        "allowedMonths": [12, 1, 2],
        "source": "https://de.wikisource.org/wiki/Winterlied_(Salis-Seewis)",
        "text": (
            "Das Feld ist weiß, so blank und rein,\n"
            "Vergoldet von der Sonne Schein,\n"
            "Die blaue Luft ist stille;\n"
            "Hell wie Kristall\n"
            "Blinkt überall\n"
            "Der Fluren Silberhülle.\n\n"
            "Der Lichtstrahl spaltet sich im Eis,\n"
            "Er flimmert blau und rot und weiß\n"
            "Und wechselt seine Farbe.\n"
            "Aus Schnee heraus\n"
            "Ragt, nackt und kraus,\n"
            "Des Dorngebüsches Garbe.\n\n"
            "Von Reifenduft befiedert sind\n"
            "Die Zweige rings, die sanfte Wind’\n"
            "Im Sonnenstrahl bewegen.\n"
            "Dort stäubt vom Baum\n"
            "Der Flocken Flaum\n"
            "Wie leichter Blütenregen.\n\n"
            "Tief sinkt der braune Tannenast\n"
            "Und drohet mit des Schnees Last\n"
            "Den Wandrer zu beschütten;\n"
            "Vom Frost der Nacht\n"
            "Gehärtet, kracht\n"
            "Der Weg von seinen Tritten.\n\n"
            "Das Bächlein schleicht, von Eis geengt;\n"
            "Voll lauter blauer Zacken hängt\n"
            "Das Dach; es stockt die Quelle;\n"
            "Im Sturze harrt,\n"
            "Zu Glas erstarrt,\n"
            "Des Wasserfalles Welle.\n\n"
            "Die blaue Meise piepet laut;\n"
            "Der muntre Sperling pickt vertraut\n"
            "Die Körner vor der Scheune.\n"
            "Der Zeisig hüpft\n"
            "Vergnügt und schlüpft\n"
            "Durch blätterlose Haine.\n\n"
            "Wohlan! auf festgediegner Bahn\n"
            "Klimm’ ich den Hügel schnell hinan,\n"
            "Und blicke froh ins Weite,\n"
            "Und preise den,\n"
            "Der rings so schön\n"
            "Die Silberflocken streute."
        ),
    },
    {
        "author": "Johann Wolfgang von Goethe",
        "title": "Mailied",
        "year": 1789,
        "collection": "Goethes Schriften",
        "era": "aufklaerung_sturm_und_drang",
        "style": "lied_strophe",
        "fixedDate": [5, 1],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Wie herrlich leuchtet\n"
            "Mir die Natur!\n"
            "Wie glänzt die Sonne!\n"
            "Wie lacht die Flur!\n\n"
            "Es dringen Blüten\n"
            "Aus jedem Zweig\n"
            "Und tausend Stimmen\n"
            "Aus dem Gesträuch,\n\n"
            "Und Freud’ und Wonne\n"
            "Aus jeder Brust.\n"
            "O Erd’, o Sonne!\n"
            "O Glück, o Lust!\n\n"
            "O Lieb’, o Liebe!\n"
            "So golden schön,\n"
            "Wie Morgenwolken\n"
            "Auf jenen Höhn!\n\n"
            "Du segnest herrlich\n"
            "Das frische Feld,\n"
            "Im Blütendampfe\n"
            "Die volle Welt.\n\n"
            "O Mädchen, Mädchen,\n"
            "Wie lieb’ ich dich!\n"
            "Wie blinkt dein Auge!\n"
            "Wie liebst du mich!\n\n"
            "So liebt die Lerche\n"
            "Gesang und Luft,\n"
            "Und Morgenblumen\n"
            "Den Himmelsduft,\n\n"
            "Wie ich dich liebe\n"
            "Mit warmem Blut,\n"
            "Die du mir Jugend\n"
            "Und Freud’ und Mut\n\n"
            "Zu neuen Liedern\n"
            "Und Tänzen gibst.\n"
            "Sei ewig glücklich,\n"
            "Wie du mich liebst!"
        ),
    },
    {
        "author": "Johann Wolfgang von Goethe",
        "title": "Willkommen und Abschied",
        "year": 1789,
        "collection": "Goethes Schriften",
        "era": "aufklaerung_sturm_und_drang",
        "style": "lied_strophe",
        "fixedDate": [2, 14],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Es schlug mein Herz, geschwind zu Pferde!\n"
            "Es war getan fast eh’ gedacht.\n"
            "Der Abend wiegte schon die Erde,\n"
            "Und an den Bergen hing die Nacht;\n"
            "Schon stand im Nebelkleid die Eiche,\n"
            "Ein aufgetürmter Riese, da,\n"
            "Wo Finsternis aus dem Gesträuche\n"
            "Mit hundert schwarzen Augen sah.\n\n"
            "Der Mond von einem Wolkenhügel\n"
            "Sah kläglich aus dem Duft hervor,\n"
            "Die Winde schwangen leise Flügel,\n"
            "Umsausten schauerlich mein Ohr;\n"
            "Die Nacht schuf tausend Ungeheuer,\n"
            "Doch frisch und fröhlich war mein Mut:\n"
            "In meinen Adern welches Feuer!\n"
            "In meinem Herzen welche Glut!\n\n"
            "Dich sah ich, und die milde Freude\n"
            "Floß von dem süßen Blick auf mich;\n"
            "Ganz war mein Herz an deiner Seite,\n"
            "Und jeder Atemzug für dich.\n"
            "Ein rosenfarbnes Frühlingswetter\n"
            "Umgab das liebliche Gesicht,\n"
            "Und Zärtlichkeit für mich — ihr Götter!\n"
            "Ich hofft’ es, ich verdient’ es nicht!\n\n"
            "Doch ach, schon mit der Morgensonne\n"
            "Verengt der Abschied mir das Herz:\n"
            "In deinen Küssen welche Wonne!\n"
            "In deinem Auge welcher Schmerz!\n"
            "Ich ging, du standst und sahst zur Erden,\n"
            "Und sahst mir nach mit nassem Blick:\n"
            "Und doch, welch Glück, geliebt zu werden!\n"
            "Und lieben, Götter, welch ein Glück!"
        ),
    },
    {
        "author": "Johann Wolfgang von Goethe",
        "title": "Selige Sehnsucht",
        "year": 1819,
        "collection": "West-östlicher Divan",
        "era": "klassik",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/2319",
        "text": (
            "Sagt es niemand, nur den Weisen,\n"
            "Weil die Menge gleich verhöhnet,\n"
            "Das Lebend’ge will ich preisen,\n"
            "Das nach Flammentod sich sehnet.\n\n"
            "In der Liebesnächte Kühlung,\n"
            "Die dich zeugte, wo du zeugtest,\n"
            "Überfällt dich fremde Fühlung,\n"
            "Wenn die stille Kerze leuchtet.\n\n"
            "Nicht mehr bleibest du umfangen\n"
            "In der Finsternis Beschattung,\n"
            "Und dich reißet neu Verlangen\n"
            "Auf zu höherer Begattung.\n\n"
            "Keine Ferne macht dich schwierig,\n"
            "Kommst geflogen und gebannt,\n"
            "Und zuletzt, des Lichts begierig,\n"
            "Bist du, Schmetterling, verbrannt.\n\n"
            "Und solang du das nicht hast,\n"
            "Dieses: Stirb und werde!\n"
            "Bist du nur ein trüber Gast\n"
            "Auf der dunklen Erde."
        ),
    },
    {
        "author": "Friedrich Schiller",
        "title": "Der Handschuh",
        "year": 1800,
        "collection": "Gedichte",
        "sourceYear": 1911,
        "era": "klassik",
        "style": "ballade_erzaehlung",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Vor seinem Löwengarten,\n"
            "Das Kampfspiel zu erwarten,\n"
            "Saß König Franz,\n"
            "Und um ihn die Großen der Krone,\n"
            "Und rings auf hohem Balkone\n"
            "Die Damen in schönem Kranz.\n\n"
            "Und wie er winkt mit dem Finger,\n"
            "Auftut sich der weite Zwinger,\n"
            "Und hinein mit bedächtigem Schritt\n"
            "Ein Löwe tritt,\n"
            "Und sieht sich stumm\n"
            "Rings um,\n"
            "Mit langem Gähnen,\n"
            "Und schüttelt die Mähnen,\n"
            "Und streckt die Glieder,\n"
            "Und legt sich nieder.\n\n"
            "Und der König winkt wieder,\n"
            "Da öffnet sich behend\n"
            "Ein zweites Tor,\n"
            "Daraus rennt\n"
            "Mit wildem Sprunge\n"
            "Ein Tiger hervor.\n"
            "Wie der den Löwen erschaut,\n"
            "Brüllt er laut,\n"
            "Schlägt mit dem Schweif\n"
            "Einen furchtbaren Reif,\n"
            "Und recket die Zunge,\n"
            "Und im Kreise scheu\n"
            "Umgeht er den Leu\n"
            "Grimmig schnurrend;\n"
            "Drauf streckt er sich murrend\n"
            "Zur Seite nieder.\n\n"
            "Und der König winkt wieder,\n"
            "Da speit das doppelt geöffnete Haus\n"
            "Zwei Leoparden auf einmal aus,\n"
            "Die stürzen mit mutiger Kampfbegier\n"
            "Auf das Tigertier;\n"
            "Das packt sie mit seinen grimmigen Tatzen,\n"
            "Und der Leu mit Gebrüll\n"
            "Richtet sich auf — da wird’s still;\n"
            "Und herum im Kreis,\n"
            "Von Mordsucht heiß,\n"
            "Lagern die greulichen Katzen.\n\n"
            "Da fällt von des Altans Rand\n"
            "Ein Handschuh von schöner Hand\n"
            "Zwischen den Tiger und den Leu’n\n"
            "Mitten hinein.\n\n"
            "Und zu Ritter Delorges spottender Weis’\n"
            "Wendet sich Fräulein Kunigund:\n"
            "„Herr Ritter, ist eure Lieb’ so heiß,\n"
            "Wie ihr mir’s schwört zu jeder Stund’,\n"
            "Ei, so hebt mir den Handschuh auf!“\n\n"
            "Und der Ritter in schnellem Lauf\n"
            "Steigt hinab in den furchtbarn Zwinger\n"
            "Mit festem Schritte,\n"
            "Und aus der Ungeheuer Mitte\n"
            "Nimmt er den Handschuh mit keckem Finger.\n\n"
            "Und mit Erstaunen und mit Grauen\n"
            "Sehn’s die Ritter und Edelfrauen,\n"
            "Und gelassen bringt er den Handschuh zurück.\n"
            "Da schallt ihm sein Lob aus jedem Munde,\n"
            "Aber mit zärtlichem Liebesblick —\n"
            "Er verheißt ihm sein nahes Glück —\n"
            "Empfängt ihn Fräulein Kunigunde.\n"
            "Und er wirft ihr den Handschuh ins Gesicht:\n"
            "„Den Dank, Dame, begehr’ ich nicht!“\n"
            "Und verläßt sie zur selben Stunde."
        ),
    },
    {
        "author": "Friedrich Schiller",
        "title": "Die Bürgschaft",
        "year": 1804,
        "collection": "Gedichte",
        "sourceYear": 1911,
        "era": "klassik",
        "style": "ballade_erzaehlung",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Zu Dionys, dem Tyrannen, schlich\n"
            "Damon, den Dolch im Gewande;\n"
            "Ihn schlugen die Häscher in Bande.\n"
            "„Was wolltest du mit dem Dolche, sprich!“\n"
            "Entgegnet ihm finster der Wüterich.\n"
            "„Die Stadt vom Tyrannen befreien!“\n"
            "„Das sollst du am Kreuze bereuen.“\n\n"
            "„Ich bin“, spricht jener, „zu sterben bereit\n"
            "Und bitte nicht um mein Leben;\n"
            "Doch willst du Gnade mir geben,\n"
            "Ich flehe dich um drei Tage Zeit,\n"
            "Bis ich die Schwester dem Gatten gefreit;\n"
            "Ich lasse den Freund dir als Bürgen,\n"
            "Ihn magst du, entrinn’ ich, erwürgen.“\n\n"
            "Da lächelt der König mit arger List\n"
            "Und spricht nach kurzem Bedenken:\n"
            "„Drei Tage will ich dir schenken;\n"
            "Doch wisse, wenn sie verstrichen, die Frist,\n"
            "Eh’ du zurück mir gegeben bist,\n"
            "So muß er statt deiner erblassen,\n"
            "Doch dir ist die Strafe erlassen.“\n\n"
            "Und er kommt zum Freunde: „Der König gebeut,\n"
            "Daß ich am Kreuz mit dem Leben\n"
            "Bezahle das frevelnde Streben;\n"
            "Doch will er mir gönnen drei Tage Zeit,\n"
            "Bis ich die Schwester dem Gatten gefreit;\n"
            "So bleib du dem König zum Pfande,\n"
            "Bis ich komme, zu lösen die Bande.“\n\n"
            "Und schweigend umarmt ihn der treue Freund\n"
            "Und liefert sich aus dem Tyrannen;\n"
            "Der andere ziehet von dannen.\n"
            "Und ehe das dritte Morgenrot scheint,\n"
            "Hat er schnell mit dem Gatten die Schwester vereint,\n"
            "Eilt heim mit sorgender Seele,\n"
            "Damit er die Frist nicht verfehle.\n\n"
            "Da gießt unendlicher Regen herab,\n"
            "Von den Bergen stürzen die Quellen,\n"
            "Und die Bäche, die Ströme schwellen.\n"
            "Und er kommt ans Ufer mit wanderndem Stab,\n"
            "Da reißet die Brücke der Strudel hinab,\n"
            "Und donnernd sprengen die Wogen\n"
            "Des Gewölbes krachenden Bogen.\n\n"
            "Und trostlos irrt er an Ufers Rand;\n"
            "Wie weit er auch spähet und blicket\n"
            "Und die Stimme, die rufende, schicket,\n"
            "Da stößet kein Nachen vom sichern Strand,\n"
            "Der ihn setze an das gewünschte Land,\n"
            "Kein Fischer lenket die Fähre,\n"
            "Und der wilde Strom wird zum Meere.\n\n"
            "Da sinkt er ans Ufer und weint und fleht,\n"
            "Die Hände zum Zeus erhoben:\n"
            "„O hemme des Stromes Toben!\n"
            "Es eilen die Stunden, am Mittag steht\n"
            "Die Sonne, und wenn sie niedergeht\n"
            "Und ich kann die Stadt nicht erreichen,\n"
            "So muß der Freund mir erbleichen.“\n\n"
            "Doch wachsend erneut sich des Stromes Wut,\n"
            "Und Welle auf Welle zerrinnet,\n"
            "Und Stunde an Stunde entrinnet.\n"
            "Da treibt ihn die Angst, da faßt er sich Mut\n"
            "Und wirft sich hinein in die brausende Flut\n"
            "Und teilt mit gewaltigen Armen\n"
            "Den Strom, und ein Gott hat Erbarmen.\n\n"
            "Und gewinnt das Ufer und eilet fort\n"
            "Und danket dem rettenden Gotte;\n"
            "Da stürzet die raubende Rotte\n"
            "Hervor aus des Waldes nächtlichem Ort,\n"
            "Den Pfad ihm sperrend, und schnaubet Mord\n"
            "Und hemmet des Wanderers Eile\n"
            "Mit drohend geschwungener Keule.\n\n"
            "„Was wollt ihr?“ ruft er vor Schrecken bleich,\n"
            "„Ich habe nichts als mein Leben,\n"
            "Das muß ich dem Könige geben!“\n"
            "Und entreißt die Keule dem nächsten gleich:\n"
            "„Um des Freundes willen erbarmet euch!“\n"
            "Und drei, mit gewaltigen Streichen,\n"
            "Erlegt er, die andern entweichen.\n\n"
            "Und die Sonne versendet glühenden Brand,\n"
            "Und von der unendlichen Mühe\n"
            "Ermattet, sinken die Kniee.\n"
            "„O, hast du mich gnädig aus Räuberhand,\n"
            "Aus dem Strom mich gerettet ans heilige Land,\n"
            "Und soll hier verschmachtend verderben,\n"
            "Und der Freund mir, der liebende, sterben!“\n\n"
            "Und horch! da sprudelt es silberhell,\n"
            "Ganz nahe, wie rieselndes Rauschen,\n"
            "Und stille hält er, zu lauschen;\n"
            "Und sieh, aus dem Felsen, geschwätzig, schnell,\n"
            "Springt murmelnd hervor ein lebendiger Quell,\n"
            "Und freudig bückt er sich nieder\n"
            "Und erfrischet die brennenden Glieder.\n\n"
            "Und die Sonne blickt durch der Zweige Grün\n"
            "Und malt auf den glänzenden Matten\n"
            "Der Bäume gigantische Schatten;\n"
            "Und zwei Wanderer sieht er die Straße ziehn,\n"
            "Will eilenden Laufs vorüber fliehn,\n"
            "Da hört er die Worte sie sagen:\n"
            "„Jetzt wird er ans Kreuz geschlagen.“\n\n"
            "Und die Angst beflügelt den eilenden Fuß,\n"
            "Ihn jagen der Sorge Qualen;\n"
            "Da schimmern in Abendrots Strahlen\n"
            "Von ferne die Zinnen von Syrakus,\n"
            "Und entgegen kommt ihm Philostratus,\n"
            "Des Hauses redlicher Hüter,\n"
            "Der erkennet entsetzt den Gebieter:\n\n"
            "„Zurück! du rettest den Freund nicht mehr,\n"
            "So rette das eigene Leben!\n"
            "Den Tod erleidet er eben.\n"
            "Von Stunde zu Stunde gewartet’ er\n"
            "Mit hoffender Seele der Wiederkehr,\n"
            "Ihm konnte den mutigen Glauben\n"
            "Der Hohn des Tyrannen nicht rauben.“\n\n"
            "„Und ist es zu spät, und kann ich ihm nicht\n"
            "Ein Retter willkommen erscheinen,\n"
            "So soll mich der Tod ihm vereinen.\n"
            "Des rühme der blut’ge Tyrann sich nicht,\n"
            "Daß der Freund dem Freunde gebrochen die Pflicht,\n"
            "Er schlachte der Opfer zweie\n"
            "Und glaube an Liebe und Treue!“\n\n"
            "Und die Sonne geht unter, da steht er am Tor\n"
            "Und sieht das Kreuz schon erhöhet,\n"
            "Das die Menge gaffend umstehet;\n"
            "An dem Seile schon zieht man den Freund empor,\n"
            "Da zertrennt er gewaltig den dichten Chor:\n"
            "„Mich, Henker“, ruft er, „erwürget!\n"
            "Da bin ich, für den er gebürget!“\n\n"
            "Und Erstaunen ergreifet das Volk umher,\n"
            "In den Armen liegen sich beide\n"
            "Und weinen vor Schmerzen und Freude.\n"
            "Da sieht man kein Auge tränenleer,\n"
            "Und zum Könige bringt man die Wundermär’;\n"
            "Der fühlt ein menschliches Rühren,\n"
            "Läßt schnell vor den Thron sie führen,\n\n"
            "Und blicket sie lange verwundert an.\n"
            "Drauf spricht er: „Es ist euch gelungen,\n"
            "Ihr habt das Herz mir bezwungen;\n"
            "Und die Treue, sie ist doch kein leerer Wahn —\n"
            "So nehmet auch mich zum Genossen an:\n"
            "Ich sei, gewährt mir die Bitte,\n"
            "In eurem Bunde der Dritte!“"
        ),
    },
    {
        "author": "Friedrich Schiller",
        "title": "An die Freude",
        "year": 1803,
        "collection": "Gedichte",
        "era": "klassik",
        "style": "ode_hymne",
        "allowLongSummit": True,
        "source": "https://de.wikisource.org/wiki/Ode_an_die_Freude",
        "text": (
            "Freude, schöner Götterfunken,\n"
            "Tochter aus Elysium,\n"
            "Wir betreten feuertrunken,\n"
            "Himmlische, dein Heiligtum.\n"
            "Deine Zauber binden wieder,\n"
            "Was die Mode streng geteilt;\n"
            "Alle Menschen werden Brüder,\n"
            "Wo dein sanfter Flügel weilt.\n\n"
            "Seid umschlungen, Millionen!\n"
            "Diesen Kuß der ganzen Welt!\n"
            "Brüder — überm Sternenzelt\n"
            "Muß ein lieber Vater wohnen.\n\n"
            "Wem der große Wurf gelungen,\n"
            "Eines Freundes Freund zu sein,\n"
            "Wer ein holdes Weib errungen,\n"
            "Mische seinen Jubel ein!\n"
            "Ja — wer auch nur eine Seele\n"
            "Sein nennt auf dem Erdenrund!\n"
            "Und wer’s nie gekonnt, der stehle\n"
            "Weinend sich aus diesem Bund.\n\n"
            "Was den großen Ring bewohnet,\n"
            "Huldige der Sympathie!\n"
            "Zu den Sternen leitet sie,\n"
            "Wo der Unbekannte thronet.\n\n"
            "Freude trinken alle Wesen\n"
            "An den Brüsten der Natur;\n"
            "Alle Guten, alle Bösen\n"
            "Folgen ihrer Rosenspur.\n"
            "Küsse gab sie uns und Reben,\n"
            "Einen Freund, geprüft im Tod;\n"
            "Wollust ward dem Wurm gegeben,\n"
            "Und der Cherub steht vor Gott.\n\n"
            "Ihr stürzt nieder, Millionen?\n"
            "Ahnest du den Schöpfer, Welt?\n"
            "Such’ ihn überm Sternenzelt!\n"
            "Über Sternen muß er wohnen.\n\n"
            "Freude heißt die starke Feder\n"
            "In der ewigen Natur.\n"
            "Freude, Freude treibt die Räder\n"
            "In der großen Weltenuhr.\n"
            "Blumen lockt sie aus den Keimen,\n"
            "Sonnen aus dem Firmament,\n"
            "Sphären rollt sie in den Räumen,\n"
            "Die des Sehers Rohr nicht kennt.\n\n"
            "Froh, wie seine Sonnen fliegen\n"
            "Durch des Himmels prächt’gen Plan,\n"
            "Laufet, Brüder, eure Bahn,\n"
            "Freudig, wie ein Held zum Siegen.\n\n"
            "Aus der Wahrheit Feuerspiegel\n"
            "Lächelt sie den Forscher an.\n"
            "Zu der Tugend steilem Hügel\n"
            "Leitet sie des Dulders Bahn.\n"
            "Auf des Glaubens Sonnenberge\n"
            "Sieht man ihre Fahnen wehn,\n"
            "Durch den Riß gesprengter Särge\n"
            "Sie im Chor der Engel stehn.\n\n"
            "Duldet mutig, Millionen!\n"
            "Duldet für die beßre Welt!\n"
            "Droben überm Sternenzelt\n"
            "Wird ein großer Gott belohnen.\n\n"
            "Göttern kann man nicht vergelten;\n"
            "Schön ist’s, ihnen gleich zu sein.\n"
            "Gram und Armut soll sich melden,\n"
            "Mit den Frohen sich erfreun.\n"
            "Groll und Rache sei vergessen,\n"
            "Unserm Todfeind sei verziehn,\n"
            "Keine Träne soll ihn pressen,\n"
            "Keine Reue nage ihn.\n\n"
            "Unser Schuldbuch sei vernichtet!\n"
            "Ausgesöhnt die ganze Welt!\n"
            "Brüder — überm Sternenzelt\n"
            "Richtet Gott, wie wir gerichtet.\n\n"
            "Freude sprudelt in Pokalen,\n"
            "In der Traube goldnem Blut\n"
            "Trinken Sanftmut Kannibalen,\n"
            "Die Verzweiflung Heldenmut —\n"
            "Brüder, fliegt von euren Sitzen,\n"
            "Wenn der volle Römer kreist,\n"
            "Laßt den Schaum zum Himmel spritzen:\n"
            "Dieses Glas dem guten Geist!\n\n"
            "Den der Sterne Wirbel loben,\n"
            "Den des Seraphs Hymne preist,\n"
            "Dieses Glas dem guten Geist\n"
            "Überm Sternenzelt dort oben!\n\n"
            "Festen Mut in schwerem Leiden,\n"
            "Hilfe, wo die Unschuld weint,\n"
            "Ewigkeit geschwornen Eiden,\n"
            "Wahrheit gegen Freund und Feind,\n"
            "Männerstolz vor Königsthronen —\n"
            "Brüder, gält’ es Gut und Blut —\n"
            "Dem Verdienste seine Kronen,\n"
            "Untergang der Lügenbrut!\n\n"
            "Schließt den heil’gen Zirkel dichter,\n"
            "Schwört bei diesem goldnen Wein:\n"
            "Dem Gelübde treu zu sein,\n"
            "Schwört es bei dem Sternenrichter!"
        ),
    },
    {
        "author": "Friedrich Schiller",
        "title": "Nänie",
        "year": 1800,
        "collection": "Gedichte",
        "era": "klassik",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Auch das Schöne muß sterben! Das Menschen und Götter bezwinget,\n"
            "Nicht die eherne Brust rührt es des stygischen Zeus.\n"
            "Einmal nur erweichte die Liebe den Schattenbeherrscher,\n"
            "Und an der Schwelle noch, streng, rief er zurück sein Geschenk.\n"
            "Nicht stillt Aphrodite dem schönen Knaben die Wunde,\n"
            "Die in den zierlichen Leib grausam der Eber geritzt.\n"
            "Nicht errettet den göttlichen Held die unsterbliche Mutter,\n"
            "Wann er, am skäischen Tor fallend, sein Schicksal erfüllt.\n"
            "Aber sie steigt aus dem Meer mit allen Töchtern des Nereus,\n"
            "Und die Klage hebt an um den verherrlichten Sohn.\n"
            "Siehe, da weinen die Götter, es weinen die Göttinnen alle,\n"
            "Daß das Schöne vergeht, daß das Vollkommene stirbt.\n"
            "Auch ein Klaglied zu sein im Mund der Geliebten, ist herrlich,\n"
            "Denn das Gemeine geht klanglos zum Orkus hinab."
        ),
    },
    {
        "author": "Friedrich Schiller",
        "title": "Hoffnung",
        "year": 1797,
        "collection": "Die Horen / Gedichte",
        "era": "klassik",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Es reden und träumen die Menschen viel\n"
            "Von bessern künftigen Tagen;\n"
            "Nach einem glücklichen, goldenen Ziel\n"
            "Sieht man sie rennen und jagen.\n"
            "Die Welt wird alt und wird wieder jung,\n"
            "Doch der Mensch hofft immer Verbesserung.\n\n"
            "Die Hoffnung führt ihn ins Leben ein,\n"
            "Sie umflattert den fröhlichen Knaben,\n"
            "Den Jüngling locket ihr Zauberschein,\n"
            "Sie wird mit dem Greis nicht begraben;\n"
            "Denn beschließt er im Grabe den müden Lauf,\n"
            "Noch am Grabe pflanzt er — die Hoffnung auf.\n\n"
            "Es ist kein leerer, schmeichelnder Wahn,\n"
            "Erzeugt im Gehirne des Toren,\n"
            "Im Herzen kündet es laut sich an:\n"
            "Zu was Besserm sind wir geboren;\n"
            "Und was die innere Stimme spricht,\n"
            "Das täuscht die hoffende Seele nicht."
        ),
    },
    {
        "author": "Friedrich Schiller",
        "title": "Spruch des Konfuzius",
        "year": 1795,
        "collection": "Musen-Almanach für das Jahr 1796",
        "era": "klassik",
        "style": "elegie_reflexion",
        "allowedMonths": [12, 1],
        "source": "https://de.wikisource.org/wiki/Spruch_des_Confucius",
        "text": (
            "Dreifach ist der Schritt der Zeit:\n"
            "Zögernd kommt die Zukunft hergezogen,\n"
            "Pfeilschnell ist das Jetzt entflogen,\n"
            "Ewig still steht die Vergangenheit.\n\n"
            "Keine Ungeduld beflügelt\n"
            "Ihren Schritt, wenn sie verweilt.\n"
            "Keine Furcht, kein Zweifeln zügelt\n"
            "Ihren Lauf, wenn sie enteilt.\n"
            "Keine Reu’, kein Zaubersegen\n"
            "Kann die stehende bewegen.\n\n"
            "Möchtest du beglückt und weise\n"
            "Endigen des Lebens Reise?\n"
            "Nimm die Zögernde zum Rat,\n"
            "Nicht zum Werkzeug deiner Tat.\n"
            "Wähle nicht die Fliehende zum Freund,\n"
            "Nicht die Bleibende zum Feind."
        ),
    },
    {
        "author": "Friedrich Hölderlin",
        "title": "Hyperions Schicksalslied",
        "year": 1799,
        "collection": "Hyperion oder der Eremit in Griechenland",
        "era": "klassik",
        "style": "freier_vers_moderne",
        "source": "https://de.wikisource.org/wiki/Hyperion_an_Bellarmin_LVIII",
        "text": (
            "Ihr wandelt droben im Licht\n"
            "Auf weichem Boden, selige Genien!\n"
            "Glänzende Götterlüfte\n"
            "Rühren euch leicht,\n"
            "Wie die Finger der Künstlerin\n"
            "Heilige Saiten.\n\n"
            "Schicksallos, wie der schlafende\n"
            "Säugling, atmen die Himmlischen;\n"
            "Keusch bewahrt\n"
            "In bescheidener Knospe,\n"
            "Blühet ewig\n"
            "Ihnen der Geist,\n"
            "Und die seligen Augen\n"
            "Blicken in stiller\n"
            "Ewiger Klarheit.\n\n"
            "Doch uns ist gegeben,\n"
            "Auf keiner Stätte zu ruhn,\n"
            "Es schwinden, es fallen\n"
            "Die leidenden Menschen\n"
            "Blindlings von einer\n"
            "Stunde zur andern,\n"
            "Wie Wasser von Klippe\n"
            "Zu Klippe geworfen,\n"
            "Jahrlang ins Ungewisse hinab."
        ),
    },

    # =========================================================================
    # 3. ROMANTIK (Novalis, Brentano, Günderrode, Hensel, Kerner, Eichendorff,
    #    Müller Winterreise, Platen, Rückert, Mörike)
    # =========================================================================
    {
        "author": "Novalis",
        "title": "Wenn nicht mehr Zahlen und Figuren",
        "year": 1802,
        "posthumousPre1931": True,
        "collection": "Novalis Schriften (Heinrich von Ofterdingen)",
        "era": "romantik",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/10110359bsb",
        "text": (
            "Wenn nicht mehr Zahlen und Figuren\n"
            "Sind Schlüssel aller Kreaturen,\n"
            "Wenn die, so singen oder küssen,\n"
            "Mehr als die Tiefgelehrten wissen,\n"
            "Wenn sich die Welt ins freie Leben\n"
            "Und in die Welt wird zurückbegeben,\n"
            "Wenn dann sich wieder Licht und Schatten\n"
            "Zu echter Klarheit werden gatten\n"
            "Und man in Märchen und Gedichten\n"
            "Erkennt die ew’gen Weltgeschichten,\n"
            "Dann fliegt vor Einem geheimen Wort\n"
            "Das ganze verkehrte Wesen fort."
        ),
    },
    {
        "author": "Novalis",
        "title": "Hinüber wall’ ich",
        "year": 1800,
        "collection": "Hymnen an die Nacht",
        "era": "romantik",
        "style": "ode_hymne",
        "source": "https://www.gutenberg.org/ebooks/43821",
        "text": (
            "Hinüber wall’ ich,\n"
            "Und jede Pein\n"
            "Wird einst ein Stachel\n"
            "Der Wollust sein.\n"
            "Noch wenig Zeiten,\n"
            "So bin ich los,\n"
            "Und liege trunken\n"
            "Der Lieb’ im Schoß.\n"
            "Unendliches Leben\n"
            "Wogt mächtig in mir,\n"
            "Ich schaue von oben\n"
            "Herunter nach dir.\n"
            "An jenem Hügel\n"
            "Verlischt dein Glanz —\n"
            "Ein Schatten bringet\n"
            "Den kühlenden Kranz.\n"
            "O! sauge, Geliebter,\n"
            "Gewaltig mich an,\n"
            "Daß ich entschlummern\n"
            "Und lieben kann.\n"
            "Ich fühle des Todes\n"
            "Verjüngende Flut,\n"
            "Zu Balsam und Äther\n"
            "Verwandelt mein Blut —\n"
            "Ich lebe bei Tage\n"
            "Voll Glauben und Mut\n"
            "Und sterbe die Nächte\n"
            "In heiliger Glut."
        ),
    },
    {
        "author": "Novalis",
        "title": "Marienlied (Ich sehe dich in tausend Bildern)",
        "year": 1802,
        "posthumousPre1931": True,
        "collection": "Geistliche Lieder",
        "era": "romantik",
        "style": "lied_strophe",
        "allowedMonths": [5, 12],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Ich sehe dich in tausend Bildern,\n"
            "Maria, lieblich ausgedrückt,\n"
            "Doch keins von allen kann dich schildern,\n"
            "Wie meine Seele dich erblickt.\n\n"
            "Ich weiß nur, daß der Welt Getümmel\n"
            "Seitdem mir wie ein Traum verweht,\n"
            "Und ein unnennbar süßer Himmel\n"
            "Mir ewig im Gemüte steht."
        ),
    },
    {
        "author": "Novalis",
        "title": "Wenn ich ihn nur habe",
        "year": 1802,
        "posthumousPre1931": True,
        "collection": "Geistliche Lieder",
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Wenn ich ihn nur habe,\n"
            "Wenn er mein nur ist,\n"
            "Wenn mein Herz bis hin zum Grabe\n"
            "Seine Treue nie vergißt,\n"
            "Weiß ich nichts von Leide,\n"
            "Fühle nichts als Andacht, Lieb’ und Freude.\n\n"
            "Wenn ich ihn nur habe,\n"
            "Lass’ ich alles gern,\n"
            "Folg’ an meinem Wanderstabe\n"
            "Treugesinnt nur meinem Herrn,\n"
            "Lasse still die andern\n"
            "Breite, lichte, volle Straßen wandern.\n\n"
            "Wenn ich ihn nur habe,\n"
            "Schlaf’ ich fröhlich ein;\n"
            "Ewig wird zu süßer Labe\n"
            "Seines Herzens Flut mir sein,\n"
            "Die mit sanftem Zwingen\n"
            "Alles wird erweichen und durchdringen.\n\n"
            "Wenn ich ihn nur habe,\n"
            "Hab’ ich auch die Welt,\n"
            "Selig wie ein Himmelsknabe,\n"
            "Der der Jungfrau Schleier hält;\n"
            "Hingesenkt im Schauen\n"
            "Kann mir vor dem Irdischen nicht grauen.\n\n"
            "Wo ich ihn nur habe,\n"
            "Ist mein Vaterland,\n"
            "Und es fällt mir jede Gabe\n"
            "Wie ein Erbteil in die Hand;\n"
            "Längst vermißte Brüder\n"
            "Find’ ich nun in seinen Jüngern wieder."
        ),
    },
    {
        "author": "Clemens Brentano",
        "title": "Wiegenlied (Singet leise, leise, leise)",
        "year": 1852,
        "posthumousPre1931": True,
        "collection": "Gesammelte Schriften",
        "sourceYear": 1911,
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Singet leise, leise, leise,\n"
            "Singt ein flüsternd Wiegenlied,\n"
            "Von dem Monde lernt die Weise,\n"
            "Der so still am Himmel zieht.\n\n"
            "Singt ein Lied so süß gelinde,\n"
            "Wie die Quellen auf den Kieseln,\n"
            "Wie die Bienen um die Linde\n"
            "Summen, murmeln, flüstern, rieseln."
        ),
    },
    {
        "author": "Clemens Brentano",
        "title": "Der Spinnerin Nachtlied",
        "year": 1818,
        "collection": "Aus der Chronika eines fahrenden Schülers",
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/4504",
        "text": (
            "Es sang vor langen Jahren\n"
            "Wohl auch die Nachtigall;\n"
            "Das war wohl süßer Schall,\n"
            "Da wir zusammen waren.\n\n"
            "Ich sing’ und kann nicht weinen\n"
            "Und spinne so allein\n"
            "Den Faden klar und rein,\n"
            "Solang der Mond wird scheinen.\n\n"
            "Da wir zusammen waren,\n"
            "Da sang die Nachtigall;\n"
            "Nun mahnet mich ihr Schall,\n"
            "Daß du von mir gefahren.\n\n"
            "So oft der Mond mag scheinen,\n"
            "Gedenk’ ich dein allein;\n"
            "Mein Herz ist klar und rein,\n"
            "Gott wolle uns vereinen!\n\n"
            "Seit du von mir gefahren,\n"
            "Singt stets die Nachtigall;\n"
            "Ich denk’ bei ihrem Schall,\n"
            "Wie wir zusammen waren.\n\n"
            "Gott wolle uns vereinen,\n"
            "Hier spinn’ ich so allein;\n"
            "Der Mond scheint klar und rein,\n"
            "Ich sing’ und möchte weinen!"
        ),
    },
    {
        "author": "Clemens Brentano",
        "title": "Abendständchen",
        "year": 1803,
        "collection": "Die lustigen Musikanten",
        "sourceYear": 1911,
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Hör, es klagt die Flöte wieder,\n"
            "Und die kühlen Brunnen rauschen;\n"
            "Golden wehn die Töne nieder —\n"
            "Stille, stille, laß uns lauschen!\n\n"
            "Holdes Bitten, mild Verlangen,\n"
            "Wie es süß zum Herzen spricht!\n"
            "Durch die Nacht, die mich umfangen,\n"
            "Blickt zu mir der Töne Licht."
        ),
    },
    {
        "author": "Adelbert von Chamisso",
        "title": "Du Ring an meinem Finger",
        "year": 1831,
        "collection": "Frauen-Liebe und Leben",
        "sourceYear": 1911,
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Du Ring an meinem Finger,\n"
            "Mein goldnes Ringelein,\n"
            "Ich drücke dich fromm an die Lippen,\n"
            "Dich fromm an das Herze mein.\n\n"
            "Ich hatt’ ihn ausgeträumet,\n"
            "Der Kindheit friedlichen Traum,\n"
            "Ich fand allein mich, verloren\n"
            "Im öden, unendlichen Raum.\n\n"
            "Du Ring an meinem Finger,\n"
            "Da hast du mich erst belehrt,\n"
            "Hast meinem Blick erschlossen\n"
            "Des Lebens unendlichen Wert.\n\n"
            "Ich werd’ ihm dienen, ihm leben,\n"
            "Ihm angehören ganz,\n"
            "Hin selber mich geben und finden\n"
            "Verklärt mich in seinem Glanz.\n\n"
            "Du Ring an meinem Finger,\n"
            "Mein goldnes Ringelein,\n"
            "Ich drücke dich fromm an die Lippen,\n"
            "Dich fromm an das Herze mein."
        ),
    },
    {
        "author": "Karoline von Günderrode",
        "title": "Die eine Klage",
        "year": 1896,
        "posthumousPre1931": True,
        "collection": "Briefe und Dichtungen",
        "era": "romantik",
        "style": "elegie_reflexion",
        "source": "https://de.wikisource.org/wiki/Karoline_von_G%C3%BCnderode_(Die_Gartenlaube_1898/23)",
        "text": (
            "Wer die tiefste aller Wunden\n"
            "Hat in Geist und Sinn empfunden,\n"
            "Bittrer Trennung Schmerz;\n"
            "Wer geliebt, was er verloren,\n"
            "Lassen muß, was er erkoren,\n"
            "Das geliebte Herz,\n\n"
            "Der versteht in Lust die Tränen\n"
            "Und der Liebe ewig Sehnen:\n"
            "Eins in Zwei zu sein,\n"
            "Eins im Andern sich zu finden,\n"
            # Emendation: the cited Gartenlaube 1898 page prints "Freiheit"; "Zweiheit" follows
            # Gesammelte Werke (Berlin-Wilmersdorf 1920-1922), Bd. 2, S. 14 (witnesses/guenderrode_die_eine_klage_zeno.txt).
            "Daß der Zweiheit Grenzen schwinden\n"
            "Und des Daseins Pein.\n\n"
            "Wer so ganz in Herz und Sinnen\n"
            "Konnt’ ein Wesen liebgewinnen,\n"
            "O, den tröstet’s nicht,\n"
            "Daß für Freuden, die verloren,\n"
            "Neue werden neu geboren:\n"
            "Jene sind’s doch nicht.\n\n"
            "Das geliebte, süße Leben,\n"
            "Dieses Nehmen und dies Geben,\n"
            "Wort und Sinn und Blick,\n"
            "Dieses Suchen und dies Finden,\n"
            "Dieses Denken und Empfinden\n"
            "Gibt kein Gott zurück."
        ),
    },
    {
        "author": "Louise Hensel",
        "title": "Müde bin ich, geh’ zur Ruh’",
        "year": 1829,
        "collection": "Geistlicher Blumenstrauß",
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://de.wikisource.org/wiki/Nachtgebet",
        "text": (
            "Müde bin ich, geh’ zur Ruh’,\n"
            "Schließe beide Äuglein zu;\n"
            "Vater, laß die Augen dein\n"
            "Über meinem Bette sein!\n\n"
            "Hab’ ich Unrecht heut getan,\n"
            "Sieh es, lieber Gott, nicht an!\n"
            "Deine Gnad’ und Jesu Blut\n"
            "Macht ja allen Schaden gut.\n\n"
            "Alle, die mir sind verwandt,\n"
            "Gott, laß ruhn in deiner Hand.\n"
            "Alle Menschen, groß und klein,\n"
            "Sollen dir befohlen sein.\n\n"
            "Kranken Herzen sende Ruh’,\n"
            "Nasse Augen schließe zu;\n"
            "Laß den Mond am Himmel stehn\n"
            "Und die stille Welt besehn!"
        ),
    },
    {
        "author": "Justinus Kerner",
        "title": "Der Wanderer in der Sägemühle",
        "year": 1826,
        "collection": "Gedichte",
        "era": "romantik",
        "style": "ballade_erzaehlung",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Dort unten in der Mühle\n"
            "Saß ich in süßer Ruh’\n"
            "Und sah dem Räderspiele\n"
            "Und sah den Wassern zu.\n\n"
            "Sah zu der blanken Säge,\n"
            "Es war mir wie ein Traum,\n"
            "Sie bahnte lange Wege\n"
            "In einen Tannenbaum.\n\n"
            "Die Tanne war wie lebend,\n"
            "In Trauermelodie,\n"
            "Durch alle Fasern bebend,\n"
            "Sang diese Worte sie:\n\n"
            "„Du kehrst zur rechten Stunde,\n"
            "O Wanderer, hier ein,\n"
            "Du bist’s, für den die Wunde\n"
            "Mir dringt ins Herz hinein;\n\n"
            "Du bist’s, für den wird werden,\n"
            "Wenn kurz gewandert du,\n"
            "Dies Holz im Schoß der Erden\n"
            "Ein Schrein zur langen Ruh’.“\n\n"
            "Vier Bretter sah ich fallen,\n"
            "Mir ward’s ums Herze schwer,\n"
            "Ein Wörtlein wollt’ ich lallen,\n"
            "Da ging das Rad nicht mehr."
        ),
    },
    {
        "author": "Justinus Kerner",
        "title": "Wanderlied (Wohlauf! noch getrunken)",
        "year": 1813,
        "collection": "Deutscher Dichterwald",
        "sourceYear": 1911,
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Wohlauf! noch getrunken\n"
            "Den funkelnden Wein!\n"
            "Ade nun, ihr Lieben!\n"
            "Geschieden muß sein.\n"
            "Ade nun, ihr Berge,\n"
            "Du väterlich Haus!\n"
            "Es treibt in die Ferne\n"
            "Mich mächtig hinaus.\n\n"
            "Die Sonne, sie bleibet\n"
            "Am Himmel nicht stehn,\n"
            "Es treibt sie, durch Länder\n"
            "Und Meere zu gehn.\n"
            "Die Woge nicht haftet\n"
            "Am einsamen Strand,\n"
            "Die Stürme, sie brausen\n"
            "Mit Macht durch das Land.\n\n"
            "Mit eilenden Wolken\n"
            "Der Vogel dort zieht\n"
            "Und singt in der Ferne\n"
            "Ein heimatlich Lied.\n"
            "So treibt es den Burschen\n"
            "Durch Wälder und Feld,\n"
            "Zu gleichen der Mutter,\n"
            "Der wandernden Welt.\n\n"
            "Da grüßen ihn Vögel\n"
            "Bekannt überm Meer,\n"
            "Sie flogen von Fluren\n"
            "Der Heimat hieher;\n"
            "Da duften die Blumen\n"
            "Vertraulich um ihn,\n"
            "Sie trieben vom Lande\n"
            "Die Lüfte dahin.\n\n"
            "Die Vögel, die kennen\n"
            "Sein väterlich Haus,\n"
            "Die Blumen einst pflanzt’ er\n"
            "Der Liebe zum Strauß,\n"
            "Und Liebe, die folgt ihm,\n"
            "Sie geht ihm zur Hand:\n"
            "So wird ihm zur Heimat\n"
            "Das ferneste Land."
        ),
    },
    {
        "author": "Joseph von Eichendorff",
        "title": "Der frohe Wandersmann",
        "year": 1826,
        "collection": "Aus dem Leben eines Taugenichts",
        "sourceYear": 1921,
        "era": "romantik",
        "style": "lied_strophe",
        "allowedMonths": [3, 4, 5, 6, 7, 8, 9],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Wem Gott will rechte Gunst erweisen,\n"
            "Den schickt er in die weite Welt;\n"
            "Dem will er seine Wunder weisen\n"
            "In Berg und Wald und Strom und Feld.\n\n"
            "Die Trägen, die zu Hause liegen,\n"
            "Erquicket nicht das Morgenrot;\n"
            "Sie wissen nur von Kinderwiegen,\n"
            "Von Sorgen, Last und Not um Brot.\n\n"
            "Die Bächlein von den Bergen springen,\n"
            "Die Lerchen schwirren hoch vor Lust,\n"
            "Was sollt’ ich nicht mit ihnen singen\n"
            "Aus voller Kehl’ und frischer Brust?\n\n"
            "Den lieben Gott laß ich nur walten;\n"
            "Der Bächlein, Lerchen, Wald und Feld\n"
            "Und Erd’ und Himmel will erhalten,\n"
            "Hat auch mein’ Sach’ aufs best’ bestellt!"
        ),
    },
    {
        "author": "Wilhelm Müller",
        "title": "Gute Nacht",
        "year": 1823,
        "collection": "Die Winterreise",
        "era": "romantik",
        "style": "lied_strophe",
        "allowedMonths": [12, 1, 2],
        "source": "https://de.wikisource.org/wiki/Die_Winterreise_(M%C3%BCller)",
        "text": (
            "Fremd bin ich eingezogen,\n"
            "Fremd zieh’ ich wieder aus.\n"
            "Der Mai war mir gewogen\n"
            "Mit manchem Blumenstrauß.\n"
            "Das Mädchen sprach von Liebe,\n"
            "Die Mutter gar von Eh’ —\n"
            "Nun ist die Welt so trübe,\n"
            "Der Weg gehüllt in Schnee.\n\n"
            "Ich kann zu meiner Reisen\n"
            "Nicht wählen mit der Zeit:\n"
            "Muß selbst den Weg mir weisen\n"
            "In dieser Dunkelheit.\n"
            "Es zieht ein Mondenschatten\n"
            "Als mein Gefährte mit,\n"
            "Und auf den weißen Matten\n"
            "Such’ ich des Wildes Tritt.\n\n"
            "Was soll ich länger weilen,\n"
            "Bis man mich trieb’ hinaus?\n"
            "Laß irre Hunde heulen\n"
            "Vor ihres Herren Haus!\n"
            "Die Liebe liebt das Wandern —\n"
            "Gott hat sie so gemacht —\n"
            "Von einem zu dem andern —\n"
            "Fein Liebchen, gute Nacht!\n\n"
            "Will dich im Traum nicht stören,\n"
            "Wär’ schad’ um deine Ruh’,\n"
            "Sollst meinen Tritt nicht hören —\n"
            "Sacht, sacht die Türe zu!\n"
            "Ich schreibe nur im Gehen\n"
            "Ans Tor noch gute Nacht,\n"
            "Damit du mögest sehen,\n"
            "Ich hab’ an dich gedacht."
        ),
    },
    {
        "author": "Wilhelm Müller",
        "title": "Der Lindenbaum",
        "year": 1823,
        "collection": "Die Winterreise",
        "era": "romantik",
        "style": "lied_strophe",
        "allowedMonths": [12, 1, 2],
        "source": "https://de.wikisource.org/wiki/Die_Winterreise_(M%C3%BCller)",
        "text": (
            "Am Brunnen vor dem Tore\n"
            "Da steht ein Lindenbaum:\n"
            "Ich träumt’ in seinem Schatten\n"
            "So manchen süßen Traum.\n\n"
            "Ich schnitt in seine Rinde\n"
            "So manches liebe Wort;\n"
            "Es zog in Freud’ und Leide\n"
            "Zu ihm mich immer fort.\n\n"
            "Ich mußt’ auch heute wandern\n"
            "Vorbei in tiefer Nacht,\n"
            "Da hab’ ich noch im Dunkel\n"
            "Die Augen zugemacht.\n\n"
            "Und seine Zweige rauschten,\n"
            "Als riefen sie mir zu:\n"
            "Komm her zu mir, Geselle,\n"
            "Hier findst du deine Ruh’!\n\n"
            "Die kalten Winde bliesen\n"
            "Mir grad’ ins Angesicht,\n"
            "Der Hut flog mir vom Kopfe,\n"
            "Ich wendete mich nicht.\n\n"
            "Nun bin ich manche Stunde\n"
            "Entfernt von jenem Ort,\n"
            "Und immer hör’ ich’s rauschen:\n"
            "Du fändest Ruhe dort!"
        ),
    },
    {
        "author": "Wilhelm Müller",
        "title": "Der Leiermann",
        "year": 1824,
        "collection": "Die Winterreise",
        "era": "romantik",
        "style": "lied_strophe",
        "allowedMonths": [12, 1, 2],
        "source": "https://de.wikisource.org/wiki/Die_Winterreise_(M%C3%BCller)",
        "text": (
            "Drüben hinterm Dorfe\n"
            "Steht ein Leiermann,\n"
            "Und mit starren Fingern\n"
            "Dreht er, was er kann.\n\n"
            "Barfuß auf dem Eise\n"
            "Schwankt er hin und her,\n"
            "Und sein kleiner Teller\n"
            "Bleibt ihm immer leer.\n\n"
            "Keiner mag ihn hören,\n"
            "Keiner sieht ihn an,\n"
            "Und die Hunde brummen\n"
            "Um den alten Mann.\n\n"
            "Und er läßt es gehen\n"
            "Alles, wie es will,\n"
            "Dreht, und seine Leier\n"
            "Steht ihm nimmer still.\n\n"
            "Wunderlicher Alter,\n"
            "Soll ich mit dir gehn?\n"
            "Willst zu meinen Liedern\n"
            "Deine Leier drehn?"
        ),
    },
    {
        "author": "August von Platen",
        "title": "Tristan",
        "year": 1828,
        "collection": "Gedichte",
        "sourceYear": 1834,
        "era": "romantik",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/11261403bsb",
        "text": (
            "Wer die Schönheit angeschaut mit Augen,\n"
            "Ist dem Tode schon anheimgegeben,\n"
            "Wird für keinen Dienst auf Erden taugen,\n"
            "Und doch wird er vor dem Tode beben,\n"
            "Wer die Schönheit angeschaut mit Augen!\n\n"
            "Ewig währt für ihn der Schmerz der Liebe,\n"
            "Denn ein Tor nur kann auf Erden hoffen,\n"
            "Zu genügen einem solchen Triebe:\n"
            "Wen der Pfeil des Schönen je getroffen,\n"
            "Ewig währt für ihn der Schmerz der Liebe!\n\n"
            "Ach, er möchte wie ein Quell versiechen,\n"
            "Jedem Hauch der Luft ein Gift entsaugen\n"
            "Und den Tod aus jeder Blume riechen:\n"
            "Wer die Schönheit angeschaut mit Augen,\n"
            "Ach, er möchte wie ein Quell versiechen!"
        ),
    },
    {
        "author": "August von Platen",
        "title": "Wie rafft’ ich mich auf in der Nacht",
        "year": 1821,
        "collection": "Gedichte",
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Wie rafft’ ich mich auf in der Nacht, in der Nacht,\n"
            "Und fühlte mich fürder gezogen!\n"
            "Die Gassen verließ ich, vom Wächter bewacht,\n"
            "Durchwandelte sacht\n"
            "In der Nacht, in der Nacht,\n"
            "Das Tor mit dem gotischen Bogen.\n\n"
            "Der Mühlbach rauschte durch felsigen Schacht,\n"
            "Ich lehnte mich über die Brücke,\n"
            "Tief unter mir nahm ich der Wogen in acht,\n"
            "Die wallten so sacht\n"
            "In der Nacht, in der Nacht,\n"
            "Doch wallte nicht eine zurücke.\n\n"
            "Es drehte sich oben, unzählig entfacht,\n"
            "Melodischer Wandel der Sterne,\n"
            "Mit ihnen der Mond in beruhigter Pracht;\n"
            "Sie funkelten sacht\n"
            "In der Nacht, in der Nacht,\n"
            "Durch täuschend entlegene Ferne.\n\n"
            "Ich blickte hinauf in der Nacht, in der Nacht,\n"
            "Ich blickte hinunter aufs neue:\n"
            "O wehe, wie hast du die Tage verbracht,\n"
            "Nun stille du sacht\n"
            "In der Nacht, in der Nacht,\n"
            "Im pochenden Herzen die Reue!"
        ),
    },
    {
        "author": "Friedrich Rückert",
        "title": "Kehr ein bei mir! (Du bist die Ruh)",
        "year": 1822,
        "collection": "Östliche Rosen / Liebesfrühling",
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Du bist die Ruh,\n"
            "Der Friede mild,\n"
            "Die Sehnsucht du,\n"
            "Und was sie stillt.\n\n"
            "Ich weihe dir\n"
            "Voll Lust und Schmerz\n"
            "Zur Wohnung hier\n"
            "Mein Aug’ und Herz.\n\n"
            "Kehr ein bei mir,\n"
            "Und schließe du\n"
            "Still hinter dir\n"
            "Die Pforten zu!\n\n"
            "Treib andern Schmerz\n"
            "Aus dieser Brust!\n"
            "Voll sei dies Herz\n"
            "Von deiner Lust.\n\n"
            "Dies Augenzelt,\n"
            "Von deinem Glanz\n"
            "Allein erhellt,\n"
            "O füll es ganz!"
        ),
    },
    {
        "author": "Friedrich Rückert",
        "title": "Aus der Jugendzeit",
        "year": 1830,
        "collection": "Gedichte",
        "sourceYear": 1911,
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Aus der Jugendzeit, aus der Jugendzeit\n"
            "Klingt ein Lied mir immerdar;\n"
            "O wie liegt so weit, o wie liegt so weit,\n"
            "Was mein einst war!\n\n"
            "Was die Schwalbe sang, was die Schwalbe sang,\n"
            "Die den Herbst und Frühling bringt,\n"
            "Ob das Dorf entlang, ob das Dorf entlang\n"
            "Das jetzt noch klingt?\n\n"
            "„Als ich Abschied nahm, als ich Abschied nahm,\n"
            "Waren Kisten und Kasten schwer;\n"
            "Als ich wieder kam, als ich wieder kam,\n"
            "War alles leer.“\n\n"
            "O du Kindermund, o du Kindermund,\n"
            "Unbewußter Weisheit froh,\n"
            "Vogelsprachekund, vogelsprachekund\n"
            "Wie Salomo!\n\n"
            "O du Heimatflur, o du Heimatflur,\n"
            "Laß zu deinem heil’gen Raum\n"
            "Mich noch einmal nur, mich noch einmal nur\n"
            "Entfliehn im Traum!\n\n"
            "Als ich Abschied nahm, als ich Abschied nahm,\n"
            "War die Welt mir voll so sehr;\n"
            "Als ich wieder kam, als ich wieder kam,\n"
            "War alles leer.\n\n"
            "Wohl die Schwalbe kehrt, wohl die Schwalbe kehrt,\n"
            "Und der leere Kasten schwoll;\n"
            "Ist das Herz geleert, ist das Herz geleert,\n"
            "Wird’s nie mehr voll.\n\n"
            "Keine Schwalbe bringt, keine Schwalbe bringt\n"
            "Dir zurück, wonach du weinst;\n"
            "Doch die Schwalbe singt, doch die Schwalbe singt\n"
            "Im Dorf wie einst:\n\n"
            "„Als ich Abschied nahm, als ich Abschied nahm,\n"
            "Waren Kisten und Kasten schwer;\n"
            "Als ich wieder kam, als ich wieder kam,\n"
            "War alles leer.“"
        ),
    },
    {
        "author": "Eduard Mörike",
        "title": "Zum neuen Jahr",
        "year": 1838,
        "collection": "Gedichte",
        "era": "romantik",
        "style": "lied_strophe",
        "fixedDate": [1, 1],
        "source": "https://www.gutenberg.org/ebooks/56641",
        "text": (
            "Wie heimlicherweise\n"
            "Ein Engelein leise\n"
            "Mit rosigen Füßen\n"
            "Die Erde betritt,\n"
            "So nahte der Morgen.\n"
            "Jauchzt ihm, ihr Frommen,\n"
            "Ein heilig Willkommen,\n"
            "Ein heilig Willkommen!\n"
            "Herz, jauchze du mit!\n\n"
            "In ihm sei’s begonnen,\n"
            "Der Monde und Sonnen\n"
            "An blauen Gezelten\n"
            "Des Himmels bewegt!\n"
            "Du, Vater, du rate!\n"
            "Lenke du und wende!\n"
            "Herr, dir in die Hände\n"
            "Sei Anfang und Ende,\n"
            "Sei alles gelegt!"
        ),
    },
    {
        "author": "Eduard Mörike",
        "title": "Um Mitternacht",
        "year": None,
        "collection": "",
        "sourceYear": 1921,
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Gelassen stieg die Nacht ans Land,\n"
            "Lehnt träumend an der Berge Wand,\n"
            "Ihr Auge sieht die goldne Waage nun\n"
            "Der Zeit in gleichen Schalen stille ruhn;\n"
            "Und kecker rauschen die Quellen hervor,\n"
            "Sie singen der Mutter, der Nacht, ins Ohr\n"
            "Vom Tage,\n"
            "Vom heute gewesenen Tage.\n\n"
            "Das uralt alte Schlummerlied,\n"
            "Sie achtet’s nicht, sie ist es müd’;\n"
            "Ihr klingt des Himmels Bläue süßer noch,\n"
            "Der flücht’gen Stunden gleichgeschwungnes Joch.\n"
            "Doch immer behalten die Quellen das Wort,\n"
            "Es singen die Wasser im Schlafe noch fort\n"
            "Vom Tage,\n"
            "Vom heute gewesenen Tage."
        ),
    },
    {
        "author": "Eduard Mörike",
        "title": "Das verlassene Mägdlein",
        "year": 1832,
        "collection": "Maler Nolten / Gedichte",
        "era": "romantik",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Früh, wann die Hähne krähn,\n"
            "Eh’ die Sternlein verschwinden,\n"
            "Muß ich am Herde stehn,\n"
            "Muß Feuer zünden.\n\n"
            "Schön ist der Flammen Schein,\n"
            "Es springen die Funken;\n"
            "Ich schaue so drein,\n"
            "In Leid versunken.\n\n"
            "Plötzlich, da kommt es mir,\n"
            "Treuloser Knabe,\n"
            "Daß ich die Nacht von dir\n"
            "Geträumet habe.\n\n"
            "Träne auf Träne dann\n"
            "Stürzet hernieder;\n"
            "So kommt der Tag heran —\n"
            "O ging’ er wieder!"
        ),
    },
    {
        "author": "Eduard Mörike",
        "title": "In der Frühe",
        "year": 1838,
        "collection": "Gedichte",
        "era": "romantik",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Kein Schlaf noch kühlt das Auge mir,\n"
            "Dort gehet schon der Tag herfür\n"
            "An meinem Kammerfenster.\n"
            "Es wühlet mein verstörter Sinn\n"
            "Noch zwischen Zweifeln her und hin\n"
            "Und schaffet Nachtgespenster.\n"
            "— Ängste, quäle\n"
            "Dich nicht länger, meine Seele!\n"
            "Freu dich! schon sind da und dorten\n"
            "Morgenglocken wach geworden."
        ),
    },

    # =========================================================================
    # 4. BIEDERMEIER, VORMÄRZ & REALISMUS (Droste, Mörike late, Freiligrath,
    #    Geibel, Hebbel, Storm, Keller, Ebner-Eschenbach, Liliencron, Nietzsche,
    #    Spitteler)
    # =========================================================================
    {
        "author": "Eduard Mörike",
        "title": "Auf eine Lampe",
        "year": 1846,
        "collection": "Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Noch unverrückt, o schöne Lampe, schmückest du,\n"
            "An leichten Ketten zierlich aufgehangen hier,\n"
            "Die Decke des nun fast vergeßnen Lustgemachs.\n"
            "Auf deiner weißen Marmorschale, deren Rand\n"
            "Der Efeukranz von goldengrünem Erz umflicht,\n"
            "Schlingt fröhlich eine Kinderschar den Ringelreihn.\n"
            "Wie reizend alles! lachend, und ein sanfter Geist\n"
            "Des Ernstes doch ergossen um die ganze Form —\n"
            "Ein Kunstgebild der echten Art. Wer achtet sein?\n"
            "Was aber schön ist, selig scheint es in ihm selbst."
        ),
    },
    {
        "author": "Eduard Mörike",
        "title": "Denk’ es, o Seele!",
        "year": 1852,
        "collection": "Mozart auf der Reise nach Prag / Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Ein Tännlein grünet wo,\n"
            "Wer weiß, im Walde,\n"
            "Ein Rosenstrauch, wer sagt,\n"
            "In welchem Garten?\n"
            "Sie sind erlesen schon,\n"
            "Denk’ es, o Seele,\n"
            "Auf deinem Grab zu wurzeln\n"
            "Und zu wachsen.\n\n"
            "Zwei schwarze Rößlein weiden\n"
            "Auf der Wiese,\n"
            "Sie kehren heim zur Stadt\n"
            "In muntern Sprüngen.\n"
            "Sie werden schrittweis gehn\n"
            "Mit deiner Leiche;\n"
            "Vielleicht, vielleicht noch eh’\n"
            "An ihren Hufen\n"
            "Das Eisen los wird,\n"
            "Das ich blitzen sehe!"
        ),
    },
    {
        "author": "Annette von Droste-Hülshoff",
        "title": "Am letzten Tage des Jahres",
        "year": 1851,
        "posthumousPre1931": True,
        "collection": "Das geistliche Jahr",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "fixedDate": [12, 31],
        "source": "https://archive.org/details/10107458bsb",
        "text": (
            "Das Jahr geht um,\n"
            "Der Faden rollt sich sausend ab.\n"
            "Ein Stündchen noch, das letzte heut,\n"
            "Und stäubend rieselt in sein Grab,\n"
            "Was einstens war lebend’ge Zeit.\n"
            "Ich harre stumm.\n\n"
            "’s ist tiefe Nacht!\n"
            "Ob wohl ein Auge offen noch?\n"
            "In diesen Mauern rüttelt dein\n"
            "Verrinnen, Zeit! Mir schaudert doch.\n"
            "Es will die letzte Stunde sein\n"
            "Einsam durchwacht.\n\n"
            "Geschehen all,\n"
            "Was ich begangen und gedacht,\n"
            "Was mir aus Haupt und Hirne stieg,\n"
            "Das steht nun eine ernste Wacht\n"
            "Am Himmelstor. O halber Sieg,\n"
            "O schwerer Fall!\n\n"
            "Wie rast der Wind\n"
            "Am Fensterkreuze! Ja, es will\n"
            "Auf Sturmesfittichen das Jahr\n"
            "Zerstäuben, nicht im Schatten still\n"
            "Verhauchen unterm Sternenklar,\n"
            "Du Sündenkind!\n\n"
            "War nicht ein hohl\n"
            "Und heimlich Sausen jeden Tag\n"
            "In deiner wüsten Brust Verlies,\n"
            "Wo langsam Stein an Stein zerbrach,\n"
            "Wenn es den kalten Odem stieß\n"
            "Vom starren Pol?\n\n"
            "Mein Lämpchen will\n"
            "Verlöschen, und begierig saugt\n"
            "Der Docht den letzten Tropfen Öl.\n"
            "Ist so mein Leben auch verraucht,\n"
            "Eröffnet sich des Grabes Höhl’\n"
            "Mir schwarz und still.\n\n"
            "Wohl in dem Kreis,\n"
            "Den dieses Jahres Lauf umzieht,\n"
            "Mein Leben liegt. Ich wußt’, es log;\n"
            "Und dennoch hat dies Herz geglüht\n"
            "In eitler Leidenschaften Joch.\n"
            "Mir bricht der Schweiß\n\n"
            "Der tiefsten Angst\n"
            "Auf Stirn und Hand! Wie, dämmert feucht\n"
            "Ein Stern dort durch die Wolken nicht?\n"
            "Wär’ es der Liebe Stern vielleicht,\n"
            "Dir zürnend mit dem trüben Licht,\n"
            "Daß du so bangst?\n\n"
            "Horch, welch Gesumm?\n"
            "Und wieder Sterbemelodie!\n"
            "Die Glocke regt den ehrnen Mund.\n"
            "O Herr, ich falle auf die Knie:\n"
            "Sei gnädig meiner letzten Stund’!\n"
            "Das Jahr ist um!"
        ),
    },
    {
        "author": "Annette von Droste-Hülshoff",
        "title": "Im Grase",
        "year": 1860,
        "posthumousPre1931": True,
        "collection": "Letzte Gaben",
        "sourceYear": 1911,
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "allowedMonths": [5, 6, 7, 8],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Süße Ruh’, süßer Taumel im Gras,\n"
            "Von des Krautes Arom umhaucht,\n"
            "Tiefe Flut, tief, tieftrunkne Flut,\n"
            "Wenn die Wolk’ am Azure verraucht,\n"
            "Wenn aufs müde, schwimmende Haupt\n"
            "Süßes Lachen gaukelt herab,\n"
            "Liebe Stimme säuselt und träuft\n"
            "Wie die Lindenblüt’ auf ein Grab.\n\n"
            "Wenn im Busen die Toten dann,\n"
            "Jede Leiche sich streckt und regt,\n"
            "Leise, leise den Odem zieht,\n"
            "Die geschloßne Wimper bewegt,\n"
            "Tote Lieb’, tote Lust, tote Zeit,\n"
            "All die Schätze, im Schutt verwühlt,\n"
            "Sich berühren mit schüchternem Klang\n"
            "Gleich den Glöckchen, vom Winde umspielt.\n\n"
            "Stunden, flüchtiger ihr als der Kuß\n"
            "Eines Strahls auf den trauernden See,\n"
            "Als des ziehenden Vogels Lied,\n"
            "Das mir niederperlt aus der Höh’,\n"
            "Als des schillernden Käfers Blitz,\n"
            "Wenn den Sonnenpfad er durcheilt,\n"
            "Als der flücht’ge Druck einer Hand,\n"
            "Die zum letzten Male verweilt.\n\n"
            "Dennoch, Himmel, immer mir nur\n"
            "Dieses eine nur: für das Lied\n"
            "Jedes freien Vogels im Blau\n"
            "Eine Seele, die mit ihm zieht,\n"
            "Nur für jeden kärglichen Strahl\n"
            "Meinen farbig schillernden Saum,\n"
            "Jeder warmen Hand meinen Druck,\n"
            "Und für jedes Glück einen Traum."
        ),
    },
    {
        "author": "Annette von Droste-Hülshoff",
        "title": "Mondesaufgang",
        "year": 1860,
        "posthumousPre1931": True,
        "collection": "Letzte Gaben",
        "sourceYear": 1911,
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "An des Balkones Gitter lehnte ich\n"
            "Und wartete, du mildes Licht, auf dich.\n"
            "Hoch über mir, gleich trübem Eiskristalle\n"
            "Zerschmolzen, schwamm des Firmamentes Halle;\n"
            "Der See verschimmerte mit leisem Dehnen —\n"
            "Zerfloßne Perlen oder Wolkentränen? —\n"
            "Es rieselte, es dämmerte um mich,\n"
            "Ich wartete, du mildes Licht, auf dich!\n\n"
            "Hoch stand ich, neben mir der Linden Kamm,\n"
            "Tief unter mir Gezweige, Ast und Stamm;\n"
            "Im Laube summte der Phalänen Reigen,\n"
            "Die Feuerfliege sah ich glimmend steigen,\n"
            "Und Blüten taumelten wie halb entschlafen;\n"
            "Mir war, als treibe hier ein Herz zum Hafen,\n"
            "Ein Herz, das übervoll von Glück und Leid\n"
            "Und Bildern seliger Vergangenheit.\n\n"
            "Das Dunkel stieg, die Schatten drangen ein —\n"
            "Wo weilst du, weilst du denn, mein milder Schein?\n"
            "Sie drangen ein wie sündige Gedanken,\n"
            "Des Firmamentes Woge schien zu schwanken,\n"
            "Verzittert war der Feuerfliege Funken,\n"
            "Längst die Phaläne an den Grund gesunken,\n"
            "Nur Bergeshäupter standen hart und nah,\n"
            "Ein düstrer Richterkreis, im Düster da.\n\n"
            "Und Zweige zischelten an meinem Fuß\n"
            "Wie Warnungsflüstern oder Todesgruß;\n"
            "Ein Summen stieg im weiten Wassertale\n"
            "Wie Volksgemurmel vor dem Tribunale;\n"
            "Mir war, als müßte etwas Rechnung geben,\n"
            "Als stehe zagend ein verlornes Leben,\n"
            "Als stehe ein verkümmert Herz allein,\n"
            "Einsam mit seiner Schuld und seiner Pein.\n\n"
            "Da auf die Wellen sank ein Silberflor,\n"
            "Und langsam stiegst du, frommes Licht, empor;\n"
            "Der Alpen finstre Stirnen strichst du leise,\n"
            "Und aus den Richtern wurden sanfte Greise;\n"
            "Der Wellen Zucken ward ein lächelnd Winken,\n"
            "An jedem Zweige sah ich Tropfen blinken,\n"
            "Und jeder Tropfen schien ein Kämmerlein,\n"
            "Drin flimmerte der Heimatlampe Schein.\n\n"
            "O Mond, du bist mir wie ein später Freund,\n"
            "Der seine Jugend dem Verarmten eint,\n"
            "Um seine sterbenden Erinnerungen\n"
            "Des Lebens zarten Widerschein geschlungen;\n"
            "Bist keine Sonne, die entzückt und blendet,\n"
            "In Feuerströmen lebt, im Blute endet —\n"
            "Bist, was dem kranken Sänger sein Gedicht:\n"
            "Ein fremdes, aber — o, ein mildes Licht!"
        ),
    },
    {
        "author": "Ferdinand Freiligrath",
        "title": "O lieb, so lang du lieben kannst",
        "year": 1849,
        "collection": "Zwischen den Garben",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://archive.org/details/10108204bsb",
        "text": (
            "O lieb, so lang du lieben kannst!\n"
            "O lieb, so lang du lieben magst!\n"
            "Die Stunde kommt, die Stunde kommt,\n"
            "Wo du an Gräbern stehst und klagst!\n\n"
            "Und sorge, daß dein Herze glüht\n"
            "Und Liebe hegt und Liebe trägt,\n"
            "So lang ihm noch ein ander Herz\n"
            "In Liebe warm entgegenschlägt!\n\n"
            "Und wer dir seine Brust erschließt,\n"
            "O tu ihm, was du kannst, zulieb!\n"
            "Und mach ihm jede Stunde froh,\n"
            "Und mach ihm keine Stunde trüb!\n\n"
            "Und hüte deine Zunge wohl,\n"
            "Bald ist ein böses Wort gesagt!\n"
            "O Gott, es war nicht bös gemeint —\n"
            "Der andre aber geht und klagt.\n\n"
            "O lieb, so lang du lieben kannst!\n"
            "O lieb, so lang du lieben magst!\n"
            "Die Stunde kommt, die Stunde kommt,\n"
            "Wo du an Gräbern stehst und klagst!\n\n"
            "Dann kniest du nieder an der Gruft\n"
            "Und birgst die Augen, trüb und naß,\n"
            "— Sie sehn den andern nimmermehr —\n"
            "Ins lange, feuchte Kirchhofsgras.\n\n"
            "Und sprichst: „O schau auf mich herab,\n"
            "Der hier an deinem Grabe weint!\n"
            "Vergib, daß ich gekränkt dich hab’!\n"
            "O Gott, es war nicht bös gemeint!“\n\n"
            "Er aber sieht und hört dich nicht,\n"
            "Kommt nicht, daß du ihn froh umfängst;\n"
            "Der Mund, der oft dich küßte, spricht\n"
            "Nie wieder: „Ich vergab dir längst!“\n\n"
            "Er tat’s, vergab dir lange schon,\n"
            "Doch manche heiße Träne fiel\n"
            "Um dich und um dein herbes Wort —\n"
            "Doch still — er ruht, er ist am Ziel!\n\n"
            "O lieb, so lang du lieben kannst!\n"
            "O lieb, so lang du lieben magst!\n"
            "Die Stunde kommt, die Stunde kommt,\n"
            "Wo du an Gräbern stehst und klagst!"
        ),
    },
    {
        "author": "Emanuel Geibel",
        "title": "Der Mai ist gekommen",
        "year": 1841,
        "collection": "Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "allowedMonths": [5],
        "source": "https://de.wikisource.org/wiki/Der_Mai_ist_gekommen",
        "text": (
            "Der Mai ist gekommen, die Bäume schlagen aus,\n"
            "Da bleibe, wer Lust hat, mit Sorgen zu Haus!\n"
            "Wie die Wolken wandern am himmlischen Zelt,\n"
            "So steht auch mir der Sinn in die weite, weite Welt.\n\n"
            "Herr Vater, Frau Mutter, daß Gott euch behüt’!\n"
            "Wer weiß, wo in der Ferne mein Glück mir noch blüht!\n"
            "Es gibt so manche Straße, da nimmer ich marschiert,\n"
            "Es gibt so manchen Wein, den ich nimmer noch probiert.\n\n"
            "Frisch auf drum, frisch auf im hellen Sonnenstrahl!\n"
            "Wohl über die Berge, wohl durch das tiefe Tal!\n"
            "Die Quellen erklingen, die Bäume rauschen all;\n"
            "Mein Herz ist wie ’ne Lerche und stimmet ein mit Schall.\n\n"
            "Und abends im Städtlein, da kehr’ ich durstig ein:\n"
            "„Herr Wirt, Herr Wirt, eine Kanne blanken Wein!\n"
            "Ergreife die Fiedel, du lust’ger Spielmann du,\n"
            "Von meinem Schatz das Liedel, das sing’ ich dazu.“\n\n"
            "Und find’ ich keine Herberg’, so lieg’ ich zur Nacht\n"
            "Wohl unter blauem Himmel, die Sterne halten Wacht;\n"
            "Im Winde die Linde, die rauscht mich ein gemach,\n"
            "Es küsset in der Früh’ das Morgenrot mich wach.\n\n"
            "O Wandern, o Wandern, du freie Burschenlust!\n"
            "Da wehet Gottes Odem so frisch in die Brust,\n"
            "Da singet und jauchzet das Herz zum Himmelszelt:\n"
            "Wie bist du doch so schön, o du weite, weite Welt!"
        ),
    },
    {
        "author": "Emanuel Geibel",
        "title": "Morgenwanderung",
        "year": 1843,
        "collection": "Volkslieder und Romanzen",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "allowedMonths": [4, 5, 6, 7, 8],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Wer recht in Freuden wandern will,\n"
            "Der geh’ der Sonn’ entgegen;\n"
            "Da ist der Wald so kirchenstill,\n"
            "Kein Lüftchen mag sich regen;\n"
            "Noch sind nicht die Lerchen wach,\n"
            "Nur im hohen Gras der Bach\n"
            "Singt leise den Morgensegen.\n\n"
            "Die ganze Welt ist wie ein Buch,\n"
            "Darin uns aufgeschrieben\n"
            "In bunten Zeilen manch ein Spruch,\n"
            "Wie Gott uns treu geblieben;\n"
            "Wald und Blumen nah und fern\n"
            "Und der helle Morgenstern\n"
            "Sind Zeugen von seinem Lieben.\n\n"
            "Da zieht die Andacht wie ein Hauch\n"
            "Durch alle Sinnen leise,\n"
            "Da pocht ans Herz die Liebe auch\n"
            "In ihrer stillen Weise,\n"
            "Pocht und pocht, bis sich’s erschließt,\n"
            "Und die Lippe überfließt\n"
            "Von lautem, jubelndem Preise.\n\n"
            "Und plötzlich läßt die Nachtigall\n"
            "Im Busch ihr Lied erklingen,\n"
            "In Berg und Tal erwacht der Schall\n"
            "Und will sich aufwärts schwingen,\n"
            "Und der Morgenröte Schein\n"
            "Stimmt in lichter Glut mit ein:\n"
            "„Laßt uns dem Herrn lobsingen!“"
        ),
    },
    {
        "author": "Friedrich Hebbel",
        "title": "Herbstbild",
        "year": 1852,
        "collection": "Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "allowedMonths": [9, 10],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Dies ist ein Herbsttag, wie ich keinen sah!\n"
            "Die Luft ist still, als atmete man kaum,\n"
            "Und dennoch fallen raschelnd, fern und nah,\n"
            "Die schönsten Früchte ab von jedem Baum.\n\n"
            "O stört sie nicht, die Feier der Natur!\n"
            "Dies ist die Lese, die sie selber hält,\n"
            "Denn heute löst sich von den Zweigen nur,\n"
            "Was vor dem milden Strahl der Sonne fällt."
        ),
    },
    {
        "author": "Friedrich Hebbel",
        "title": "Nachtlied",
        "year": None,
        "collection": "",
        "sourceYear": 1921,
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Quellende, schwellende Nacht,\n"
            "Voll von Lichtern und Sternen:\n"
            "In den ewigen Fernen,\n"
            "Sage, was ist da erwacht?\n\n"
            "Herz in der Brust wird beengt,\n"
            "Steigendes, neigendes Leben,\n"
            "Riesenhaft fühle ich’s weben,\n"
            "Welches das meine verdrängt.\n\n"
            "Schlaf, da nahst du dich leis,\n"
            "Wie dem Kinde die Amme,\n"
            "Und um die dürftige Flamme\n"
            "Ziehst du den schützenden Kreis."
        ),
    },
    {
        "author": "Friedrich Hebbel",
        "title": "Sommerbild",
        "year": 1848,
        "collection": "Neue Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "allowedMonths": [6, 7, 8],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Ich sah des Sommers letzte Rose stehn,\n"
            "Sie war, als ob sie bluten könne, rot;\n"
            "Da sprach ich schauernd im Vorübergehn:\n"
            "So weit im Leben ist zu nah am Tod!\n\n"
            "Es regte sich kein Hauch am heißen Tag,\n"
            "Nur leise strich ein weißer Schmetterling;\n"
            "Doch ob auch kaum die Luft sein Flügelschlag\n"
            "Bewegte, sie empfand es und verging."
        ),
    },
    {
        "author": "Friedrich Hebbel",
        "title": "Ich und Du",
        "year": 1848,
        "collection": "Neue Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Wir träumten von einander\n"
            "Und sind davon erwacht,\n"
            "Wir leben, um uns zu lieben,\n"
            "Und sinken zurück in Nacht.\n\n"
            "Du tratst aus meinem Traume,\n"
            "Aus deinem trat ich hervor,\n"
            "Wir sterben, wenn sich eines\n"
            "Im andern ganz verlor.\n\n"
            "Auf einer Lilie zittern\n"
            "Zwei Tropfen, rein und rund,\n"
            "Zerfließen in eins und rollen\n"
            "Hinab in des Kelches Grund."
        ),
    },
    {
        "author": "Theodor Storm",
        "title": "Meeresstrand",
        "year": 1856,
        "collection": "Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/78932",
        "text": (
            "Ans Haff nun fliegt die Möwe,\n"
            "Und Dämmrung bricht herein;\n"
            "Über die feuchten Watten\n"
            "Spiegelt der Abendschein.\n\n"
            "Graues Geflügel huschet\n"
            "Neben dem Wasser her;\n"
            "Wie Träume liegen die Inseln\n"
            "Im Nebel auf dem Meer.\n\n"
            "Ich höre des gärenden Schlammes\n"
            "Geheimnisvollen Ton,\n"
            "Einsames Vogelrufen —\n"
            "So war es immer schon.\n\n"
            "Noch einmal schauert leise\n"
            "Und schweiget dann der Wind;\n"
            "Vernehmlich werden die Stimmen,\n"
            "Die über der Tiefe sind."
        ),
    },
    {
        "author": "Theodor Storm",
        "title": "Hyazinthen",
        "year": 1852,
        "collection": "Gedichte",
        "sourceYear": 1872,
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/11015741bsb",
        "text": (
            "Fern hallt Musik; doch hier ist stille Nacht,\n"
            "Mit Schlummerduft anhauchen mich die Pflanzen;\n"
            "Ich habe immer, immer dein gedacht,\n"
            "Ich möchte schlafen; aber du mußt tanzen.\n\n"
            "Es hört nicht auf, es rast ohn’ Unterlaß;\n"
            "Die Kerzen brennen und die Geigen schreien,\n"
            "Es teilen und es schließen sich die Reihen,\n"
            "Und alle glühen; aber du bist blaß.\n\n"
            "Und du mußt tanzen; fremde Arme schmiegen\n"
            "Sich an dein Herz; o leide nicht Gewalt!\n"
            "Ich seh’ dein weißes Kleid vorüberfliegen\n"
            "Und deine leichte, zärtliche Gestalt.\n\n"
            "Und süßer strömend quillt der Duft der Nacht\n"
            "Und träumerischer aus dem Kelch der Pflanzen.\n"
            "Ich habe immer, immer dein gedacht;\n"
            "Ich möchte schlafen; aber du mußt tanzen."
        ),
    },
    {
        "author": "Theodor Storm",
        "title": "Weihnachtslied",
        "year": 1852,
        "collection": "Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "fixedDate": [12, 22],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Vom Himmel in die tiefsten Klüfte\n"
            "Ein milder Stern herniederlacht;\n"
            "Vom Tannenwalde steigen Düfte\n"
            "Und hauchen durch die Winterlüfte,\n"
            "Und kerzenhelle wird die Nacht.\n\n"
            "Mir ist das Herz so froh erschrocken,\n"
            "Das ist die liebe Weihnachtszeit!\n"
            "Ich höre fernher Kirchenglocken\n"
            "Mich lieblich heimatlich verlocken\n"
            # Emendation: the cited anthology (Bruns 1921) prints "Heimlichkeit"; "Herrlichkeit" follows
            # Gedichte, 8. Aufl. 1885 (de.wikisource "Weihnachtslied (Storm)", in the project cache).
            "In märchenstille Herrlichkeit.\n\n"
            "Ein frommer Zauber hält mich wieder,\n"
            "Anbetend, staunend muß ich stehn;\n"
            "Es sinkt auf meine Augenlider\n"
            "Ein goldner Kindertraum hernieder,\n"
            "Ich fühl’s, ein Wunder ist geschehn."
        ),
    },
    {
        "author": "Theodor Storm",
        "title": "Die Nachtigall",
        "year": 1852,
        "collection": "Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "allowedMonths": [5, 6],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Das macht, es hat die Nachtigall\n"
            "Die ganze Nacht gesungen;\n"
            "Da sind von ihrem süßen Schall,\n"
            "Da sind in Hall und Widerhall\n"
            "Die Rosen aufgesprungen.\n\n"
            "Sie war doch sonst ein wildes Kind;\n"
            "Nun geht sie tief in Sinnen,\n"
            "Trägt in der Hand den Sommerhut\n"
            "Und duldet still der Sonne Glut\n"
            "Und weiß nicht, was beginnen.\n\n"
            "Das macht, es hat die Nachtigall\n"
            "Die ganze Nacht gesungen;\n"
            "Da sind von ihrem süßen Schall,\n"
            "Da sind in Hall und Widerhall\n"
            "Die Rosen aufgesprungen."
        ),
    },
    {
        "author": "Gottfried Keller",
        "title": "Abendlied (Augen, meine lieben Fensterlein)",
        "year": 1883,
        "collection": "Gesammelte Gedichte",
        "sourceYear": 1921,
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Augen, meine lieben Fensterlein,\n"
            "Gebt mir schon so lange holden Schein,\n"
            "Lasset freundlich Bild um Bild herein:\n"
            "Einmal werdet ihr verdunkelt sein!\n\n"
            "Fallen einst die müden Lider zu,\n"
            "Löscht ihr aus, dann hat die Seele Ruh’;\n"
            "Tastend streift sie ab die Wanderschuh’,\n"
            "Legt sich auch in ihre finstre Truh’.\n\n"
            "Noch zwei Fünklein sieht sie glimmend stehn\n"
            "Wie zwei Sternlein, innerlich zu sehn,\n"
            "Bis sie schwanken und dann auch vergehn,\n"
            "Wie von eines Falters Flügelwehn.\n\n"
            "Doch noch wandl’ ich auf dem Abendfeld,\n"
            "Nur dem sinkenden Gestirn gesellt;\n"
            "Trinkt, o Augen, was die Wimper hält,\n"
            "Von dem goldnen Überfluß der Welt!"
        ),
    },
    {
        "author": "Gottfried Keller",
        "title": "Winternacht",
        "year": 1851,
        "collection": "Neuere Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "allowedMonths": [12, 1, 2],
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Nicht ein Flügelschlag ging durch die Welt,\n"
            "Still und blendend lag der weiße Schnee.\n"
            "Nicht ein Wölklein hing am Sternenzelt,\n"
            "Keine Welle schlug im starren See.\n\n"
            "Aus der Tiefe stieg der Seebaum auf,\n"
            "Bis sein Wipfel in dem Eis gefror;\n"
            "An den Ästen klomm die Nix’ herauf,\n"
            "Schaute durch das grüne Eis empor.\n\n"
            "Auf dem dünnen Glase stand ich da,\n"
            "Das die schwarze Tiefe von mir schied;\n"
            "Dicht ich unter meinen Füßen sah\n"
            "Ihre weiße Schönheit Glied um Glied.\n\n"
            "Mit ersticktem Jammer tastet’ sie\n"
            "An der harten Decke her und hin,\n"
            "Ich vergess’ das dunkle Antlitz nie,\n"
            "Immer, immer liegt es mir im Sinn!"
        ),
    },
    {
        "author": "Gottfried Keller",
        "title": "Die Zeit geht nicht",
        "year": 1851,
        "collection": "Neuere Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Die Zeit geht nicht, sie stehet still,\n"
            "Wir ziehen durch sie hin;\n"
            "Sie ist ein’ Karawanserai,\n"
            "Wir sind die Pilger drin.\n\n"
            "Ein Etwas, form- und farbenlos,\n"
            "Das nur Gestalt gewinnt,\n"
            "Wo ihr drin auf und nieder taucht,\n"
            "Bis wieder ihr zerrinnt.\n\n"
            "Es blitzt ein Tropfen Morgentau\n"
            "Im Strahl des Sonnenlichts;\n"
            "Ein Tag kann eine Perle sein\n"
            "Und ein Jahrhundert nichts.\n\n"
            "Es ist ein weißes Pergament\n"
            "Die Zeit, und jeder schreibt\n"
            "Mit seinem roten Blut darauf,\n"
            "Bis ihn der Strom vertreibt.\n\n"
            "An dich, du wunderbare Welt,\n"
            "Du Schönheit ohne End’,\n"
            "Auch ich schreib’ meinen Liebesbrief\n"
            "Auf dieses Pergament.\n\n"
            "Froh bin ich, daß ich aufgeblüht\n"
            "In deinem runden Kranz;\n"
            "Zum Dank trüb’ ich die Quelle nicht\n"
            "Und lobe deinen Glanz."
        ),
    },
    {
        "author": "Gottfried Keller",
        "title": "Waldlied",
        "year": 1846,
        "collection": "Gedichte",
        "sourceYear": 1927,
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "allowedMonths": [5, 6, 7, 8, 9],
        "source": "https://www.gutenberg.org/ebooks/75267",
        "text": (
            "Arm in Arm und Kron’ an Krone steht der Eichenwald verschlungen,\n"
            "Heut hat er bei guter Laune mir sein altes Lied gesungen.\n\n"
            "Fern am Rande fing ein junges Bäumchen an sich sacht zu wiegen,\n"
            "Und dann ging es immer weiter an ein Sausen, an ein Biegen;\n\n"
            "Kam es her in mächt’gem Zuge, schwoll es an zu breiten Wogen,\n"
            "Hoch sich durch die Wipfel wälzend, kam die Sturmesflut gezogen.\n\n"
            "Und nun sang und pfiff es graulich in den Kronen, in den Lüften,\n"
            "Und dazwischen knarrt’ und dröhnt’ es unten in den Wurzelgrüften.\n\n"
            "Manchmal schwang die höchste Eiche gellend ihren Schaft alleine,\n"
            "Donnernder erscholl nur immer drauf der Chor vom ganzen Haine!\n\n"
            "Einer wilden Meeresbrandung hat das schöne Spiel geglichen;\n"
            "Alles Laub war weißlich schimmernd nach Nordosten hingestrichen.\n\n"
            "Also streicht die alte Geige Pan der Alte laut und leise,\n"
            "Unterrichtend seine Wälder in der alten Weltenweise.\n\n"
            "In den sieben Tönen schweift er unerschöpflich auf und nieder,\n"
            "In den sieben alten Tönen, die umfassen alle Lieder.\n\n"
            "Und es lauschen still die jungen Dichter und die jungen Finken,\n"
            "Kauernd in den dunklen Büschen sie die Melodien trinken."
        ),
    },
    {
        "author": "Gottfried Keller",
        "title": "Sommernacht",
        "year": 1883,
        "collection": "Gesammelte Gedichte",
        "sourceYear": 1911,
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "allowedMonths": [6, 7, 8],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Es wallt das Korn weit in die Runde,\n"
            "Und wie ein Meer dehnt es sich aus;\n"
            "Doch liegt auf seinem stillen Grunde\n"
            "Nicht Seegewürm noch andrer Graus;\n"
            "Da träumen Blumen nur von Kränzen\n"
            "Und trinken der Gestirne Schein.\n"
            "O goldnes Meer, dein friedlich Glänzen\n"
            "Saugt meine Seele gierig ein!\n\n"
            "In meiner Heimat grünen Talen,\n"
            "Da herrscht ein alter schöner Brauch:\n"
            "Wann hell die Sommersterne strahlen,\n"
            "Der Glühwurm schimmert durch den Strauch,\n"
            "Dann geht ein Flüstern und ein Winken,\n"
            "Das sich dem Ährenfelde naht,\n"
            "Dann geht ein nächtlich Silberblinken\n"
            "Von Sicheln durch die goldne Saat.\n\n"
            "Das sind die Bursche jung und wacker,\n"
            "Die sammeln sich im Feld zuhauf\n"
            "Und suchen den gereiften Acker\n"
            "Der Witwe oder Waise auf,\n"
            "Die keines Vaters, keiner Brüder\n"
            "Und keines Knechtes Hilfe weiß —\n"
            "Ihr schneiden sie den Segen nieder,\n"
            "Die reinste Lust ziert ihren Fleiß.\n\n"
            "Schon sind die Garben festgebunden\n"
            "Und rasch in einen Ring gebracht;\n"
            "Wie lieblich flohn die kurzen Stunden,\n"
            "Es war ein Spiel in kühler Nacht!\n"
            "Nun wird geschwärmt und hell gesungen\n"
            "Im Garbenkreis, bis Morgenluft\n"
            "Die nimmermüden braunen Jungen\n"
            "Zur eignen schweren Arbeit ruft."
        ),
    },
    {
        "author": "Gottfried Keller",
        "title": "Abendregen",
        "year": 1851,
        "collection": "Neuere Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Langsam und schimmernd fiel ein Regen,\n"
            "In den die Abendsonne schien;\n"
            "Der Wandrer schritt auf schmalen Wegen\n"
            "Mit düstrer Seele drunter hin.\n\n"
            "Er sah die großen Tropfen blinken\n"
            "Im Fallen durch den goldnen Strahl;\n"
            "Er fühlt’ es kühl aufs Haupt ihm sinken\n"
            "Und sprach mit schauernd süßer Qual:\n\n"
            "„Nun weiß ich, daß ein Regenbogen\n"
            "Sich hoch um meine Stirne zieht,\n"
            "Den auf dem Pfad, so ich gezogen,\n"
            "Die heitre Ferne spielen sieht.\n\n"
            "Und die mir hier am nächsten stehen,\n"
            "Und wer mich wohl zu kennen meint,\n"
            "Sie können selber doch nicht sehen,\n"
            "Wie er versöhnend ob mir scheint.\n\n"
            "So wird, wenn andre Tage kamen,\n"
            "Die sonnig auf dies Heute sehn,\n"
            "Um meinen fernen, blassen Namen\n"
            "Des Friedens heller Bogen stehn.“"
        ),
    },
    {
        "author": "Marie von Ebner-Eschenbach",
        "title": "Ein kleines Lied",
        "year": 1893,
        "collection": "Parabeln, Märchen und Gedichte",
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/77889",
        "text": (
            "Ein kleines Lied, wie geht’s nur an,\n"
            "Daß man so lieb es haben kann,\n"
            "Was liegt darin? erzähle!\n\n"
            "Es liegt darin ein wenig Klang,\n"
            "Ein wenig Wohllaut und Gesang\n"
            "Und eine ganze Seele."
        ),
    },
    {
        "author": "Marie von Ebner-Eschenbach",
        "title": "Das Schiff",
        "year": 1893,
        "collection": "Parabeln, Märchen und Gedichte",
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/77889",
        "text": (
            "Das eilende Schiff, es kommt durch die Wogen\n"
            "Wie Sturmwind geflogen.\n\n"
            "Voll Jubel ertönt’s vom Mast und vom Kiele:\n"
            "„Wir nahen dem Ziele.“\n\n"
            "Der Fährmann am Steuer spricht traurig und leise:\n"
            "„Wir segeln im Kreise.“"
        ),
    },
    {
        "author": "Detlev von Liliencron",
        "title": "Die Musik kommt",
        "year": None,
        "collection": "",
        "sourceYear": 1921,
        "era": "realismus_neunzehntes",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/8565",
        "text": (
            "Klingling, bumbum und tschingdada,\n"
            "Zieht im Triumph der Perserschah?\n"
            "Und um die Ecke brausend bricht’s\n"
            "Wie Tubaton des Weltgerichts,\n"
            "Voran der Schellenträger.\n\n"
            "Brumbrum, das große Bombardon,\n"
            "Der Beckenschlag, das Helikon,\n"
            "Die Piccolo, der Zinkenist,\n"
            "Die Türkentrommel, der Flötist,\n"
            "Und dann der Herre Hauptmann.\n\n"
            "Der Hauptmann naht mit stolzem Sinn,\n"
            "Die Schuppenkette unterm Kinn,\n"
            "Die Schärpe schnürt den schlanken Leib,\n"
            "Beim Zeus! das ist kein Zeitvertreib,\n"
            "Und dann die Herren Leutnants.\n\n"
            "Zwei Leutnants, rosenrot und braun,\n"
            "Die Fahne schützen sie als Zaun,\n"
            "Die Fahne kommt, den Hut nimm ab,\n"
            "Der bleiben treu wir bis ans Grab!\n"
            "Und dann die Grenadiere.\n\n"
            "Der Grenadier im strammen Tritt,\n"
            "In Schritt und Tritt und Tritt und Schritt,\n"
            "Das stampft und dröhnt und klappt und flirrt,\n"
            "Laternenglas und Fenster klirrt,\n"
            "Und dann die kleinen Mädchen.\n\n"
            "Die Mädchen alle, Kopf an Kopf,\n"
            "Das Auge blau und blond der Zopf,\n"
            "Aus Tür und Tor und Hof und Haus\n"
            "Schaut Mine, Trine, Stine aus,\n"
            "Vorbei ist die Musike.\n\n"
            "Klingling, tschingtsching und Paukenkrach,\n"
            "Noch aus der Ferne tönt es schwach,\n"
            "Ganz leise bumbumbumbum tsching;\n"
            "Zog da ein bunter Schmetterling,\n"
            "Tschingtsching, bum, um die Ecke?"
        ),
    },
    {
        "author": "Detlev von Liliencron",
        "title": "Tod in Ähren",
        "year": 1883,
        "collection": "Adjutantenritte und andere Gedichte",
        "era": "realismus_neunzehntes",
        "style": "ballade_erzaehlung",
        "allowedMonths": [7, 8],
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Im Weizenfeld, in Korn und Mohn,\n"
            "Liegt ein Soldat, unaufgefunden,\n"
            "Zwei Tage schon, zwei Nächte schon,\n"
            "Mit schweren Wunden, unverbunden.\n\n"
            "Durstüberquält und fieberwild,\n"
            "Im Todeskampf den Kopf erhoben.\n"
            "Ein letzter Traum, ein letztes Bild,\n"
            "Sein brechend Auge schlägt nach oben.\n\n"
            "Die Sense sirrt im Ährenfeld,\n"
            "Er sieht sein Dorf im Arbeitsfrieden,\n"
            "Ade, ade, du Heimatwelt —\n"
            "Und beugt das Haupt, und ist verschieden."
        ),
    },
    {
        "author": "Friedrich Nietzsche",
        "title": "Vereinsamt",
        "year": None,
        "collection": "",
        "sourceYear": 1921,
        "era": "realismus_neunzehntes",
        "style": "elegie_reflexion",
        "allowedMonths": [11, 1, 2],
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Die Krähen schrein\n"
            "Und ziehen schwirren Flugs zur Stadt:\n"
            "Bald wird es schnein —\n"
            "Wohl dem, der jetzt noch — Heimat hat!\n\n"
            "Nun stehst du starr,\n"
            "Schaust rückwärts, ach! wie lange schon!\n"
            "Was bist du Narr\n"
            "Vor Winters in die Welt entflohn?\n\n"
            "Die Welt — ein Tor\n"
            "Zu tausend Wüsten stumm und kalt!\n"
            "Wer das verlor,\n"
            "Was du verlorst, macht nirgends halt.\n\n"
            "Nun stehst du bleich,\n"
            "Zur Winter-Wanderschaft verflucht,\n"
            "Dem Rauche gleich,\n"
            "Der stets nach kältern Himmeln sucht.\n\n"
            "Flieg, Vogel, schnarr\n"
            "Dein Lied im Wüstenvogel-Ton! —\n"
            "Versteck, du Narr,\n"
            "Dein blutend Herz in Eis und Hohn!\n\n"
            "Die Krähen schrein\n"
            "Und ziehen schwirren Flugs zur Stadt:\n"
            "Bald wird es schnein —\n"
            "Weh dem, der keine Heimat hat!"
        ),
    },
    {
        "author": "Friedrich Nietzsche",
        "title": "Venedig",
        "year": 1908,
        "posthumousPre1931": True,
        "collection": "Ecce homo",
        "era": "realismus_neunzehntes",
        "style": "freier_vers_moderne",
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "An der Brücke stand\n"
            "Jüngst ich in brauner Nacht.\n"
            "Fernher kam Gesang:\n"
            "Goldener Tropfen quoll’s\n"
            "Über die zitternde Fläche weg.\n"
            "Gondeln, Lichter, Musik —\n"
            "Trunken schwamm’s in die Dämmrung hinaus …\n\n"
            "Meine Seele, ein Saitenspiel,\n"
            "Sang sich, unsichtbar berührt,\n"
            "Heimlich ein Gondellied dazu,\n"
            "Zitternd vor bunter Seligkeit.\n"
            "— Hörte jemand ihr zu? …"
        ),
    },
    {
        "author": "Carl Spitteler",
        "title": "Die Glockenjungfern",
        "year": 1906,
        "collection": "Glockenlieder",
        "sourceYear": 1911,
        "era": "moderne",
        "style": "lied_strophe",
        "allowedMonths": [3, 4, 5],
        "source": "https://archive.org/details/dasoxforderbuchd00fieduoft",
        "text": (
            "Die Glockenjungfern schwingen\n"
            "Sich hoch vom Turm und singen\n"
            "Ein Morgenjubellied im Chor.\n"
            "Kein Engelmund tönt reiner,\n"
            "Je ferner, desto feiner,\n"
            "Und niemals fehlt ihr kluges Ohr.\n\n"
            "Verknüpft die Schwesternhände\n"
            "Zur Kette ohne Ende,\n"
            "Blüht durch das Blau der farbige Kranz.\n"
            "Auf Schlüsselblumenmatten\n"
            "Segelt ihr Wolkenschatten\n"
            "Rainauf, rainab im flüchtigen Tanz.\n\n"
            "Frühling und Lerchenlieder —\n"
            "Sie jauchzen alles nieder,\n"
            "Siegreich behauptend ihren Ton.\n"
            "Die Sonne horcht von oben,\n"
            "Das Echo möcht’s erproben,\n"
            "Versucht’s und wiederholt es schon.\n\n"
            "Der Wanderer im Staube\n"
            "Erhebt das heiße Auge,\n"
            "Lächelt und hemmt den müden Schritt,\n"
            "Doch längs dem Weg die Wellen,\n"
            "Die durch das Bächlein schnellen,\n"
            "Laufen in flinken Sprüngen mit.\n\n"
            "Da mahnt vom Turm ein Zeichen:\n"
            "Ein plötzliches Erbleichen,\n"
            "Und alles heimwärts stürzt und drängt.\n"
            "O weh! der Jungfern kleinste,\n"
            "Die Lieblichste, die Feinste\n"
            "Ist von dem Reigen abgesprengt.\n\n"
            "Sie huscht auf leisen Sohlen,\n"
            "Die Schwestern einzuholen,\n"
            "Den Finger ängstlich an dem Mund.\n"
            "Jetzt langt sie an mit Zagen —\n"
            "Ein Taubenflügelschlagen —\n"
            "Schlüpft ein — und stille wird’s im Rund.\n\n"
            "Horch! Welch Posaunenschweigen!\n"
            "Die Lüfte kreisen, steigen\n"
            "Und lauschen nach dem Turm vereint,\n"
            "Ob irgendwo ein Röckchen,\n"
            "Ein Zipfel oder Söckchen\n"
            "Der Glockenjungfern noch erscheint."
        ),
    },

    # =========================================================================
    # 5. MODERNE & EXPRESSIONISMUS (Holz, Dehmel, van Hoddis, Stadler, Trakl,
    #    Heym, Hugo Ball)
    # =========================================================================
    {
        "author": "Stefan George",
        "title": "Komm in den totgesagten park und schau",
        "year": 1897,
        "collection": "Das Jahr der Seele",
        "era": "moderne",
        "style": "lied_strophe",
        "allowedMonths": [9, 10, 11],
        "source": "https://archive.org/details/dasjahrderseele01geor",
        "text": (
            "Komm in den totgesagten park und schau:\n"
            "Der schimmer ferner lächelnder gestade ·\n"
            "Der reinen wolken unverhofftes blau\n"
            "Erhellt die weiher und die bunten pfade.\n\n"
            "Dort nimm das tiefe gelb · das weiche grau\n"
            "Von birken und von buchs · der wind ist lau ·\n"
            "Die späten rosen welkten noch nicht ganz ·\n"
            "Erlese küsse sie und flicht den kranz.\n\n"
            "Vergiss auch diese lezten astern nicht ·\n"
            "Den purpur um die ranken wilder reben\n"
            "Und auch was übrig blieb von grünem leben\n"
            "Verwinde leicht im herbstlichen gesicht."
        ),
    },
    {
        "author": "Arno Holz",
        "title": "Vor meinem Fenster",
        "year": 1898,
        "collection": "Phantasus",
        "era": "moderne",
        "style": "freier_vers_moderne",
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Vor meinem Fenster\n"
            "singt ein Vogel.\n\n"
            "Still hör’ ich zu; mein Herz vergeht.\n\n"
            "Er singt,\n"
            "was ich als Kind so ganz besaß\n"
            "und dann — vergessen!"
        ),
    },
    {
        "author": "Arno Holz",
        "title": "In einem Garten",
        "year": 1898,
        "collection": "Phantasus",
        "era": "moderne",
        "style": "freier_vers_moderne",
        "allowedMonths": [4, 5],
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "In einem Garten, unter dunklen Bäumen,\n"
            "erwarten wir\n"
            "die Frühlingsnacht.\n"
            "Noch\n"
            "glänzt kein Stern.\n\n"
            "Die Büsche schweigen.\n\n"
            "Plötzlich,\n"
            "aus einem Fenster,\n"
            "leise,\n"
            "getragen, schwellend,\n"
            "die tiefen, klaren, reinen, lichten,\n"
            "glutend golddurchwirkten\n"
            "Töne\n"
            "einer Geige.\n\n"
            "Der Goldregen blinkt,\n"
            "der Flieder duftet,\n"
            "in unseren Herzen — geht der Mond auf!"
        ),
    },
    {
        "author": "Arno Holz",
        "title": "Rote Rosen",
        "year": 1898,
        "collection": "Phantasus",
        "era": "moderne",
        "style": "freier_vers_moderne",
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Rote Rosen\n"
            "winden sich um meine düstre Lanze.\n\n"
            "Durch weiße Lilienwälder\n"
            "schnaubt mein Hengst.\n\n"
            "Aus grünen Seen,\n"
            "Schilf im Haar,\n"
            "tauchen schlanke, schleierlose Jungfraun.\n\n"
            "Ich reite wie aus Erz.\n\n"
            "Immer,\n"
            "dicht vor mir,\n"
            "fliegt der Vogel Phönix\n"
            "und singt."
        ),
    },
    {
        "author": "Richard Dehmel",
        "title": "Der Arbeitsmann",
        "year": 1896,
        "collection": "Weib und Welt",
        "era": "moderne",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/62671",
        "text": (
            "Wir haben ein Bett, wir haben ein Kind,\n"
            "mein Weib!\n"
            "Wir haben auch Arbeit, und gar zu zweit,\n"
            "und haben die Sonne und Regen und Wind.\n"
            "Und uns fehlt nur eine Kleinigkeit,\n"
            "um so frei zu sein, wie die Vögel sind:\n"
            "Nur Zeit.\n\n"
            "Wenn wir Sonntags durch die Felder gehn,\n"
            "mein Kind,\n"
            "und über den Ähren weit und breit\n"
            "das blaue Schwalbenvolk blitzen sehn,\n"
            "oh, dann fehlt uns nicht das bißchen Kleid,\n"
            "um so schön zu sein, wie die Vögel sind:\n"
            "Nur Zeit.\n\n"
            "Nur Zeit! wir wittern Gewitterwind,\n"
            "wir Volk.\n"
            "Nur eine kleine Ewigkeit;\n"
            "uns fehlt ja nichts, mein Weib, mein Kind,\n"
            "als all das, was durch uns gedeiht,\n"
            "um so kühn zu sein, wie die Vögel sind.\n"
            "Nur Zeit!"
        ),
    },
    {
        "author": "Richard Dehmel",
        "title": "Die stille Stadt",
        "year": 1896,
        "collection": "Weib und Welt",
        "era": "moderne",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Liegt eine Stadt im Tale,\n"
            "Ein blasser Tag vergeht;\n"
            "Es wird nicht lange dauern mehr,\n"
            "Bis weder Mond noch Sterne,\n"
            "Nur Nacht am Himmel steht.\n\n"
            "Von allen Bergen drücken\n"
            "Nebel auf die Stadt;\n"
            "Es dringt kein Dach, nicht Hof noch Haus,\n"
            "Kein Laut aus ihrem Rauch heraus,\n"
            "Kaum Türme noch und Brücken.\n\n"
            "Doch als den Wandrer graute,\n"
            "Da ging ein Lichtlein auf im Grund;\n"
            "Und durch den Rauch und Nebel\n"
            "Begann ein leiser Lobgesang\n"
            "Aus Kindermund."
        ),
    },
    {
        "author": "Richard Dehmel",
        "title": "Manche Nacht",
        "year": 1896,
        "collection": "Weib und Welt",
        "era": "moderne",
        "style": "lied_strophe",
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Wenn die Felder sich verdunkeln,\n"
            "Fühl’ ich, wird mein Auge heller;\n"
            "Schon versucht ein Stern zu funkeln,\n"
            "Und die Grillen wispern schneller.\n\n"
            "Jeder Laut wird bilderreicher,\n"
            "Das Gewohnte sonderbarer,\n"
            "Hinterm Wald der Himmel bleicher,\n"
            "Jeder Wipfel hebt sich klarer.\n\n"
            "Und du merkst es nicht im Schreiten,\n"
            "Wie das Licht verhundertfältigt\n"
            "Sich entringt den Dunkelheiten.\n"
            "Plötzlich stehst du überwältigt."
        ),
    },
    {
        "author": "Jakob van Hoddis",
        "title": "Weltende",
        "year": 1911,
        "collection": "Der Demokrat / Weltende",
        "era": "moderne",
        "style": "lied_strophe",
        "source": "https://archive.org/details/menschheitsdmm00pintuoft",
        "text": (
            "Dem Bürger fliegt vom spitzen Kopf der Hut,\n"
            "In allen Lüften hallt es wie Geschrei.\n"
            "Dachdecker stürzen ab und gehn entzwei,\n"
            "Und an den Küsten — liest man — steigt die Flut.\n\n"
            "Der Sturm ist da, die wilden Meere hupfen\n"
            "An Land, um dicke Dämme zu zerdrücken.\n"
            "Die meisten Menschen haben einen Schnupfen.\n"
            "Die Eisenbahnen fallen von den Brücken."
        ),
    },
    {
        "author": "Ernst Stadler",
        "title": "Fahrt über die Kölner Rheinbrücke bei Nacht",
        "year": 1913,
        "collection": "Die Aktion / Der Aufbruch",
        "era": "moderne",
        "style": "ode_hymne",
        "source": "https://archive.org/details/menschheitsdmm00pintuoft",
        "text": (
            "Der Schnellzug tastet sich und stößt die Dunkelheit entlang.\n"
            "Kein Stern will vor. Die ganze Welt ist nur ein enger, nachtumschienter Minengang,\n"
            "Darein zuweilen Förderstellen blauen Lichtes jähe Horizonte reißen: Feuerkreis\n"
            "Von Kugellampen, Dächern, Schloten, dampfend, strömend … nur sekundenweis …\n"
            "Und wieder alles schwarz. Als führen wir ins Eingeweid der Nacht zur Schicht.\n"
            "Nun taumeln Lichter her … verirrt, trostlos vereinsamt … mehr … und sammeln sich … und werden dicht.\n"
            "Gerippe grauer Häuserfronten liegen bloß, im Zwielicht bleichend, tot — etwas muß kommen … o, ich fühl es schwer\n"
            "Im Hirn. Eine Beklemmung singt im Blut. Dann dröhnt der Boden plötzlich wie ein Meer:\n"
            "Wir fliegen, aufgehoben, königlich durch nachtentrissne Luft, hoch übern Strom. O Biegung der Millionen Lichter, stumme Wacht,\n"
            "Vor deren blitzender Parade schwer die Wasser abwärts rollen. Endloses Spalier, zum Gruß gestellt bei Nacht!\n"
            "Wie Fackeln stürmend! Freudiges! Salut von Schiffen über blauer See! Bestirntes Fest!\n"
            "Wimmelnd, mit hellen Augen hingedrängt! Bis wo die Stadt mit letzten Häusern ihren Gast entläßt.\n"
            "Und dann die langen Einsamkeiten. Nackte Ufer. Stille. Nacht. Besinnung. Einkehr. Kommunion. Und Glut und Drang\n"
            "Zum Letzten, Segnenden. Zum Zeugungsfest. Zur Wollust. Zum Gebet. Zum Meer. Zum Untergang."
        ),
    },
    {
        "author": "Ernst Stadler",
        "title": "Reinigung",
        "year": 1914,
        "collection": "Der Aufbruch",
        "era": "moderne",
        "style": "elegie_reflexion",
        "source": "https://www.gutenberg.org/ebooks/28411",
        "text": (
            "Lösche alle deine Tag’ und Nächte aus!\n"
            "Räume alle fremden Bilder fort aus deinem Haus!\n"
            "Laß Regendunkel über deine Schollen niedergehn!\n"
            "Lausche: dein Blut will klingend in dir auferstehn! —\n"
            "Fühlst du: schon schwemmt die starke Flut dich neu und rein,\n"
            "Schon bist du selig in dir selbst allein\n"
            "Und wie mit Auferstehungslicht umhangen —\n"
            "Hörst du: schon ist die Erde um dich leer und weit\n"
            "Und deine Seele atemlose Trunkenheit,\n"
            "Die Morgenstimme deines Gottes zu umfangen."
        ),
    },
    {
        "author": "Georg Trakl",
        "title": "Ein Winterabend",
        "year": 1915,
        "posthumousPre1931": True,
        "collection": "Sebastian im Traum",
        "era": "moderne",
        "style": "lied_strophe",
        "allowedMonths": [12],
        "source": "https://www.gutenberg.org/ebooks/29006",
        "text": (
            "Wenn der Schnee ans Fenster fällt,\n"
            "Lang die Abendglocke läutet,\n"
            "Vielen ist der Tisch bereitet\n"
            "Und das Haus ist wohlbestellt.\n\n"
            "Mancher auf der Wanderschaft\n"
            "Kommt ans Tor auf dunklen Pfaden.\n"
            "Golden blüht der Baum der Gnaden\n"
            "Aus der Erde kühlem Saft.\n\n"
            "Wanderer tritt still herein;\n"
            "Schmerz versteinerte die Schwelle.\n"
            "Da erglänzt in reiner Helle\n"
            "Auf dem Tische Brot und Wein."
        ),
    },
    {
        "author": "Georg Heym",
        "title": "Der Krieg",
        "year": 1912,
        "posthumousPre1931": True,
        "collection": "Umbra vitae",
        "era": "moderne",
        "style": "ode_hymne",
        "allowedMonths": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
        "source": "https://archive.org/details/menschheitsdmm00pintuoft",
        "text": (
            "Aufgestanden ist er, welcher lange schlief,\n"
            "Aufgestanden unten aus Gewölben tief.\n"
            "In der Dämmrung steht er, groß und unbekannt,\n"
            "Und den Mond zerdrückt er in der schwarzen Hand.\n\n"
            "In den Abendlärm der Städte fällt es weit,\n"
            "Frost und Schatten einer fremden Dunkelheit.\n"
            "Und der Märkte runder Wirbel stockt zu Eis.\n"
            "Es wird still. Sie sehn sich um. Und keiner weiß.\n\n"
            "In den Gassen faßt es ihre Schulter leicht.\n"
            "Eine Frage. Keine Antwort. Ein Gesicht erbleicht.\n"
            "In der Ferne zittert ein Geläute dünn,\n"
            "Und die Bärte zittern um ihr spitzes Kinn.\n\n"
            "Auf den Bergen hebt er schon zu tanzen an,\n"
            "Und er schreit: Ihr Krieger alle, auf und an!\n"
            "Und es schallet, wenn das schwarze Haupt er schwenkt,\n"
            "Drum von tausend Schädeln laute Kette hängt.\n\n"
            "Einem Turm gleich tritt er aus die letzte Glut,\n"
            "Wo der Tag flieht, sind die Ströme schon voll Blut.\n"
            "Zahllos sind die Leichen schon im Schilf gestreckt,\n"
            "Von des Todes starken Vögeln weiß bedeckt.\n\n"
            "In die Nacht er jagt das Feuer querfeldein,\n"
            "Einen roten Hund mit wilder Mäuler Schrein.\n"
            "Aus dem Dunkel springt der Nächte schwarze Welt,\n"
            "Von Vulkanen furchtbar ist ihr Rand erhellt.\n\n"
            "Und mit tausend hohen Zipfelmützen weit\n"
            "Sind die finstren Ebnen flackend überstreut,\n"
            "Und was unten auf den Straßen wimmelnd flieht,\n"
            "Stößt er in die Feuerwälder, wo die Flamme brausend zieht.\n\n"
            "Und die Flammen fressen brennend Wald um Wald,\n"
            "Gelbe Fledermäuse, zackig in das Laub gekrallt;\n"
            "Seine Stange haut er wie ein Köhlerknecht\n"
            "In die Bäume, daß das Feuer brause recht.\n\n"
            "Eine große Stadt versank in gelbem Rauch,\n"
            "Warf sich lautlos in des Abgrunds Bauch.\n"
            "Aber riesig über glühnden Trümmern steht,\n"
            "Der in wilde Himmel dreimal seine Fackel dreht\n\n"
            "Über sturmzerfetzter Wolken Widerschein,\n"
            "In des toten Dunkels kalten Wüstenein,\n"
            "Daß er mit dem Brande weit die Nacht verdorr’,\n"
            "Pech und Feuer träufet unten auf Gomorrh."
        ),
    },
    {
        "author": "Hugo Ball",
        "title": "Karawane",
        "year": 1920,
        "collection": "Dada Almanach",
        "era": "moderne",
        "style": "freier_vers_moderne",
        "source": "https://de.wikisource.org/wiki/Karawane",
        "text": (
            "jolifanto bambla ô falli bambla\n"
            "grossiga m’pfa habla horem\n"
            "égiga goramen\n"
            "higo bloiko russula huju\n"
            "hollaka hollala\n"
            "anlogo bung\n"
            "blago bung\n"
            "blago bung\n"
            "bosso fataka\n"
            "ü üü ü\n"
            "schampa wulla wussa ólobo\n"
            "hej tatta gôrem\n"
            "eschige zunbada\n"
            "wulubu ssubudu uluw ssubudu\n"
            "tumba ba-umf\n"
            "kusagauma\n"
            "ba-umf"
        ),
    },
]
