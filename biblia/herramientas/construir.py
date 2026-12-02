#!/usr/bin/env python3
"""Construye los datos de Biblia Raíces (66 libros) a partir de:
 - Hebreo: Open Scriptures Hebrew Bible (Códice de Leningrado / WLC), CC BY 4.0
 - Griego: Códice Sinaítico (siglo IV), texto del copista original, transcripción del
   Codex Sinaiticus Project (CC BY-NC-SA 3.0), github.com/itsee-birmingham/codex-sinaiticus
 - Español provisional: Reina-Valera 1909 (dominio público), ortografía actualizada
 - Versión moderna: capítulos ya traducidos directamente de los manuscritos (moderna.json)
"""
import json, re, sys, os, collections
import xml.etree.ElementTree as ET
class DD(collections.defaultdict): pass

F = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

LIBROS = [  # id, nombre, osis (hebreo), nombre original
 ("genesis","Génesis","Gen","בְּרֵאשִׁית Bereshit"),("exodo","Éxodo","Exod","שְׁמוֹת Shemot"),
 ("levitico","Levítico","Lev","וַיִּקְרָא Vayikrá"),("numeros","Números","Num","בְּמִדְבַּר Bemidbar"),
 ("deuteronomio","Deuteronomio","Deut","דְּבָרִים Devarim"),("josue","Josué","Josh","יְהוֹשֻׁעַ Yehoshúa"),
 ("jueces","Jueces","Judg","שֹׁפְטִים Shoftim"),("rut","Rut","Ruth","רוּת Rut"),
 ("1samuel","1 Samuel","1Sam","שְׁמוּאֵל א Shemuel"),("2samuel","2 Samuel","2Sam","שְׁמוּאֵל ב Shemuel"),
 ("1reyes","1 Reyes","1Kgs","מְלָכִים א Melajim"),("2reyes","2 Reyes","2Kgs","מְלָכִים ב Melajim"),
 ("1cronicas","1 Crónicas","1Chr","דִּבְרֵי הַיָּמִים א Divré HaYamim"),("2cronicas","2 Crónicas","2Chr","דִּבְרֵי הַיָּמִים ב Divré HaYamim"),
 ("esdras","Esdras","Ezra","עֶזְרָא Ezrá"),("nehemias","Nehemías","Neh","נְחֶמְיָה Nejemyá"),
 ("ester","Ester","Esth","אֶסְתֵּר Ester"),("job","Job","Job","אִיּוֹב Iyov"),
 ("salmos","Salmos","Ps","תְּהִלִּים Tehilim"),("proverbios","Proverbios","Prov","מִשְׁלֵי Mishlé"),
 ("eclesiastes","Eclesiastés","Eccl","קֹהֶלֶת Kohélet"),("cantares","Cantares","Song","שִׁיר הַשִּׁירִים Shir HaShirim"),
 ("isaias","Isaías","Isa","יְשַׁעְיָהוּ Yeshayahu"),("jeremias","Jeremías","Jer","יִרְמְיָהוּ Yirmeyahu"),
 ("lamentaciones","Lamentaciones","Lam","אֵיכָה Ejá"),("ezequiel","Ezequiel","Ezek","יְחֶזְקֵאל Yejezkel"),
 ("daniel","Daniel","Dan","דָּנִיֵּאל Daniel"),("oseas","Oseas","Hos","הוֹשֵׁעַ Hoshea"),
 ("joel","Joel","Joel","יוֹאֵל Yoel"),("amos","Amós","Amos","עָמוֹס Amós"),
 ("abdias","Abdías","Obad","עֹבַדְיָה Ovadyá"),("jonas","Jonás","Jonah","יוֹנָה Yoná"),
 ("miqueas","Miqueas","Mic","מִיכָה Mijá"),("nahum","Nahúm","Nah","נַחוּם Najum"),
 ("habacuc","Habacuc","Hab","חֲבַקּוּק Javakuk"),("sofonias","Sofonías","Zeph","צְפַנְיָה Tsefanyá"),
 ("hageo","Hageo","Hag","חַגַּי Jagai"),("zacarias","Zacarías","Zech","זְכַרְיָה Zejaryá"),
 ("malaquias","Malaquías","Mal","מַלְאָכִי Malají"),
 ("mateo","Mateo",None,"ΚΑΤΑ ΜΑΘΘΑΙΟΝ"),("marcos","Marcos",None,"ΚΑΤΑ ΜΑΡΚΟΝ"),
 ("lucas","Lucas",None,"ΚΑΤΑ ΛΟΥΚΑΝ"),("juan","Juan",None,"ΚΑΤΑ ΙΩΑΝΝΗΝ"),
 ("hechos","Hechos",None,"ΠΡΑΞΕΙΣ ΑΠΟΣΤΟΛΩΝ"),("romanos","Romanos",None,"ΠΡΟΣ ΡΩΜΑΙΟΥΣ"),
 ("1corintios","1 Corintios",None,"ΠΡΟΣ ΚΟΡΙΝΘΙΟΥΣ Α"),("2corintios","2 Corintios",None,"ΠΡΟΣ ΚΟΡΙΝΘΙΟΥΣ Β"),
 ("galatas","Gálatas",None,"ΠΡΟΣ ΓΑΛΑΤΑΣ"),("efesios","Efesios",None,"ΠΡΟΣ ΕΦΕΣΙΟΥΣ"),
 ("filipenses","Filipenses",None,"ΠΡΟΣ ΦΙΛΙΠΠΗΣΙΟΥΣ"),("colosenses","Colosenses",None,"ΠΡΟΣ ΚΟΛΟΣΣΑΕΙΣ"),
 ("1tesalonicenses","1 Tesalonicenses",None,"ΠΡΟΣ ΘΕΣΣΑΛΟΝΙΚΕΙΣ Α"),("2tesalonicenses","2 Tesalonicenses",None,"ΠΡΟΣ ΘΕΣΣΑΛΟΝΙΚΕΙΣ Β"),
 ("1timoteo","1 Timoteo",None,"ΠΡΟΣ ΤΙΜΟΘΕΟΝ Α"),("2timoteo","2 Timoteo",None,"ΠΡΟΣ ΤΙΜΟΘΕΟΝ Β"),
 ("tito","Tito",None,"ΠΡΟΣ ΤΙΤΟΝ"),("filemon","Filemón",None,"ΠΡΟΣ ΦΙΛΗΜΟΝΑ"),
 ("hebreos","Hebreos",None,"ΠΡΟΣ ΕΒΡΑΙΟΥΣ"),("santiago","Santiago",None,"ΙΑΚΩΒΟΥ"),
 ("1pedro","1 Pedro",None,"ΠΕΤΡΟΥ Α"),("2pedro","2 Pedro",None,"ΠΕΤΡΟΥ Β"),
 ("1juan","1 Juan",None,"ΙΩΑΝΝΟΥ Α"),("2juan","2 Juan",None,"ΙΩΑΝΝΟΥ Β"),
 ("3juan","3 Juan",None,"ΙΩΑΝΝΟΥ Γ"),("judas","Judas",None,"ΙΟΥΔΑ"),
 ("apocalipsis","Apocalipsis",None,"ΑΠΟΚΑΛΥΨΙΣ ΙΩΑΝΝΟΥ"),
]
assert len(LIBROS) == 66

# ---------- Español: Reina-Valera 1909 con ortografía actual ----------
RV = json.load(open(f"{F}/sm/formats/json/SpaRV.json"))["books"]
# arreglo de la numeración de versículos de la Reina-Valera 1909 (versículos vacíos, unidos o corridos), guiado por la de 1865
import versificacion
for _c in versificacion.arreglar(RV, json.load(open(f"{F}/sm/formats/json/SpaRV1865.json"))["books"]): print("Numeración arreglada:", _c)
REEMPL = [(r"\bá\b","a"),(r"\bÁ\b","A"),(r"\bé\b","e"),(r"\bó\b","o"),(r"\bú\b","u"),
  (r"\bfué\b","fue"),(r"\bFué\b","Fue"),(r"\bfuí\b","fui"),(r"\bdió\b","dio"),(r"\bDió\b","Dio"),
  (r"\bvió\b","vio"),(r"\bVió\b","Vio"),(r"\bví\b","vi"),(r"\btí\b","ti"),
  (r"\bCriador\b","Creador"),(r"\bcriador\b","creador"),
  (r"\bla haz\b","la faz"),(r"\bLa haz\b","La faz"),
  (r"\b([ée])st([aeo]s?)\b", lambda m: "est"+m.group(2) if m.group(1)=="é" else m.group(0)),
  (r"\bÉst([aeo]s?)\b", r"Est\1"),(r"\bés([aeo]s?)\b", r"es\1"),(r"\baqu[ée]l(l[ao]s?)?\b", lambda m: "aquel"+(m.group(1) or "")),
  # palabras partidas en el texto digital («oyéndo lo» → «oyéndolo»)
  (r"\b((?!cuándo\b|Cuándo\b)\w+[áéí]ndo) (la|lo|le|los|las|les|me|te|nos|os|se)\b", r"\1\2"),
  (r"\benvía lo\b","envíalo"),
  (r"\bJESUS\b","JESÚS"),(r"\bJUDIOS\b","JUDÍOS"),
  (r"\bJEHOVÁ\b","{YHWH}"),(r"\bJehová\b","{YHWH}")]
# «crió/criado…» significa «creó/creado…» solo cuando el original tiene «crear» (hebreo bará, griego ktízo);
# en otros lugares «criar» significa «criar (a un niño)» y «criado» significa «siervo».
CREAR = [(r"\bcrió\b","creó"),(r"\bCrió\b","Creó"),(r"\bcriado\b","creado"),(r"\bcriados\b","creados"),(r"\bcriada\b","creada"),
  (r"\bcriadas\b","creadas"),(r"\bcriar\b","crear"),(r"\bcriaste\b","creaste"),(r"\bcrié\b","creé"),(r"\bcriaré\b","crearé"),
  (r"\bcriará\b","creará"),(r"\bcriaba\b","creaba"),(r"\bcriando\b","creando"),(r"\bcría\b","crea"),(r"\bcrío\b","creo"),
  (r"\bcriaron\b","crearon"),(r"\bcriadas\b","creadas"),(r"\bcriólos\b","los creó"),(r"\bcriólo\b","lo creó")]
PALABRA_MAYUS = re.compile(r"^([¡¿«(]?)([A-ZÁÉÍÓÚÑ]{2,})(?![\w}])")
# palabras que aparecen en minúscula en el texto (para saber si una palabra es común o nombre propio)
MINUS = collections.Counter(w for b in RV for ch in b["chapters"] for v in ch["verses"]
                            for w in re.findall(r"\b[a-záéíóúñü]\w*", v["text"]))
def mayusculas(t):
    """La RV1909 escribe en MAYÚSCULAS la primera palabra de cada capítulo: se pasa a minúscula.
    Las inscripciones a mitad de versículo («YO SOY EL QUE SOY», «SANTIDAD A…») se dejan como están."""
    pal = t.split(" ")
    for i in range(min(3, len(pal))):
        m = PALABRA_MAYUS.match(pal[i])
        if m:
            # si la siguiente palabra también está en mayúsculas, es una inscripción: no tocar
            sig = pal[i+1] if i+1 < len(pal) else ""
            if re.match(r"^[A-ZÁÉÍÓÚÑ]{2,}\b", sig): break
            def cambiar(x):
                palabra = x.group(2).lower()
                if i > 0 and MINUS[palabra] > 0: return x.group(1) + palabra  # «Y ACUÉRDATE» → «Y acuérdate»
                return x.group(1) + palabra[0].upper() + palabra[1:]          # «Y JACOB» → «Y Jacob»
            pal[i] = PALABRA_MAYUS.sub(cambiar, pal[i])
            break
    return " ".join(pal)
def moderno(t, crear=False):
    t = t.strip()
    for a,b in REEMPL: t = re.sub(a,b,t)
    if crear:
        for a,b in CREAR: t = re.sub(a,b,t)
    return mayusculas(t)

def titulo_salmo(t):
    """En la RV1909 el título del salmo va pegado al v. 1; la 1.ª palabra del salmo va en MAYÚSCULAS."""
    m = re.search(r"(?:^|(?<=[.:;] ))([¡¿]?(?:[A-ZÁÉÍÓÚÑ]{2,}|[AOY]\b))(?=[\s,!;:.])", t)
    if m and m.start(1) > 3:
        return t[:m.start(1)].strip(), t[m.start(1):]
    return None, t

# ---------- Hebreo ----------
NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"
CANT = re.compile("[֑-ֽ֯׀׃-׆]")
VMAP = {}
for el in ET.parse(f"{F}/morphhb/wlc/VerseMap.xml").getroot().iter():
    if el.get("wlc") and el.get("type") == "full": VMAP[el.get("wlc")] = el.get("kjv")
def hebreo(osis):
    root = ET.parse(f"{F}/morphhb/wlc/{osis}.xml").getroot()
    datos = DD(list)  # (cap,ver) KJV -> palabras
    nativo = DD(list)  # (cap,ver) hebreo -> palabras
    for verse in root.iter(NS+"verse"):
        ref = verse.get("osisID")
        def clave(r):
            _, c, v = r.split(".")
            return (int(c), max(1, int(re.match(r"\d+", v).group())))  # v.0 (título) se une al v.1
        palabras = datos[clave(VMAP.get(ref, ref))]
        pal_nat = nativo[clave(ref)]
        hijos = list(verse)
        for i, ch in enumerate(hijos):
            if ch.tag == NS+"note" and (ch.text or "").startswith("KJV:"):
                palabras = datos[clave(ch.text[4:])]  # numeración española (KJV) desde aquí
            elif ch.tag == NS+"w":
                w = ch
                if ch.get("type") == "x-ketiv":  # usar la lectura (qere) vocalizada
                    nx = hijos[i+1] if i+1 < len(hijos) else None
                    q = nx.find(f".//{NS}rdg/{NS}w") if nx is not None else None
                    if q is not None: w = q
                txt = CANT.sub("", w.text or "")
                palabras.append([txt, w.get("lemma",""), w.get("morph","")])
                pal_nat.append(palabras[-1])
            elif ch.tag == NS+"seg" and ch.get("type") == "x-maqqef" and palabras:
                palabras[-1][0] += "־"
    datos.nativo = nativo
    return datos

# ---------- Griego ----------
NTF = sorted(f for f in os.listdir(f"{F}/sblgnt") if f.endswith("morphgnt.txt"))
def griego(idx):
    datos = DD(list)
    datos.nativo = datos
    for linea in open(f"{F}/sblgnt/{NTF[idx]}", encoding="utf-8"):
        p = linea.split()
        ref, pos, par, texto, lema = p[0], p[1], p[2], re.sub("[⸀⸁⸂⸃⸄⸅⟦⟧]", "", p[3]), p[6]
        datos[(int(ref[2:4]), int(ref[4:6]))].append([texto, lema, pos+par])
    return datos

CLAVES = json.load(open(f"{F}/claves.json"))
# Vocabulario ampliado (vocabulario.py): la palabra original se toma del diccionario de Strong (openscriptures/strongs)
import vocabulario
def _strong(ruta):
    t = open(ruta, encoding="utf-8").read()
    return json.loads(t[t.index("{"):t.rindex("}")+1])
_H = _strong(f"{F}/strongs/hebrew/strongs-hebrew-dictionary.js"); _G = _strong(f"{F}/strongs/greek/strongs-greek-dictionary.js")
_vh, _va, _vg = vocabulario.entradas(_H, _G)
CURADAS = {t: list(CLAVES[t]) for t in ("h", "g")}
_g_n = {str(v["n"]) for v in CLAVES["g"].values()}
for k, v in _vh.items(): CLAVES["h"].setdefault(k, v)
for k, v in _va.items(): CLAVES["h"].setdefault(k, v)
for k, v in _vg.items():
    if str(v["n"]) not in _g_n: CLAVES["g"].setdefault(k, v)
STRONG_G = {str(v["n"]): k for k, v in CLAVES["g"].items()}
USO = collections.Counter(); PRIMERA = {}
import sinaitico
from variantes import VARIANTES
SIN = sinaitico.leer(f"{F}/codex-sinaiticus/sinaiticus_full_v195.xml")
MODERNA = json.load(open(f"{F}/moderna.json"))
VERSIF = {
 "2corintios.13.14": "En el texto griego este versículo es el 13:13 (las Biblias en español dividen 13:12 en dos).",
 "hechos.19.41": "En el texto griego estas palabras forman parte del versículo 19:40.",
 "3juan.1.15": "En el texto griego estas palabras forman parte del versículo 14.",
 "nehemias.7.68": "Este versículo no aparece en el Códice de Leningrado ni en la mayoría de los manuscritos hebreos; se toma de algunos manuscritos hebreos y de Esdras 2:66.",
}
NOTAS_MSS = json.load(open(f"{F}/notas_manuscritos.json"))

def comprobar(var, sv, texto_rv):
    """Una nota sobre el Códice Sinaítico solo se pone si los datos del manuscrito la confirman."""
    if sv is None: return False
    st, cr = sv["strongs"], sv["crudo"]
    if any(str(n) in st for n in var.get("falta", [])): return False
    if any(str(n) not in st for n in var.get("tiene", [])): return False
    if any(s not in cr for s in var.get("crudo", [])): return False
    if any(s in cr for s in var.get("sin", [])): return False
    for n, k in var.get("cuenta", {}).items():
        if st.count(str(n)) != k: return False
    if var.get("rv") and not re.search(var["rv"], texto_rv): return False
    return True

AJUSTES, SIN_CLAVES, RECHAZADAS, NO_ENCONTRADO, CORREGIDOS = [], [], [], [], [0]
frec_h = collections.Counter()
resumen = []
for i, (lid, nombre, osis, orig) in enumerate(LIBROS):
    at = i < 39
    if at: orig_words = hebreo(osis)
    else:
        orig_words = DD(list); orig_words.nativo = orig_words
    caps = []
    for cap in RV[i]["chapters"]:
        c = cap["chapter"]
        mod = MODERNA.get(lid, {}).get(str(c))
        versos = []
        tit = None
        fuente = orig_words
        def ajuste(m):
            # qué tan bien coinciden las longitudes de los versículos (español vs. original)
            import math
            r = [math.log((len(vv["text"])+20)/(len(m.get((c, vv["verse"]), []))*6+20)) for vv in cap["verses"]]
            med = sum(r)/len(r)
            return sum(abs(x-med) for x in r)/len(r)
        claves_ok = True
        if at:
            a1, a2 = ajuste(orig_words), ajuste(orig_words.nativo)
            if a2 < a1 - 0.01: fuente = orig_words.nativo
            AJUSTES.append((round(min(a1,a2),3), lid, c))
            vacios = any(not vv["text"].strip() for vv in cap["verses"])
            n_orig = len({v for (cc, v) in fuente if cc == c})
            # si la numeración no coincide bien con el hebreo, no se ponen palabras clave (para no equivocarse)
            if min(a1, a2) > 0.2 or vacios or n_orig != len(cap["verses"]):
                claves_ok = False; SIN_CLAVES.append(f"{lid} {c}")
        for vv in cap["verses"]:
            v = vv["verse"]; t = vv["text"]
            clave_ref = f"{lid}.{c}.{v}"
            o = {"v": v}
            ks = []
            crear = False
            if at:
                w = fuente.get((c, v)) or []
                for x in w:
                    arameo = x[2][:1] == "A"
                    for lem in x[1].split("/"):
                        k = re.sub(r"\D","",lem)
                        if k: frec_h[k] += 1
                        if k == "1254": crear = True
                        if arameo and k: k = "a" + k
                        # cada palabra tantas veces como aparece en el manuscrito de este versículo
                        if claves_ok and k in CLAVES["h"] and k != "3068": ks.append(k)  # el Nombre ya se muestra como Yahweh
                if not w and clave_ref in VERSIF: o["n"] = [VERSIF[clave_ref]]
                sv = None
            else:
                sv = SIN.get(lid, {}).get((c, v))
                if sv and sv["strongs"]:
                    crear = "2936" in sv["strongs"]
                    for n in sv["strongs"]:
                        k = STRONG_G.get(n)
                        if k: ks.append(k)
                elif clave_ref in VERSIF:
                    o["n"] = [VERSIF[clave_ref]]
                else:
                    o["sin"] = 1
                    if lid == "juan" and c == 8:
                        o["n"] = ["Ver la nota de Juan 7:53: este pasaje (7:53 – 8:11) no está en el Códice Sinaítico ni en los papiros más antiguos."]
                    elif clave_ref in NOTAS_MSS:
                        pass
                    elif sv and sv["corr"]:
                        o["n"] = ["El copista original del Códice Sinaítico no escribió este versículo; lo añadió después un corrector. Por eso no forma parte del texto. La Reina-Valera 1909 lo tomó de manuscritos posteriores."]
                    else:
                        o["n"] = ["Este versículo no está en el Códice Sinaítico (siglo IV), el Nuevo Testamento completo más antiguo que existe. Por eso no forma parte del texto. La Reina-Valera 1909 lo tomó de manuscritos posteriores."]
            if lid == "salmos" and v == 1:
                tit, t = titulo_salmo(t)
                if tit: tit = moderno(tit)
            o["t"] = moderno(t, crear)
            if ks:
                o["k"] = ks
                for k in ks:
                    USO[k] += 1
                    PRIMERA.setdefault(k, f"{nombre} {c}:{v}")
            # notas sobre manuscritos (comprobadas con los datos cuando es posible)
            # El Códice Sinaítico manda: donde la Reina-Valera difiere, se corrige según él
            var = VARIANTES.get(clave_ref)
            if var:
                if not comprobar(var, sv, o["t"]):
                    RECHAZADAS.append(clave_ref)
                elif var.get("info"):
                    o.setdefault("n", []).append(var["info"])
                else:
                    original, t2, ok = o["t"], o["t"], True
                    for de, a in var["cambios"]:
                        if de not in t2: ok = False; break
                        t2 = t2.replace(de, a, 1)
                    if ok:
                        o["t"] = t2; o["aj"] = 1; CORREGIDOS[0] += 1
                        nota = f"Corregido según el Códice Sinaítico. La Reina-Valera 1909 dice: «{original.rstrip('.')}»."
                        if var.get("extra"): nota += " " + var["extra"]
                        o.setdefault("n", []).insert(0, nota)
                    else:
                        NO_ENCONTRADO.append(clave_ref)
            nm = NOTAS_MSS.get(clave_ref)
            if nm:
                for x in nm:
                    if x not in o.get("n", []): o.setdefault("n", []).append(x)
            versos.append(o)
        if mod:
            por_v = {x["v"]: x for x in mod["versos"]}
            faltan = [o["v"] for o in versos if o["v"] not in por_v]
            if faltan: print("AVISO: versión moderna incompleta", lid, c, faltan)
            if mod.get("titulo"): tit_m = mod["titulo"]
            for o in versos:
                r = por_v.get(o["v"])
                if r:
                    o["m"] = r["t"]
                    if r.get("n"): o["nm"] = r["n"]
        entrada = {"c": c, "versos": versos}
        if tit: entrada["titulo"] = tit
        if mod and mod.get("titulo"): entrada["tituloM"] = mod["titulo"]
        caps.append(entrada)
    idioma = "hebreo" if at else "griego"
    if lid in ("esdras", "daniel"): idioma = "hebreo y arameo"
    libro = {"id": lid, "nombre": nombre, "orig": orig, "idioma": idioma, "caps": caps}
    with open(f"{OUT}/{lid}.json", "w", encoding="utf-8") as fh:
        json.dump(libro, fh, ensure_ascii=False, separators=(",", ":"))
    resumen.append({"id": lid, "nombre": nombre, "caps": len(caps), "at": at,
                    "mod": sorted(int(k) for k in MODERNA.get(lid, {}))})
json.dump(resumen, open(f"{OUT}/indice.json","w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
# Palabras originales para el lector y el diccionario: p = prioridad (primero las curadas, luego las menos
# frecuentes, que son las más específicas), nv = veces que aparece, pr = primera aparición en la Biblia
def lema_es(k, e):
    """Palabra en español para el diccionario: el nombre (personas, lugares) o el primer significado."""
    FIJOS = {"3068": "Yahweh", "1471": "Nación (gentiles)", "ἔθνος": "Nación (gentiles)"}
    if k in FIJOS: return FIJOS[k]
    if e.get("c", "palabra") != "palabra":
        d, a = 0, e["re"]
        for i, ch in enumerate(a):
            if ch in "([": d += 1
            elif ch in ")]": d -= 1
            elif ch == "|" and not d: a = a[:i]; break
        a = re.sub(r"\(\?:[^)]*\)\??", "", a); a = re.sub(r"\[([^\]])[^\]]*\]", r"\1", a)
        a = a.replace("\\w*", "").replace("\\w+", ""); a = re.sub(r".\?", "", a)
        a = re.sub(r"[^\w\s\-áéíóúñüÁÉÍÓÚÑ]", "", a).strip()
        if a: return a[0].upper() + a[1:]
    for seg in re.split(r"[:;,(]", e["s"]):
        seg = seg.replace("«", "").replace("»", "").strip()
        if seg: return seg
    return e["tr"]
salida = {}
for t in ("h", "g"):
    tabla = {}
    orden = CURADAS[t] + sorted((k for k in CLAVES[t] if k not in CURADAS[t]), key=lambda k: (USO[k], k))
    for i, k in enumerate(orden):
        e = dict(CLAVES[t][k]); e["p"] = i
        if t == "g": e.setdefault("o", k)
        e.setdefault("c", "palabra")
        e["es"] = lema_es(k, e)
        if k in CURADAS[t]: e["cur"] = 1   # palabras clave escogidas a mano (se resaltan en el interlineal)
        if USO[k]: e["nv"] = USO[k]; e["pr"] = PRIMERA[k]
        if k == "3068": e["nv"] = frec_h["3068"]; e["pr"] = "Génesis 2:4"; e["re"] = "(?!)"
        tabla[k] = e
    salida[t] = tabla
json.dump(salida, open(f"{OUT}/claves.json","w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
print("Palabras originales:", {t: len(salida[t]) for t in salida}, "sin usar:", [k for t in salida for k in salida[t] if not USO[k]][:40])
print("Capítulos sin palabras clave (numeración distinta):", len(SIN_CLAVES), SIN_CLAVES)
print("Correcciones NO confirmadas por el manuscrito (no se aplicaron):", RECHAZADAS)
print("Correcciones cuyo texto no se encontró en la Reina-Valera:", NO_ENCONTRADO)
print("Versículos corregidos según el Sinaítico:", CORREGIDOS[0])
print("libros:", len(resumen), "capítulos:", sum(r["caps"] for r in resumen))
