#!/usr/bin/env python3
"""Genera datos/genealogia.json: personajes bíblicos con padre, madre, cónyuges y citas.

Formato de cada línea:
  id | nombre | padre | madre | sexo (m/f) | cita | nota | otros nombres (como en la Reina-Valera 1909 u otras Biblias)
El árbol se comprueba: cada padre o madre debe existir y no puede haber ciclos.
"""
import json, sys, re, unicodedata

DATOS = r"""
adan|Adán|||m|Génesis 2:7; 5:1-5|El primer ser humano, formado del polvo de la tierra (adamá).|
eva|Eva|||f|Génesis 2:22; 3:20|«Madre de todos los vivientes».|
cain|Caín|adan|eva|m|Génesis 4:1|Primer hijo de Adán y Eva; mató a su hermano Abel.|
abel|Abel|adan|eva|m|Génesis 4:2|Pastor de ovejas; su ofrenda agradó a Dios.|
set|Set|adan|eva|m|Génesis 4:25; 5:3|Dado en lugar de Abel; de él viene la línea de Noé.|Seth
enoc_cain|Enoc, hijo de Caín|cain||m|Génesis 4:17|Caín le puso su nombre a una ciudad.|
irad|Irad|enoc_cain||m|Génesis 4:18||
mehujael|Mehujael|irad||m|Génesis 4:18||Maviael
metusael|Metusael|mehujael||m|Génesis 4:18||Mathusael
lamec_cain|Lamec, descendiente de Caín|metusael||m|Génesis 4:18-24|Tuvo dos mujeres, Ada y Zila.|Lamech
ada_lamec|Ada, mujer de Lamec|||f|Génesis 4:19||
zila|Zila|||f|Génesis 4:19||
jabal|Jabal|lamec_cain|ada_lamec|m|Génesis 4:20|Padre de los que habitan en tiendas y crían ganado.|
jubal|Jubal|lamec_cain|ada_lamec|m|Génesis 4:21|Padre de los que tocan arpa y flauta.|
tubalcain|Tubal-caín|lamec_cain|zila|m|Génesis 4:22|Artífice de bronce y hierro.|
naama_lamec|Naama, hija de Lamec|lamec_cain|zila|f|Génesis 4:22||
enos|Enós|set||m|Génesis 4:26; 5:6|Entonces se comenzó a invocar el nombre de Yahweh.|
cainan|Cainán|enos||m|Génesis 5:9|Quenán.|Quenán
mahalaleel|Mahalaleel|cainan||m|Génesis 5:12||
jared|Jared|mahalaleel||m|Génesis 5:15||
enoc|Enoc|jared||m|Génesis 5:18-24; Hebreos 11:5|«Caminó con Dios, y desapareció, porque Dios se lo llevó».|Enoch
matusalen|Matusalén|enoc||m|Génesis 5:21-27|Vivió 969 años, la vida más larga de la Biblia.|Mathusalam
lamec|Lamec, padre de Noé|matusalen||m|Génesis 5:25-31||Lamech
noe|Noé|lamec||m|Génesis 5:29; 6–9|Construyó el arca; Dios hizo pacto con él.|
sem|Sem|noe||m|Génesis 5:32; 10:21; 11:10|Antepasado de los semitas, de Abraham y de Israel.|
cam|Cam|noe||m|Génesis 5:32; 10:6|Padre de Cus, Mizraim (Egipto), Fut y Canaán.|
jafet|Jafet|noe||m|Génesis 5:32; 10:2|Antepasado de los pueblos de las costas y del norte.|Japhet
cus|Cus|cam||m|Génesis 10:6-8|Etiopía.|
mizraim|Mizraim|cam||m|Génesis 10:6|Egipto.|
fut|Fut|cam||m|Génesis 10:6|Libia.|Phut
canaan|Canaán|cam||m|Génesis 9:18; 10:6, 15|Padre de Sidón y de los pueblos cananeos.|
nimrod|Nimrod|cus||m|Génesis 10:8-12|«Vigoroso cazador»; fundó Babel y Nínive.|
sidon|Sidón|canaan||m|Génesis 10:15|Primogénito de Canaán.|
gomer|Gomer|jafet||m|Génesis 10:2||
magog|Magog|jafet||m|Génesis 10:2||
madai|Madai|jafet||m|Génesis 10:2|Los medos.|
javan|Javán|jafet||m|Génesis 10:2|Los griegos (jonios).|
tubal|Tubal|jafet||m|Génesis 10:2||
mesec|Mesec|jafet||m|Génesis 10:2||
tiras|Tiras|jafet||m|Génesis 10:2||
elam|Elam|sem||m|Génesis 10:22|Los elamitas.|
asur_sem|Asur|sem||m|Génesis 10:22|Asiria.|Assur
aram_sem|Aram|sem||m|Génesis 10:22|Los arameos (sirios).|
arfaxad|Arfaxad|sem||m|Génesis 10:22; 11:10|Línea de Abraham.|Arphaxad
sala|Sala|arfaxad||m|Génesis 11:12|Lucas 3:35-36 pone a Cainán entre Arfaxad y Sala, como la Septuaginta.|Selah
heber|Heber|sala||m|Génesis 11:14|De su nombre viene «hebreo».|Eber
peleg|Peleg|heber||m|Génesis 10:25; 11:16|«En sus días fue repartida la tierra».|Phaleg
joctan|Joctán|heber||m|Génesis 10:25|Antepasado de tribus de Arabia.|
reu|Reu|peleg||m|Génesis 11:18||Ragau
serug|Serug|reu||m|Génesis 11:20||Sarug
nacor_abuelo|Nacor, abuelo de Abraham|serug||m|Génesis 11:22||Nachôr
tare|Taré|nacor_abuelo||m|Génesis 11:24-32|Salió de Ur de los caldeos con Abram hacia Canaán.|Thare
abraham|Abraham|tare||m|Génesis 11:26–25:10|Padre de la fe; Dios le prometió una descendencia como las estrellas.|Abram
sara|Sara|tare||f|Génesis 11:29; 20:12; 21:1-3|Esposa de Abraham, hija de Taré pero no de la madre de Abraham (Génesis 20:12); madre de Isaac en su vejez.|Sarai
nacor|Nacor, hermano de Abraham|tare||m|Génesis 11:26; 22:20||Nachôr
haran|Harán|tare||m|Génesis 11:26-28|Murió en Ur, antes que su padre.|Arán
lot|Lot|haran||m|Génesis 11:27; 19|Sobrino de Abraham; escapó de Sodoma.|
milca|Milca|haran||f|Génesis 11:29; 22:20|Esposa de Nacor.|Milchâ
moab|Moab|lot||m|Génesis 19:37|Padre de los moabitas.|
benami|Ben-ammi|lot||m|Génesis 19:38|Padre de los amonitas.|Ben-ammi
betuel|Betuel|nacor|milca|m|Génesis 22:22-23|Padre de Rebeca y de Labán.|Bethuel
rebeca|Rebeca|betuel||f|Génesis 24:15|Esposa de Isaac; madre de Esaú y Jacob.|
laban|Labán|betuel||m|Génesis 24:29; 29|Hermano de Rebeca; padre de Lea y Raquel.|
lea|Lea|laban||f|Génesis 29:16|Primera esposa de Jacob; madre de seis tribus.|
raquel|Raquel|laban||f|Génesis 29:16|Esposa amada de Jacob; madre de José y Benjamín.|Rachêl
agar|Agar|||f|Génesis 16|Sierva egipcia de Sara.|
cetura|Cetura|||f|Génesis 25:1|Esposa de Abraham después de Sara.|
ismael|Ismael|abraham|agar|m|Génesis 16:15; 25:12-16|«Dios oye»; padre de doce príncipes.|
nebaiot|Nebaiot|ismael||m|Génesis 25:13|Primogénito de Ismael.|Nabaioth
cedar|Cedar|ismael||m|Génesis 25:13||Kedar
isaac|Isaac|abraham|sara|m|Génesis 21:1-3; 25:19-26|El hijo de la promesa.|
madian|Madián|abraham|cetura|m|Génesis 25:2|Padre de los madianitas.|
esau|Esaú|isaac|rebeca|m|Génesis 25:25; 36|También llamado Edom; vendió su primogenitura.|Edom
jacob|Jacob|isaac|rebeca|m|Génesis 25:26; 32:28|Dios le cambió el nombre a Israel.|Israel
elifaz|Elifaz, hijo de Esaú|esau||m|Génesis 36:4, 10||Eliphaz
amalec|Amalec|elifaz||m|Génesis 36:12|Padre de los amalecitas.|
bilha|Bilha|||f|Génesis 30:3|Sierva de Raquel.|
zilpa|Zilpa|||f|Génesis 30:9|Sierva de Lea.|Zilpa
ruben|Rubén|jacob|lea|m|Génesis 29:32|Primogénito de Jacob.|
simeon|Simeón|jacob|lea|m|Génesis 29:33||
levi|Leví|jacob|lea|m|Génesis 29:34|Padre de la tribu sacerdotal.|
juda|Judá|jacob|lea|m|Génesis 29:35; 49:10|De su tribu vienen David y el Mesías.|
dan|Dan|jacob|bilha|m|Génesis 30:6||
neftali|Neftalí|jacob|bilha|m|Génesis 30:8||Nephtalí
gad|Gad|jacob|zilpa|m|Génesis 30:11||
aser|Aser|jacob|zilpa|m|Génesis 30:13||
isacar|Isacar|jacob|lea|m|Génesis 30:18||Issachâr
zabulon|Zabulón|jacob|lea|m|Génesis 30:20||
dina|Dina|jacob|lea|f|Génesis 30:21; 34||
jose|José|jacob|raquel|m|Génesis 30:24; 37–50|Vendido por sus hermanos; gobernador de Egipto.|
benjamin|Benjamín|jacob|raquel|m|Génesis 35:18|Raquel murió al darlo a luz.|
asenat|Asenat|||f|Génesis 41:45|Hija de Potifera, sacerdote de On; esposa de José.|Asenath
manases_jose|Manasés, hijo de José|jose|asenat|m|Génesis 41:51||
efrain|Efraín|jose|asenat|m|Génesis 41:52; 48|Jacob lo bendijo por encima de su hermano mayor.|Ephraim
gerson_levi|Gersón, hijo de Leví|levi||m|Éxodo 6:16||
coat|Coat|levi||m|Éxodo 6:16-18||Coath
merari|Merari|levi||m|Éxodo 6:16||
amram|Amram|coat||m|Éxodo 6:18-20|Padre de Moisés, Aarón y María.|
izhar|Izhar|coat||m|Éxodo 6:18, 21||
uziel|Uziel|coat||m|Éxodo 6:18, 22||Uzziel
jocabed|Jocabed|levi||f|Éxodo 6:20; Números 26:59|Madre de Moisés; «hija de Leví».|Jochâbed
aaron|Aarón|amram|jocabed|m|Éxodo 4:14; 6:20; 28|Primer sumo sacerdote.|
moises|Moisés|amram|jocabed|m|Éxodo 2:10; 6:20|Sacó a Israel de Egipto; recibió la ley en el Sinaí.|
maria_miriam|María, hermana de Moisés|amram|jocabed|f|Éxodo 15:20; Números 26:59|Profetisa (Miriam).|Miriam
sefora|Séfora|||f|Éxodo 2:21|Hija de Jetro, sacerdote de Madián; esposa de Moisés.|Zippora
gerson|Gersón, hijo de Moisés|moises|sefora|m|Éxodo 2:22|«Forastero soy en tierra ajena».|Gersom
eliezer_moises|Eliezer, hijo de Moisés|moises|sefora|m|Éxodo 18:4||
elisabet_aaron|Elisabet, esposa de Aarón|aminadab||f|Éxodo 6:23|Hija de Aminadab y hermana de Naasón.|Elisabeth
nadab|Nadab|aaron|elisabet_aaron|m|Éxodo 6:23; Levítico 10|Murió por ofrecer fuego extraño.|
abiu|Abiú|aaron|elisabet_aaron|m|Éxodo 6:23; Levítico 10||
eleazar|Eleazar|aaron|elisabet_aaron|m|Éxodo 6:23; Números 20:28|Sumo sacerdote después de Aarón.|
itamar|Itamar|aaron|elisabet_aaron|m|Éxodo 6:23||Ithamar
finees|Finees|eleazar||m|Éxodo 6:25; Números 25|Celoso por Dios; sacerdocio perpetuo.|Phinees
core|Coré|izhar||m|Números 16|Se rebeló contra Moisés y Aarón.|
abisua|Abisúa|finees||m|1 Crónicas 6:4; Esdras 7:5||
buqui|Buqui|abisua||m|1 Crónicas 6:5||
uzi|Uzi|buqui||m|1 Crónicas 6:5||Uzzi
zeraias|Zeraías|uzi||m|1 Crónicas 6:6||
meraiot|Meraiot|zeraias||m|1 Crónicas 6:6||Meraioth
amarias_sac|Amarías, sacerdote|meraiot||m|1 Crónicas 6:7||
ahitob|Ahitob|amarias_sac||m|1 Crónicas 6:7-8||Achîtob
sadoc|Sadoc|ahitob||m|2 Samuel 8:17; 1 Crónicas 6:8|Sacerdote en tiempos de David y Salomón.|
er|Er|juda||m|Génesis 38:3|Primogénito de Judá.|
onan|Onán|juda||m|Génesis 38:4||
sela|Sela|juda||m|Génesis 38:5||Sela
tamar_juda|Tamar, nuera de Judá|||f|Génesis 38; Mateo 1:3|Madre de Fares y Zara.|Thamar
fares|Fares|juda|tamar_juda|m|Génesis 38:29; Rut 4:18; Mateo 1:3|Línea de David.|Phares; Pérez
zara|Zara|juda|tamar_juda|m|Génesis 38:30||Zéraj
hezron|Hezrón|fares||m|Rut 4:18; Mateo 1:3||Esrom
ram|Ram|hezron||m|Rut 4:19; Mateo 1:3|Aram.|Aram
aminadab|Aminadab|ram||m|Rut 4:19; Mateo 1:4||
naason|Naasón|aminadab||m|Números 1:7; Rut 4:20|Príncipe de la tribu de Judá en el desierto.|
salmon|Salmón|naason||m|Rut 4:20; Mateo 1:4||
rahab|Rahab|||f|Josué 2; Mateo 1:5; Hebreos 11:31|Escondió a los espías en Jericó; madre de Booz según Mateo.|
booz|Booz|salmon|rahab|m|Rut 2–4; Mateo 1:5|Pariente redentor de Rut.|
elimelec|Elimelec|||m|Rut 1:2|De Belén; murió en Moab.|Elimelech
noemi|Noemí|||f|Rut 1:2|Suegra de Rut.|Naomi
mahlon|Mahlón|elimelec|noemi|m|Rut 1:2; 4:10|Primer esposo de Rut.|Mahalón
quelion|Quelión|elimelec|noemi|m|Rut 1:2||Chêlión
rut|Rut|||f|Rut 1–4; Mateo 1:5|La moabita que dijo: «Tu pueblo será mi pueblo, y tu Dios mi Dios».|Ruth
obed|Obed|booz|rut|m|Rut 4:17; Mateo 1:5||
isai|Isaí|obed||m|Rut 4:22; 1 Samuel 16|De Belén; padre de David.|Jessé
eliab|Eliab|isai||m|1 Samuel 16:6; 1 Crónicas 2:13|Hijo mayor de Isaí.|
abinadab_isai|Abinadab, hijo de Isaí|isai||m|1 Samuel 16:8||
sama|Sama|isai||m|1 Samuel 16:9||Simea
david|David|isai||m|1 Samuel 16:13; 2 Samuel 5|El rey según el corazón de Dios; Dios le prometió un reino eterno.|
sarvia|Sarvia|isai||f|1 Crónicas 2:16|Hermana de David.|Sarvia
abigail_isai|Abigail, hermana de David|isai||f|1 Crónicas 2:16||
joab|Joab|||m|2 Samuel 2:18; 1 Crónicas 2:16|Hijo de Sarvia; jefe del ejército de David.|
abisai|Abisai|||m|1 Crónicas 2:16|Hijo de Sarvia.|
asael|Asael|||m|1 Crónicas 2:16|Hijo de Sarvia.|
ahinoam|Ahinoam de Jezreel|||f|1 Samuel 25:43||
abigail|Abigail, esposa de David|||f|1 Samuel 25|Viuda de Nabal.|
maaca_david|Maaca, esposa de David|||f|2 Samuel 3:3|Hija de Talmai, rey de Gesur.|
haguit|Haguit|||f|2 Samuel 3:4||
betsabe|Betsabé|||f|2 Samuel 11; Mateo 1:6|Antes esposa de Urías heteo; madre de Salomón.|Bath-sheba; Bet-súa
amnon|Amnón|david|ahinoam|m|2 Samuel 3:2; 13|Primogénito de David.|
quileab|Quileab|david|abigail|m|2 Samuel 3:3|Llamado también Daniel (1 Crónicas 3:1).|Chileab
absalon|Absalón|david|maaca_david|m|2 Samuel 3:3; 15–18|Se rebeló contra su padre.|Absalom
tamar_david|Tamar, hija de David|david|maaca_david|f|2 Samuel 13:1||
adonias|Adonías|david|haguit|m|2 Samuel 3:4; 1 Reyes 1|Quiso ser rey antes que Salomón.|
natan_david|Natán, hijo de David|david|betsabe|m|2 Samuel 5:14; 1 Crónicas 3:5; Lucas 3:31|Por él traza Lucas la genealogía de Jesús.|Nathán
salomon|Salomón|david|betsabe|m|2 Samuel 12:24; 1 Reyes 1–11|Rey sabio; construyó el templo.|
naama|Naama la amonita|||f|1 Reyes 14:21|Esposa de Salomón; madre de Roboam.|
roboam|Roboam|salomon|naama|m|1 Reyes 12; 14:21|En su tiempo se dividió el reino.|
maaca|Maaca, esposa de Roboam|||f|2 Crónicas 11:20||
abias|Abías|roboam|maaca|m|1 Reyes 15:1; 2 Crónicas 13|Rey de Judá.|Abiam
asa|Asa|abias||m|1 Reyes 15:9-24|Rey de Judá; quitó los ídolos.|
josafat|Josafat|asa||m|1 Reyes 22:41; 2 Crónicas 17–20|Rey de Judá; buscó a Dios.|Josaphat
joram|Joram, rey de Judá|josafat||m|2 Reyes 8:16|Se casó con Atalía, hija de Acab.|
omri|Omri|||m|1 Reyes 16:23|Rey de Israel; fundó Samaria.|Amri
acab|Acab|omri||m|1 Reyes 16:29–22:40|Rey de Israel; se enfrentó a Elías.|Achâb
jezabel|Jezabel|||f|1 Reyes 16:31|Hija de Et-baal, rey de los sidonios; esposa de Acab.|
atalia|Atalía|acab||f|2 Reyes 8:18, 26; 11|Hija de Acab (8:18) y nieta de Omri (8:26); reinó en Judá seis años.|
ocozias_israel|Ocozías, rey de Israel|acab||m|1 Reyes 22:51||Ochôzías
joram_israel|Joram, rey de Israel|acab|jezabel|m|2 Reyes 3:1; 9:22|Jehú le habla de «Jezabel tu madre».|
ocozias|Ocozías, rey de Judá|joram|atalia|m|2 Reyes 8:26||Ochôzías
joas|Joás, rey de Judá|ocozias||m|2 Reyes 11–12|Rescatado de niño por Josaba.|
amasias|Amasías|joas||m|2 Reyes 14:1||
uzias|Uzías|amasias||m|2 Reyes 15:1; 2 Crónicas 26|También llamado Azarías.|Azarías; Ozías
jotam|Jotam|uzias||m|2 Reyes 15:32||Jotham
acaz|Acaz|jotam||m|2 Reyes 16|Rey de Judá en tiempos de Isaías.|Achâz
ezequias|Ezequías|acaz||m|2 Reyes 18–20; Isaías 36–39|Confió en Dios ante Senaquerib.|Ezechîas
manases|Manasés, rey de Judá|ezequias||m|2 Reyes 21; 2 Crónicas 33|Se humilló al final de su vida.|
amon|Amón, rey de Judá|manases||m|2 Reyes 21:19||
josias|Josías|amon||m|2 Reyes 22–23|Halló el libro de la ley en el templo.|
joacaz|Joacaz|josias||m|2 Reyes 23:31||Joachâz
joacim|Joacim|josias||m|2 Reyes 23:34|Antes llamado Eliaquim.|Eliaquim
sedequias|Sedequías|josias||m|2 Reyes 24:17|Último rey de Judá.|Sedechîas; Matanías
joaquin|Joaquín|joacim||m|2 Reyes 24:8; Mateo 1:11|Llamado también Jeconías; llevado a Babilonia.|Jeconías; Jechônías
salatiel|Salatiel|joaquin||m|1 Crónicas 3:17; Mateo 1:12|En Lucas 3:27 aparece como hijo de Neri (otra línea).|Sealtiel
zorobabel|Zorobabel|salatiel||m|Esdras 3; Hageo 1:1; Mateo 1:12|Guió el regreso y la reconstrucción del templo. 1 Crónicas 3:19 lo cuenta como hijo de Pedaías, hermano de Salatiel.|
abiud|Abiud|zorobabel||m|Mateo 1:13||
eliaquim|Eliaquim|abiud||m|Mateo 1:13||
azor|Azor|eliaquim||m|Mateo 1:13||
sadoc_mt|Sadoc|azor||m|Mateo 1:14||
aquim|Aquim|sadoc_mt||m|Mateo 1:14||
eliud|Eliud|aquim||m|Mateo 1:14||
eleazar_mt|Eleazar|eliud||m|Mateo 1:15||
matan|Matán|eleazar_mt||m|Mateo 1:15||
jacob_mt|Jacob, padre de José|matan||m|Mateo 1:15-16|Lucas 3:23 llama a José «hijo de Elí».|
jose_maria|José, esposo de María|jacob_mt||m|Mateo 1:16-25; Lucas 1:27|Carpintero de Nazaret, «de la casa de David».|
maria|María, madre de Jesús|||f|Lucas 1:26-38; Mateo 1:16|La virgen de Nazaret; muchos entienden que Lucas 3 sigue su línea, por Natán hijo de David.|
jesus|Jesús|jose_maria|maria|m|Mateo 1:16; Lucas 1:31-35; 3:23|Mateo 1 traza su línea legal por José hasta David y Abraham; Lucas 3 llega hasta «Adán, hijo de Dios». Lucas aclara que era hijo de José «según se creía» (3:23): fue concebido por el Espíritu Santo. Mateo 13:55 menciona a sus hermanos Jacobo, José, Simón y Judas.|Yeshúa
cis|Cis|abiel||m|1 Samuel 9:1|Benjamita, padre de Saúl.|
abiel|Abiel|||m|1 Samuel 9:1; 14:51|De la tribu de Benjamín.|
saul|Saúl|cis||m|1 Samuel 9–31|Primer rey de Israel.|
ahinoam_saul|Ahinoam, esposa de Saúl|||f|1 Samuel 14:50||
jonatan|Jonatán|saul||m|1 Samuel 14; 18:1-4|Amigo fiel de David.|Jonathán
mical|Mical|saul||f|1 Samuel 18:20-27|Esposa de David.|Michâl
merab|Merab|saul||f|1 Samuel 14:49||
isboset|Is-boset|saul||m|2 Samuel 2:8|Reinó sobre Israel dos años.|Isboseth; Es-baal
mefiboset|Mefi-boset|jonatan||m|2 Samuel 4:4; 9|Lisiado de los pies; comía a la mesa de David.|Mephi-boseth
elcana|Elcana|||m|1 Samuel 1:1||
ana|Ana|||f|1 Samuel 1–2|Oró por un hijo y lo dedicó a Dios.|
samuel|Samuel|elcana|ana|m|1 Samuel 1:20; 3|Profeta y último juez; ungió a Saúl y a David.|
eli|Elí|||m|1 Samuel 1–4|Sacerdote en Silo.|Eli
ofni|Ofni|eli||m|1 Samuel 2:34||Ophni
finees_eli|Finees, hijo de Elí|eli||m|1 Samuel 2:34; 4:19||Phinees
joas_gedeon|Joás abiezerita|||m|Jueces 6:11||Joas
gedeon|Gedeón|joas_gedeon||m|Jueces 6–8|Venció a Madián con trescientos hombres.|Jerobaal
manoa|Manoa|||m|Jueces 13:2|De la tribu de Dan.|
sanson|Sansón|manoa||m|Jueces 13–16|Juez de Israel, nazareo desde el vientre.|Samsón
nabat|Nabat|||m|1 Reyes 11:26||
jeroboam|Jeroboam|nabat||m|1 Reyes 11:26; 12|Primer rey del reino del norte (Israel).|
josafat_nimsi|Josafat, hijo de Nimsi|nimsi||m|2 Reyes 9:2||
nimsi|Nimsi|||m|2 Reyes 9:2||
jehu|Jehú|josafat_nimsi||m|2 Reyes 9–10|Rey de Israel; acabó con la casa de Acab.|
amoz|Amoz|||m|Isaías 1:1||
isaias|Isaías|amoz||m|Isaías 1:1|Profeta en tiempos de Uzías, Jotam, Acaz y Ezequías.|
hilcias_jer|Hilcías de Anatot|||m|Jeremías 1:1|Sacerdote de Anatot.|
jeremias|Jeremías|hilcias_jer||m|Jeremías 1:1|Profeta de la caída de Jerusalén.|
buzi|Buzi|||m|Ezequiel 1:3|Sacerdote.|
ezequiel|Ezequiel|buzi||m|Ezequiel 1:3|Profeta en el exilio, junto al río Quebar.|
beeri|Beeri|||m|Oseas 1:1||
oseas|Oseas|beeri||m|Oseas 1:1||
petuel|Petuel|||m|Joel 1:1||
joel|Joel|petuel||m|Joel 1:1||
amitai|Amitai|||m|Jonás 1:1||Amittai
jonas|Jonás|amitai||m|Jonás 1:1; 2 Reyes 14:25|Profeta enviado a Nínive.|
safat|Safat|||m|1 Reyes 19:16||Saphat
eliseo|Eliseo|safat||m|1 Reyes 19:16-21; 2 Reyes 2–13|Sucesor de Elías con doble porción de su espíritu.|
iddo|Iddo|||m|Zacarías 1:1||
berequias|Berequías|iddo||m|Zacarías 1:1||
zacarias_profeta|Zacarías, el profeta|berequias||m|Zacarías 1:1|Profeta después del exilio.|
seraias|Seraías|||m|Esdras 7:1|Descendiente de Aarón (Esdras 7:1-5).|
esdras|Esdras|seraias||m|Esdras 7:1-6|Sacerdote y escriba «diestro en la ley de Moisés».|
hacalias|Hacalías|||m|Nehemías 1:1||Hachâlías
nehemias|Nehemías|hacalias||m|Nehemías 1:1|Reconstruyó los muros de Jerusalén.|
jair|Jair|||m|Ester 2:5|Benjamita.|
mardoqueo|Mardoqueo|jair||m|Ester 2:5-7|Crió a su prima Ester.|Mardochêo
abihail|Abihail|||m|Ester 2:15|Tío de Mardoqueo.|
ester|Ester|abihail||f|Ester 2:7, 15|Reina de Persia que salvó a su pueblo.|Hadasa; Esther
zacarias|Zacarías, padre de Juan|||m|Lucas 1:5-23|Sacerdote del grupo de Abías.|
elisabet|Elisabet|||f|Lucas 1:5-7|«De las hijas de Aarón»; pariente de María.|
juan_bautista|Juan el Bautista|zacarias|elisabet|m|Lucas 1:57-80; Juan 1|Preparó el camino del Señor.|Juan Bautista
zebedeo|Zebedeo|||m|Mateo 4:21|Pescador de Galilea.|
jacobo_zebedeo|Jacobo, hijo de Zebedeo|zebedeo||m|Mateo 4:21; Hechos 12:2|Apóstol (Santiago el Mayor).|Santiago
juan_apostol|Juan, el apóstol|zebedeo||m|Mateo 4:21; Juan 21:20-24|El discípulo amado; escribió el evangelio de Juan.|
jonas_pedro|Jonás (Juan), padre de Pedro|||m|Mateo 16:17; Juan 1:42||
pedro|Simón Pedro|jonas_pedro||m|Mateo 16:17-18; Juan 1:42|Apóstol; Jesús lo llamó Cefas (Piedra).|Cefas; Simón
andres|Andrés|jonas_pedro||m|Juan 1:40|Apóstol; llevó a su hermano a Jesús.|
alfeo|Alfeo|||m|Mateo 10:3||
jacobo_alfeo|Jacobo, hijo de Alfeo|alfeo||m|Mateo 10:3|Apóstol.|
herodes|Herodes el Grande|||m|Mateo 2|Rey de Judea cuando nació Jesús.|
arquelao|Arquelao|herodes||m|Mateo 2:22||
antipas|Herodes Antipas|herodes||m|Lucas 3:1; 23:7|Mandó decapitar a Juan el Bautista.|
felipe_tetrarca|Felipe el tetrarca|herodes||m|Lucas 3:1||
aristobulo|Aristóbulo|herodes||m|—|Hijo de Herodes el Grande (dato histórico, no bíblico).|
agripa1|Herodes Agripa I|aristobulo||m|Hechos 12|Mató a Jacobo y encarceló a Pedro. El parentesco viene de la historia (Flavio Josefo), no del texto bíblico.|
agripa2|Agripa II|agripa1||m|Hechos 25–26|Escuchó la defensa de Pablo. El parentesco viene de la historia (Flavio Josefo), no del texto bíblico.|Agripa
berenice|Berenice|agripa1||f|Hechos 25:13|El parentesco viene de la historia (Flavio Josefo), no del texto bíblico.|
drusila|Drusila|agripa1||f|Hechos 24:24|Esposa del gobernador Félix. El parentesco viene de la historia (Flavio Josefo), no del texto bíblico.|
eunice|Eunice|||f|2 Timoteo 1:5|Madre de Timoteo.|
loida|Loida|||f|2 Timoteo 1:5|Abuela de Timoteo.|
timoteo|Timoteo|||m|Hechos 16:1; 2 Timoteo 1:5|Hijo de una judía creyente (Eunice) y de padre griego; Pablo menciona también la fe de su abuela Loida.|
"""

# madre de Timoteo (sin padre con nombre en la Biblia)
EXTRA_MADRE = {"timoteo": "eunice"}
# cónyuges (para mostrarlos; la descendencia sale de padre y madre)
CONYUGES = [("adan","eva"),("lamec_cain","ada_lamec"),("lamec_cain","zila"),("abraham","sara"),("abraham","agar"),("abraham","cetura"),
 ("nacor","milca"),("isaac","rebeca"),("jacob","lea"),("jacob","raquel"),("jacob","bilha"),("jacob","zilpa"),("jose","asenat"),
 ("amram","jocabed"),("moises","sefora"),("aaron","elisabet_aaron"),("juda","tamar_juda"),("salmon","rahab"),("booz","rut"),
 ("mahlon","rut"),("elimelec","noemi"),("david","mical"),("david","ahinoam"),("david","abigail"),("david","maaca_david"),
 ("david","haguit"),("david","betsabe"),("salomon","naama"),("roboam","maaca"),("acab","jezabel"),("joram","atalia"),
 ("saul","ahinoam_saul"),("elcana","ana"),("jose_maria","maria"),("zacarias","elisabet")]
# hermanos sin padres con nombre en la lista (hijos de Sarvia)
NOTA_SARVIA = ["joab","abisai","asael"]

def slug(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")

gente = {}
for linea in DATOS.strip().splitlines():
    p = [x.strip() for x in linea.split("|")]
    p += [""] * (8 - len(p))
    i, n, pa, ma, sx, ref, nota, otros = p[:8]
    assert i not in gente, i
    gente[i] = {"id": i, "n": n, "p": pa or None, "m": ma or None, "s": sx, "ref": ref, "nota": nota,
                "otros": [o.strip() for o in otros.split(";") if o.strip()]}
for k, v in EXTRA_MADRE.items(): gente[k]["m"] = v
for k in NOTA_SARVIA: gente[k]["m"] = "sarvia"
for a, b in CONYUGES:
    assert a in gente and b in gente, (a, b)
    gente[a].setdefault("c", []).append(b); gente[b].setdefault("c", []).append(a)
for g in gente.values():
    for r in ("p", "m"):
        assert g[r] is None or g[r] in gente, (g["id"], r, g[r])
# sin ciclos
for g in gente.values():
    vistos, x = set(), g
    while x and x["p"]:
        assert x["id"] not in vistos, g["id"]; vistos.add(x["id"]); x = gente[x["p"]]
json.dump({"fuente": "Genealogías de Génesis, Éxodo, Rut, 1 Samuel–2 Reyes, 1 Crónicas, Mateo 1 y Lucas 1–3, entre otros.",
           "personas": list(gente.values())}, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(gente), "personas")
