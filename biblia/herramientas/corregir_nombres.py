#!/usr/bin/env python3
"""Corrige nombres propios cortados o en inglés en los datos ya generados (sin volver a bajar las fuentes).

Problema: al sacar el nombre en español de la Reina-Valera 1909 se cortaba en la primera letra con acento
circunflejo o en el guion: «Achâb» quedaba «Ach», «Ezechîas» → «Ezech», «Rachêl» → «Rach», «Beth-lehem» → «Beth».
Además, unos 300 personajes sin número Strong salían con su nombre en inglés (Cyrus, Amorite…).

Qué hace:
  1. Con la alineación palabra por palabra (datos/il/<libro>.json) busca la forma completa en la RV 1909.
  2. La pasa al español de hoy: en la RV 1909, «ch» + vocal con ^ suena «k» (Achâb → Acab, Rachêl → Raquel,
     Ezechîas → Ezequías); th → t, ph → f; sin acentos circunflejos.
  3. Arregla datos/il/lex-h.json, lex-g.json (diccionario y tarjetas), datos/descendencia.json y datos/lugares.json.
Se puede correr varias veces: lo ya corregido no se vuelve a tocar.
Uso: python3 herramientas/corregir_nombres.py   (desde la carpeta biblia)   — luego subir VD en las páginas.
"""
import json, re, os, sys, collections, difflib, unicodedata

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos")
LETRA = "A-Za-zÁÉÍÓÚáéíóúÜüÑñâêîôûÂÊÎÔÛ"
CIRC = "âêîôûÂÊÎÔÛ"
ESPECIALES = {  # formas de hoy que no salen de las reglas (Reina-Valera 1960)
    "Bet-lehem": "Belén", "Issacar": "Isacar", "Siquem": "Siquem", "Molequet": "Moloc", "Chiriat": "Quiriat",
    "Caran": "Harán", "Cam": "Cam", "Staquis": "Estaquis", "Tiquico": "Tíquico", "Jaquin": "Jaquín",
    "Maquir": "Maquir", "Aquis": "Aquis", "Micas": "Micaía", "Quio": "Quío", "Kiriat-jearim": "Quiriat-jearim", "Joaquin": "Joaquín", "Absalom": "Absalón", "Fallu": "Falú",
}
INGLES = {  # personajes sin número Strong cuyo nombre quedó en inglés
    "Cyrus": "Ciro", "Artaxerxes": "Artajerjes", "Amorite": "amorreo", "Arkite": "araceo", "Arvadite": "arvadeo",
    "Canaanitish woman": "mujer cananea", "Concubine the Aramitess": "concubina siria", "Holy Spirit": "Espíritu Santo",
    "Chedorlaomer": "Quedorlaomer", "Chemosh": "Quemos", "Ashtoreth": "Astoret", "Baal-zebub": "Baal-zebub",
    "Candace": "Candace", "Bezaleel": "Bezaleel", "Adoni-bezek": "Adoni-bezec", "Adoni-zedek": "Adonisedec",
    "Carchemish": "Carquemis", "Chushan-rishathaim": "Cusan-risataim", "Jahath": "Jahat",
    "Pharaoh-nechoh": "Faraón Necao", "Pharaoh-hophra": "Faraón Hofra", "Pharaoh": "Faraón",
}

def moderno(w):
    """RV 1909 → ortografía de hoy."""
    x = w
    # «ch» + vocal con ^ = sonido k
    x = re.sub(r"([Cc])h([âÂ])", lambda m: ("C" if m.group(1) == "C" else "c") + "a", x)
    x = re.sub(r"([Cc])h([ôÔ])", lambda m: ("C" if m.group(1) == "C" else "c") + "o", x)
    x = re.sub(r"([Cc])h([ûÛ])", lambda m: ("C" if m.group(1) == "C" else "c") + "u", x)
    x = re.sub(r"([Cc])h([êÊ])", lambda m: ("Qu" if m.group(1) == "C" else "qu") + "e", x)
    x = re.sub(r"([Cc])h([îÎ])", lambda m: ("Qu" if m.group(1) == "C" else "qu") + "i", x)
    x = re.sub(r"([Cc])h(?=$|-|[^aeiouáéíóúAEIOUÁÉÍÓÚh])", lambda m: m.group(1), x)  # Lamech → Lamec
    for a, b in zip("âêîôûÂÊÎÔÛ", "aeiouAEIOU"): x = x.replace(a, b)
    x = re.sub(r"[Pp]h", lambda m: "F" if m.group(0)[0] == "P" else "f", x)
    x = re.sub(r"([Tt])h", lambda m: m.group(1), x)
    if re.search(r"(?:[^aeiou]|qu)ias$", x) and not re.search(r"[áéíóú]", x): x = x[:-3] + "ías"
    return ESPECIALES.get(x, x)

PREFIJOS = [("Tower of ", "torre de "), ("Valley of ", "valle de "), ("Mount ", "monte "), ("Pool of ", "estanque de "),
            ("Brook ", "arroyo "), ("Wilderness of ", "desierto de "), ("Sea of ", "mar de "), ("Plain of ", "llanura de ")]
def en_es(en):
    """Nombre de lugar en inglés → (prefijo en español, nombre con la ortografía de hoy)."""
    pre = ""
    for a, b in PREFIJOS:
        if en.startswith(a): pre, en = b, en[len(a):]; break
    x = moderno(en.replace("ch", "ch"))
    x = re.sub(r"[Ss]h", lambda m: "S" if m.group(0)[0] == "S" else "s", x)
    x = re.sub(r"(?<=[a-z])ah(?=$|-)", "a", x)
    return pre, ESPECIALES.get(x, x)

def clave(s):
    """Para comparar dos escrituras del mismo nombre (Boquim = Bochim, Siquem = Sechem)."""
    x = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()
    for a, b in (("qu", "k"), ("ch", "k"), ("c", "k"), ("sh", "s"), ("z", "s"), ("ph", "f"), ("-", ""), ("y", "i")): x = x.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", x)

def parecidos(a, b):
    ka, kb = clave(a), clave(b)
    return abs(len(ka) - len(kb)) <= 1 and difflib.SequenceMatcher(None, ka, kb).ratio() >= 0.75

LEX = {}
POR_STRONG = {"H4601": "Maaca", "H1024": "Bet-marcabot", "H7157": "Quiriat-jearim", "H5864": "Iim", "H5593": "Saf",
              "H204": "On", "H1010": "Bet-baal-meón", "H3112": "Joaquín", "G2536": "Cainán",
              "H4316": "Micaía", "H4317": "Micael", "H4352": "Maqui", "H2419": "Hiel"}
# personajes con el número Strong de otro (error de los datos de origen): (nombre, primera cita) → (nombre, Strong)
PARCHES = {("Israel", "genesis.25.26"): ("Jacob (Israel)", "H3290"), ("Jacob (Israel)", "mateo.1.15"): ("Jacob", "G2384"),
           ("Judá", "genesis.30.6"): ("Dan", "H1835"), ("Samuel", "genesis.29.33"): ("Simeón", "H8095"),
           ("Seba", "genesis.25.2"): ("Jocsán", "H3370"), ("Gad", "genesis.1.1"): ("Dios", "H430"),
           ("Naggai", "lucas.3.26"): ("Nagai", "G3477"), ("Mich", "daniel.10.13"): ("Miguel", "H4317")}
NO_TOCAR = {"H3068", "H3069", "H136", "H430"}   # Yahweh, Adonay, Elohim: tienen su propia explicación
def clave_tr(s):
    x = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()
    for a, b in (("qu", "k"), ("ch", "k"), ("c", "k"), ("sh", "s"), ("ts", "s"), ("z", "s"), ("ph", "f"), ("v", "b"), ("j", "h"), ("y", "i"), ("-", ""), ("'", "")):
        x = x.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", x.replace("h", ""))
def parecido_tr(nombre, pronuncia):
    return difflib.SequenceMatcher(None, clave_tr(nombre), clave_tr(pronuncia)).ratio()

def sin_acento(s): return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()

# ---- forma completa de cada número Strong en la RV 1909 (por la alineación)
def alineacion():
    idx = json.load(open(f"{B}/indice.json"))
    AL = collections.defaultdict(collections.Counter); TX = {}
    for b in idx:
        d = json.load(open(f"{B}/{b['id']}.json")); il = json.load(open(f"{B}/il/{b['id']}.json"))
        for ci, cap in enumerate(d["caps"]):
            txt = {v["v"]: v["t"] for v in cap["versos"]}
            for v, t in txt.items(): TX[f"{b['id']}.{ci+1}.{v}"] = t
            if ci >= len(il["c"]): continue
            for fila in il["c"][ci]:
                if len(fila) < 3 or not txt.get(fila[0]): continue
                t = txt[fila[0]]
                for s, e, wi in fila[2]:
                    if wi < len(fila[1]): AL[fila[1][wi][2]][t[s:e]] += 1
    return AL, TX

def completo(tok, spans):
    """«Ach» + ["Achâb", "de Achâb"…] → "Achâb" (solo si lo que sigue tiene ^ o un guion)."""
    c = collections.Counter()
    pat = re.compile(rf"(?<![{LETRA}]){re.escape(tok)}((?:[{LETRA}]|-(?=[{LETRA}]))+)")
    for sp, n in spans.items():
        for m in pat.finditer(sp):
            if re.search(f"[{CIRC}]", m.group(1)) or m.group(1).startswith("-"): c[tok + m.group(1)] += n
    return c.most_common(1)[0][0] if c else None

# nombres en español escritos a mano (no se tocan)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from personajes_es import P as _CUR
    PROTEGIDOS = {c["es"] for c in _CUR}
except Exception:
    PROTEGIDOS = set()

# significados que en la Reina-Valera 1909 usan una palabra que hoy se entiende distinto (léxico y palabras clave)
SIGNIFICADOS = {"H1366": "territorio, frontera, límite (la Reina-Valera 1909 dice «término»)",
                "H1379": "poner límites, marcar la frontera"}

def significados():
    for arch in ("il/lex-h.json", "claves.json"):
        ruta = f"{B}/{arch}"; d = json.load(open(ruta)); n = 0
        for k, s in SIGNIFICADOS.items():
            e = d.get(k) if arch.startswith("il/") else d.get("h", {}).get(k[1:])
            if e is not None and e.get("s") != s: e["s"] = s; n += 1
        if n: json.dump(d, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(arch, "significados actualizados:", n)

def main():
    significados()
    AL, TX = alineacion()
    cambios = {}   # Strong -> (viejo, nuevo)
    for arch in ("lex-h.json", "lex-g.json"):
        ruta = f"{B}/il/{arch}"; lex = json.load(open(ruta)); n = 0
        for k, e in lex.items():
            toks = [x.strip() for x in (e.get("s") or "").split(",")]
            if not toks[0] or not toks[0][0].isupper(): continue
            full = completo(toks[0], AL.get(k, {}))
            if not full: continue
            nuevo = moderno(full)
            if nuevo == toks[0]: continue
            cambios[k] = (toks[0], nuevo); toks[0] = nuevo
            e["s"] = ", ".join(t for t in toks if t); n += 1
        # nombres que la alineación cambió por otra palabra del versículo («Abida» → «Enech», «Elisabet» → «tomóse»)
        n2 = 0
        for k, e in lex.items():
            if e.get("t") not in ("p", "l") or k in NO_TOCAR: continue
            toks = [x.strip() for x in (e.get("s") or "").split(",")]
            p = e.get("p") or ""
            if not toks[0] or not p or k in cambios: continue
            if parecido_tr(toks[0], p) >= 0.5: continue
            spans = collections.Counter()
            for sp, c in AL.get(k, {}).items():
                for w in re.findall(rf"[A-ZÁÉÍÓÚÑ][{LETRA}-]+", sp): spans[moderno(w)] += c
            mejor = max(spans, key=lambda w: parecido_tr(w, p), default=None)
            if e.get("n", 0) > 60: continue
            actual = spans.get(moderno(toks[0]), 0)
            if mejor and parecido_tr(mejor, p) >= 0.75 and not (actual >= 5 and actual >= 3 * spans[mejor]):
                nuevo = moderno(mejor)
            elif not actual and not toks[0][0].isupper() and e.get("n", 0) <= 20:
                nuevo = p[0].upper() + p[1:]          # no hay nombre en el versículo: su pronunciación
            else: continue
            cambios[k] = (toks[0], nuevo); toks[0] = nuevo; e["s"] = ", ".join(t for t in toks if t); n2 += 1
        n3 = 0
        for k, e in lex.items():
            toks = [x.strip() for x in (e.get("s") or "").split(",")]
            nuevo = POR_STRONG.get(k) or (moderno(toks[0]) if e.get("t") in ("p", "l", "g") and toks[0][:1].isupper() and k not in NO_TOCAR else toks[0])
            if nuevo != toks[0]:
                cambios.setdefault(k, (toks[0], nuevo)); cambios[k] = (cambios[k][0], nuevo)
                toks[0] = nuevo; e["s"] = ", ".join(t for t in toks if t); n3 += 1
        json.dump(lex, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(arch, "nombres cortados:", n, "· cambiados por otra palabra:", n2, "· ortografía de hoy:", n3)
        LEX.update(lex)

    # ---- personajes
    ruta = f"{B}/descendencia.json"; D = json.load(open(ruta)); P = D["p"]; n1 = n2 = 0
    # parches de personajes cambiados
    datos_jacob = {}
    for p in P:
        clave_p = (p["n"], p.get("r"))
        if clave_p == ("Jacob (Israel)", "mateo.1.15"):
            for c in ("funcion", "edad", "edad_cita", "siglo"): 
                if c in p: datos_jacob[c] = p.pop(c)
    for p in P:
        clave_p = (p["n"], p.get("r"))
        nuevo = PARCHES.get(clave_p)
        if p["n"] == "Medan" and p.get("r") == "genesis.25.2" and p.get("h"): nuevo = ("Madián", "H4080")
        if p["n"] == "Milca" and p.get("r") == "genesis.11.29" and not p.get("h"): nuevo = ("Isca", "H3252")
        if not nuevo: continue
        p["n"], p["st"] = nuevo
        lx = LEX.get(nuevo[1])
        if lx: p["o"], p["p"] = lx["l"], lx["p"]
        if nuevo[0] == "Jacob (Israel)": p.update(datos_jacob)
        n2 += 1
    for p in P:
        st = p.get("st")
        if st in cambios and p["n"] == cambios[st][0]: p["n"] = cambios[st][1]; n1 += 1
        elif not st and p["n"] in INGLES: p["n"] = INGLES[p["n"]]; n2 += 1
        elif not st and p.get("r") in TX and p["n"] not in PROTEGIDOS and p["n"] not in INGLES.values() and p["n"][:1].isupper() and not re.search(r"[áéíóúñü]", p["n"], re.I):
            # nombre en inglés: buscar en su primer versículo la palabra de la RV más parecida
            par = re.search(r"\((.*)\)$", p["n"])
            if par and not re.search(r"\b(son|daughter|wife|of|the|Family|Head|Prince|King)\b", par.group(1)): continue
            base = re.sub(r"\s*\(.*\)$", "", p["n"])
            if " " in base or re.search(rf"(?<![{LETRA}]){re.escape(base)}(?![{LETRA}])", TX[p["r"]]): continue
            cand = set(re.findall(rf"(?<![{LETRA}])[A-ZÁÉÍÓÚÑ][{LETRA}-]+", TX[p["r"]][1:]))
            def norm(s): return clave(moderno(s))
            mejor = max(cand, key=lambda c: difflib.SequenceMatcher(None, norm(base), norm(c)).ratio(), default=None)
            ini = lambda w: norm(w).lstrip("h")[:1]
            if mejor and ini(base) == ini(mejor) and difflib.SequenceMatcher(None, norm(base), norm(mejor)).ratio() >= 0.75 and moderno(mejor) != p["n"]:
                p["n"] = moderno(mejor); n2 += 1
    for p in P:
        if p["n"] not in PROTEGIDOS:
            m = moderno(p["n"])
            if m != p["n"]: p["n"] = m; n1 += 1
    # «hijo de …» para los que se llaman igual
    rep = collections.Counter(p["n"] for p in P)
    for p in P:
        p.pop("q", None)
        if rep[p["n"]] > 1 and p.get("pa"):
            p["q"] = ("hija de " if p["g"] == "f" else "hijo de ") + P[p["pa"][0]]["n"]
    json.dump(D, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("descendencia.json: cortados", n1, "· en inglés", n2)

    # ---- lugares de los mapas (aquí también está el nombre en inglés para comprobar)
    ruta = f"{B}/lugares.json"; L = json.load(open(ruta)); n = 0
    for x in L["l"]:
        st = x.get("st"); en = re.sub(r"\s+\d+$", "", x.get("en") or "")
        cand = None
        if st in cambios and x["n"] == cambios[st][0]: cand = cambios[st][1]
        elif en and x["n"] != en and sin_acento(en).startswith(sin_acento(x["n"])) and en[len(x["n"]):][:1] == "-":
            full = completo(x["n"], AL.get(st, {})) if st else None
            cand = moderno(full) if full else None
        else: continue
        ref = en_es(en) if en else None
        if ref:
            pre, nom = ref
            if not cand or not parecidos(cand, nom): cand = nom
            cand = pre + cand
        if cand and cand != x["n"]: x["n"] = cand; n += 1
    for x in L["l"]:
        m = moderno(x["n"])
        if m != x["n"]: x["n"] = m; n += 1
    json.dump(L, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("lugares.json: corregidos", n)

    # ---- fichas del diccionario: nombres de parientes («padre de: Ochôzías») con la ortografía de hoy
    n = 0
    carpeta = f"{B}/il/det"
    for arch in sorted(os.listdir(carpeta)):
        ruta = os.path.join(carpeta, arch); D = json.load(open(ruta)); cambio = False
        for k, e in D.items():
            for per in e.get("per", []) if isinstance(e, dict) else []:
                for rel in per.get("rel", []):
                    for par in rel[1]:
                        nuevo = POR_STRONG.get(par[0]) or (LEX.get(par[0], {}).get("s", "").split(",")[0].strip() if par[0] in cambios else "") or moderno(par[1])
                        if nuevo and nuevo != par[1]: par[1] = nuevo; cambio = True; n += 1
        if cambio: json.dump(D, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("fichas del diccionario: nombres de parientes", n)

if __name__ == "__main__":
    main()
