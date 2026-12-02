#!/usr/bin/env python3
"""Construye los datos de Biblia Raíces (66 libros) a partir de:
 - Hebreo: Open Scriptures Hebrew Bible (Códice de Leningrado / WLC), CC BY 4.0
 - Griego: Códice Sinaítico (siglo IV), texto del copista original, transcripción del
   Codex Sinaiticus Project (CC BY-NC-SA 3.0), github.com/itsee-birmingham/codex-sinaiticus
 - Español provisional: Reina-Valera 1909 (dominio público), ortografía actualizada
 - Traducción Raíces: capítulos ya traducidos desde el original (raices.json)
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
REEMPL = [(r"\bá\b","a"),(r"\bÁ\b","A"),(r"\bé\b","e"),(r"\bó\b","o"),(r"\bú\b","u"),
  (r"\bfué\b","fue"),(r"\bFué\b","Fue"),(r"\bfuí\b","fui"),(r"\bdió\b","dio"),(r"\bDió\b","Dio"),
  (r"\bvió\b","vio"),(r"\bVió\b","Vio"),(r"\bví\b","vi"),(r"\btí\b","ti"),(r"\bcrió\b","creó"),
  (r"\bcriado\b","creado"),(r"\bcriados\b","creados"),(r"\bcriar\b","crear"),
  (r"\bla haz\b","la faz"),(r"\bLa haz\b","La faz"),
  (r"\b([ée])st([aeo]s?)\b", lambda m: "est"+m.group(2) if m.group(1)=="é" else m.group(0)),
  (r"\bÉst([aeo]s?)\b", r"Est\1"),(r"\bés([aeo]s?)\b", r"es\1"),(r"\baqu[ée]l(l[ao]s?)?\b", lambda m: "aquel"+(m.group(1) or "")),
  (r"\bJEHOVÁ\b","{YHWH}"),(r"\bJehová\b","{YHWH}")]
MAYUS = re.compile(r"(?<![{\w])([¡¿«(]?)([A-ZÁÉÍÓÚÑ]{2,})(?![\w}])")
def moderno(t):
    t = t.strip()
    for a,b in REEMPL: t = re.sub(a,b,t)
    t = MAYUS.sub(lambda m: m.group(1)+m.group(2)[0]+m.group(2)[1:].lower(), t)
    return t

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
STRONG_G = {str(v["n"]): k for k, v in CLAVES["g"].items()}
import sinaitico
SIN = sinaitico.leer(f"{F}/codex-sinaiticus/sinaiticus_full_v195.xml")
RAICES = json.load(open(f"{F}/raices.json"))
VERSIF = {
 "2corintios.13.14": "En el texto griego este versículo es el 13:13 (las Biblias en español dividen 13:12 en dos).",
 "hechos.19.41": "En el texto griego estas palabras forman parte del versículo 19:40.",
 "3juan.1.15": "En el texto griego estas palabras forman parte del versículo 14.",
 "nehemias.7.68": "Este versículo no aparece en el Códice de Leningrado ni en la mayoría de los manuscritos hebreos; se toma de algunos manuscritos hebreos y de Esdras 2:66.",
}
NOTAS_MSS = json.load(open(f"{F}/notas_manuscritos.json"))

AJUSTES = []
frec_h, frec_g = collections.Counter(), collections.Counter()
resumen = []
for i, (lid, nombre, osis, orig) in enumerate(LIBROS):
    at = i < 39
    if at: orig_words = hebreo(osis)
    else:
        orig_words = DD(list); orig_words.nativo = orig_words
    caps = []
    trad_caps = 0
    for cap in RV[i]["chapters"]:
        c = cap["chapter"]
        rai = RAICES.get(lid, {}).get(str(c))
        versos = []
        tit = None
        nums = {vv["verse"] for vv in cap["verses"]}
        fuente = orig_words
        k1 = {v for (cc, v) in orig_words if cc == c}
        k2 = {v for (cc, v) in orig_words.nativo if cc == c}
        def ajuste(m):
            # qué tan bien coinciden las longitudes de los versículos (español vs. original)
            import math
            r = [math.log((len(vv["text"])+20)/(len(m.get((c, vv["verse"]), []))*6+20)) for vv in cap["verses"]]
            med = sum(r)/len(r)
            return sum(abs(x-med) for x in r)/len(r)
        a1, a2 = ajuste(orig_words), ajuste(orig_words.nativo)
        if a2 < a1 - 0.01: fuente = orig_words.nativo
        AJUSTES.append((min(a1,a2), lid, c))
        for vv in cap["verses"]:
            v = vv["verse"]; t = vv["text"]
            if lid == "salmos" and v == 1:
                tit, t = titulo_salmo(t)
                if tit: tit = moderno(tit)
            t = moderno(t)
            o = {"v": v, "t": t}
            clave_ref = f"{lid}.{c}.{v}"
            if at:
                w = fuente.get((c, v))
                if w:
                    ks = []
                    for x in w:
                        for lem in x[1].split("/"):
                            k = re.sub(r"\D","",lem)
                            if k: frec_h[k] += 1
                            if k in CLAVES["h"] and k not in ks: ks.append(k)
                    if ks: o["k"] = ks
                elif clave_ref in VERSIF:
                    o["n"] = [VERSIF[clave_ref]]
            else:
                sv = SIN.get(lid, {}).get((c, v))
                if sv and sv["strongs"]:
                    ks = []
                    for n in sv["strongs"]:
                        k = STRONG_G.get(n)
                        if k and k not in ks: ks.append(k)
                    if ks: o["k"] = ks
                elif clave_ref in VERSIF:
                    o["n"] = [VERSIF[clave_ref]]
                else:
                    o["sin"] = 1
                    if lid == "juan" and c == 8:
                        o["n"] = ["Ver la nota de Juan 7:53: este pasaje (7:53 – 8:11) no está en el Códice Sinaítico ni en los papiros más antiguos."]
                    elif clave_ref in NOTAS_MSS:
                        pass
                    elif sv and sv["corr"]:
                        o["n"] = ["Este versículo no lo escribió el copista original del Códice Sinaítico (siglo IV); lo añadió después un corrector. Aparece en manuscritos posteriores, de donde lo tomó la Reina-Valera."]
                    else:
                        o["n"] = ["Este versículo no aparece en el Códice Sinaítico (siglo IV), el Nuevo Testamento completo más antiguo que existe. Aparece en manuscritos posteriores, de donde lo tomó la Reina-Valera."]
            nm = NOTAS_MSS.get(f"{lid}.{c}.{v}")
            if nm: o.setdefault("n", []).extend(nm)
            versos.append(o)
        if rai:
            trad_caps += 1
            por_v = {x["v"]: x for x in rai["versos"]}
            if rai.get("titulo"): tit = rai["titulo"]
            for o in versos:
                r = por_v.get(o["v"])
                if r:
                    o["t"] = r["t"]; o["r"] = 1
                    if r.get("n"): o["n"] = r["n"] + [x for x in o.get("n", []) if x not in r["n"]]
        entrada = {"c": c, "versos": versos}
        if tit: entrada["titulo"] = tit
        caps.append(entrada)
    idioma = "hebreo" if at else "griego"
    if lid in ("esdras", "daniel"): idioma = "hebreo y arameo"
    libro = {"id": lid, "nombre": nombre, "orig": orig, "idioma": idioma, "caps": caps}
    with open(f"{OUT}/{lid}.json", "w", encoding="utf-8") as fh:
        json.dump(libro, fh, ensure_ascii=False, separators=(",", ":"))
    resumen.append({"id": lid, "nombre": nombre, "caps": len(caps), "at": at,
                    "raices": sorted(int(k) for k in RAICES.get(lid, {}))})
json.dump(resumen, open(f"{OUT}/indice.json","w",encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
json.dump({"h": frec_h.most_common(), "g": frec_g.most_common()}, open(f"{F}/frecuencias.json","w"), ensure_ascii=False)
AJUSTES.sort(reverse=True); print("peores:", AJUSTES[:25]); print("libros:", len(resumen), "capítulos:", sum(r["caps"] for r in resumen))
