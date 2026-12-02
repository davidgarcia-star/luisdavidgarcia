"""Vocabulario ampliado de palabras originales (se suma a claves.json).

Cada palabra se coloca encima de la palabra en español SOLO si ese número Strong está de verdad en el
manuscrito de ese versículo (Códice de Leningrado / Códice Sinaítico), y tantas veces como aparece allí.
La palabra original (o) se toma del diccionario de Strong (openscriptures/strongs, dominio público);
la pronunciación (tr) está escrita para lectores de habla hispana (j = sonido de la j española).

Formato de cada línea:  número | pronunciación | significado | formas en español (expresión regular)
En el griego la pronunciación se genera sola a partir de la palabra original (ver tr_griego).
"""
import unicodedata, re

HEBREO = r"""
430|Elohim|Dios; plural de majestad: el Dios único en toda su grandeza|Dios(?:es)?|dioses
410|El|Dios, el Poderoso|Dios|dioses
136|Adonai|Señor, mi Señor (título de Dios)|Señor
113|adón|señor, amo, dueño|señor(?:es)?|amos?
559|amar|decir, hablar, mandar|dij\w*|dic\w*|dir[áéií]\w*|dec\w*|dig[oa]\w*|respond\w*|diciendo
1696|dibber|hablar, declarar|habl\w*|dij\w*|dic\w*
1697|davar|palabra; asunto, cosa|palabras?|cosas?|asuntos?|negocios?|dichos?|hechos|causa
1121|ben|hijo, descendiente|hijos?|nietos?|años
1323|bat|hija|hijas?
1|av|padre, antepasado|padres?
517|em|madre|madres?
251|aj|hermano, pariente|hermanos?
269|ajot|hermana|hermanas?
376|ish|hombre, varón, esposo|hombres?|varón|varones|marido|cada uno|cada cual|alguno|ninguno
802|ishá|mujer, esposa|mujer(?:es)?|esposas?
120|adam|ser humano, hombre (del polvo de la tierra, adamá); Adán|hombres?|Adán|humanos?
4428|mélej|rey|rey(?:es)?
4427|malaj|reinar|rein[óaée]\w*|reinar\w*|reinado
4467|mamlajá|reino|reinos?
3678|kisé|trono|tronos?|sillas?
8269|sar|príncipe, jefe, capitán|príncipes?|capitán|capitanes|jefes?|gobernador\w*|mayoral\w*
5387|nasí|príncipe, jefe de tribu|príncipes?|jefes?|principales
5650|éved|siervo, servidor|siervos?|siervas?|criad[oa]s?|esclav\w*
5647|avad|servir, trabajar|serv\w*|sirv\w*|labr\w*|trabaj\w*
5656|avodá|servicio, trabajo, culto|servicios?|servidumbre|ministerio|labor\w*|trabajos?
3548|kohén|sacerdote|sacerdotes?
3881|leví|levita|levitas?|Leví
5030|naví|profeta: el que habla de parte de Dios|profetas?|profetisa
5012|nabá|profetizar|profetiz\w*|profeci\w*
5288|náar|joven, muchacho, criado|jóvenes|joven|mancebos?|muchach[oa]s?|niños?|criados?
2205|zakén|anciano|ancian[oa]s?|viej[oa]s?
1060|bejor|primogénito|primogénit[oa]s?
4940|mishpajá|familia, clan|familias?|linajes?
1755|dor|generación|generación|generaciones|edad(?:es)?
2233|zéra|simiente, descendencia|simientes?|descendencia|linaje|semillas?|sementera
5971|am|pueblo|pueblos?
1471|goy|nación (a menudo, las naciones paganas)|naciones|nación|gentes|gentiles
5712|edá|congregación, comunidad|congregación|compañía|junta
6951|kahal|asamblea, congregación|congregación|asamblea|multitud|reunión
1616|guer|extranjero que vive entre el pueblo|extranjer[oa]s?|peregrin[oa]s?|forasteros?
490|almaná|viuda|viudas?
3490|yatom|huérfano|huérfan[oa]s?
6041|aní|pobre, afligido, humilde|pobres?|afligid[oa]s?|humildes?|menesteros[oa]s?
34|evyón|necesitado, menesteroso|menesteros[oa]s?|pobres?|necesitados?
341|oyev|enemigo|enemig[oa]s?
6862|tsar|angustia; adversario|angustias?|adversari[oa]s?|tribulaci\w*|aflicci\w*
7453|réa|prójimo, compañero, amigo|prójimos?|compañer[oa]s?|amig[oa]s?|vecinos?
1167|báal|señor, dueño, marido|marido|dueños?|señor(?:es)?
1168|Báal|Baal: dios cananeo|Baal|baales
776|érets|tierra, país|tierras?|país(?:es)?
127|adamá|tierra, suelo|tierras?|suelo
6083|afar|polvo|polvo|cenizas?
8064|shamáyim|cielos|cielos?
3220|yam|mar; occidente|mar(?:es)?|occidente
4325|máyim|aguas|aguas?
5104|nahar|río|ríos?
5158|nájal|arroyo, torrente, valle|arroyos?|torrentes?|valles?
6010|émek|valle, llanura|valles?|llanuras?
2022|har|monte, montaña|montes?|montañas?
4057|midbar|desierto|desiertos?
7704|sadé|campo|campos?|campiñas?
5892|ir|ciudad|ciudad(?:es)?
2691|jatser|atrio; aldea|atrios?|aldeas?|patios?
1004|báyit|casa, familia, templo|casas?|templo
1964|hejal|templo, palacio|templos?|palacios?
168|óhel|tienda|tiendas?|tabernáculos?|cabañas?
4908|mishkán|tabernáculo, morada|tabernáculos?|moradas?|habitaci\w*
8179|sháar|puerta de la ciudad|puertas?|portal(?:es)?
6607|pétaj|entrada, puerta|entradas?|puertas?|umbral(?:es)?
2346|jomá|muro, muralla|muros?|murallas?
4725|makom|lugar|lugar(?:es)?
1870|dérej|camino; manera de vivir|caminos?
1366|gvul|término, frontera|términos?|fronteras?|límites?|confin\w*|territorios?
2351|juts|fuera; calle|fuera|calles?|plazas?
4196|mizbéaj|altar|altar(?:es)?
5930|olá|holocausto: ofrenda que sube entera en el fuego|holocaustos?
2077|zévaj|sacrificio|sacrificios?|víctimas?
2076|zavaj|sacrificar|sacrific\w*
4503|minjá|ofrenda, presente|ofrendas?|presentes?|dones?|tributo
7004|ketoret|incienso|incienso|perfumes?|sahumerio
6999|katar|quemar incienso|sahum\w*|quem[óaée]\w*|perfum\w*
727|arón|arca, cofre|arcas?|cofre
5982|amud|columna|columnas?
8081|shémen|aceite|aceites?|grosura|ungüentos?
4886|mashaj|ungir|ung\w*|unj\w*
7676|shabat|sábado: día de reposo|sábados?|reposo
2320|jódesh|mes; luna nueva|mes|meses|novilunios?|nuevas? lunas?
4150|moed|tiempo señalado; reunión|reunión|testimonio|solemnidad(?:es)?|fiestas? solemnes?|plazo
6944|kódesh|santidad, cosa santa|santidad|santuario|sant[oa]s?
6942|kadash|santificar, consagrar|santific\w*|consagr\w*|dedic\w*
2930|tamé|inmundo, contaminado|inmund\w*|contamin\w*|amancill\w*
8441|toevá|abominación|abominaci\w*|abominable\w*
6456|pésel|imagen tallada, ídolo|esculturas?|ídolos?|imágenes|imagen
457|elil|ídolo, cosa vana|ídolos?|vanidad(?:es)?
2706|jok|estatuto, decreto|estatutos?|fueros?|ordenanzas?|decretos?|leyes
2708|jukká|estatuto, ordenanza|estatutos?|ordenanzas?|ritos?|costumbres?
4687|mitsvá|mandamiento|mandamientos?|preceptos?|mandatos?
4941|mishpat|juicio, derecho|juicios?|derechos?|costumbres?
6680|tsavá|mandar, ordenar|mand[óaée]\w*|orden[óaée]\w*
8199|shafat|juzgar|juzg\w*|jueces|juez
6662|tsadik|justo|just[oa]s?
7563|rashá|impío, culpable|impí[oa]s?|culpables?|perversos?
3477|yashar|recto|rect[oa]s?|derech[oa]s?|rectitud|equidad
2398|jatá|pecar, errar el blanco|pec[aóeé]\w*|pecar\w*
6588|pesha|rebelión, transgresión|rebeli\w*|transgresi\w*|prevaricaci\w*|delitos?
5545|salaj|perdonar|perdon\w*
3722|kafar|expiar, cubrir el pecado|expi\w*|reconcili\w*|aplac\w*|propici\w*
1350|gaal|redimir, rescatar (como pariente)|redim\w*|redent\w*|vengador\w*|rescat\w*
3467|yashá|salvar, librar|salv\w*|socorr\w*|defend\w*
5337|natsal|librar, rescatar|libr[aóeé]\w*|librar\w*|escap\w*
7356|rajamim|misericordias, compasión entrañable|misericordias?|piedad(?:es)?|entrañas|compasi\w*
7355|rajam|compadecerse|compadec\w*|misericordi\w*|apiad\w*
2603|janan|tener misericordia, favorecer|apiád\w*|apiad\w*|misericordi\w*|piedad|compadec\w*
1293|berajá|bendición|bendici\w*
779|arar|maldecir|maldit\w*|maldec\w*|maldig\w*|maldij\w*
7045|kelalá|maldición|maldici\w*
6419|palal|orar, interceder|or[óaée]\w*|orar\w*|rog[óa]\w*|interced\w*
8605|tefilá|oración|oraci\w*|ruegos?|súplicas?
7812|shajá|postrarse, adorar|ador[aóeé]\w*|adorar\w*|postr\w*|inclin\w*|reverenci\w*
3034|yadá|alabar, dar gracias, confesar|alab\w*|confes\w*|celebr\w*|gracias
7891|shir|cantar|cant[aóeé]\w*|cantar\w*|cantores?|cantoras?
7892|shir|cántico, canción|cánticos?|canciones?|cantos?|canción
8057|simjá|alegría, gozo|alegrías?|gozo|regocijo|placer
8055|samaj|alegrarse|alegr\w*|goz\w*|regocij\w*
3374|yirá|temor (reverente)|temor|miedo
3372|yaré|temer, reverenciar|tem[eaíi]\w*|temor\w*|temed
982|batáj|confiar|confi\w*|confí\w*|segur\w*|esperanza
6960|kavá|esperar|esper\w*
539|amán|creer, ser fiel, firme|cre(?:e|en|es|yó|yeron|ído|ed|er|ía|ían|yendo|yere|áis)|fiel(?:es)?|firmes?|amén
157|ahav|amar|am(?:a|as|an|o|ó|é|e|en|es|ad|ar|aba|aban|abas|ado|ada|ados|adas|aste|aron|amos|aré|ará|arán|arás|aréis)|amor(?:es)?|amig[oa]s?
8130|sané|aborrecer, odiar|aborrec\w*|aborrezc\w*|odi\w*
2142|zajar|recordar|acord\w*|acuerd\w*|record\w*|memoria|mencion\w*
7911|shajaj|olvidar|olvid\w*
3045|yadá|conocer, saber (por experiencia)|conoc\w*|conozc\w*|sab(?:e|en|es|éis|emos|ed|er|ía|ían|ías|iendo|ido|rá|rán|ré|rás|réis)|sup\w*|sé|entend\w*|sab\w*
995|bin|entender, discernir|entend\w*|entiend\w*|consider\w*|discern\w*
998|biná|inteligencia, entendimiento|inteligencia|entendimiento|prudencia
8394|tevuná|entendimiento, prudencia|inteligencia|entendimiento|prudencia
1847|dáat|conocimiento|conocimiento|ciencia|saber
2451|jojmá|sabiduría|sabiduría
2450|jajam|sabio|sabi[oa]s?|entendid[oa]s?|hábil(?:es)?|perit[oa]s?
3684|kesil|necio, insensato|necios?|insensat[oa]s?|fatuos?
7200|raá|ver|vi|vio|vieron|viste|visteis|vimos|ver|ve|ves|ved|veo|vea|vean|veis|veía|veían|visto|vista|vistos|viendo|verá|veré|verán|verás|veréis|mir\w*|apareci\w*|aparec\w*|mostr\w*
5869|áyin|ojo; manantial|ojos?|fuentes?
241|ozen|oído, oreja|oídos?|orejas?
6310|pe|boca|bocas?|dicho|mandamiento
3956|lashón|lengua; idioma|lenguas?
8193|safá|labio; idioma; orilla|labios?|lenguaje|orillas?|riberas?|bordes?
6440|panim|rostro, presencia|rostros?|faz|presencia|delante|ante|faz
7218|rosh|cabeza; principal|cabezas?|cumbres?|principales?|jefes?|caudill\w*|principio
3027|yad|mano; poder|manos?|poder|mano
3709|kaf|palma de la mano; planta del pie|palmas?|plantas?|cucharas?
3225|yamín|mano derecha, diestra; sur|derecha|diestra|mediodía
2220|zeroa|brazo; poder|brazos?|espaldilla
7272|réguel|pie|pies?|pisadas?
1320|basar|carne; el ser humano frágil|carnes?|cuerpo
1818|dam|sangre|sangres?
6106|étsem|hueso; el mismo|huesos?|mismo|misma
7130|kérev|interior, en medio de|medio|entrañas|interior|dentro
8432|tavej|en medio|medio
639|af|nariz; ira (el rostro encendido)|ira|furor|enojo|narices|nariz
2534|jemá|ira ardiente; veneno|ira|furor|saña|ponzoña|veneno
6963|kol|voz, sonido|voz|voces|sonidos?|estruendo|truenos?
8034|shem|nombre; fama|nombres?
3117|yom|día|días?|hoy|tiempo|siempre
3915|láyil|noche|noches?
1242|bóker|mañana|mañanas?|madrugad\w*|alba
6153|érev|tarde|tardes?|anochec\w*|víspera
8141|shaná|año|años?
6256|et|tiempo, momento|tiempos?|sazón|hora
5769|olam|eternidad, siempre|siempre|perpetu\w*|etern[oa]s?|antigu[oa]s?|siglos?
8548|tamid|continuamente|continu\w*|siempre|perpetu\w*
216|or|luz|luz|luces|lumbre|luminar\w*|alumbr\w*
2822|jóshej|tinieblas, oscuridad|tinieblas?|oscuridad
8121|shémesh|sol|sol
3394|yaréaj|luna|luna
3556|kojav|estrella|estrellas?|luceros?
6051|anán|nube|nubes?
4306|matar|lluvia|lluvias?
784|esh|fuego|fuegos?|llamas?
68|éven|piedra|piedras?|pedernal
3701|késef|plata; dinero|plata|dinero
2091|zahav|oro|oro
5178|nejóshet|bronce, metal|metal(?:es)?|bronce|cobre|cadenas?|grillos?
1270|barzel|hierro|hierros?
6086|ets|árbol; madera|árbol(?:es)?|maderas?|leños?|maderos?|horca
6212|ésev|hierba|hierbas?|yerbas?
6529|perí|fruto|frutos?|fruta
1715|dagán|trigo, grano|trigo|grano
3899|léjem|pan, alimento|pan(?:es)?|comida
3196|yáyin|vino|vinos?
5175|najash|serpiente|serpientes?
3123|yoná|paloma|palomas?
738|arí|león|leones?|león|leona
6629|tson|ovejas, rebaño|ovejas?|rebaños?|manadas?
3532|kéves|cordero|corderos?
352|áyil|carnero|carneros?
1241|bakar|ganado vacuno, bueyes|vacas?|bueyes|buey|vacadas?|becerr\w*
6499|par|becerro, novillo|becerros?|novillos?|toros?
929|behemá|animal, bestia|bestias?|animal(?:es)?|ganados?|jumentos?
5483|sus|caballo|caballos?|yeguas?
7393|réjev|carro (de guerra)|carros?
2719|jérev|espada|espadas?|cuchillos?
4421|miljamá|guerra, batalla|guerras?|batallas?|pelea
6635|tsavá|ejército, hueste|ejércitos?|huestes?|milicias?
2428|jáyil|fuerza, valor, ejército|valientes?|valor|riquezas?|fuerzas?|virtuos[oa]s?|ejércitos?|gente de guerra
4264|majané|campamento|campamentos?|real(?:es)?
1368|guibor|valiente, poderoso|valientes?|poderos[oa]s?|gigantes?|valeros[oa]s?
2389|jazak|fuerte|fuertes?|esforzad[oa]s?
3581|kóaj|fuerza, poder|fuerzas?|potencia|vigor
899|béged|vestido, ropa|vestidos?|vestiduras?|ropas?
3627|kli|utensilio, vaso, arma|vasos?|vasijas?|utensilios?|alhajas?|armas?|instrumentos?|enseres
5612|séfer|libro, rollo, carta|libros?|cartas?|escrituras?
3789|katav|escribir|escri\w*
5608|safar|contar, relatar|cont[óa]\w*|contar\w*|cuent[ae]\w*|relat\w*|numer\w*
4557|mispar|número|números?|cuenta
505|élef|mil|mil|millares?
3967|meá|cien|cien|ciento|centenares?|centenas?
8147|shnáyim|dos|dos
7969|shalosh|tres|tres
702|arbá|cuatro|cuatro
2568|jamesh|cinco|cinco
8337|shesh|seis|seis
7651|shéva|siete|siete
8083|shmoné|ocho|ocho
6235|éser|diez|diez
6242|esrim|veinte|veinte
7970|shloshim|treinta|treinta
705|arbaim|cuarenta|cuarenta
2572|jamishim|cincuenta|cincuenta
259|ejad|uno, único|uno|una|un|primer[oa]?
7223|rishón|primero|primer[oa]?s?|principio
8145|shení|segundo|segund[oa]s?
7992|shlishí|tercero|tercer[oa]?s?
1419|gadol|grande|grandes?|gran|mayor(?:es)?
6996|katán|pequeño|pequeñ[oa]s?|menor(?:es)?|chic[oa]s?
7227|rav|mucho, grande|much[oa]s?|multitud|muchedumbre|grande
7230|rov|abundancia, multitud|multitud(?:es)?|abundancia|grandeza
3966|meod|mucho, en gran manera|mucho|muy|sobremanera|en gran manera|grandemente
4592|meat|poco|poc[oa]s?|poquito
2896|tov|bueno|buen[oa]?s?|bien|mejor(?:es)?
7451|ra|malo, mal|mal[oa]?s?|males|maldad(?:es)?
7489|raá|hacer mal, afligir|afligi\w*|dañ\w*|quebrant\w*|malign\w*
2319|jadash|nuevo|nuev[oa]s?
312|ajer|otro, extraño|otr[oa]s?|ajen[oa]s?|extrañ[oa]s?
6918|kadosh|santo|sant[oa]s?
6213|asá|hacer|hac\w*|hiz\w*|hech[oa]s?|har[áée]\w*|hag[oa]\w*|haz|hic\w*|obr[aó]\w*
935|bo|venir, entrar|vin\w*|ven[ií]\w*|ven|vendr\w*|veng[oa]\w*|entr\w*|lleg\w*|traj\w*|tra[eé]\w*|met[ií]\w*|venido
3318|yatsá|salir|sali\w*|salid\w*|saldr\w*|sale|salen|salgan?|salía\w*|sacó|sacaron|sacar\w*|saca|sacad\w*|saqué|sac\w*|libr\w*
5927|alá|subir|sub\w*|ascend\w*|ofrec\w*|holocausto
3381|yarad|descender|descend\w*|desciend\w*|baj[óaée]\w*|bajar\w*
7725|shuv|volver; convertirse, arrepentirse|volv\w*|vuelv\w*|vuelt[oa]s?|torn\w*|convert\w*|restitu\w*|devolv\w*|respond\w*
1980|halaj|andar, ir|and\w*|anduv\w*|camin\w*
3212|yalaj|ir, andar|and\w*|anduv\w*|camin\w*|id|ve|vete|voy|vamos|iré|irá|irán|fue|fueron|fuese|iba\w*|vaya\w*|ir
5674|avar|pasar, cruzar|pas[aéóe]\w*|pasar\w*|traspas\w*
5975|amad|estar en pie, detenerse|estuv\w*|en pie|par[óa]\w*|detuv\w*|permanec\w*|qued\w*|present\w*
6965|kum|levantarse, establecer|levant\w*|confirm\w*|establec\w*|alz\w*
3427|yashav|sentarse, habitar|habit\w*|morador\w*|morab\w*|sentad[oa]s?|sent[óo]|sentaron|asent\w*|mor[óa]\w*|qued[óa]\w*|sent[óa]se|asiento
7931|shajan|habitar, morar|habit\w*|reposar\w*
2583|janá|acampar|acamp\w*
5265|nasá|partir, ponerse en marcha|parti\w*|partió|move\w*|movi\w*|arranc\w*
5127|nus|huir|hu[yíi]\w*|huir|fug\w*
7291|radaf|perseguir|persigu\w*|persegu\w*|sigu\w*|alcanz\w*
5307|nafal|caer|cay\w*|cae\w*|caí\w*|postr\w*
5375|nasá|alzar, llevar|alz\w*|llev\w*|levant\w*|tom\w*|perdon\w*
3947|lakaj|tomar|tom\w*
3920|lajad|capturar, tomar|tom[óa]\w*|tomaron|prend\w*
5414|natán|dar, poner|dio|dieron|di|doy|da|dan|das|dad|dar|daré|dará|darán|darás|daremos|daba|dado|dada|dados|dadas|dé|des|den|diere|entreg\w*|pus\w*|pon\w*|puest[oa]s?
7760|sum|poner, colocar|pus\w*|pon\w*|puest[oa]s?|hiz\w*|ech\w*
7971|shalaj|enviar, extender|envi\w*|enví\w*|extend\w*
5186|natá|extender, inclinar|extend\w*|extiend\w*|inclin\w*|torc\w*
7993|shalaj|arrojar|ech\w*|arroj\w*|lanz\w*
622|asaf|reunir, recoger|junt\w*|recog\w*|reun\w*|congreg\w*
6908|kavats|juntar, reunir|junt\w*|reun\w*|recog\w*|congreg\w*
1129|baná|edificar|edific\w*|constru\w*|reedific\w*
3335|yatsar|formar (como el alfarero)|form\w*|alfarer[oa]s?
5193|natá|plantar|plant\w*
2232|zará|sembrar|sembr\w*|siembr\w*
4390|malé|llenar, cumplir|llen\w*|cumpl\w*|consagr\w*
3615|kalá|acabar, consumir|acab\w*|consum\w*|termin\w*|desfallec\w*
7999|shalam|pagar, completar|pag[óaeué]\w*|pagar\w*|restitu\w*|retribu\w*|recompens\w*
1431|gadal|engrandecer, crecer|engrandec\w*|crec\w*|creci\w*|magnific\w*
7235|ravá|multiplicarse|multiplic\w*|aument\w*
3254|yasaf|añadir, volver a hacer|añad\w*|aument\w*|acrecent\w*
7311|rum|exaltar, alzar|ensalz\w*|exalt\w*|enalt\w*|alt[oa]s?|altiv\w*
3513|kaved|honrar; ser pesado|honr\w*|glorific\w*|agrav\w*|endurec\w*
954|bosh|avergonzarse|avergonz\w*|vergüenza|confund\w*|confus[oa]s?
2388|jazak|ser fuerte, fortalecer|esfuerz\w*|esforz\w*|fortalec\w*|endurec\w*|fuertes?|ech\w* mano|tom\w*
3559|kun|establecer, preparar|confirm\w*|establec\w*|aparej\w*|prepar\w*|afirm\w*|firmes?
3201|yajol|poder|pud\w*|pod\w*|pued\w*
4672|matsá|hallar|hall\w*|encontr\w*|encuentr\w*
1245|bakash|buscar|busc\w*|busqu\w*|procur\w*
1875|darash|buscar, consultar|busc\w*|busqu\w*|consult\w*|requer\w*|inquir\w*
7592|shaal|preguntar, pedir|pregunt\w*|pidi\w*|pid[aoe]\w*|pedi\w*|pedir\w*|consult\w*|demand\w*
6030|aná|responder|respond\w*|respuestas?
5046|nagad|anunciar, declarar|declar\w*|anunci\w*|denunci\w*|manifest\w*|cont[óa]\w*|dij\w*|dar a saber|hac\w* saber
7121|kará|llamar, clamar, proclamar, leer|llam\w*|clam\w*|proclam\w*|pregon\w*|le(?:e|en|er|ía|yó|yeron|ído|ed)|nombr\w*|convoc\w*
8104|shamar|guardar, cuidar|guard\w*|observ\w*|cuid\w*
6485|pakad|visitar, pasar revista|visit\w*|empadron\w*|castig\w*|cont[óa]\w*|contad[oa]s?|pusiese|encomend\w*
2803|jashav|pensar, considerar|pens\w*|piens\w*|imagin\w*|estim\w*|consider\w*|atribu\w*
398|ajal|comer|come|comen|comes|comed|comer|comía|comían|comió|comieron|comido|comida|comiendo|comerá|comerán|comeré|comerás|comeréis|coma|coman|comas|comáis|comamos|consum\w*|devor\w*
8354|shatá|beber|beb\w*
7901|shajav|acostarse, dormir|dorm\w*|durm\w*|acost\w*|yac\w*
4191|mut|morir|morir\w*|moriré|morimos|moría\w*|muer\w*|muri\w*|mat[óaée]\w*|muert[oa]s?
4194|mávet|muerte|muertes?
2026|harag|matar|mat[óaéeá]\w*|matar\w*
5221|nakah|herir, golpear|hiri\w*|herid\w*|hiere\w*|herir\w*|heriré|herirá\w*|derrot\w*|mat[óa]\w*|hir\w*|batió|batieron
6912|kavar|sepultar|sepult\w*|enterr\w*
7585|sheol|Seol: el lugar de los muertos, el sepulcro|sepulcro|infierno|abismo|profundo
2421|jayá|vivir|viv\w*|resucit\w*
3205|yalad|dar a luz, engendrar|naci[óe]\w*|nacid\w*|nacer\w*|engendr\w*|pari\w*|dio a luz
3423|yarash|heredar, poseer|hered\w*|pose\w*|despoj\w*|arroj\w*
5159|najalá|heredad, herencia|heredad(?:es)?|herencias?|posesión
1540|galá|descubrir; ir al destierro|descubr\w*|revel\w*|transport\w*|cautiv\w*|desterr\w*
6|avad|perecer, destruir|perec\w*|perezc\w*|destru\w*|pierd\w*|perd\w*
7843|shajat|destruir, corromper|destru\w*|corromp\w*|corrupt\w*|dañ\w*|derrib\w*
5493|sur|apartarse, quitar|apart\w*|quit\w*|desvi\w*
5800|azav|dejar, abandonar|dej\w*|desampar\w*|abandon\w*
7604|shaar|quedar, sobrar|qued\w*|resto|remanente
3498|yatar|quedar, sobrar|qued\w*|sobr\w*
5437|savav|rodear, dar vuelta|rode\w*|alrededor|cerc[óa]\w*
5048|néged|delante, enfrente|delante|enfrente|frente
5060|nagá|tocar, alcanzar|toc\w*|toqu\w*|alcanz\w*
5066|nagash|acercarse|acerc\w*|lleg\w*|allega\w*
7126|karav|acercarse, ofrecer|acerc\w*|ofrec\w*|allega\w*
6437|paná|volverse, mirar|mir\w*|volv\w*|vuelv\w*
7665|shavar|quebrar, romper|quebr\w*|quiebr\w*|romp\w*|rot[oa]s?|despedaz\w*
6605|patáj|abrir|abr\w*|abiert[oa]s?|desat\w*|solt\w*
3680|kasá|cubrir|cubr\w*|cubi\w*|encubr\w*
3847|lavash|vestir|vist\w*|vest\w*|revest\w*
8313|saraf|quemar|quem\w*|abras\w*|incendi\w*
8210|shafaj|derramar|derram\w*|vert\w*|esparc\w*
1058|bajá|llorar|llor\w*|lament\w*
5162|najam|consolar; arrepentirse|consol\w*|consuel\w*|arrepent\w*|arrepient\w*|compadec\w*
3898|lajam|pelear|pele\w*|combat\w*
977|bajar|escoger|escog\w*|escoj\w*|eleg\w*|elig\w*
7650|shavá|jurar|jur\w*|juramentos?|conjur\w*
3772|karat|cortar; hacer un pacto|cort\w*|talar\w*|tal[óa]|extermin\w*|desarraig\w*|hiz\w* pacto|concert\w*
2490|jalal|profanar; comenzar|profan\w*|comenz\w*|comienz\w*
4399|melajá|obra, trabajo|obras?|trabajos?|faenas?|labor(?:es)?|oficios?
4639|maasé|obra, hechura|obras?|hechuras?
4758|mareé|apariencia, visión|aspectos?|apariencia|vista|visión|parecer|semejanza
2377|jazón|visión profética|visión|visiones|profecía|revelación
2472|jalom|sueño|sueños?
1116|bamá|lugar alto (de culto)|altos|alturas?|excelsos
7323|ruts|correr|corr[iíeé]\w*|corredor\w*|correos?|de la guardia
2677|jetsí|mitad|mitad|medio|media
6471|páam|vez; paso|vez|veces|pasos?
7458|raav|hambre|hambres?
5850|atará|corona|coronas?
520|amá|codo (medida)|codos?
7341|rójav|anchura|anchura|anch[oa]s?
6828|tsafón|norte|norte|aquilón|septentrión
5045|négueb|sur, el Négueb|mediodía|sur|austral
3671|kanaf|ala; borde|alas?|faldas?|bordes?|extremos?
7626|shévet|tribu; vara, cetro|tribus?|varas?|cetros?
4294|maté|vara; tribu|varas?|tribus?|báculo
3162|yájad|juntamente|juntamente|junt[oa]s?|a una
8267|shéker|mentira, engaño|mentir\w*|mient\w*|fals[oa]s?|falsedad(?:es)?|engaños?
3190|yatav|ir bien, hacer bien|enmend\w*|agrad\w*
3068|Yahweh|el Nombre propio de Dios (יהוה, YHWH), ligado al verbo hayá, «ser»: «Yo soy el que soy» (Éxodo 3:14)|YHWH
3478|Israel|«el que lucha con Dios»; nombre dado a Jacob y a su pueblo|Israel|israelitas?
3063|Yehudá|Judá: «alabanza»|Judá|judíos?
3389|Yerushaláyim|Jerusalén; su nombre se explica tradicionalmente como «ciudad de paz» (shalom)|Jerusalén|Jerusalem
6726|Tsiyón|Sion: el monte de Jerusalén|Sion|Sión
4714|Mitsráyim|Egipto|Egipto|egipci[oa]s?
894|Bavel|Babilonia (Babel)|Babilonia|Babel
804|Ashur|Asiria|Asiria|asirios?
758|Aram|Siria (Aram), Mesopotamia|Siria|sirios?|Mesopotamia
6430|Pelishtí|filisteo|filisteos?|Filistea
4124|Moav|Moab|Moab|moabitas?
5983|Amón|Amón, amonitas|Amón|Ammón|amonitas?|ammonitas?
123|Edom|Edom: «rojo»; los descendientes de Esaú|Edom|edomitas?|Idumea
3667|Kenáan|Canaán|Canaán|cananeos?
8111|Shomrón|Samaria|Samaria
1008|Bet-El|Betel: «casa de Dios»|Bet-el|Betel|Bethel|Beth-el
1035|Bet-Léjem|Belén: «casa del pan»|Belén|Beth-lehem|Bethlehem
2275|Jevrón|Hebrón|Hebrón
3405|Yerijó|Jericó|Jericó
5514|Sinai|Sinaí|Sinaí
2722|Jorev|Horeb, el monte de Dios|Horeb
3383|Yardén|Jordán: «el que desciende»|Jordán
1568|Guilad|Galaad|Galaad
3844|Levanón|Líbano: «blanco»|Líbano
6865|Tsor|Tiro: «roca»|Tiro
6721|Tsidón|Sidón|Sidón
1834|Dammések|Damasco|Damasco
5210|Nineve|Nínive|Nínive
6539|Parás|Persia|Persia|persas?
5731|Éden|Edén: «delicia»|Edén
5467|Sedom|Sodoma|Sodoma
6017|Amorá|Gomorra|Gomorra
4872|Moshé|Moisés: «sacado (de las aguas)»|Moisés
175|Aharón|Aarón|Aarón
3091|Yehoshúa|Josué: «Yahweh salva»|Josué
1732|David|David: «amado»|David
8010|Shlomó|Salomón: «pacífico»|Salomón
7586|Shaul|Saúl: «pedido»|Saúl
8050|Shmuel|Samuel: «oído por Dios»|Samuel
85|Avraham|Abraham: «padre de multitudes»|Abraham|Abram
8283|Sará|Sara: «princesa»|Sara|Sarai
3327|Yitsjak|Isaac: «él reirá»|Isaac
7259|Rivká|Rebeca|Rebeca
3290|Yaakov|Jacob: «el que toma el talón»|Jacob
7354|Rajel|Raquel: «oveja»|Raquel|Rachêl
3812|Leá|Lea|Lea
6215|Esav|Esaú|Esaú|Edom
3130|Yosef|José: «él añadirá»|José
7205|Reuvén|Rubén: «ved, un hijo»|Rubén
8095|Shimón|Simeón: «el que oye»|Simeón
3878|Leví|Leví: «unido»|Leví
1835|Dan|Dan: «juez»|Dan
5321|Naftalí|Neftalí|Neftalí|Nephtalí|Nephtalim
1410|Gad|Gad: «buena fortuna»|Gad
836|Asher|Aser: «dichoso»|Aser
3485|Yisasjar|Isacar|Isacar|Issachâr
2074|Zevulún|Zabulón|Zabulón
1144|Binyamín|Benjamín: «hijo de la mano derecha»|Benjamín
669|Efráyim|Efraín: «doblemente fructífero»|Efraín|Ephraim
4519|Menashé|Manasés: «el que hace olvidar»|Manasés
3612|Kalev|Caleb|Caleb
4813|Miryam|María (Miriam)|María
6547|Paró|Faraón: título de los reyes de Egipto|Faraón
5146|Nóaj|Noé: «reposo»|Noé
8035|Shem|Sem: «nombre»|Sem
2526|Jam|Cam|Cam
3315|Yéfet|Jafet|Jafet|Japhet
3876|Lot|Lot|Lot
3458|Yishmael|Ismael: «Dios oye»|Ismael
2332|Javá|Eva: «viviente»|Eva
7014|Káyin|Caín|Caín
1893|Hével|Abel: «soplo»|Abel
2585|Janoj|Enoc: «dedicado»|Enoc|Enoch
1439|Guidón|Gedeón|Gedeón
8123|Shimshón|Sansón: «como el sol»|Sansón|Samsón
1683|Devorá|Débora: «abeja»|Débora
2584|Janá|Ana: «gracia»|Ana
5941|Elí|Elí|Elí|Eli
1555|Golyat|Goliat|Goliat|Goliath
3083|Yehonatán|Jonatán: «Yahweh ha dado»|Jonatán|Jonathán
5416|Natán|Natán: «él dio»|Natán|Nathán
1339|Bat-Sheva|Betsabé|Betsabé|Bath-sheba
256|Ajav|Acab|Acab|Achâb
348|Izével|Jezabel|Jezabel
452|Eliyahu|Elías: «mi Dios es Yahweh»|Elías
477|Elishá|Eliseo: «Dios salva»|Eliseo
2396|Jizkiyá|Ezequías: «Yahweh fortalece»|Ezequías|Ezechîas
3470|Yeshayahu|Isaías: «Yahweh salva»|Isaías
3414|Yirmeyahu|Jeremías: «Yahweh levanta»|Jeremías
3168|Yejezkel|Ezequiel: «Dios fortalece»|Ezequiel
1840|Daniel|Daniel: «Dios es mi juez»|Daniel
3124|Yoná|Jonás: «paloma»|Jonás
347|Iyov|Job|Job
7327|Rut|Rut: «amiga»|Rut|Ruth
1162|Bóaz|Booz|Booz
635|Ester|Ester: «estrella»|Ester|Esther
4782|Mordejai|Mardoqueo|Mardoqueo|Mardochêo
5166|Nejemyá|Nehemías: «Yahweh consuela»|Nehemías
5830|Ezrá|Esdras: «ayuda»|Esdras
3566|Kóresh|Ciro|Ciro
5019|Nevujadnetsar|Nabucodonosor|Nabucodonosor
3097|Yoav|Joab|Joab
53|Avshalom|Absalón: «padre de paz»|Absalón|Absalom|Absalóm
3379|Yarovam|Jeroboam|Jeroboam
"""

ARAMEO = r"""
426|Elah|Dios (en arameo)|Dios(?:es)?|dioses
4430|mélej|rey (en arameo)|rey(?:es)?
4437|maljú|reino|reinos?
560|amar|decir|dij\w*|dic\w*|dec\w*|dig[oa]\w*
3046|yedá|saber, conocer|sab\w*|sup\w*|conoc\w*|declar\w*
8065|shemayín|cielos|cielos?
772|ará|tierra|tierras?
1005|bayit|casa|casas?|templo
6591|peshar|interpretación|interpretaci\w*|declaraci\w*
2493|jelem|sueño|sueños?
2370|jazá|ver (en visión)|vi|vio|vieron|viste|visto|veía|mir\w*
6032|aná|responder|respond\w*
5648|avad|hacer|hac\w*|hiz\w*|hech[oa]s?|har[áée]\w*
3052|yehav|dar|dio|dieron|dado|dada|da|dar|daré|entreg\w*
606|enash|ser humano, hombre|hombres?|humanos?
1400|guevar|hombre, varón|varones|varón|hombres?
6755|tsélem|imagen, estatua|imágenes|imagen|estatuas?
5135|nur|fuego|fuego
1722|dehav|oro|oro
6523|parzel|hierro|hierro
2423|jeivá|bestia|bestias?|animal(?:es)?
5943|Ilai|el Altísimo|Altísimo|altísimo
5957|alam|eternidad, siempre|siempre|eterno|siglos?
1882|dat|decreto, ley|decretos?|leyes|ley
2445|jakim|sabio|sabios?
1841|Daniel|Daniel: «Dios es mi juez»|Daniel
5020|Nevujadnetsar|Nabucodonosor|Nabucodonosor
3390|Yerushlem|Jerusalén|Jerusalén
895|Bavel|Babilonia|Babilonia
"""

GRIEGO = r"""
3004|decir|diciendo|respond\w*|dij\w*|dic\w*|dec\w*|dig[oa]\w*|dir[áée]\w*
5346|decir, afirmar|dij\w*|dic\w*
2980|hablar|habl\w*
2424|Jesús: forma griega del hebreo Yeshúa, «Yahweh salva»|Jesús
2192|tener|tien[ee]\w*|tienes|tenía\w*|tener|tenemos|tenéis|tuv\w*|tendr\w*|teng[oa]\w*
1096|llegar a ser, suceder|hech[oa]s?|aconteci\w*|sucedi\w*
2064|venir, ir|vin\w*|ven[ií]\w*|ven|vengo|viene\w*|vendr\w*|veng[oa]\w*|lleg\w*
3708|ver|vi|vio|vieron|viste|visteis|vimos|ver|veo|vea|vean|veréis|verás|verán|veré|verá|visto|vista|viendo|aparec\w*
1492|ver, saber|sab\w*|sup\w*|vi|vio|vieron|visto|viendo|conoc\w*
991|mirar, ver|mir\w*|ve|ven|ves|ved|veo|veía\w*|viendo|guardaos|guardad
2334|contemplar|vieron|vio|viendo|veían|veía|ven|veis|mir\w*|contempl\w*
444|ser humano, hombre|hombres?|humanos?
435|varón, esposo|varón|varones|maridos?|marido|hombres?
1135|mujer, esposa|mujer(?:es)?|esposas?
3962|padre|padres?|Padre
3384|madre|madres?
5207|hijo|hij[oa]s?|Hijo
5043|hijo, niño|hij[oa]s?|hijitos|niños?
3813|niño pequeño|niños?|niña|hijitos|muchach\w*
80|hermano|herman[oa]s?
4160|hacer|hac\w*|hiz\w*|hech[oa]s?|har[áée]\w*|hag[oa]\w*|haz
191|oír, escuchar|o[íi]\w*|oy\w*|oig\w*|escuch\w*
2250|día|días?|hoy
3571|noche|noches?
5610|hora|horas?
2540|tiempo oportuno|tiempos?|sazón|ocasión|oportunidad
5550|tiempo (que transcurre)|tiempos?
165|siglo, era, eternidad|siglos?|eternidad|siempre|edades
166|eterno|etern[oa]s?|perpetu\w*
2094|año|años?
1325|dar|dio|dieron|di|doy|da|dan|das|dad|dar|daré|dará|darán|daremos|daba|dado|dada|dados|dadas|dé|des|den|diere|entreg\w*
591|devolver, pagar|pag\w*|devolv\w*|recompens\w*|retribu\w*|rend\w*
3860|entregar|entreg\w*|traicion\w*
4183|mucho|much[oa]s?|grandes?|gran
3173|grande|grandes?|gran|mayor(?:es)?
3398|pequeño|pequeñ[oa]s?|poco|menor(?:es)?
1520|uno|uno|una
1417|dos|dos
5140|tres|tres
4002|cinco|cinco
2033|siete|siete
1427|doce|doce
4413|primero|primer[oa]?s?|principales
5154|tercero|tercer[oa]?s?
2078|último|postrer[oa]?s?|últim[oa]s?|postrimer\w*
3772|cielo|cielos?
1093|tierra|tierras?|país
2281|mar|mar(?:es)?
5204|agua|aguas?
4442|fuego|fuego
5457|luz|luz|luces|lumbre
2246|sol|sol
3735|monte|montes?|montañas?
2048|desierto, lugar desolado|desiertos?|desolad[oa]s?|desamparad[oa]s?
68|campo|campos?|heredad(?:es)?|granjas?
3598|camino|caminos?
5117|lugar|lugar(?:es)?
4172|ciudad|ciudad(?:es)?
3624|casa, familia|casas?|familia
3614|casa|casas?|familia
2374|puerta|puertas?
2411|templo (todo el recinto)|templo
3485|santuario (el templo mismo)|templos?|santuario
4864|sinagoga|sinagogas?|congregación
5438|cárcel; vigilia|cárcel(?:es)?|guardias?|vela|prisión
4143|barca, nave|barcos?|barcas?|naves?|navíos?
3101|discípulo|discípul[oa]s?
3793|multitud|multitud(?:es)?|gentíos?|compañía|gente
2992|pueblo|pueblos?
1484|nación, gentiles|gentiles?|naciones|nación|gentes
2453|judío|judí[oa]s?
5330|fariseo|fariseos?
1122|escriba|escribas?
749|sumo sacerdote|sumos? sacerdotes?|pontífices?|príncipes? de los sacerdotes
4245|anciano|ancian[oa]s?|presbíter[oa]s?
4396|profeta|profetas?
935|rey|rey(?:es)?
758|príncipe, gobernante|príncipes?|gobernantes?|magistrad[oa]s?|principales?
1401|siervo, esclavo|siervos?|siervas?|esclav\w*
1320|maestro|Maestro|maestros?|doctor(?:es)?
3144|testigo|testigos?|mártir(?:es)?
268|pecador|pecador(?:es|a)?
4434|pobre|pobres?|mendig\w*
5185|ciego|ciegos?
3498|muerto|muert[oa]s?
1140|demonio|demonios?
1228|diablo: el acusador|diablo|calumniador\w*
4567|Satanás: el adversario|Satanás
2342|bestia, fiera|bestias?|fieras?|víbora
4263|oveja|ovejas?|rebaño
2588|corazón|corazón|corazones
4983|cuerpo|cuerpos?
129|sangre|sangre
3788|ojo|ojos?
3775|oído|oídos?|orejas?
4750|boca|bocas?|filo
1100|lengua|lenguas?
2776|cabeza|cabezas?|cabecera
5495|mano|manos?
4228|pie|pies?|estrado
3196|miembro|miembros?
4383|rostro|rostros?|faz|presencia|apariencia
5456|voz, sonido|voz|voces|sonidos?|ruido
3686|nombre|nombres?
4487|palabra dicha|palabras?|dichos?
2041|obra|obras?
740|pan|pan(?:es)?
3631|vino|vinos?
2590|fruto|frutos?
4690|simiente, descendencia|simientes?|descendencia|linaje|semillas?
3037|piedra|piedras?
2440|manto, vestido|vestidos?|ropas?|mantos?|capa|vestiduras?
4716|cruz|cruz
4521|sábado|sábados?|semana
2362|trono|tronos?|sillas?
1074|generación|generaci\w*|edades?|linaje
746|principio|principio|principados?|comienzo
5056|fin, cumplimiento|fin(?:es)?|final|cumplimiento
2288|muerte|muertes?
1391|gloria|gloria
1411|poder, milagro|poder(?:es)?|potencias?|virtud(?:es)?|maravillas|milagros|fuerza
1785|mandamiento|mandamientos?|mandatos?
2307|voluntad|voluntad
1860|promesa|promes\w*
3141|testimonio|testimonios?
1124|escritura|Escrituras?|escrituras?
3850|parábola|parábolas?
4678|sabiduría|sabiduría
5479|gozo|gozo|alegrías?
5401|temor|temor|miedo
3709|ira|ira|enojo
2347|tribulación, aflicción|tribulaci\w*|aflicci\w*|angustias?
1939|deseo|deseos?|concupiscencias?|codicias?
2920|juicio|juicios?|condenación
4335|oración|oraci\w*
1248|servicio, ministerio|ministerios?|servicio|socorro|suministr\w*
4061|circuncisión|circuncisi\w*|circuncid\w*
5092|honra, precio|honra|honor|precios?|valor|estima
2570|bueno, hermoso|buen[oa]?s?|hermos[oa]s?|bien
18|bueno|buen[oa]?s?|bien(?:es)?
4190|malo, maligno|mal[oa]s?|malign\w*|perver\w*
2556|malo|mal[oa]?s?|males
1342|justo|just[oa]s?
4103|fiel, creyente|fiel(?:es)?|creyentes?
27|amado|amad[oa]s?
514|digno|dign[oa]s?
3107|bienaventurado, dichoso|bienaventurad[oa]s?|dichos[oa]s?
2537|nuevo|nuev[oa]s?
3441|solo, único|sol[oa]s?|únic[oa]s?|solamente
1188|derecho, diestra|derecha|diestra
281|amén: «así es, verdaderamente»|amén|De cierto|de cierto
3759|¡ay!|Ay|ay
3842|siempre|siempre
4594|hoy|hoy
1854|fuera|fuera|afuera
1799|delante de|delante|presencia
2983|recibir, tomar|recib\w*|tom\w*
3880|recibir, tomar consigo|tom\w*|recib\w*
1209|recibir, aceptar|recib\w*|acept\w*
611|responder|respond\w*
1831|salir|sali\w*|salid\w*|saldr\w*|sale|salen|salga\w*
1607|salir, proceder|sali\w*|sale|salen|salía\w*|proced\w*
1525|entrar|entr\w*
4198|ir, caminar|id|ve|vete|idos|vayan?|voy|vamos|va|van|iba\w*|ir|iré|irá\w*|fue|fueron|camin\w*|parti\w*
565|irse|fue|fueron|fuese|vete|id|ir|iré|fui|apart\w*
4334|acercarse|lleg\w*|acerc\w*|vin\w*
3854|llegar, presentarse|vin\w*|lleg\w*
1448|acercarse|acerc\w*|lleg\w*
305|subir|sub\w*|ascend\w*
2597|descender|descend\w*|desciend\w*|baj\w*
4043|andar, vivir|and\w*|anduv\w*|camin\w*
1330|pasar, recorrer|pas\w*|atraves\w*|recorr\w*
190|seguir|sigu\w*|segu\w*
1377|perseguir; seguir|persigu\w*|persegu\w*|sigu\w*|prosig\w*
1994|volver, convertirse|volv\w*|vuelv\w*|convert\w*|convier\w*
2476|estar en pie, poner|estuv\w*|en pie|par[óa]\w*|firmes?|estad
450|levantarse, resucitar|levant\w*|resucit\w*
1453|levantar, resucitar|levant\w*|resucit\w*|despert\w*
2521|estar sentado|sent\w*|asent\w*
2523|sentarse|sent\w*|asent\w*
3306|permanecer|permanec\w*|permanez\w*|qued\w*|mora|moraba\w*|mor[óa]|morad
2730|habitar|habit\w*|morad\w*|moradores
4098|caer|cay\w*|cae\w*|caí\w*|postr\w*
142|quitar, alzar|quit\w*|alz\w*|llev\w*|levant\w*
906|echar, arrojar|ech\w*|arroj\w*|lanz\w*
1544|echar fuera|ech\w*|lanz\w*
5087|poner|pus\w*|pon\w*|puest[oa]s?
71|llevar, conducir|llev\w*|traj\w*|traed|traer\w*|conduc\w*
5342|traer, llevar|traj\w*|tra[eé]\w*|llev\w*|traíd\w*
4374|ofrecer, traer|ofrec\w*|traj\w*|present\w*
649|enviar (con una misión)|envi\w*|enví\w*
3992|enviar|envi\w*|enví\w*
630|soltar, despedir|despid\w*|despedi\w*|solt\w*|suelt\w*|repudi\w*
863|dejar, perdonar|perdon\w*|dej\w*|abandon\w*
3089|desatar, destruir|desat\w*|destru\w*|deshac\w*|quebrant\w*|abrog\w*
1210|atar|at[óaée]\w*|atar\w*|atad[oa]s?|presos?|ligad\w*|ligar\w*
2902|tomar, retener|tom[óa]\w*|reten\w*|retuv\w*|prend\w*|asid[oa]s?
622|perder, destruir|perd\w*|pierd\w*|perec\w*|perezc\w*|destru\w*
599|morir|mur\w*|muer\w*|morir\w*|morimos
2198|vivir|viv\w*
2068|comer|come|comen|comer|comes|coméis|comía|comían|comiendo|comed|coma|coman
5315|comer|come|comen|comer|comió|comieron|comido|comamos|coma|coman|comas|comed|comí\w*
4095|beber|beb\w*
2564|llamar|llam\w*|convid\w*
5455|llamar en voz alta|llam\w*|cant[óa]\w*|clam\w*|voces
2896|clamar, gritar|clam\w*|grit\w*|voces
3870|rogar, consolar, exhortar|rog\w*|rueg\w*|exhort\w*|consol\w*|consuel\w*
2065|preguntar, rogar|rog\w*|rueg\w*|pregunt\w*
1905|preguntar|pregunt\w*|interrog\w*
154|pedir|pidi\w*|pid[aoe]\w*|pedi\w*|pedir\w*|demand\w*
2212|buscar|busc\w*|busqu\w*|procur\w*
2147|hallar|hall\w*|encontr\w*
1097|conocer|conoc\w*|conozc\w*|sab\w*|entend\w*
1921|reconocer, conocer bien|conoc\w*|reconoc\w*
1321|enseñar|enseñ\w*
2784|proclamar, predicar|predic\w*|pregon\w*
2097|anunciar la buena noticia|evangeliz\w*|anunci\w*|buenas nuevas
3140|dar testimonio|testific\w*|testimoni\w*
1125|escribir|escri\w*
2309|querer|quier\w*|quis\w*|quer\w*|querr\w*
1410|poder|pued\w*|pod\w*|pud\w*
5399|temer|tem[eaíi]\w*|miedo|atemoriz\w*|espant\w*
4336|orar|or[óaée]\w*|orar\w*|orad
4352|adorar, postrarse|ador[aóeé]\w*|adorar\w*|postr\w*
2127|bendecir, hablar bien|bendij\w*|bendic\w*|bendec\w*|bendit[oa]s?
2168|dar gracias|gracias|agradec\w*
2744|gloriarse|glori\w*|jact\w*
5463|alegrarse; ¡salve!|goz\w*|alegr\w*|regocij\w*|salve
2799|llorar|llor\w*
2296|maravillarse|maravill\w*|asombr\w*|admir\w*
3958|padecer|padec\w*|padezc\w*|sufr\w*
264|pecar|pec[aóeé]\w*|pecar\w*
1653|tener misericordia|misericordi\w*|compadec\w*|apiad\w*
2919|juzgar|juzg\w*|conden\w*|determin\w*
1344|justificar, declarar justo|justific\w*
5083|guardar|guard\w*|observ\w*|reserv\w*
4137|cumplir, llenar|cumpl\w*|llen\w*|complet\w*
2323|sanar|san[óaée]\w*|sanar\w*|cur\w*
4717|crucificar|crucific\w*
1080|engendrar, nacer|engendr\w*|naci[óe]\w*|nacid[oa]s?|nacer|nace
2090|preparar|prepar\w*|aparej\w*
4863|reunir|junt\w*|reun\w*|congreg\w*|recog\w*
455|abrir|abr\w*|abiert[oa]s?
680|tocar|toc\w*|toqu\w*
782|saludar|salud\w*|abraz\w*
3618|edificar|edific\w*|constru\w*
4105|engañar, extraviar|engañ\w*|err\w*|extravi\w*|descarri\w*
5293|someterse|sujet\w*|someti\w*|somet\w*
3049|contar, considerar|contad[oa]s?|imput\w*|atribu\w*|consider\w*|estim\w*
5319|manifestar|manifest\w*|apareci\w*
2038|trabajar, obrar|obr\w*|trabaj\w*
3972|Pablo: «pequeño»|Pablo
4074|Pedro: «piedra»|Pedro
4613|Simón|Simón
2491|Juan: del hebreo Yojanán, «Yahweh es misericordioso»|Juan
2385|Jacobo (Santiago): del hebreo Yaakov|Jacobo|Santiago
5376|Felipe|Felipe
2455|Judas (Judá)|Judas|Judá
2501|José|José
3137|María: del hebreo Miryam|María
11|Abraham|Abraham
1138|David|David
3475|Moisés|Moisés
2474|Israel|Israel
2264|Herodes|Herodes
4091|Pilato|Pilato
2414|Jerusalén|Jerusalén
2419|Jerusalén|Jerusalén
1056|Galilea|Galilea
2449|Judea|Judea
"""

def _leer(txt, campos):
    out = []
    for linea in txt.strip().splitlines():
        p = linea.split("|")
        out.append(p[:campos] + ["|".join(p[campos:])])
    return out

# ---------- Pronunciación del griego (para lectores de habla hispana) ----------
_G = {"α":"a","β":"b","γ":"g","δ":"d","ε":"e","ζ":"z","η":"e","θ":"th","ι":"i","κ":"k","λ":"l","μ":"m","ν":"n",
      "ξ":"x","ο":"o","π":"p","ρ":"r","σ":"s","ς":"s","τ":"t","υ":"y","φ":"f","χ":"j","ψ":"ps","ω":"o"}
_TILDE = {"a":"á","e":"é","i":"í","o":"ó","u":"ú","y":"ý"}
def tr_griego(lema):
    letras = []  # (letra base, tiene acento, aspiración, diéresis)
    for ch in unicodedata.normalize("NFD", lema):
        if unicodedata.combining(ch):
            if not letras: continue
            b = letras[-1]
            if ch in "́̀͂": b[1] = True
            elif ch == "̔": b[2] = True
            elif ch == "̈": b[3] = True
        else:
            letras.append([ch, False, False, False])
    mayus = bool(letras) and letras[0][0].isupper()
    out, i, h = [], 0, any(x[2] for x in letras[:2] if x[0].lower() != "ρ")
    while i < len(letras):
        c, ac = letras[i][0].lower(), letras[i][1]
        sig = letras[i+1] if i+1 < len(letras) else None
        s = sig[0].lower() if sig else ""
        if c in "αεηο" and s and s in "υι" and not sig[3]:  # diptongo: el acento se escribe en la 1.ª vocal
            v = _G[c]
            if c == "ο" and s == "υ": v = "u"; out.append(_TILDE["u"] if (ac or sig[1]) else "u"); i += 2; continue
            seg = (_TILDE[v] if (ac or sig[1]) else v) + ("u" if s == "υ" else "i")
            out.append(seg); i += 2; continue
        if c == "γ" and s and s in "γκξχ": out.append("n"); i += 1; continue
        v = _G.get(c, c)
        if ac and v in _TILDE: v = _TILDE[v]
        out.append(v); i += 1
    t = ("h" if h else "") + "".join(out)
    return t[0].upper() + t[1:] if mayus else t

# categorías para el diccionario
DIOS = {"h":{"430","410","136","3068"},"a":{"426","5943"},"g":set()}
LUGARES = {"h":{"3389","6726","4714","894","804","758","4124","5983","123","3667","8111","1008","1035","2275","3405","5514","2722",
                "3383","1568","3844","6865","6721","1834","5210","6539","5731","5467","6017"},
           "a":{"3390","895"},"g":{"2414","2419","1056","2449"}}
PUEBLOS = {"h":{"3478","3063","6430","3881","1471","5971"},"a":set(),"g":{"2474","2453","5330","1484","2992"}}
PERSONAS_DESDE = "4872"   # en HEBREO, desde Moisés todo son personas
PERSONAS_G = {"2424","3972","4074","4613","2491","2385","5376","2455","2501","3137","11","1138","3475","2264","4091","4567"}
def categoria(t, n, en_personas=False):
    if n in DIOS[t]: return "dios"
    if n in LUGARES[t]: return "lugar"
    if n in PUEBLOS[t]: return "pueblo"
    if (t == "g" and n in PERSONAS_G) or en_personas or (t == "a" and n in {"1841","5020"}): return "persona"
    return "palabra"

def entradas(H, G):
    """H, G: diccionarios de Strong (openscriptures). Devuelve (hebreo, arameo, griego) listos para claves."""
    heb, ara, gri = {}, {}, {}
    pers = False
    for n, tr, s, rx in _leer(HEBREO, 3):
        if n == PERSONAS_DESDE: pers = True
        d = H.get("H" + n)
        if d: heb[n] = {"o": d["lemma"], "tr": tr, "s": s, "re": rx, "c": categoria("h", n, pers)}
    for n, tr, s, rx in _leer(ARAMEO, 3):
        d = H.get("H" + n)
        if d: ara["a" + n] = {"o": d["lemma"], "tr": tr, "s": s, "re": rx, "l": "aram.", "c": categoria("a", n)}
    for n, s, rx in _leer(GRIEGO, 2):
        d = G.get("G" + n)
        if d: gri[d["lemma"]] = {"o": d["lemma"], "tr": tr_griego(d["lemma"]), "s": s, "re": rx, "n": int(n), "c": categoria("g", n)}
    return heb, ara, gri

if __name__ == "__main__":
    for w in ["λόγος","πνεῦμα","ψυχή","χάρις","εἰρήνη","ἁμαρτία","εὐαγγέλιον","Χριστός","Ἰησοῦς","ἀκούω","εὑρίσκω","υἱός","ἄγγελος","οὐρανός","Ἱεροσόλυμα","ῥῆμα"]:
        print(w, tr_griego(w))
