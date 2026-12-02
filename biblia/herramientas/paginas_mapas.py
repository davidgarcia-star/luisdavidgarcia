#!/usr/bin/env python3
"""Lugares de la Biblia: nombre antiguo (en español, según la Reina-Valera), nombre actual, país de hoy y coordenadas.
Fuente: OpenBible.info Bible Geocoding Data (CC BY 4.0). País por coordenadas (datasets/geo-countries, Natural Earth).
Uso: python3 mapas.py <carpeta datos>"""
import json, os, sys, re, difflib, collections
import numpy as np
from matplotlib.path import Path
DATOS = sys.argv[1]
F = os.path.dirname(os.path.abspath(__file__))
anc = [json.loads(l) for l in open(f"{F}/geo/data/ancient.jsonl")]
mod = {m["id"]: m for m in (json.loads(l) for l in open(f"{F}/geo/data/modern.jsonl"))}
indice = json.load(open(os.path.join(DATOS, "indice.json")))
OSIS = ["Gen","Exod","Lev","Num","Deut","Josh","Judg","Ruth","1Sam","2Sam","1Kgs","2Kgs","1Chr","2Chr","Ezra","Neh","Esth","Job","Ps","Prov",
        "Eccl","Song","Isa","Jer","Lam","Ezek","Dan","Hos","Joel","Amos","Obad","Jonah","Mic","Nah","Hab","Zeph","Hag","Zech","Mal",
        "Matt","Mark","Luke","John","Acts","Rom","1Cor","2Cor","Gal","Eph","Phil","Col","1Thess","2Thess","1Tim","2Tim","Titus","Phlm","Heb","Jas",
        "1Pet","2Pet","1John","2John","3John","Jude","Rev"]
LID = {o: b["id"] for o, b in zip(OSIS, indice)}
lexh = json.load(open(os.path.join(DATOS, "il", "lex-h.json"))); lexg = json.load(open(os.path.join(DATOS, "il", "lex-g.json")))
def cargar_js(r):
    t = open(r, encoding="utf-8").read(); return json.loads(t[t.index("{"):t.rindex("}") + 1])
SH = cargar_js(f"{F}/strongs/hebrew/strongs-hebrew-dictionary.js"); SG = cargar_js(f"{F}/strongs/greek/strongs-greek-dictionary.js")

# nombres de lugar (Strong) -> versículos
lugar_versos = collections.defaultdict(set)
for o, b in zip(OSIS, indice):
    d = json.load(open(os.path.join(DATOS, "il", f"{b['id']}.json")))
    for ci, cap in enumerate(d["c"]):
        for fila in cap:
            if len(fila) < 2: continue
            for w in fila[1]:
                k = w[2]; lx = lexh.get(k) if k.startswith("H") else lexg.get(k)
                if lx and lx.get("t") in ("l", "p", "g"): lugar_versos[k].add(f"{o}.{ci+1}.{fila[0]}")
def kjv(k):
    d = (SH if k.startswith("H") else SG).get(k, {})
    return re.split(r"[ ,.;(]", (d.get("kjv_def") or "").strip())[0]

# países
paises = json.load(open(f"{F}/paises/data/countries.geojson"))
ES = {"ISR": "Israel", "PSE": "Palestina", "JOR": "Jordania", "LBN": "Líbano", "SYR": "Siria", "EGY": "Egipto", "IRQ": "Irak", "IRN": "Irán",
      "TUR": "Turquía", "GRC": "Grecia", "ITA": "Italia", "CYP": "Chipre", "SAU": "Arabia Saudita", "MLT": "Malta", "KWT": "Kuwait", "ETH": "Etiopía",
      "SDN": "Sudán", "LBY": "Libia", "YEM": "Yemen", "OMN": "Omán", "ARM": "Armenia", "ESP": "España", "AZE": "Azerbaiyán", "GEO": "Georgia",
      "ERI": "Eritrea", "SOM": "Somalia", "TUN": "Túnez", "ALB": "Albania", "MKD": "Macedonia del Norte", "BGR": "Bulgaria", "RUS": "Rusia",
      "UKR": "Ucrania", "IND": "India", "AFG": "Afganistán", "PAK": "Pakistán", "TKM": "Turkmenistán", "ARE": "Emiratos Árabes Unidos", "QAT": "Catar",
      "BHR": "Baréin", "CYN": "Chipre", "SSD": "Sudán del Sur", "DJI": "Yibuti", "HRV": "Croacia", "FRA": "Francia", "SRB": "Serbia", "MNE": "Montenegro", "BIH": "Bosnia y Herzegovina"}
POLY = []
for f in paises["features"]:
    pr = f["properties"]; iso = pr.get("ISO3166-1-Alpha-3") or pr.get("ISO_A3") or ""
    nombre = ES.get(iso) or pr.get("name") or pr.get("ADMIN") or ""
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for p in polys:
        ring = np.array(p[0])
        if ring[:, 0].max() < -20 or ring[:, 0].min() > 80 or ring[:, 1].max() < 0 or ring[:, 1].min() > 60: continue
        POLY.append((nombre, Path(ring), ring[:, 0].min(), ring[:, 0].max(), ring[:, 1].min(), ring[:, 1].max()))
def pais(lon, lat):
    for nombre, path, x0, x1, y0, y1 in POLY:
        if x0 <= lon <= x1 and y0 <= lat <= y1 and path.contains_point((lon, lat)): return nombre
    # en el mar: el país más cercano (a menos de ~25 km)
    mejor, d0 = "", 0.25
    for nombre, path, x0, x1, y0, y1 in POLY:
        if x0 - .3 <= lon <= x1 + .3 and y0 - .3 <= lat <= y1 + .3:
            v = path.vertices; d = np.min(np.hypot(v[:, 0] - lon, v[:, 1] - lat))
            if d < d0: mejor, d0 = nombre, d
    return mejor

MOD_ES = {"Jerusalem": "Jerusalén", "Damascus": "Damasco", "Hebron": "Hebrón", "Bethlehem": "Belén", "Nazareth": "Nazaret", "Jericho": "Jericó",
          "Mediterranean Sea": "mar Mediterráneo", "Dead Sea": "mar Muerto", "Sea of Galilee": "mar de Galilea", "Jordan River": "río Jordán",
          "Euphrates River": "río Éufrates", "Tigris River": "río Tigris", "Nile River": "río Nilo", "Red Sea": "mar Rojo", "Gulf of Aqaba": "golfo de Aqaba",
          "Rome": "Roma", "Athens": "Atenas", "Corinth": "Corinto", "Cyprus": "Chipre", "Crete": "Creta", "Malta": "Malta", "Egypt": "Egipto",
          "Antakya": "Antakya (Antioquía)", "Tarsus": "Tarso", "Izmir": "Esmirna (İzmir)", "Nablus": "Nablus", "Gaza": "Gaza", "Tyre": "Tiro",
          "Sidon": "Sidón", "Beirut": "Beirut", "Amman": "Ammán", "Baghdad": "Bagdad", "Mosul": "Mosul", "Cairo": "El Cairo", "Alexandria": "Alejandría",
          "Babylon": "Babilonia (ruinas)", "Nineveh": "Nínive (ruinas)", "Mount Hermon": "monte Hermón", "Mount Carmel": "monte Carmelo",
          "Mount Tabor": "monte Tabor", "Mount of Olives": "monte de los Olivos", "Mount Nebo": "monte Nebo", "Patmos": "Patmos", "Syracuse": "Siracusa",
          "Reggio Calabria": "Reggio Calabria", "Pozzuoli": "Pozzuoli", "Kavala": "Kavala", "Thessaloniki": "Salónica", "Veria": "Veria",
          "Mount Sinai": "monte Sinaí (Jebel Musa)", "Jebel Musa": "Jebel Musa (monte Moisés)", "Beersheba": "Beerseba", "Ashkelon": "Ascalón",
          "Ashdod": "Asdod", "Jaffa": "Jaffa", "Caesarea": "Cesarea", "Tiberias": "Tiberíades", "Persian Gulf": "golfo Pérsico", "Susa": "Susa",
          "Hamadan": "Hamadán", "Harran": "Harán", "Kerak": "Kerak", "Shush": "Shush (Susa)"}
TIPOS = {"settlement": "ciudad o poblado", "river": "río", "mountain": "monte", "region": "región", "water": "mar o lago", "spring": "fuente",
         "valley": "valle", "hill": "colina", "island": "isla", "people group": "pueblo", "road": "camino", "well": "pozo", "wadi": "arroyo",
         "mountain range": "cordillera", "body of water": "mar o lago", "altar": "altar", "tree": "árbol", "garden": "huerto", "field": "campo",
         "gate": "puerta", "pool": "estanque", "tower": "torre", "cave": "cueva", "stone": "piedra", "desert": "desierto", "campsite": "campamento"}

def ref_lid(osis):
    o, c, v = osis.split(".")
    return f"{LID.get(o, o)}.{c}.{v}"

NOMBRE_ES = {"Jerusalem": "Jerusalén", "Megiddo": "Meguido", "Capernaum": "Capernaúm", "Nineveh": "Nínive", "Bethel": "Betel", "Ai": "Hai",
 "Beersheba": "Beerseba", "Hebron": "Hebrón", "Shechem": "Siquem", "Haran": "Harán", "Ur": "Ur de los caldeos", "Egypt": "Egipto", "Goshen": "Gosén",
 "Rameses": "Ramesés", "Succoth": "Sucot", "Etham": "Etam", "Pi-hahiroth": "Pi-hahirot", "Red Sea": "mar Rojo", "Marah": "Mara", "Rephidim": "Refidim",
 "Mount Sinai": "monte Sinaí", "Kadesh-barnea": "Cades-barnea", "Mount Nebo": "monte Nebo", "Jericho": "Jericó", "Gibeon": "Gabaón", "Shiloh": "Silo",
 "Lachish": "Laquis", "Bethlehem": "Belén", "Gath": "Gat", "Rabbah": "Rabá", "Damascus": "Damasco", "Tyre": "Tiro", "Sidon": "Sidón",
 "Ezion-geber": "Ezión-geber", "Tirzah": "Tirsa", "Mount Carmel": "monte Carmelo", "Zarephath": "Sarepta", "Cherith": "arroyo de Querit",
 "Mount Horeb": "monte Horeb", "Shunem": "Sunem", "Babylon": "Babilonia", "Nazareth": "Nazaret", "Cana": "Caná", "Bethsaida": "Betsaida",
 "Sea of Galilee": "mar de Galilea", "Bethany": "Betania", "Gethsemane": "Getsemaní", "Golgotha": "Gólgota", "Emmaus": "Emaús",
 "Caesarea Philippi": "Cesarea de Filipo", "Sychar": "Sicar", "Jordan": "río Jordán", "Antioch 1": "Antioquía de Siria", "Antioch 2": "Antioquía de Pisidia",
 "Salamis": "Salamina", "Paphos": "Pafos", "Perga": "Perge", "Iconium": "Iconio", "Lystra": "Listra", "Philippi": "Filipos", "Thessalonica": "Tesalónica",
 "Athens": "Atenas", "Corinth": "Corinto", "Ephesus": "Éfeso", "Caesarea": "Cesarea", "Syracuse": "Siracusa", "Rhegium": "Regio", "Rome": "Roma",
 "Smyrna": "Esmirna", "Pergamum": "Pérgamo", "Thyatira": "Tiatira", "Philadelphia": "Filadelfia", "Eden": "Edén", "Pishon": "Pisón", "Gihon": "Gihón",
 "Tigris": "Tigris (Hidekel)", "Euphrates": "Éufrates", "Ararat": "montes de Ararat", "Shinar": "Sinar", "Tarsus": "Tarso", "Joppa": "Jope", "Nain": "Naín",
 "Mount of Olives": "monte de los Olivos", "Bethphage": "Betfagé", "Chorazin": "Corazín", "Hierapolis": "Hierápolis", "Colossae": "Colosas", "Crete": "Creta",
 "Cyprus": "Chipre", "Miletus": "Mileto", "Myra": "Mira", "Fair Havens": "Buenos Puertos", "Cauda": "Clauda", "Ptolemais": "Tolemaida", "Neapolis": "Neápolis",
 "Amphipolis": "Anfípolis", "Apollonia": "Apolonia", "Cenchreae": "Cencrea", "Attalia": "Atalia", "Sodom": "Sodoma", "Penuel": "Peniel", "Dothan": "Dotán",
 "Samaria": "Samaria", "Jezreel": "Jezreel", "Gilgal": "Gilgal", "Hazor": "Hazor", "Dan": "Dan", "Susa": "Susa", "Elim": "Elim", "Moriah": "Moriah",
 "Mamre": "Mamre", "Gerar": "Gerar", "Zoar": "Zoar", "Salem": "Salem", "Seleucia": "Seleucia", "Derbe": "Derbe", "Troas": "Troas", "Berea": "Berea",
 "Malta": "Malta", "Puteoli": "Puteoli", "Sardis": "Sardis", "Laodicea": "Laodicea", "Patmos": "Patmos", "Gadara": "Gadara", "Kadesh": "Cades",
 "Mount Hermon": "monte Hermón", "Mount Tabor": "monte Tabor", "Dead Sea": "mar Muerto (mar Salado)", "Mediterranean Sea": "mar Grande (Mediterráneo)",
 "Nile": "río Nilo", "Assyria": "Asiria", "Babylonia": "Babilonia (región)", "Persia": "Persia", "Media": "Media", "Edom": "Edom", "Moab": "Moab",
 "Ammon": "Amón", "Philistia": "Filistea", "Galilee": "Galilea", "Judea": "Judea", "Macedonia": "Macedonia", "Achaia": "Acaya", "Asia": "Asia",
 "Galatia": "Galacia", "Cilicia": "Cilicia", "Syria": "Siria", "Arabia": "Arabia", "Ethiopia": "Etiopía (Cus)", "Gaza": "Gaza", "Ashdod": "Asdod",
 "Ashkelon": "Ascalón", "Ekron": "Ecrón", "Gezer": "Gezer", "Beth-shemesh": "Bet-semes", "Ramah": "Ramá", "Mizpah": "Mizpa", "Gibeah": "Gabaa",
 "Anathoth": "Anatot", "Tekoa": "Tecoa", "Carmel": "Carmelo", "Endor": "Endor", "Mount Gilboa": "monte Gilboa", "Mount Gerizim": "monte Gerizim",
 "Mount Ebal": "monte Ebal", "Ziklag": "Siclag", "Adullam": "Adulam", "Engedi": "En-gadi", "Zion": "Sion", "Bethesda": "Betesda", "Siloam": "Siloé",
 "Arimathea": "Arimatea", "Lydda": "Lida", "Magdala": "Magdala", "Tiberias": "Tiberias"}
def base(en): return re.sub(r" \d+$", "", en)

lugares = []
for a in anc:
    ma = a.get("modern_associations") or {}
    if not ma: continue
    mid = max(ma, key=lambda k: ma[k].get("score", 0))
    m = mod.get(mid)
    if not m or not m.get("lonlat"): continue
    lon, lat = [float(x) for x in m["lonlat"].split(",")]
    vs = [v["osis"] for v in a.get("verses", [])]
    sv = set(vs)
    cand = collections.Counter({k: len(s & sv) for k, s in lugar_versos.items() if s & sv})
    en = a["friendly_id"]
    nombre, orig = "", None
    if cand:
        def punt(k): return cand[k] / max(1, len(sv)) + 1.5 * difflib.SequenceMatcher(None, en.lower(), kjv(k).lower()).ratio()
        k = max(cand, key=punt)
        if difflib.SequenceMatcher(None, en.lower(), kjv(k).lower()).ratio() >= 0.5:
            lx = lexh.get(k) if k.startswith("H") else lexg.get(k)
            if lx:
                nombre = (lx.get("s") or "").split(",")[0].strip(); orig = (lx["l"], lx["p"], k)
    mod_n = (m.get("names") or [{}])[0].get("name") or m["friendly_id"]
    nombre = NOMBRE_ES.get(en) or NOMBRE_ES.get(base(en)) or nombre or base(en)
    e = {"id": a["id"], "n": nombre, "en": en, "lat": round(lat, 5), "lon": round(lon, 5),
         "hoy": MOD_ES.get(mod_n, mod_n), "pais": pais(lon, lat), "v": len(vs)}
    if a.get("types"): e["t"] = TIPOS.get(a["types"][0], a["types"][0])
    if vs: e["r"] = ref_lid(sorted(a["verses"], key=lambda v: v["sort"])[0]["osis"])
    if orig: e["o"], e["p"], e["st"] = orig
    sc = ma[mid].get("score", 0)
    e["seg"] = 3 if sc >= 500 else 2 if sc >= 200 else 1   # seguridad de la identificación
    lugares.append(e)
json.dump({"l": lugares}, open(os.path.join(DATOS, "lugares.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(lugares), "lugares;", sum(1 for e in lugares if e["n"] != e["en"]), "con nombre de la Reina-Valera")
for en in ("Ur", "Haran", "Bethel", "Megiddo", "Capernaum", "Philippi", "Laodicea", "Mount Sinai", "Jerusalem", "Nineveh", "Patmos"):
    for e in lugares:
        if e["en"] == en: print(e); break
