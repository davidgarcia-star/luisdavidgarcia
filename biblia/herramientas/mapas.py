#!/usr/bin/env python3
"""Genera datos/mapas.json: mapas bíblicos comparados (tierras bíblicas ↔ hoy).

Costas y fronteras: Natural Earth (dominio público) vía github.com/datasets/geo-countries (data/countries.geojson).
Uso:  python3 mapas.py ../datos/mapas.json   (con geo-countries/ clonado junto a este archivo)
Las coordenadas de los lugares son las de los sitios arqueológicos o la ubicación tradicional cuando el sitio es incierto
(se indica en la nota).
"""
import json, math, sys, os
F = os.path.dirname(os.path.abspath(__file__))

# nombres de países en español (los que pueden salir en los mapas)
ES = {"Israel":"Israel","Palestine":"Palestina","Jordan":"Jordania","Lebanon":"Líbano","Syria":"Siria","Egypt":"Egipto",
 "Iraq":"Irak","Iran":"Irán","Turkey":"Turquía","Saudi Arabia":"Arabia Saudita","Kuwait":"Kuwait","Cyprus":"Chipre",
 "Northern Cyprus":"Chipre","Libya":"Libia","Sudan":"Sudán","Greece":"Grecia","Italy":"Italia","Malta":"Malta","Albania":"Albania",
 "Bulgaria":"Bulgaria","Macedonia":"Macedonia del Norte","North Macedonia":"Macedonia del Norte","Tunisia":"Túnez",
 "Armenia":"Armenia","Azerbaijan":"Azerbaiyán","Georgia":"Georgia","Qatar":"Catar","Bahrain":"Baréin","Montenegro":"Montenegro",
 "Serbia":"Serbia","Croatia":"Croacia","Bosnia and Herzegovina":"Bosnia","Romania":"Rumania","Ukraine":"Ucrania",
 "Kosovo":"Kosovo","Republic of Serbia":"Serbia","Akrotiri Sovereign Base Area":"Chipre","Dhekelia Sovereign Base Area":"Chipre",
 "Cyprus No Mans Area":"Chipre","Bir Tawil":"Egipto","Halayib Triangle":"Egipto","Vatican":"Italia","San Marino":"Italia",
 "United Arab Emirates":"Emiratos Árabes","Oman":"Omán","Eritrea":"Eritrea","Ethiopia":"Etiopía","Russia":"Rusia","Algeria":"Argelia",
 "Slovenia":"Eslovenia","Hungary":"Hungría","Moldova":"Moldavia","Turkmenistan":"Turkmenistán","Afghanistan":"Afganistán","Pakistan":"Pakistán"}

MAPAS = [
 {"id":"at","titulo":"El mundo del Antiguo Testamento","sub":"De Ur de los caldeos a Egipto: patriarcas, éxodo, reinos e imperios",
  "bbox":[24.5,21.5,54.0,40.6],
  "hoy":[("EGIPTO",30.0,26.4),("ISRAEL",34.6,30.55),("JORDANIA",36.9,30.6),("LÍBANO",35.5,34.35),("SIRIA",38.7,35.1),("IRAK",43.4,32.9),
   ("IRÁN",51.5,32.6),("TURQUÍA",34.0,38.9),("ARABIA SAUDITA",42.8,25.3),("KUWAIT",47.65,29.25),("CHIPRE",33.2,35.15),("LIBIA",25.8,27.6),("SUDÁN",30.6,22.2)],"lagos":["muerto","galilea"],"rios":["nilo","eufrates","tigris","jordan"],
  "regiones":[ # nombre antiguo, lon, lat
   ("EGIPTO",30.4,27.2),("CANAÁN",35.0,31.4),("ARAM",37.6,34.6),("ASIRIA",43.4,37.2),("BABILONIA",45.2,31.6),("CALDEA",46.4,30.1),
   ("ELAM",48.9,31.2),("MEDIA",49.6,35.6),("ARABIA",41.5,27.0),("MESOPOTAMIA",40.6,36.4),("EDOM",35.5,30.3),("MOAB",35.9,31.2),
   ("GOSÉN",31.3,30.65),("DESIERTO DEL SINAÍ",33.7,29.6),("HATTI",33.0,39.0),("FENICIA",35.75,33.9)],
  "aguas":[("Mar Grande",29.5,33.4),("Mar Rojo",37.3,23.4),("Mar de Abajo",50.6,27.4)],
  "aguasHoy":[("Mar Mediterráneo",29.5,33.4),("Mar Rojo",37.3,23.4),("Golfo Pérsico",50.6,27.4)],
  "lugares":[
   ("Ur de los caldeos",46.103,30.962,"Tell el-Muqayyar, cerca de Nasiriya","Irak","Génesis 11:31","Ciudad de donde salió Abram con Taré."),
   ("Harán",39.03,36.865,"Harran","Turquía","Génesis 11:31; 12:4","Abram vivió allí antes de ir a Canaán."),
   ("Nínive",43.152,36.359,"Ruinas en Mosul","Irak","Jonás 3:3","Capital de Asiria; Jonás predicó allí."),
   ("Asur",43.262,35.457,"Qal'at Sherqat","Irak","Génesis 10:11","Primera capital de Asiria."),
   ("Babilonia",44.421,32.536,"Ruinas cerca de Hilla","Irak","Daniel 1:1; 2 Reyes 25","Capital de Nabucodonosor; lugar del exilio de Judá."),
   ("Susa",48.257,32.19,"Shush","Irán","Ester 1:2; Nehemías 1:1","Palacio de los reyes persas (Ester, Nehemías, Daniel)."),
   ("Ecbatana",48.515,34.797,"Hamadán","Irán","Esdras 6:2","Allí se halló el decreto de Ciro."),
   ("Carquemis",38.016,36.83,"Karkamış (Turquía) y Jarablus (Siria)","Turquía / Siria","Jeremías 46:2","Batalla de Nabucodonosor contra el faraón Necao (605 a. C.)."),
   ("Damasco",36.291,33.511,"Damasco","Siria","Génesis 14:15; Hechos 9","Una de las ciudades habitadas más antiguas del mundo."),
   ("Tiro",35.194,33.271,"Sur","Líbano","Ezequiel 26","Gran puerto de los fenicios."),
   ("Sidón",35.373,33.563,"Saida","Líbano","Génesis 10:15","Ciudad fenicia."),
   ("Jerusalén",35.2345,31.7767,"Jerusalén","Israel / Palestina","2 Samuel 5:6-9","Ciudad de David; el templo de Salomón."),
   ("Siquem",35.282,32.213,"Tell Balata, en Nablus","Cisjordania (Palestina)","Génesis 12:6; Josué 24","Primera parada de Abram en Canaán."),
   ("Beerseba",34.841,31.245,"Tel Be'er Sheva","Israel","Génesis 21:31","Pozo del juramento de Abraham."),
   ("Rabá de Amón",35.934,31.953,"Amán","Jordania","2 Samuel 12:26","Capital de los amonitas; hoy capital de Jordania."),
   ("Ezión-geber",35.0,29.53,"Entre Eilat (Israel) y Áqaba (Jordania)","Israel / Jordania","1 Reyes 9:26","Puerto de las naves de Salomón."),
   ("Cades-barnea",34.42,30.69,"Ein el-Qudeirat (ubicación probable)","Egipto","Números 13:26; 20:1","Campamento de Israel en el desierto."),
   ("Monte Sinaí",33.975,28.539,"Jebel Musa (ubicación tradicional)","Egipto","Éxodo 19","Donde Dios dio la ley a Moisés; el sitio exacto se discute."),
   ("Ramsés",31.83,30.8,"Qantir","Egipto","Éxodo 1:11; 12:37","Ciudad de almacenaje que construyeron los israelitas."),
   ("On",31.307,30.129,"Matariya, en El Cairo","Egipto","Génesis 41:45","Heliópolis; José se casó con Asenat, hija del sacerdote de On."),
   ("Menfis",31.255,29.845,"Mit Rahina, cerca de El Cairo","Egipto","Oseas 9:6; Jeremías 46:14","Antigua capital de Egipto (Nof)."),
   ("Tebas",32.64,25.70,"Lúxor","Egipto","Nahúm 3:8; Jeremías 46:25","No-Amón, gran capital del sur de Egipto."),
   ("Montes de Ararat",44.30,39.70,"Monte Ararat (Ağrı Dağı)","Turquía","Génesis 8:4","Donde reposó el arca; la Biblia dice «los montes de Ararat», la región de Urartu."),
  ]},
 {"id":"jesus","titulo":"Israel en tiempos de Jesús","sub":"Galilea, Samaria y Judea en el siglo I",
  "bbox":[34.15,30.95,36.25,33.65],
  "hoy":[("ISRAEL",34.85,31.2),("ISRAEL",35.12,32.95),("CISJORDANIA",35.25,32.0),("(PALESTINA)",35.25,31.92),("GAZA",34.38,31.43),
   ("JORDANIA",35.98,31.65),("LÍBANO",35.45,33.48),("SIRIA",36.12,33.25),("ALTOS DEL GOLÁN",35.78,33.02),("EGIPTO",34.28,31.05)],"lagos":["muerto","galilea"],"rios":["jordan"],
  "regiones":[("GALILEA",35.33,32.86),("SAMARIA",35.18,32.25),("JUDEA",34.95,31.62),("IDUMEA",34.82,31.2),("PEREA",35.72,31.95),
   ("DECÁPOLIS",35.95,32.5),("FENICIA",35.25,33.4),("ITUREA",35.9,33.35),("GAULANÍTIDE",35.78,32.95)],
  "aguas":[("Mar Grande",34.45,32.4),("Mar de Galilea",35.59,32.79),("Mar Muerto",35.49,31.48),("Río Jordán",35.66,32.2)],
  "aguasHoy":[("Mar Mediterráneo",34.45,32.4),("Lago de Tiberíades",35.59,32.79),("Mar Muerto",35.49,31.48),("Río Jordán",35.66,32.2)],
  "lugares":[
   ("Jerusalén",35.2345,31.7767,"Jerusalén (Ciudad Vieja)","Israel / Palestina","Lucas 19:41; Juan 19","Muerte y resurrección de Jesús."),
   ("Belén",35.2003,31.7054,"Belén","Cisjordania (Palestina)","Mateo 2:1; Lucas 2:4","Nacimiento de Jesús."),
   ("Nazaret",35.3035,32.6996,"Nazaret","Israel","Lucas 2:39; 4:16","Donde Jesús creció."),
   ("Caná",35.3427,32.7468,"Kafr Kanna (o Jirbet Qana)","Israel","Juan 2:1-11","Primera señal: el agua convertida en vino."),
   ("Capernaúm",35.5751,32.8803,"Kfar Nahum (ruinas)","Israel","Mateo 4:13; Marcos 2:1","«Su ciudad» durante el ministerio en Galilea."),
   ("Betsaida",35.630,32.910,"Et-Tell o El-Araj","Israel","Juan 1:44; Marcos 8:22","Pueblo de Pedro, Andrés y Felipe."),
   ("Corazín",35.564,32.911,"Korazim","Israel","Mateo 11:21","Ciudad que Jesús reprendió."),
   ("Magdala",35.517,32.825,"Migdal","Israel","Lucas 8:2","Pueblo de María Magdalena."),
   ("Tiberias",35.531,32.792,"Tiberíades","Israel","Juan 6:23","Ciudad de Herodes Antipas junto al lago."),
   ("Naín",35.347,32.633,"Nein","Israel","Lucas 7:11","Jesús resucitó al hijo de la viuda."),
   ("Monte Tabor",35.390,32.687,"Monte Tabor","Israel","Mateo 17:1","Monte tradicional de la transfiguración."),
   ("Cesarea de Filipo",35.694,33.2486,"Banias","Altos del Golán","Mateo 16:13","Pedro confesó: «Tú eres el Cristo»."),
   ("Cesarea",34.8913,32.5,"Cesarea","Israel","Hechos 10; 23:23","Capital romana; Pedro y Cornelio."),
   ("Samaria (Sebaste)",35.19,32.276,"Sebastia","Cisjordania (Palestina)","Hechos 8:5","Felipe predicó en Samaria."),
   ("Sicar",35.285,32.21,"Askar, en Nablus (pozo de Jacob)","Cisjordania (Palestina)","Juan 4:5","Jesús y la mujer samaritana."),
   ("Jericó",35.444,31.871,"Jericó","Cisjordania (Palestina)","Lucas 19:1","Zaqueo y el ciego Bartimeo."),
   ("Betania",35.2617,31.7714,"Al-Eizariya","Cisjordania (Palestina)","Juan 11","Casa de Lázaro, Marta y María."),
   ("Betania al otro lado del Jordán",35.5527,31.837,"Al-Maghtas","Jordania","Juan 1:28","Donde Juan bautizaba."),
   ("Emaús",34.99,31.84,"Imwas (una de las ubicaciones propuestas)","Israel","Lucas 24:13","Jesús resucitado con dos discípulos."),
   ("Jope",34.752,32.0535,"Jaffa (Tel Aviv-Yafo)","Israel","Hechos 9:36; 10:5","Pedro resucitó a Tabita."),
   ("Lida",34.889,31.9516,"Lod","Israel","Hechos 9:32","Pedro sanó a Eneas."),
   ("Gaza",34.4668,31.5017,"Gaza","Franja de Gaza (Palestina)","Hechos 8:26","Camino donde Felipe bautizó al etíope."),
   ("Hebrón",35.0998,31.5326,"Hebrón","Cisjordania (Palestina)","Génesis 23:19","Tumba de los patriarcas."),
   ("Qumrán",35.4589,31.7413,"Qumrán","Cisjordania (Palestina)","—","Cuevas donde se hallaron los Rollos del Mar Muerto (1947)."),
   ("Masada",35.3536,31.3156,"Masada","Israel","—","Fortaleza de Herodes; último bastión judío (73 d. C.)."),
   ("Gadara",35.679,32.6556,"Umm Qais","Jordania","Mateo 8:28","Región de los gadarenos."),
   ("Gerasa",35.8917,32.2722,"Jerash","Jordania","Marcos 5:1","Ciudad de la Decápolis."),
   ("Tiro",35.194,33.271,"Sur","Líbano","Marcos 7:24","Jesús y la mujer sirofenicia."),
   ("Sidón",35.373,33.563,"Saida","Líbano","Marcos 7:31","Jesús pasó por Sidón."),
   ("Monte Carmelo",35.05,32.73,"Monte Carmelo (Haifa)","Israel","1 Reyes 18","Elías y los profetas de Baal."),
   ("Monte Hermón",35.858,33.416,"Monte Hermón","Siria / Líbano / Golán","Salmo 133:3","El monte más alto de la región."),
  ]},
 {"id":"pablo","titulo":"Los viajes de Pablo y las iglesias","sub":"De Jerusalén a Roma: Hechos y las cartas",
  "bbox":[11.0,30.3,37.4,42.4],
  "hoy":[("ITALIA",15.8,40.4),("GRECIA",22.0,39.4),("TURQUÍA",32.2,38.8),("CHIPRE",33.2,35.12),("SIRIA",37.2,35.3),("LÍBANO",35.85,34.0),
   ("ISRAEL",34.9,31.25),("EGIPTO",30.5,30.6),("LIBIA",21.5,31.2),("MALTA",14.42,35.75),("ALBANIA",20.05,41.0),("BULGARIA",25.3,42.15),
   ("MACEDONIA DEL NORTE",21.7,41.62)],"lagos":[],"rios":[],
  "regiones":[("ITALIA",15.2,41.3),("MACEDONIA",22.5,40.95),("ACAYA",22.2,37.6),("ASIA",28.3,38.6),("GALACIA",32.6,39.4),
   ("CAPADOCIA",35.6,38.6),("CILICIA",34.8,37.15),("SIRIA",37.0,34.9),("JUDEA",35.0,31.3),("EGIPTO",30.6,30.9),("CRETA",24.9,35.2),
   ("CHIPRE",33.1,35.05),("LICIA",29.6,36.65),("PANFILIA",31.2,37.0),("BITINIA",30.6,40.6),("TRACIA",26.2,41.6)],
  "aguas":[("Mar Grande",19.5,34.3),("Mar Egeo",25.0,38.9),("Mar Adriático",17.0,42.1)],
  "aguasHoy":[("Mar Mediterráneo",19.5,34.3),("Mar Egeo",25.0,38.9),("Mar Adriático",17.0,42.1)],
  "lugares":[
   ("Jerusalén",35.2345,31.7767,"Jerusalén","Israel / Palestina","Hechos 15; 21","Concilio de Jerusalén; Pablo arrestado en el templo."),
   ("Damasco",36.291,33.511,"Damasco","Siria","Hechos 9:3-25","Conversión de Saulo."),
   ("Antioquía de Siria",36.16,36.2,"Antakya","Turquía","Hechos 11:26; 13:1","Allí llamaron «cristianos» a los discípulos por primera vez."),
   ("Tarso",34.895,36.917,"Tarsus","Turquía","Hechos 9:11; 22:3","Ciudad natal de Pablo."),
   ("Cesarea",34.8913,32.5,"Cesarea","Israel","Hechos 23–26","Pablo preso dos años."),
   ("Salamina",33.90,35.18,"Ruinas cerca de Famagusta","Chipre","Hechos 13:5","Primer viaje misionero."),
   ("Pafos",32.41,34.76,"Pafos","Chipre","Hechos 13:6-12","El procónsul Sergio Paulo creyó."),
   ("Perge",30.85,36.96,"Aksu, cerca de Antalya","Turquía","Hechos 13:13","Juan Marcos se volvió a Jerusalén."),
   ("Antioquía de Pisidia",31.19,38.31,"Yalvaç","Turquía","Hechos 13:14","Sermón de Pablo en la sinagoga."),
   ("Iconio",32.48,37.87,"Konya","Turquía","Hechos 14:1","Muchos judíos y griegos creyeron."),
   ("Listra",32.33,37.58,"Cerca de Hatunsaray","Turquía","Hechos 14:8; 16:1","Pablo apedreado; pueblo de Timoteo."),
   ("Derbe",33.36,37.35,"Cerca de Ekinözü (Karaman)","Turquía","Hechos 14:20","Fin del primer viaje."),
   ("Troas",26.16,39.75,"Ruinas de Alejandría de Tróade","Turquía","Hechos 16:8-11; 20:6","Visión del varón macedonio."),
   ("Filipos",24.29,41.01,"Filippoi","Grecia","Hechos 16:12; Filipenses","Lidia; el carcelero de Filipos."),
   ("Tesalónica",22.94,40.64,"Salónica","Grecia","Hechos 17:1; 1 y 2 Tesalonicenses","Iglesia de los tesalonicenses."),
   ("Berea",22.20,40.52,"Veria","Grecia","Hechos 17:10-11","Escudriñaban las Escrituras cada día."),
   ("Atenas",23.726,37.97,"Atenas","Grecia","Hechos 17:16-34","Discurso en el Areópago."),
   ("Corinto",22.88,37.906,"Antigua Corinto","Grecia","Hechos 18; 1 y 2 Corintios","Pablo vivió allí año y medio."),
   ("Éfeso",27.341,37.94,"Ruinas junto a Selçuk","Turquía","Hechos 19; Efesios; Apocalipsis 2:1","Tres años de enseñanza de Pablo."),
   ("Mileto",27.278,37.53,"Ruinas de Mileto (Balat)","Turquía","Hechos 20:17-38","Despedida de los ancianos de Éfeso."),
   ("Rodas",28.227,36.44,"Rodas","Grecia","Hechos 21:1","Escala del tercer viaje."),
   ("Buenos Puertos",24.80,34.93,"Kali Limenes","Grecia (Creta)","Hechos 27:8","Escala antes de la tormenta."),
   ("Malta",14.38,35.94,"Malta (Melita)","Malta","Hechos 28:1","Naufragio de Pablo."),
   ("Siracusa",15.29,37.075,"Siracusa","Italia","Hechos 28:12","Tres días de escala."),
   ("Regio",15.65,38.11,"Reggio Calabria","Italia","Hechos 28:13",""),
   ("Puteoli",14.12,40.82,"Pozzuoli","Italia","Hechos 28:13-14","Pablo halló hermanos allí."),
   ("Roma",12.483,41.893,"Roma","Italia","Hechos 28:16; Romanos","Pablo preso en una casa alquilada; escribió cartas."),
   ("Patmos",26.55,37.31,"Patmos","Grecia","Apocalipsis 1:9","Juan recibió el Apocalipsis."),
   ("Esmirna",27.14,38.42,"Esmirna (İzmir)","Turquía","Apocalipsis 2:8","Una de las siete iglesias."),
   ("Pérgamo",27.18,39.12,"Bergama","Turquía","Apocalipsis 2:12","Una de las siete iglesias."),
   ("Tiatira",27.84,38.92,"Akhisar","Turquía","Apocalipsis 2:18","Una de las siete iglesias."),
   ("Sardis",28.04,38.49,"Sart","Turquía","Apocalipsis 3:1","Una de las siete iglesias."),
   ("Filadelfia",28.52,38.35,"Alaşehir","Turquía","Apocalipsis 3:7","Una de las siete iglesias."),
   ("Laodicea",29.11,37.835,"Ruinas junto a Denizli","Turquía","Apocalipsis 3:14; Colosenses 4:16","Una de las siete iglesias."),
   ("Colosas",29.26,37.79,"Cerca de Honaz","Turquía","Colosenses 1:2","Iglesia a la que Pablo escribió."),
   ("Alejandría",29.92,31.2,"Alejandría","Egipto","Hechos 18:24; 27:6","Ciudad de Apolos; barcos de trigo hacia Roma."),
  ]},
]

LAGOS = {
 "galilea":[(35.523,32.875),(35.555,32.887),(35.598,32.882),(35.637,32.86),(35.652,32.82),(35.643,32.765),(35.618,32.712),(35.587,32.705),(35.557,32.727),(35.536,32.763),(35.516,32.81),(35.51,32.85)],
 "muerto":[(35.47,31.765),(35.53,31.762),(35.578,31.72),(35.592,31.6),(35.565,31.45),(35.535,31.37),(35.525,31.3),(35.47,31.2),(35.42,31.12),(35.39,31.15),(35.405,31.3),(35.43,31.45),(35.452,31.6),(35.462,31.7)],
}
RIOS = {
 "nilo":[(31.33,21.8),(31.6,22.6),(32.9,24.09),(32.9,24.6),(32.64,25.69),(32.72,26.16),(31.7,26.55),(31.18,27.18),(30.75,28.1),(31.1,29.07),(31.23,30.05),(30.9,30.6),(30.4,31.4)],
 "nilo2":[(31.23,30.05),(31.3,30.6),(31.8,31.45)],
 "eufrates":[(38.8,38.8),(38.3,37.6),(38.016,36.83),(38.2,36.0),(39.0,35.95),(40.14,35.33),(40.92,34.45),(42.35,34.13),(43.3,33.42),(43.78,33.35),(44.42,32.54),(45.28,31.31),(46.26,31.04),(47.43,31.0),(47.8,30.5),(48.6,29.95)],
 "tigris":[(39.9,38.4),(40.23,37.91),(42.19,37.33),(43.13,36.34),(43.68,34.6),(43.87,34.2),(44.37,33.33),(45.82,32.5),(47.15,31.84),(47.43,31.0)],
 "jordan":[(35.6,33.25),(35.615,33.05),(35.632,32.9),(35.571,32.712),(35.585,32.55),(35.555,32.35),(35.535,32.1),(35.552,31.95),(35.535,31.77)],
}
ETIQUETA_RIO = {"nilo":"Río Nilo","eufrates":"Río Éufrates","tigris":"Río Tigris","jordan":"Río Jordán"}

def proy(b, W=1000):
    lon0, lat0, lon1, lat1 = b
    k = math.cos(math.radians((lat0+lat1)/2))
    H = W * (lat1-lat0) / ((lon1-lon0)*k)
    def f(lon, lat): return ((lon-lon0)/(lon1-lon0)*W, (lat1-lat)/(lat1-lat0)*H)
    return f, W, H

def dp(pts, eps):  # Douglas-Peucker
    if len(pts) < 3: return pts
    (x1,y1),(x2,y2) = pts[0], pts[-1]
    dx, dy = x2-x1, y2-y1; L = math.hypot(dx,dy) or 1e-9
    imax, dmax = 0, 0
    for i in range(1,len(pts)-1):
        d = abs(dy*pts[i][0]-dx*pts[i][1]+x2*y1-y2*x1)/L
        if d > dmax: imax, dmax = i, d
    if dmax > eps: return dp(pts[:imax+1],eps)[:-1] + dp(pts[imax:],eps)
    return [pts[0], pts[-1]]

def anillos(geom):
    if geom["type"] == "Polygon": return [geom["coordinates"][0]]
    return [p[0] for p in geom["coordinates"]]

def camino(pts, cerrar=True):
    s = "M" + "L".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    return s + ("Z" if cerrar else "")

geo = json.load(open(f"{F}/geo-countries/data/countries.geojson"))
salida = []
for m in MAPAS:
    f, W, H = proy(m["bbox"])
    lon0, lat0, lon1, lat1 = m["bbox"]; mx, my = (lon1-lon0)*.25, (lat1-lat0)*.25
    paises = {}
    for ft in geo["features"]:
        nombre = ft["properties"].get("ADMIN") or ft["properties"].get("name")
        for ring in anillos(ft["geometry"]):
            xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
            if max(xs) < lon0-mx or min(xs) > lon1+mx or max(ys) < lat0-my or min(ys) > lat1+my: continue
            pts = [f(*p) for p in ring]
            # recortar puntos muy lejanos para que el archivo sea pequeño
            pts = [(min(max(x,-60),W+60), min(max(y,-60),H+60)) for x,y in pts]
            h = len(pts)//2
            pts = dp(pts[:h+1], 0.7)[:-1] + dp(pts[h:], 0.7)  # anillo cerrado: se simplifica en dos mitades
            if len(pts) < 3: continue
            area = abs(sum(pts[i][0]*pts[i-1][1]-pts[i-1][0]*pts[i][1] for i in range(len(pts))))/2
            if area < 4: continue
            es = ES.get(nombre, nombre)
            paises.setdefault(es, []).append(camino(pts))
    d = {"id":m["id"],"titulo":m["titulo"],"sub":m["sub"],"w":W,"h":round(H,1),
         "paises":[{"n":n,"d":"".join(v)} for n,v in paises.items()],
         "lagos":[camino([f(*p) for p in LAGOS[l]]) for l in m["lagos"]],
         "rios":[{"d":camino([f(*p) for p in RIOS[r]],False),"n":ETIQUETA_RIO.get(r,"")} for r in m["rios"] + (["nilo2"] if "nilo" in m["rios"] else [])],
         "regiones":[{"n":n,"x":round(f(lo,la)[0],1),"y":round(f(lo,la)[1],1)} for n,lo,la in m["regiones"]],
         "aguas":[{"n":n,"x":round(f(lo,la)[0],1),"y":round(f(lo,la)[1],1)} for n,lo,la in m["aguas"]],
         "aguasHoy":[{"n":n,"x":round(f(lo,la)[0],1),"y":round(f(lo,la)[1],1)} for n,lo,la in m["aguasHoy"]],
         "lugares":[{"n":n,"x":round(f(lo,la)[0],1),"y":round(f(lo,la)[1],1),"hoy":h,"pais":p,"ref":r,"nota":nt,"lon":lo,"lat":la}
                    for n,lo,la,h,p,r,nt in m["lugares"]]}
    # etiqueta de cada país: el punto medio de su polígono más grande que cae dentro del mapa
    d["hoy"] = [{"n":n,"x":round(f(lo,la)[0],1),"y":round(f(lo,la)[1],1)} for n,lo,la in m["hoy"]]
    salida.append(d)
json.dump({"fuente":"Costas y fronteras: Natural Earth (dominio público). Lugares: sitios arqueológicos o ubicación tradicional.",
           "mapas":salida}, open(sys.argv[1],"w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
print({m["id"]:(len(m["paises"]), sum(len(p["d"]) for p in m["paises"])) for m in salida})
