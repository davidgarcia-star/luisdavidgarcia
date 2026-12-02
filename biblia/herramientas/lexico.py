#!/usr/bin/env python3
"""Léxico hebreo/arameo y griego para las tarjetas y el diccionario:
lema, pronunciación, significado en español, origen (raíz), tipo (persona/lugar/pueblo), veces y primera cita.
Uso: python3 lexico.py <carpeta datos>"""
import json, re, os, sys, collections, unicodedata
DATOS = sys.argv[1]
sys.argv = [sys.argv[0], DATOS]
import interlineal as IL
import pronuncia

F = IL.F
def cargar_js(r):
    t = open(r, encoding="utf-8").read(); return json.loads(t[t.index("{"):t.rindex("}") + 1])
SH = cargar_js(f"{F}/strongs/hebrew/strongs-hebrew-dictionary.js")
SG = cargar_js(f"{F}/strongs/greek/strongs-greek-dictionary.js")
_g = open(f"{F}/glosas.py", encoding="utf-8").read()
ns = {"H": re.search(r'H = """(.*?)"""', _g, re.S).group(1), "G": re.search(r'G = """(.*?)"""', _g, re.S).group(1)}
GL_H = {}; GL_G = {}
for par in ns["H"].replace("\n", "").split("|"):
    m = re.match(r"\s*(\d+)\s+(.*)", par)
    if m: GL_H["H" + m.group(1)] = m.group(2).strip()
for par in ns["G"].replace("\n", "").split("|"):
    p = par.strip().split(" ", 1)
    if len(p) == 2: GL_G[IL.base_gr(p[0])] = p[1].strip()
USOS = json.load(open(f"{F}/usos.json", encoding="utf-8"))
# significados escritos a mano (palabras clave y vocabulario de la Biblia): tienen prioridad sobre los sacados de la alineación
try:
    _cl = json.load(open(os.path.join(DATOS, "claves.json"), encoding="utf-8"))
    ESCRITO = {"H" + k: v["s"] for k, v in _cl.get("h", {}).items() if v.get("s")}
    ESCRITO.update({"G" + str(v["n"]): v["s"] for v in _cl.get("g", {}).values() if v.get("s") and v.get("n")})
except Exception:
    ESCRITO = {}
VACIAS = set("el la los las lo un una unos unas de del a al en por para con sin y e ni o u que se su sus mi mis tu tus le les me te nos os es".split())

LUGAR = re.compile(r"\b(capital|Palestine|city|town|place|region|district|province|island|river|brook|stream|mountain|mount|hill|valley|desert|wilderness|land|country|sea|lake|well|fountain|spring|village|plain|gate|tower|pool|station|harbor|haven)\b", re.I)
PUEBLO = re.compile(r"\b(inhabitants?|descendants? of|a native of|patronymic|people|tribe|nation|-ite\b|ites\b|gentilic)\b", re.I)
PERSONA = re.compile(r"\b(Israelite|Israelites|Christian|king|queen|son of|daughter of|a man|a woman|wife|prophet|priest|Levite|Edomite|Egyptian|Persian|Babylonian|Assyrian|Philistine|the name of|an? \w+ian\b)", re.I)

def tipo(d, mayus):
    txt = (d.get("strongs_def", "") + " " + d.get("kjv_def", "") + " " + d.get("derivation", ""))
    if not mayus: return ""
    sd = d.get("strongs_def", "")
    ml, mp = LUGAR.search(sd), PERSONA.search(sd)
    if ml and (not mp or ml.start() < mp.start()): return "l"
    if re.search(r"\bdescendants?\b|\bpatronymic\b|\bthe inhabitants?\b|\bgentilic\b", d.get("strongs_def", ""), re.I): return "g"
    if PERSONA.search(txt): return "p"
    return "p" if mayus else ""

def origen(d, heb):
    der = d.get("derivation", "") or ""
    refs = [r[0] + str(int(r[1:])) for r in re.findall(r"\b([HG]\d+)\b", der)]
    nota = ""
    if re.search(r"primitive root", der): nota = "raíz primitiva (palabra base)"
    elif re.search(r"primary (word|verb|particle|preposition|pronoun)", der): nota = "palabra primaria (no viene de otra)"
    elif re.search(r"of Hebrew origin", der): nota = "de origen hebreo"
    elif re.search(r"of Chaldee origin|\(Aramaic\)|Aramaic", der): nota = "de origen arameo"
    elif re.search(r"of Latin origin", der): nota = "de origen latino"
    elif re.search(r"of Egyptian origin", der): nota = "de origen egipcio"
    elif re.search(r"of Persian origin", der): nota = "de origen persa"
    elif re.search(r"of foreign origin|of uncertain|uncertain derivation", der): nota = "de origen extranjero o incierto"
    elif re.search(r"corresponding to", der): nota = "equivale a"
    return nota, list(dict.fromkeys(refs))[:3]

def main():
    # veces, arameo y primera cita
    veces = {"h": collections.Counter(), "g": collections.Counter()}
    aram = collections.Counter()
    for li, osis in enumerate(IL.OSIS):
        kjv, nat = IL.hebreo(osis)
        for ws in nat.values():
            for x in ws:
                k = IL.clave_heb(x)
                if k:
                    veces["h"][k] += 1
                    if x["morph"].startswith("A"): aram[k] += 1
    SIN = IL.sinaitico()
    for lid in SIN:
        for ws in SIN[lid].values():
            for x in ws:
                if x["n"]: veces["g"]["G" + x["n"]] += 1
    primera = {}
    for lid, _ in IL.LIBROS:
        d = json.load(open(os.path.join(DATOS, "il", f"{lid}.json")))
        for ci, cap in enumerate(d["c"]):
            for fila in cap:
                if len(fila) < 2: continue
                for w in fila[1]:
                    if w[2] and w[2] not in primera: primera[w[2]] = f"{lid}.{ci+1}.{fila[0]}"
    todos = {}
    for lang, SD, GL in (("h", SH, GL_H), ("g", SG, GL_G)):
        lex = {}
        todos[lang] = lex
        for k, d in SD.items():
            if not veces[lang].get(k) and k not in primera: continue
            lema = d.get("lemma", "")
            pr = pronuncia.heb(lema) if lang == "h" else pronuncia.gr(lema)
            if k in ("H3068", "H3069"): pr = "Yahweh"
            mayus = (lang == "g" and lema[:1].isupper()) or (lang == "h" and bool(re.match(r"[A-Z]", (d.get("kjv_def") or "").strip()[:1] or "")) and not re.match(r"(a|an|the)\b", d.get("strongs_def", "").strip(), re.I) is None and bool(re.search(r"\b(an?|the) (Israelite|place|city|name)", d.get("strongs_def", ""))))
            if lang == "h":
                sd = d.get("strongs_def", "")
                mayus = bool(re.search(r"\b(Israelite|Israelites|Edomite|Levite|place|city|town|region|river|mountain|mount|name of|son of|wife of|king of|a (?:Canaanite|Philistine|Persian|Babylonian|Syrian|Egyptian|Moabite|Ammonite|Midianite))", sd)) and bool(re.match(r"[A-Z]", d.get("kjv_def", "").strip()[:1] or "x"))
            t = tipo(d, mayus)
            crudos = USOS["usos"][lang].get(k, [])
            cuenta_l = collections.Counter()
            for w, n in crudos:
                if w != "YHWH" and w.lower() not in VACIAS: cuenta_l[w.lower()] += n
            us = [w for w, _ in cuenta_l.most_common()]
            deriv = False
            if t in ("p", "l", "g"):
                nombres = [w for w, n in crudos if w[:1].isupper() and w.lower() not in VACIAS and w != "YHWH" and n >= max(1, crudos[0][1] * 0.15)]
                sig = ", ".join(list(dict.fromkeys(nombres))[:2])
            else:
                sig = GL.get(k) if lang == "h" else GL.get(IL.base_gr(lema))
                deriv = False
                if not sig and us:
                    # solo las traducciones frecuentes (así no se cuelan palabras de una alineación dudosa)
                    tot = sum(cuenta_l.values()); top = cuenta_l.most_common(1)[0][1]
                    buenas = [w for w, n in cuenta_l.most_common() if (n >= 2 and n >= 0.2 * top) or (n == top and tot <= 3)]
                    sig = ", ".join(buenas[:4] if tot > 3 else buenas[:2]); deriv = True
            nota, refs = origen(d, lang == "h")
            if t not in ("p", "l", "g") and k in ESCRITO:
                sig = ESCRITO[k]; deriv = False
            e = {"l": lema, "p": pr, "s": sig or ""}
            if t not in ("p", "l", "g") and deriv: e["rv"] = 1
            if nota: e["on"] = nota
            if refs: e["o"] = refs
            if t: e["t"] = t
            if lang == "h" and aram[k] and aram[k] >= veces["h"][k] / 2: e["a"] = 1
            if veces[lang].get(k): e["n"] = veces[lang][k]
            if k in primera: e["r"] = primera[k]
            lex[k] = e
    # raíces citadas como origen que no aparecen solas en la Biblia: se añaden para que el origen siempre se pueda mostrar
    for _ in range(2):
        for lang in ("h", "g"):
            for e in list(todos[lang].values()):
                for r in e.get("o", []):
                    t2 = "h" if r.startswith("H") else "g"
                    if r in todos[t2]: continue
                    d = (SH if t2 == "h" else SG).get(r)
                    if not d: continue
                    lema = d.get("lemma", "")
                    x = {"l": lema, "p": pronuncia.heb(lema) if t2 == "h" else pronuncia.gr(lema), "s": (GL_H.get(r) if t2 == "h" else GL_G.get(IL.base_gr(lema))) or "", "x": 1}
                    nota, refs = origen(d, t2 == "h")
                    if nota: x["on"] = nota
                    if refs: x["o"] = refs
                    todos[t2][r] = x
    for lang in ("h", "g"):
        lex = todos[lang]
        json.dump(lex, open(os.path.join(DATOS, "il", f"lex-{lang}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(lang, len(lex), "con significado:", sum(1 for e in lex.values() if e["s"]), "raíces añadidas:", sum(1 for e in lex.values() if e.get("x")))

if __name__ == "__main__":
    main()
