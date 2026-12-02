#!/usr/bin/env python3
"""Detalle profundo del diccionario (se carga al abrir una palabra).

Fuentes originales usadas (todas abiertas y citables):
  · Léxicos de STEPBible.org (Tyndale House, Cambridge; CC BY 4.0), github.com/STEPBible/STEPBible-Data
      TBESH: Brown-Driver-Briggs (BDB, 1906) abreviado, para el hebreo y el arameo
      TBESG: Abbott-Smith, «Manual Greek Lexicon of the New Testament» (1922), para el griego
      TIPNR: personas y lugares, con padres, hijos, cónyuges, época y todas las citas
  · Diccionario de James Strong (1890, dominio público), vía Open Scriptures
  · Texto: Códice de Leningrado (OSHB) y Códice Sinaítico; traducciones: Reina-Valera 1909 y la traducción moderna de este sitio

Uso: python3 -I detalle_diccionario.py <carpeta biblia> <carpeta fuentes (con STEPBible-Data)>
Salida: datos/il/det/h-<n>.json y g-<n>.json (bloques de 250 números de Strong) y datos/il/estudios.json.
También completa en lex-h.json / lex-g.json las palabras que no tenían significado, con su traducción en la Reina-Valera
(correr este script después de lexico.py).
"""
import json, os, re, sys, collections, html

RAIZ, FUENTES = sys.argv[1], sys.argv[2]
DATOS = os.path.join(RAIZ, "datos")
STEP = os.path.join(FUENTES, "STEPBible-Data")
BLOQUE = 250

LEX = {t: json.load(open(os.path.join(DATOS, "il", f"lex-{t}.json"), encoding="utf-8")) for t in "hg"}
INDICE = json.load(open(os.path.join(DATOS, "indice.json"), encoding="utf-8"))
NOMBRE = {b["id"]: b["nombre"] for b in INDICE}
try:
    ESTUDIOS = json.load(open(os.path.join(RAIZ, "herramientas", "estudios_es.json"), encoding="utf-8"))
except FileNotFoundError:
    ESTUDIOS = {}

def norm(k):
    """H0430G → H430 ; G0026 → G26"""
    m = re.match(r"([HG])0*(\d+)", k or "")
    return m.group(1) + m.group(2) if m else None

# ---------- 1. Traducciones (Reina-Valera 1909 y moderna), libros y citas ----------
VACIAS = set("y e o u ni que el la los las lo un una unos unas de del a al en con por para se le les me te nos os su sus mi mis tu tus sobre".split())
def limpiar(s):
    p = re.sub(r"[^\w\- ]", " ", s).split()
    p = [x.strip("-") for x in p if x.strip("-")]
    while p and p[0].lower() in VACIAS: p.pop(0)
    while p and p[-1].lower() in VACIAS: p.pop()
    if not p or len(p) > 4: return ""
    return " ".join(p)

RV = collections.defaultdict(collections.Counter)
MO = collections.defaultdict(collections.Counter)
LIBROS = collections.defaultdict(collections.Counter)
CITAS = collections.defaultdict(list)
for b in INDICE:
    lid = b["id"]
    try:
        il = json.load(open(os.path.join(DATOS, "il", f"{lid}.json"), encoding="utf-8"))
        tx = json.load(open(os.path.join(DATOS, f"{lid}.json"), encoding="utf-8"))
    except FileNotFoundError:
        continue
    caps = {c["c"]: {v["v"]: v for v in c["versos"]} for c in tx["caps"]}
    for ci, cap in enumerate(il["c"]):
        for fila in cap:
            if len(fila) < 2: continue
            v, palabras = fila[0], fila[1]
            vt = caps.get(ci + 1, {}).get(v, {})
            vistos = set()
            for w in palabras:
                k = w[2] if len(w) > 2 else None
                if not k: continue
                LIBROS[k][lid] += 1
                if k not in vistos:
                    vistos.add(k)
                    if len(CITAS[k]) < 400: CITAS[k].append(f"{lid}.{ci+1}.{v}")
            for campo, destino, al in (("t", RV, fila[2] if len(fila) > 2 else []), ("m", MO, fila[3] if len(fila) > 3 else [])):
                texto = vt.get(campo, "")
                for s, e, i in al:
                    if i < len(palabras) and len(palabras[i]) > 2 and palabras[i][2]:
                        while s > 0 and (texto[s-1].isalnum() or texto[s-1] == "-"): s -= 1
                        while e < len(texto) and (texto[e].isalnum() or texto[e] == "-"): e += 1
                        t = limpiar(texto[s:e]); kk = palabras[i][2]
                        lx = LEX["h" if kk[0] == "H" else "g"].get(kk, {})
                        if t and not lx.get("t") and t not in ("Dios", "Señor", "Jehová", "Yahweh", "Jesús", "Cristo", "Espíritu"): t = t.lower()
                        if t: destino[kk][t] += 1

def mejores(c, maximo=10):
    if not c: return []
    top = c.most_common(1)[0][1]; tot = sum(c.values())
    return [[w, n] for w, n in c.most_common(maximo) if (n >= 2 and n >= top * .02) or tot <= 3 or n >= top * .5]

# ---------- 2. Gramática ----------
GRAM = {
    "N-M": "sustantivo masculino", "N-F": "sustantivo femenino", "N-N": "sustantivo neutro", "N": "sustantivo", "N-M/F": "sustantivo masculino o femenino",
    "N-M/N": "sustantivo masculino o neutro", "V": "verbo", "A": "adjetivo", "A-M": "adjetivo masculino", "A-F": "adjetivo femenino", "Adv": "adverbio", "ADV": "adverbio",
    "Prep": "preposición", "PREP": "preposición", "Conj": "conjunción", "CONJ": "conjunción", "Intj": "interjección", "INJ": "interjección",
    "Intg": "interrogativo", "DemP": "pronombre demostrativo", "Cond": "partícula condicional", "COND": "partícula condicional", "Neg": "partícula negativa",
    "Part": "partícula", "PRT": "partícula", "PRT-N": "partícula negativa", "D": "pronombre demostrativo", "P-1": "pronombre personal (1.ª persona)",
    "P-2": "pronombre personal (2.ª persona)", "A-NUI": "número (indeclinable)", "N-PRI": "nombre propio indeclinable", "N-LI": "letra",
    "N-M-P": "nombre propio de hombre", "N-F-P": "nombre propio de mujer", "N--L": "nombre de lugar", "N-F-L": "nombre de lugar", "N-M-L": "nombre de lugar",
    "N--LG": "nombre de lugar y de su pueblo", "N--PG": "nombre de pueblo o familia", "N-M-T": "título o nombre", "N--T": "título o nombre", "N--TG": "nombre de grupo", "A--LG": "adjetivo de lugar o pueblo",
}
def gramatica(cod):
    if not cod: return ""
    idi, _, resto = cod.partition(":")
    g = GRAM.get(resto, "")
    if idi == "A" and g: g += " (arameo)"
    return g

# ---------- 3. Léxicos BDB (hebreo) y Abbott-Smith (griego) ----------
def texto_plano(s):
    s = re.sub(r"<ref=['\"]([^'\"]+)['\"]>.*?</ref>", lambda m: m.group(1).replace(".", " ", 1).replace(".", ":"), s)
    s = re.sub(r"<(br|BR)\s*/?>", "\n", s)
    s = re.sub(r"</?(?!b>|/b>|i>|/i>)[^>]+>", "", s)
    s = s.replace("__", "")
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    return "\n".join(x.strip() for x in s.split("\n") if x.strip())

DEF, GR, LXX = {}, {}, {}
for arch, t in (("TBESH", "h"), ("TBESG", "g")):
    ruta = [f for f in os.listdir(os.path.join(STEP, "Lexicons")) if f.startswith(arch)][0]
    for linea in open(os.path.join(STEP, "Lexicons", ruta), encoding="utf-8"):
        c = linea.rstrip("\n").split("\t")
        if len(c) < 8 or not re.match(r"[HG]\d{4}", c[0]): continue
        k = norm(c[0])
        if k in DEF: continue          # la primera fila es la entrada principal
        if " a Name of" in c[1] or " a Part of" in c[1]: continue
        d = texto_plano(c[7])
        if t == "g":
            m = re.search(r"\[in LXX (?:chiefly |mostly |often |also )*for ([^;\]]+)", d)
            if m:
                heb = re.findall(r"[א-תְ-ׇ֑-֯]+(?:[ ־][א-תְ-ׇ]+)?", m.group(1))
                if heb: LXX[k] = list(dict.fromkeys(heb))[:6]
            d = re.sub(r"\s*\(AS\)\s*$", "", d)
        if len(d) > 2400: d = d[:2400].rsplit("\n", 1)[0] + "\n…"
        DEF[k] = d; GR[k] = gramatica(c[5])

# ---------- 4. Personas y lugares (TIPNR) ----------
EPOCA = {
    "the time before the Flood": "antes del diluvio", "the time of the Patriarchs": "tiempo de los patriarcas",
    "the time of Egypt and Wilderness": "tiempo de Egipto y del desierto", "before Israel's Monarchy": "tiempo de los jueces (antes de los reyes)",
    "the time of United Monarchy": "reino unido (Saúl, David y Salomón)", "the time of Divided Monarchy": "reino dividido (Israel y Judá)",
    "the time of Exile and Return": "exilio y regreso", "the time of the New Testament": "tiempo del Nuevo Testamento",
}
OFICIO = {"Man": "hombre", "Woman": "mujer", "Male": "hombre", "Female": "mujer", "Levite": "levita", "Warrior": "guerrero", "King": "rey", "Queen": "reina",
    "Prophet": "profeta", "Prophetess": "profetisa", "Priest": "sacerdote", "High Priest": "sumo sacerdote", "Judge": "juez", "Apostle": "apóstol", "Singer": "cantor",
    "Pharaoh": "faraón", "Giant": "gigante", "Edomite": "edomita", "Arabian": "árabe", "Gatekeeper": "portero", "Official": "funcionario", "Governor": "gobernador",
    "Disciple": "discípulo", "Christian": "cristiano", "Benjamite": "benjamita", "Ammonite": "amonita", "Moabite": "moabita", "Egyptian": "egipcio",
    "Philistine": "filisteo", "Canaanite": "cananeo", "Persian": "persa", "Babylonian": "babilonio", "Assyrian": "asirio", "Midianite": "madianita",
    "Horite": "horeo", "Aramean": "arameo", "Hittite": "heteo", "Gentile": "gentil", "Roman": "romano", "Greek": "griego", "Jew": "judío",
    "Jacob's son": "hijo de Jacob", "David's son": "hijo de David", "David's brother": "hermano de David", "David's compatriot": "compañero de David", "David's wife": "esposa de David"}
REL = [("son of", "hijo de"), ("daughter of", "hija de"), ("a brother of", "hermano de"), ("brother of", "hermano de"), ("a sister of", "hermana de"), ("sister of", "hermana de"),
       ("husband of", "esposo de"), ("wife of", "esposa de"), ("married to", "casado con"), ("father of", "padre de"), ("mother of", "madre de"),
       ("had concubines", "tuvo por concubinas a"), ("had concubine", "tuvo por concubina a"), ("descendant of", "descendiente de"), ("ancestor of", "antepasado de")]

def nombre_es(dk):
    k = norm(dk)
    if not k: return None
    e = LEX["h" if k[0] == "H" else "g"].get(k)
    if not e: return None
    # el nombre como lo escribe la Reina-Valera 1909 (la forma con mayúscula más usada)
    for w, n in (RV.get(k) or collections.Counter()).most_common(6):
        if w[:1].isupper() and " " not in w: return w
    s = re.split(r"[,:;(«]", e.get("s") or "")[0].strip()
    return (s[:1].upper() + s[1:]) if s else e.get("p")

def ref_osis(r):
    m = re.match(r"(\w+)\.(\d+)\.(\d+)", r or "")
    return m and OSIS2ID.get(m.group(1)) and f"{OSIS2ID[m.group(1)]}.{m.group(2)}.{m.group(3)}"

OSIS = ["Gen","Exo","Lev","Num","Deu","Jos","Jdg","Rut","1Sa","2Sa","1Ki","2Ki","1Ch","2Ch","Ezr","Neh","Est","Job","Psa","Pro","Ecc","Sng","Isa","Jer","Lam","Ezk","Dan",
        "Hos","Jol","Amo","Oba","Jon","Mic","Nam","Hab","Zep","Hag","Zec","Mal","Mat","Mrk","Luk","Jhn","Act","Rom","1Co","2Co","Gal","Eph","Php","Col","1Th","2Th",
        "1Ti","2Ti","Tit","Phm","Heb","Jas","1Pe","2Pe","1Jn","2Jn","3Jn","Jud","Rev"]
OSIS2ID = {o: b["id"] for o, b in zip(OSIS, INDICE)}

PER = collections.defaultdict(list)
ruta = os.path.join(STEP, "Proper Nouns", os.listdir(os.path.join(STEP, "Proper Nouns"))[0])
tipo_bloque = ""
for linea in open(ruta, encoding="utf-8"):
    c = linea.rstrip("\n").split("\t")
    if c[0].startswith("$=========="): tipo_bloque = c[0].strip("$=").strip(); continue
    if not re.match(r"[^–\s][^@\t]*@[\w.]+-?\w*=[HG]\d", c[0]): continue
    m = re.match(r"[^@]+@([\w.]+)[^=]*=([HG]\d+\w*)", c[0])
    if not m: continue
    k = norm(m.group(2))
    resumen = next((x for x in c if x.startswith("#")), "")
    tipo = c[-1].strip() if c[-1].strip() else next((x.strip() for x in reversed(c) if x.strip() in ("Male", "Female", "Place", "Group", "Other", "Supernatural", "Time")), "")
    tipo = next((x.strip() for x in c if x.strip() in ("Male", "Female", "Place", "Group")), tipo)
    ent = {"r": ref_osis(m.group(1)) or ""}
    if tipo_bloque.startswith("PERSON") and tipo in ("Male", "Female"):
        desc = c[1].strip()
        ofi, _, ep = desc.partition(" living at ")
        ep = ep or (desc.partition(" living ")[2])
        ent["ep"] = EPOCA.get(ep.replace("at ", "", 1).strip(), "") or EPOCA.get(ep.strip(), "")
        ofi = ofi.strip()
        ent["of"] = OFICIO.get(ofi, "mujer" if tipo == "Female" else "hombre") if ofi not in ("Man", "Woman", "") else ("mujer" if tipo == "Female" else "hombre")
        rel = []
        for parte in re.split(r";\s*<br>|<br>", resumen):
            p = re.sub(r"\s+", " ", parte).strip()
            for en, es in REL:
                if p.startswith(en) or p.startswith("and " + en):
                    ks = re.findall(r'<strong="([HG]\d+\w*)">', p)
                    nombres = [[norm(x), nombre_es(x)] for x in ks]
                    nombres = [x for x in nombres if x[1]]
                    if nombres: rel.append([es, nombres])
                    break
        if rel: ent["rel"] = rel
        PER[k].append(ent)
    elif tipo_bloque.startswith("PLACE"):
        g = re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+)", linea)
        if g: ent["geo"] = [round(float(g.group(1)), 4), round(float(g.group(2)), 4)]
        cerca = re.search(r'A location near <strong="([HG]\d+\w*)">', resumen)
        if cerca and nombre_es(cerca.group(1)): ent["cerca"] = nombre_es(cerca.group(1))
        tribu = c[6].strip() if len(c) > 6 else ""
        if tribu.startswith("Tribe of "):
            ent["tribu"] = tribu[9:]
        PER[k].append(ent)

TRIBUS = {"Reuben": "Rubén", "Simeon": "Simeón", "Levi": "Leví", "Judah": "Judá", "Dan": "Dan", "Naphtali": "Neftalí", "Gad": "Gad", "Asher": "Aser",
          "Issachar": "Isacar", "Zebulun": "Zabulón", "Joseph": "José", "Benjamin": "Benjamín", "Manasseh": "Manasés", "Ephraim": "Efraín"}
for k, lista in PER.items():
    for e in lista:
        if "tribu" in e: e["tribu"] = TRIBUS.get(e["tribu"], e["tribu"])

# ---------- 5. Familia de palabras (las que vienen de esta) ----------
HIJAS = collections.defaultdict(list)
for t in "hg":
    for k, e in LEX[t].items():
        for o in e.get("o", []):
            if not e.get("x"): HIJAS[o].append(k)

# ---------- 6. Palabras sin significado en el léxico: se completa con su traducción en la Reina-Valera ----------
llenas = 0
FIJOS = {"H3068": "Yahweh: el nombre propio de Dios (YHWH)", "H3050": "Yah: forma breve del nombre de Dios (como en «aleluya»)"}
for k, v in FIJOS.items():
    if k in LEX["h"]: LEX["h"][k]["s"] = v; LEX["h"][k].pop("rv", None)
for t in "hg":
    for k, e in LEX[t].items():
        if e.get("s") or e.get("x"): continue
        r = mejores(RV.get(k), 3)
        r = [w for w, n in r if w not in ("YHWH",) and len(w) > 1]
        if r:
            e["s"] = ", ".join(r[:3]); e["rv"] = 1; llenas += 1
    json.dump(LEX[t], open(os.path.join(DATOS, "il", f"lex-{t}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("significados completados con la Reina-Valera:", llenas)

# ---------- 7. Armar bloques ----------
salida = collections.defaultdict(dict)
total = collections.Counter()
for t in "hg":
    for k, e in LEX[t].items():
        d = {}
        if GR.get(k): d["g"] = GR[k]
        if ESTUDIOS.get(k): d["es"] = ESTUDIOS[k]
        rv = mejores(RV.get(k)); mo = mejores(MO.get(k))
        if rv: d["rv"] = rv
        if mo: d["mo"] = mo
        if LIBROS.get(k):
            c = LIBROS[k]
            at = sum(n for b, n in c.items() if next((x["at"] for x in INDICE if x["id"] == b), True))
            d["li"] = c.most_common(6); d["at"] = at; d["nt"] = sum(c.values()) - at; d["nl"] = len(c)
        cit = CITAS.get(k, [])
        if cit:
            sel = [cit[0]] + ([cit[len(cit) // 2]] if len(cit) > 2 else []) + ([cit[-1]] if len(cit) > 1 else [])
            d["ej"] = list(dict.fromkeys(sel))
        if HIJAS.get(k): d["fam"] = HIJAS[k][:40]
        if LXX.get(k): d["lxx"] = LXX[k]
        if PER.get(k): d["per"] = PER[k][:40]; d["nper"] = len(PER[k])
        if DEF.get(k): d["def"] = DEF[k]
        if d:
            n = int(k[1:])
            salida[f"{t}-{n // BLOQUE}"][k] = d; total[t] += 1

carpeta = os.path.join(DATOS, "il", "det")
os.makedirs(carpeta, exist_ok=True)
for f in os.listdir(carpeta): os.remove(os.path.join(carpeta, f))
for nombre, d in salida.items():
    json.dump(d, open(os.path.join(carpeta, nombre + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump(sorted(k for k in ESTUDIOS if any(k in LEX[t] for t in "hg")), open(os.path.join(DATOS, "il", "estudios.json"), "w", encoding="utf-8"))
print("entradas con detalle:", dict(total), "bloques:", len(salida), "estudios en español:", len(ESTUDIOS))
