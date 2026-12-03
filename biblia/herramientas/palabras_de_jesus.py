#!/usr/bin/env python3
"""Palabras de Jesús en rojo (Nuevo Testamento).

De dónde sale QUÉ PARTE de cada versículo dice Jesús: la marca <wj> («words of Jesus») de la Biblia
«Palabra de Dios para ti» (spa-pddpt.usfx.xml, CC BY-SA 4.0, repositorio github.com/seven1m/open-bibles).
De ella solo se toma dónde habla Jesús en cada versículo (no su texto). Luego se ubica ese tramo en nuestros textos:
  - Reina-Valera 1909 (versión antigua, v.t): el habla empieza después de «dijo:», «respondió:», «diciendo:»…
  - versión moderna (v.m): el habla va entre comillas «…».
Guarda en datos/<libro>.json:  v.j = 1 (todo el versículo) o [[inicio, fin], …] sobre v.t;  v.jm = lo mismo sobre v.m.
Si en un versículo esa Biblia no marca nada (p. ej. Lucas 23:34), se usa la World English Bible (eng-web.usfx.xml, dominio público).
Uso: python3 herramientas/palabras_de_jesus.py /ruta/spa-pddpt.usfx.xml /ruta/eng-web.usfx.xml   (desde la carpeta biblia)
"""
import json, os, re, sys, collections

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos")
USFX = ["MAT","MRK","LUK","JHN","ACT","ROM","1CO","2CO","GAL","EPH","PHP","COL","1TH","2TH","1TI","2TI","TIT","PHM","HEB","JAS",
        "1PE","2PE","1JN","2JN","3JN","JUD","REV"]
LETRA = re.compile(r"[^\W\d_]", re.U)

def leer_pdt(ruta):
    """{(LIBRO, cap, vers): [(es_jesus, texto), …]}"""
    s = open(ruta, encoding="utf-8").read()
    s = re.sub(r"<f\b.*?</f>|<x\b.*?</x>|<s\b.*?</s>|<toc\b.*?</toc>|<h>.*?</h>", "", s, flags=re.S)
    out = collections.defaultdict(list)
    libro = None; c = v = 0; wj = False
    for m in re.finditer(r"<(/?)(\w+)([^>]*?)(/?)>|([^<]+)", s):
        if m.group(5) is not None:
            if libro and v: out[(libro, c, v)].append((wj, m.group(5)))
            continue
        cierre, tag, attrs = m.group(1), m.group(2), m.group(3)
        if tag == "book" and not cierre:
            b = re.search(r'id="(\w+)"', attrs); libro = b.group(1) if b and b.group(1) in USFX else None; c = v = 0
        elif tag == "c" and not cierre:
            c = int(re.search(r'id="(\d+)', attrs).group(1)); v = 0
        elif tag == "v" and not cierre:
            v = int(re.search(r'id="(\d+)', attrs).group(1))
        elif tag == "ve": pass
        elif tag == "wj": wj = not cierre
    return out

def corridas(segs):
    """[(es_jesus, letras), …] juntando las seguidas del mismo tipo."""
    out = []
    for j, t in segs:
        k = len(LETRA.findall(t))
        if not k: continue
        if out and out[-1][0] == j: out[-1][1] += k
        else: out.append([j, k])
    return out if any(j for j, k in out) else None

def tramos_jesus(c):
    """fracciones [a, b] del versículo (0 a 1) donde habla Jesús."""
    total = sum(k for j, k in c); pos = 0; res = []
    for j, k in c:
        if j: res.append([pos / total, (pos + k) / total])
        pos += k
    return res

def ubicar(t, fr, inicio):
    """lleva una fracción del versículo a una posición del texto, en el borde de una frase."""
    n = len(t); meta = fr * n
    if inicio:
        cand = [m.end() for m in re.finditer(r":\s*", t)] + [m.end() for m in re.finditer(r"[.;?!»]\s+", t)]
    else:
        cand = [m.end() for m in re.finditer(r"[.;?!:»]", t)]
    cand = [x for x in cand if 0 < x < n] if inicio else [x for x in cand if 0 < x <= n]
    if cand:
        x = min(cand, key=lambda x: (abs(x - meta) + (0 if (inicio and t[x-1:x+1].strip().startswith(":")) or (inicio and t[:x].rstrip().endswith(":")) else n * 0.06)))
        if abs(x - meta) <= n * 0.3: return x
    esp = [m.start() + 1 for m in re.finditer(r"\s", t)] or [0]
    return min(esp, key=lambda x: abs(x - meta)) if inicio else n

def tramo_rv(t, c):
    fr = tramos_jesus(c)
    if len(fr) == 1 and fr[0][0] == 0 and fr[0][1] == 1: return 1
    out = []
    for a, b in fr:
        ini = 0 if a <= 0.02 else ubicar(t, a, True)
        fin = len(t) if b >= 0.98 else ubicar(t, b, False)
        while ini < len(t) and t[ini] == " ": ini += 1
        if fin > ini: out.append([ini, fin])
    if not out: return None
    if len(out) == 1 and out[0] == [0, len(t)]: return 1
    return out

def tramos_mod(t, c):
    fr = tramos_jesus(c)
    comillas = [(m.start(), m.end()) for m in re.finditer(r"«[^»]*(?:»|$)", t)]
    todo = len(fr) == 1 and fr[0][0] == 0 and fr[0][1] == 1
    if not comillas: return 1 if todo else None
    n = len(t); out = []
    if fr[0][0] <= 0.02 and comillas[0][0] > 0:
        out.append([0, comillas[0][0]])          # continúa hablando desde el versículo anterior
    for x, y in comillas:
        centro = (x + y) / 2 / n
        if any(a - 0.12 <= centro <= b + 0.12 for a, b in fr): out.append([x, y])
    if not out: return None
    return 1 if out == [[0, n]] else out

def main():
    pdt = leer_pdt(sys.argv[1])
    web = leer_pdt(sys.argv[2]) if len(sys.argv) > 2 else {}   # respaldo: World English Bible (dominio público)
    indice = json.load(open(f"{B}/indice.json"))
    nt = [b for b in indice if not b.get("at")]
    n_v = n_m = 0
    for b, cod in zip(nt, USFX):
        ruta = f"{B}/{b['id']}.json"; d = json.load(open(ruta, encoding="utf-8")); cambio = False
        for cap in d["caps"]:
            for v in cap["versos"]:
                antes_j, antes_jm = v.pop("j", None), v.pop("jm", None)
                f = corridas(pdt.get((cod, cap["c"], v["v"]), [])) or corridas(web.get((cod, cap["c"], v["v"]), []))
                if f and not v.get("sin"):
                    j = tramo_rv(v["t"], f)
                    if j: v["j"] = j; n_v += 1
                    if v.get("m"):
                        jm = tramos_mod(v["m"], f)
                        if jm: v["jm"] = jm; n_m += 1
                if (antes_j, antes_jm) != (v.get("j"), v.get("jm")): cambio = True
        if cambio:
            json.dump(d, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("versículos con palabras de Jesús:", n_v, "· en la versión moderna:", n_m)

if __name__ == "__main__":
    main()
