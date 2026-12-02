#!/usr/bin/env python3
"""Personajes y descendencia (Theographic Bible Metadata, CC BY-SA 4.0) con nombres en español
(tomados de la Reina-Valera por medio del número Strong de cada nombre) y datos de personajes_es.py.
Uso: python3 genealogia.py <carpeta datos>"""
import json, os, sys, re, difflib, collections
DATOS = sys.argv[1]
F = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, F)
from personajes_es import P as CURADOS
T = f"{F}/theo/json"
gente = json.load(open(f"{T}/people.json"))
versos = {r["id"]: r["fields"]["osisRef"] for r in json.load(open(f"{T}/verses.json"))}
indice = json.load(open(os.path.join(DATOS, "indice.json")))
OSIS_AT = ["Gen","Exod","Lev","Num","Deut","Josh","Judg","Ruth","1Sam","2Sam","1Kgs","2Kgs","1Chr","2Chr","Ezra","Neh","Esth","Job","Ps","Prov",
           "Eccl","Song","Isa","Jer","Lam","Ezek","Dan","Hos","Joel","Amos","Obad","Jonah","Mic","Nah","Hab","Zeph","Hag","Zech","Mal"]
OSIS_NT = ["Matt","Mark","Luke","John","Acts","Rom","1Cor","2Cor","Gal","Eph","Phil","Col","1Thess","2Thess","1Tim","2Tim","Titus","Phlm","Heb","Jas",
           "1Pet","2Pet","1John","2John","3John","Jude","Rev"]
OSIS = OSIS_AT + OSIS_NT
LID = {o: b["id"] for o, b in zip(OSIS, indice)}
ORD = {o: i for i, o in enumerate(OSIS)}
lexh = json.load(open(os.path.join(DATOS, "il", "lex-h.json")))
lexg = json.load(open(os.path.join(DATOS, "il", "lex-g.json")))
def cargar_js(r):
    t = open(r, encoding="utf-8").read(); return json.loads(t[t.index("{"):t.rindex("}") + 1])
SH = cargar_js(f"{F}/strongs/hebrew/strongs-hebrew-dictionary.js"); SG = cargar_js(f"{F}/strongs/greek/strongs-greek-dictionary.js")

# números Strong de nombres de persona -> versículos donde aparecen
nombre_versos = collections.defaultdict(set)
for o, b in zip(OSIS, indice):
    d = json.load(open(os.path.join(DATOS, "il", f"{b['id']}.json")))
    for ci, cap in enumerate(d["c"]):
        for fila in cap:
            if len(fila) < 2: continue
            for w in fila[1]:
                k = w[2]
                lx = lexh.get(k) if k.startswith("H") else lexg.get(k)
                if lx and lx.get("t") == "p": nombre_versos[k].add(f"{o}.{ci+1}.{fila[0]}")

def kjv_nombre(k):
    d = (SH if k.startswith("H") else SG).get(k, {})
    return re.split(r"[ ,.;(]", (d.get("kjv_def") or d.get("strongs_def") or "").strip())[0]

por_id = {r["id"]: r["fields"] for r in gente}
ids = list(por_id)
pos = {i: n for n, i in enumerate(ids)}
def refs(f): return [versos[v] for v in f.get("verses", []) if v in versos]

def mejor_strong(f):
    vs = set(refs(f))
    if not vs: return None
    cuenta = collections.Counter()
    for v in vs:
        pass
    cand = collections.Counter()
    for k, s in nombre_versos.items():
        n = len(s & vs)
        if n: cand[k] = n
    if not cand: return None
    en = f.get("name", "")
    def puntaje(k):
        sim = difflib.SequenceMatcher(None, en.lower(), kjv_nombre(k).lower()).ratio()
        return cand[k] / len(vs) + 1.5 * sim
    k = max(cand, key=puntaje)
    sim = difflib.SequenceMatcher(None, en.lower(), kjv_nombre(k).lower()).ratio()
    return k if sim >= 0.5 else None

def es_nombre(k):
    lx = lexh.get(k) if k.startswith("H") else lexg.get(k)
    s = (lx or {}).get("s", "")
    return s.split(",")[0].strip() if s else ""

# datos curados: buscar a la persona por nombre en inglés y por un versículo
curado = {}
def nombres_de(f): return [f.get("name", "")] + [x.strip() for x in (f.get("alsoCalled") or "").split(",") if x.strip()]
PADRE = {("Jehoram", "2Kgs.8.17"): "Jehoshaphat", ("Jehoram", "2Kgs.3.1"): "Ahab", ("Ahaziah", "2Kgs.8.26"): "Jehoram|Joram",
         ("Ahaziah", "1Kgs.22.51"): "Ahab", ("Joash", "2Kgs.12.1"): "Ahaziah", ("Jehoash", "2Kgs.13.10"): "Jehoahaz",
         ("Jehoahaz", "2Kgs.23.31"): "Josiah", ("Jehoahaz", "2Kgs.13.1"): "Jehu", ("Jeroboam", "2Kgs.14.23"): "Joash|Jehoash",
         ("Jeroboam", "1Kgs.14.20"): "Nebat", ("Zechariah", "2Kgs.15.8"): "Jeroboam", ("Zechariah", "Zech.1.1"): "Berechiah",
         ("John", "Luke.3.2"): "Zacharias|Zechariah", ("James", "Matt.10.2"): "Zebedee", ("James", "Matt.10.3"): "Alphaeus"}
def padres(i): return [n for x in por_id[i].get("father", []) if x in por_id for n in nombres_de(por_id[x])]
for c in CURADOS:
    exactos = [i for i in ids if c["en"] in nombres_de(por_id[i]) and i not in curado]
    pc = PADRE.get((c["en"], c["ref"]))
    if pc:
        con = [i for i in exactos if set(padres(i)) & set(pc.split("|"))]
        if con: exactos = con
    cap = ".".join(c["ref"].split(".")[:2]) + "."
    elegido = None
    for paso in (lambda i: c["ref"] in refs(por_id[i]), lambda i: any(r.startswith(cap) for r in refs(por_id[i]))):
        cand = sorted([i for i in exactos if paso(i)], key=lambda i: -por_id[i].get("verseCount", 0))
        if cand: elegido = cand[0]; break
    if elegido is None:
        def sim(i): return max(difflib.SequenceMatcher(None, c["en"].lower(), n.lower()).ratio() for n in nombres_de(por_id[i]))
        cand = sorted([i for i in ids if c["ref"] in refs(por_id[i]) and i not in curado], key=lambda i: -sim(i))
        if cand and sim(cand[0]) >= 0.75: elegido = cand[0]
    if elegido is None and exactos:
        elegido = max(exactos, key=lambda i: por_id[i].get("verseCount", 0))
    if elegido: curado[elegido] = c
    else: print("sin pareja:", c["en"], c["ref"])

def primera(f):
    rs = refs(f)
    if not rs: return ""
    rs.sort(key=lambda r: (ORD.get(r.split(".")[0], 99), int(r.split(".")[1]), int(r.split(".")[2])))
    o, c, v = rs[0].split(".")
    return f"{LID.get(o, o)}.{c}.{v}"

salida = []
sin_es = 0
for i in ids:
    f = por_id[i]
    k = mejor_strong(f)
    if k and i in curado and difflib.SequenceMatcher(None, curado[i]["en"].lower(), kjv_nombre(k).lower()).ratio() < 0.5: k = None
    nombre = curado[i]["es"] if i in curado else (es_nombre(k) if k else "")
    if not nombre:
        nombre = f.get("displayTitle") or f.get("name"); sin_es += 1
    lx = (lexh.get(k) if k and k.startswith("H") else lexg.get(k)) if k else None
    e = {"n": nombre, "g": "f" if f.get("gender") == "Female" else "m"}
    if f.get("father"): e["pa"] = [pos[x] for x in f["father"] if x in pos]
    if f.get("mother"): e["ma"] = [pos[x] for x in f["mother"] if x in pos]
    if f.get("children"): e["h"] = [pos[x] for x in f["children"] if x in pos]
    if f.get("partners"): e["c"] = [pos[x] for x in f["partners"] if x in pos]
    if f.get("verseCount"): e["v"] = f["verseCount"]
    r = primera(f)
    if r: e["r"] = r
    if lx: e["o"] = lx["l"]; e["p"] = lx["p"]; e["st"] = k
    if f.get("birthYear"): e["b"] = int(f["birthYear"])
    if f.get("deathYear"): e["d"] = int(f["deathYear"])
    if i in curado:
        x = {kk: vv for kk, vv in curado[i].items() if kk not in ("en", "ref", "es")}
        e.update(x)
    salida.append(e)

# nombres repetidos: añadir "hijo/hija de …"
rep = collections.Counter(e["n"] for e in salida)
for e in salida:
    if rep[e["n"]] > 1 and e.get("pa"):
        padre = salida[e["pa"][0]]["n"]
        e["q"] = ("hija de " if e["g"] == "f" else "hijo de ") + padre
json.dump({"p": salida}, open(os.path.join(DATOS, "descendencia.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(salida), "personas;", sin_es, "sin nombre en español;", len(curado), "con datos curados")
for nom in ("Enós", "Joás (de Israel)", "Pedro", "Tadeo (Judas hijo de Jacobo)", "David"):
    for e in salida:
        if e["n"] == nom and e.get("funcion"): print({k: v for k, v in e.items() if k not in ("h",)}); break
