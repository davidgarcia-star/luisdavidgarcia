#!/usr/bin/env python3
"""Pone en español los nombres actuales de los lugares (datos/lugares.json) que la fuente
(OpenBible.info Bible Geocoding Data) trae en inglés, y corrige el tipo de lugar.
No cambia ninguna identificación ni coordenada: solo traduce el texto.
Uso: python3 -I lugares_es.py <carpeta datos>"""
import json, os, re, sys

RUTA = os.path.join(sys.argv[1], "lugares.json")
d = json.load(open(RUTA, encoding="utf-8"))

EXACTO = {
    "Church of the Holy Sepulchre": "Iglesia del Santo Sepulcro (Jerusalén)",
    "City of David": "Ciudad de David (Jerusalén)",
    "Herod’s palace in Jerusalem": "palacio de Herodes en Jerusalén",
    "Gihon Spring": "fuente de Gihón (Jerusalén)",
    "Well of Harod": "fuente de Harod (Ein Harod)",
    "Pool of Bethesda": "estanque de Betesda (Jerusalén)",
    "Pool of Siloam": "estanque de Siloé (Jerusalén)",
    "Cave of the Patriarchs": "Cueva de los Patriarcas (Hebrón)",
    "Sharon Plain": "llanura de Sarón",
    "Antioch on the Orontes": "Antioquía del Orontes (Antakya)",
    "Antioch in Pisidia": "Antioquía de Pisidia (cerca de Yalvaç)",
    "Laodicea on the Lycus": "Laodicea del Lico (cerca de Denizli)",
    "ancient theater at Mitylene": "teatro antiguo de Mitilene (isla de Lesbos)",
    "Adriatic and Ionian Seas": "mares Adriático y Jónico",
    "intersection of Kidron Valley and Valley of Hinnom": "unión del valle del Cedrón y el valle de Hinom (Jerusalén)",
    "near the mouth of the Jordan River": "cerca de la desembocadura del río Jordán",
    "Sandikli archaeological site in Sidon": "sitio arqueológico de Sandikli (Sidón)",
    "plain near Jabal Jinayfah": "llanura cerca de Jabal Jinayfah",
    "Mount Moriah": "monte Moria (explanada del Templo, Jerusalén)",
    "Jordan Valley": "valle del Jordán", "Beqaa Valley": "valle de la Becá", "Kidron Valley": "valle del Cedrón", "Valley of Hinnom": "valle de Hinom",
    "Jezreel Valley": "valle de Jezreel", "Hula Valley": "valle de Hula", "Arabah": "el Arabá",
    "Jordan River": "río Jordán", "Kidron River": "arroyo Cedrón", "Kishon River": "río Cisón", "Yarkon River": "río Yarcón",
    "Gulf of Suez": "golfo de Suez", "Gulf of Aqaba": "golfo de Áqaba", "Persian Gulf": "golfo Pérsico",
    "Mount Lebanon": "monte Líbano", "Mount Gerizim": "monte Guerizim", "Mount Ebal": "monte Ebal", "Mount Hermon": "monte Hermón", "Mount Tabor": "monte Tabor",
    "Mount of Olives": "monte de los Olivos", "Dead Sea": "mar Muerto", "Mediterranean Sea": "mar Mediterráneo", "Red Sea": "mar Rojo",
    "Northern Cyprus": "Chipre (norte)", "Gethsemane": "Getsemaní (monte de los Olivos)", "Ephesus": "Éfeso (cerca de Selçuk)", "Pergamon": "Pérgamo (Bergama)",
    "Philippi": "Filipos (ruinas)", "Miletus": "Mileto (ruinas)", "Sardis": "Sardis (Sart)", "Myra": "Mira (Demre)", "Perga": "Perge (cerca de Antalya)",
    "Amphipolis": "Anfípolis", "Apollonia": "Apolonia", "Seleucia Pieria": "Seleucia de Pieria (cerca de Samandağ)", "Caesarea Maritima": "Cesarea Marítima",
    "Alexandria Troas": "Alejandría de Tróade (ruinas)", "Salamis": "Salamina (ruinas)", "New Paphos": "Nea Pafos (Pafos)", "Assos": "Assos (Behramkale)",
    "Rhodes": "Rodas", "Samaria": "Sebastia (Samaria)", "Tel Lystra": "Listra (cerca de Hatunsaray)", "Gulf of Suez ": "golfo de Suez",
}
REGLAS = [
    (r"^mouth of (the )?(.+) River$", r"desembocadura del río \2"),
    (r"^mouth of (.+)$", r"desembocadura del \1"),
    (r"^Valley of (.+)$", r"valle de \1"),
    (r"^hills of (.+)$", r"montes de \1"),
    (r"^Pelusiac branch of the Nile$", "brazo pelusíaco del Nilo"),
    (r"^western cliff of (.+)$", r"peñasco occidental del \1"),
    (r"^Upper Egypt$", "Alto Egipto"),
    (r"^Mount Zion$", "monte Sion (Jerusalén)"),
    (r"^Mount (.+)$", r"monte \1"),
    (r"^(.+) River$", r"río \1"),
    (r"^(.+) Valley$", r"valle de \1"),
    (r"^(.+) Cave$", r"cueva \1"),
    (r"^(.+) Spring$", r"fuente de \1"),
    (r"^(.+) Plain$", r"llanura de \1"),
    (r"^(.+) Desert$", r"desierto de \1"),
    (r"^road between (.+) and (.+)$", r"camino entre \1 y \2"),
    (r"^between (.+) and (.+)$", r"entre \1 y \2"),
    (r"^(south|north|east|west) of (the )?(.+)$", lambda m: {"south": "al sur de ", "north": "al norte de ", "east": "al este de ", "west": "al oeste de "}[m.group(1)] + ("el " if m.group(2) else "") + m.group(3)),
    (r"^near (the )?(.+)$", lambda m: "cerca de " + ("el " if m.group(1) else "") + m.group(2)),
    (r"^Upper (.+)$", r"\1 alto"),
]
TIPO = {"mountain pass": "paso de montaña", "rock": "roca", "forest": "bosque", "canal": "canal", "fortification": "fortaleza", "natural area": "zona natural",
        "stone heap": "montón de piedras", "district in settlement": "barrio", "structure": "construcción", "promontory": "promontorio", "hall": "sala",
        "special": "lugar especial", "cliff": "peñasco", "ford": "vado", "room": "aposento"}

NOMBRES = {"Aleppo": "Alepo", "Carchemish": "Carquemis", "Gibeon": "Gabaón", "Kadesh-barnea": "Cades-barnea", "Dedan": "Dedán", "Kedar": "Cedar",
    "Mizpah": "Mizpa", "Beersheba": "Beerseba", "Hebron": "Hebrón", "Lachish": "Laquis", "Gath": "Gat", "Eshtaol": "Estaol", "Zorah": "Zora",
    "Aiath": "Ajat", "Michmash": "Micmas", "Gibeah": "Gabaa", "Ramah": "Ramá", "Damascus": "Damasco", "Hamath": "Hamat", "Kedesh-naphtali": "Cedes de Neftalí",
    "Kadesh": "Cades", "Ephraim": "Efraín", "Jehoshaphat": "Josafat", "Elah": "Ela", "Rephaim": "Refaim", "Hinnom": "Hinom", "Ayalon": "Ajalón",
    "Kishon": "Cisón", "Tigris": "Tigris", "Indus": "Indo", "Zin": "Zin", "Lisan": "Lisán (península del mar Muerto)", "Egypt": "Egipto",
    "Dead Sea": "mar Muerto", "Gulf of Aqaba": "golfo de Áqaba"}

cambios = 0
for e in d["l"]:
    h = e["hoy"]
    nuevo = EXACTO.get(h)
    if not nuevo:
        for pat, rep in REGLAS:
            if re.match(pat, h):
                nuevo = re.sub(pat, rep, h); break
    if nuevo:
        for en, es in EXACTO.items():   # nombres dentro de la frase: «entre Mizpah y Shen» se deja; «Jordan River» → «río Jordán»
            nuevo = nuevo.replace(en, es) if en in nuevo and en != h else nuevo
        for en, es in NOMBRES.items(): nuevo = re.sub(r"\b" + re.escape(en) + r"\b", es, nuevo)
        nuevo = nuevo.replace(" the ", " ").replace("de el ", "del ").replace(" el the ", " el ").replace("entre mar", "entre el mar").replace(" y golfo", " y el golfo")
        if nuevo != h: e["hoy"] = nuevo; cambios += 1
    if e.get("pais") == "Northern Cyprus": e["pais"] = "Chipre (norte)"; cambios += 1
    if e.get("t") in TIPO: e["t"] = TIPO[e["t"]]; cambios += 1
json.dump(d, open(RUTA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("cambios:", cambios)
