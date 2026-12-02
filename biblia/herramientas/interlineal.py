#!/usr/bin/env python3
"""Palabra original encima de cada palabra en español (toda la Biblia).
Alinea la Reina-Valera 1909 (corregida) y la versión moderna con el hebreo/arameo del Códice de Leningrado (OSHB)
y con el griego del Códice Sinaítico, mediante un modelo estadístico (IBM 1) entrenado con toda la Biblia,
y escribe datos/il/<libro>.json y datos/il/lex-h.json, lex-g.json.
Uso: python3 interlineal.py <carpeta datos>"""
import json, re, os, sys, unicodedata, collections, math
import numpy as np
import xml.etree.ElementTree as ET
import pronuncia

F = os.path.dirname(os.path.abspath(__file__))
DATOS = sys.argv[1]
OUT = os.path.join(DATOS, "il"); os.makedirs(OUT, exist_ok=True)
NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"
CANT = re.compile("[֑-ֽ֯]")
indice = json.load(open(os.path.join(DATOS, "indice.json")))
LIBROS = [(b["id"], b) for b in indice]
OSIS = ["Gen","Exod","Lev","Num","Deut","Josh","Judg","Ruth","1Sam","2Sam","1Kgs","2Kgs","1Chr","2Chr","Ezra","Neh","Esth","Job","Ps","Prov",
        "Eccl","Song","Isa","Jer","Lam","Ezek","Dan","Hos","Joel","Amos","Obad","Jonah","Mic","Nah","Hab","Zeph","Hag","Zech","Mal"]

# ---------------------------------------------------------------- textos originales
VMAP = {}
for el in ET.parse(f"{F}/morphhb/wlc/VerseMap.xml").getroot().iter():
    if el.get("wlc") and el.get("type") == "full": VMAP[el.get("wlc")] = el.get("kjv")

def hebreo(osis):
    root = ET.parse(f"{F}/morphhb/wlc/{osis}.xml").getroot()
    kjv = collections.defaultdict(list); nat = collections.defaultdict(list)
    def clave(r):
        _, c, v = r.split(".")
        return (int(c), max(1, int(re.match(r"\d+", v).group())))
    for verse in root.iter(NS + "verse"):
        ref = verse.get("osisID")
        pal = kjv[clave(VMAP.get(ref, ref))]; pn = nat[clave(ref)]
        hijos = list(verse)
        for i, ch in enumerate(hijos):
            if ch.tag == NS + "note" and (ch.text or "").startswith("KJV:"):
                pal = kjv[clave(ch.text[4:])]
            elif ch.tag == NS + "w":
                w = ch
                if ch.get("type") == "x-ketiv":
                    nx = hijos[i + 1] if i + 1 < len(hijos) else None
                    q = nx.find(f".//{NS}rdg/{NS}w") if nx is not None else None
                    if q is not None: w = q
                x = {"raw": (w.text or "").replace("/", ""), "lemma": w.get("lemma", ""), "morph": w.get("morph", "")}
                pal.append(x); pn.append(x)
            elif ch.tag == NS + "seg" and ch.get("type") == "x-maqqef" and pal:
                pal[-1]["maq"] = True
    return kjv, nat

def sinaitico():
    root = ET.parse(f"{F}/codex-sinaiticus/sinaiticus_full_v195.xml").getroot()
    import sinaitico as S
    out = collections.defaultdict(dict)
    for ab in root.iter("ab"):
        m = re.match(r"V-B(\d+)K(\d+)V(\d+)-\d+-(\w+)", ab.get("{http://www.w3.org/XML/1998/namespace}id") or "")
        if not m or m.group(4) not in S.NOMBRES: continue
        lid, c, v = S.NOMBRES[m.group(4)], int(m.group(2)), int(m.group(3))
        if v == 0: continue
        lista = out[lid].setdefault((c, v), [])
        def rec(el, corr):
            for ch in el:
                if ch.tag == "rdg": rec(ch, corr or ch.get("type") == "corr")
                elif ch.tag == "w":
                    if corr: continue
                    raw = re.sub(r"\s+", "", "".join(ch.itertext()))
                    n = re.sub(r"\D", "", ch.get("lemma") or "") or S.sacra(raw) or ""
                    norm = ch.get("norm") or ""
                    if not raw and not norm: continue
                    lista.append({"raw": raw, "norm": norm.replace("’", "").replace("'", "").replace("᾿", ""), "n": n, "lem": ch.get("corresp") or ""})
                elif ch.tag == "seg" and ch.get("type") == "margin": continue
                elif ch.tag == "note": continue
                else: rec(ch, corr)
        rec(ab, False)
    # palabras del copista original sin lema: buscar la misma palabra en la SBLGNT del versículo
    import difflib
    lem2n = {}
    for lid in out:
        for ws in out[lid].values():
            for x in ws:
                if x["n"] and x["lem"]: lem2n.setdefault(base_gr(x["lem"]), x["n"])
    try:
        sd = json.load(open(f"{F}/strongs/greek/strongs-greek-dictionary.js".replace(".js", ".json")))
    except Exception:
        txt = open(f"{F}/strongs/greek/strongs-greek-dictionary.js", encoding="utf-8").read()
        sd = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
    for k, v in sd.items():
        lem2n.setdefault(base_gr(v.get("lemma", "")), k[1:])
    NTF = sorted(f for f in os.listdir(f"{F}/sblgnt") if f.endswith("morphgnt.txt"))
    nt_ids = [lid for lid, _ in LIBROS][39:]
    for bi, fn in enumerate(NTF):
        lid = nt_ids[bi]
        sbl = collections.defaultdict(list)
        for linea in open(f"{F}/sblgnt/{fn}", encoding="utf-8"):
            p = linea.split()
            sbl[(int(p[0][2:4]), int(p[0][4:6]))].append((re.sub("[⸀⸁⸂⸃⸄⸅⟦⟧]", "", p[4]), p[6]))
        for cv, ws in out.get(lid, {}).items():
            cand = sbl.get(cv, [])
            usadas_sbl = set()
            for x in ws:
                if x["n"] and not x["norm"] and cand:
                    # nombre sagrado abreviado (θϲ, κϲ, ιϲ…): tomar la palabra completa de la SBLGNT con el mismo lema
                    for k2, (forma, lema) in enumerate(cand):
                        if k2 not in usadas_sbl and lem2n.get(base_gr(lema)) == x["n"]:
                            x["norm"] = forma; usadas_sbl.add(k2); break
                if x["n"] or not cand: continue
                b = itac(x["raw"])
                mejor, mf = 0, None
                for forma, lema in cand:
                    r = difflib.SequenceMatcher(None, b, itac(forma)).ratio()
                    if r > mejor: mejor, mf = r, (forma, lema)
                if mejor >= 0.6:
                    x["n"] = lem2n.get(base_gr(mf[1]), "")
                    x["norm"] = mf[0]
    return out

def base_gr(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(ch for ch in t if not unicodedata.combining(ch)).replace("ς", "σ").replace("ϲ", "σ")

def itac(t):
    t = base_gr(t)
    for a, b in (("ει", "ι"), ("αι", "ε"), ("οι", "ι"), ("η", "ι"), ("υ", "ι"), ("ω", "ο"), ("ϊ", "ι"), ("ϋ", "ι")):
        t = t.replace(a, b)
    return re.sub(r"[^α-ω]", "", t)

# ---------------------------------------------------------------- tokens
PALABRA = re.compile(r"\{YHWH\}|[A-Za-zÁÉÍÓÚÜÑáéíóúüñàèìòùÀÈÌÒÙ]+")
def norm_es(w):
    if w == "{YHWH}": return "yhwh"
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(ch for ch in w if not unicodedata.combining(ch))
    return w
def raiz_es(w):
    n = norm_es(w)
    return n[:5]

def fuente_heb(x):
    """Fichas de una palabra hebrea: prefijos, lema y sufijo pronominal."""
    toks = []
    partes = x["lemma"].split("/")
    morf = x["morph"][1:].split("/") if x["morph"] else []
    for k, p in enumerate(partes):
        p = p.strip()
        if not p: continue
        if re.fullmatch(r"[a-z]", p): toks.append("P" + p)
        else:
            d = re.sub(r"\D", "", p)
            if d: toks.append("H" + d)
    if morf and morf[-1].startswith("S"): toks.append("S" + morf[-1][1:])
    return toks or ["H?"]

def clave_heb(x):
    for p in reversed(x["lemma"].split("/")):
        d = re.sub(r"\D", "", p)
        if d: return "H" + d
    return ""

# ---------------------------------------------------------------- modelo IBM 1
def entrenar(pares, iters=7):
    """pares: lista de (fuente_tokens, destino_tokens). Devuelve t[(f,e)] como dict anidado (prob de e dado f)."""
    vf, ve = {"NULL": 0}, {}
    S, T = [], []
    for fs, es in pares:
        S.append([0] + [vf.setdefault(f, len(vf)) for f in fs])
        T.append([ve.setdefault(e, len(ve)) for e in es])
    occ_s, occ_t, occ_id = [], [], []
    k = 0
    for s, t in zip(S, T):
        if not s or not t: continue
        sa = np.array(s, np.int32); ta = np.array(t, np.int32)
        occ_s.append(np.tile(sa, len(ta))); occ_t.append(np.repeat(ta, len(sa)))
        occ_id.append(np.repeat(np.arange(k, k + len(ta), dtype=np.int64), len(sa))); k += len(ta)
    occ_s = np.concatenate(occ_s); occ_t = np.concatenate(occ_t); occ_id = np.concatenate(occ_id)
    clave = occ_s.astype(np.int64) * len(ve) + occ_t
    uniq, pid = np.unique(clave, return_inverse=True)
    us = (uniq // len(ve)).astype(np.int64)
    prob = np.full(len(uniq), 1.0 / len(ve))
    for it in range(iters):
        p = prob[pid]
        den = np.bincount(occ_id, p, minlength=k)
        post = p / den[occ_id]
        cnt = np.bincount(pid, post, minlength=len(uniq))
        tot = np.bincount(us, cnt, minlength=len(vf))
        prob = cnt / np.maximum(tot[us], 1e-12)
    tabla = {}
    ue = (uniq % len(ve)).astype(np.int64)
    inv_f = {i: f for f, i in vf.items()}; inv_e = {i: e for e, i in ve.items()}
    for a, b, pr in zip(us.tolist(), ue.tolist(), prob.tolist()):
        if pr > 1e-4: tabla[(inv_f[a], inv_e[b])] = pr
    return tabla

ESPERAN_SIG = set("el la los las lo un una unos unas de del a al en por para con sin y e ni o u que se su sus mi mis tu tus nuestro nuestra nuestros nuestras vuestro vuestra vuestros vuestras le les me te nos os".split())
FUNC_SRC_H = {"H853", "H834", "H3588", "H5921", "H413", "H4480", "H5973", "H854"}
FUNC_SRC_G = {"G3588", "G2532", "G1161", "G1063", "G3754", "G846", "G1722", "G1519", "G1537"}

FUNC_ES = set("el la los las lo un una unos unas de del a al en por para con sin y e ni o u que se su sus mi mis tu tus le les me te nos os es".split())

def alinear(tabla, fuente, palabras_es, lam=2.0, inv=None, n_pal=None, func_src=None):
    """Devuelve, para cada palabra española, el índice de la palabra original (o -1).
    1) puntaje con las dos direcciones del modelo y cercanía de posición;
    2) enlaces de mayor a menor puntaje, con un cupo por palabra original;
    3) las palabras de contenido que quedan sueltas se unen con palabras originales sueltas cercanas."""
    I, J = len(palabras_es), len(fuente)
    W = n_pal if n_pal is not None else (max(wi for _, wi in fuente) + 1 if fuente else 0)
    pos_w = collections.defaultdict(list); cupo = collections.Counter()
    for j, (f, wi) in enumerate(fuente): pos_w[wi].append(j); cupo[wi] += 1
    cand = []
    for i, e in enumerate(palabras_es):
        for j, (f, wi) in enumerate(fuente):
            p1 = tabla.get((f, e), 0.0)
            p2 = inv.get((e, f), 0.0) if inv is not None else p1
            if p1 <= 0 or p2 <= 0: continue
            lj = 9.0 if e in FUNC_ES else lam
            s = math.sqrt(p1 * p2) * math.exp(-lj * abs((i + 0.5) / I - (j + 0.5) / J))
            if s >= 0.012: cand.append((s, i, wi))
    cand.sort(reverse=True)
    res = [-1] * I; usados = collections.Counter()
    for s, i, wi in cand:
        if res[i] != -1 or usados[wi] >= cupo[wi] + 1: continue
        res[i] = wi; usados[wi] += 1
    # huecos: palabras de contenido sin pareja <-> palabras originales de contenido sin pareja
    sueltas_w = [wi for wi in range(W) if usados[wi] == 0 and not (func_src and wi in func_src)]
    if sueltas_w:
        for i, e in enumerate(palabras_es):
            if res[i] != -1 or e in FUNC_ES or len(e) < 3: continue
            ri = (i + 0.5) / I
            mejor, mw = 0.22, None
            for wi in sueltas_w:
                rj = (sum(pos_w[wi]) / len(pos_w[wi]) + 0.5) / J
                d = abs(ri - rj)
                if d < mejor: mejor, mw = d, wi
            if mw is not None:
                res[i] = mw; usados[mw] += 1
                if usados[mw] >= 2: sueltas_w.remove(mw)
                if not sueltas_w: break
    return res

MANUAL = json.load(open(os.path.join(F, "il_manual.json"), encoding="utf-8")) if os.path.exists(os.path.join(F, "il_manual.json")) else {}
def quitar(t):
    """forma sin vocales ni acentos, para comparar."""
    t = unicodedata.normalize("NFD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch) and not ("\u0591" <= ch <= "\u05c7"))
    return t.lower().replace("ς", "σ").replace("ϲ", "σ").replace("/", "")

def segmentar(texto, asign, toks):
    """Une palabras españolas seguidas que vienen de la misma palabra original. toks: lista de (inicio, fin, palabra)."""
    n = len(toks)
    a = asign[:]
    # palabras sin pareja: artículos y preposiciones van con la siguiente; las demás con la anterior
    for i in range(n):
        if a[i] != -1: continue
        w = norm_es(toks[i][2])
        sig = next((a[k] for k in range(i + 1, min(n, i + 4)) if a[k] != -1 and not re.search(r"[.;:!?]", texto[toks[i][1]:toks[k][0]])), -1)
        ant = next((a[k] for k in range(i - 1, max(-1, i - 4), -1) if a[k] != -1 and not re.search(r"[.;:!?]", texto[toks[k][1]:toks[i][0]])), -1)
        if w in ESPERAN_SIG: a[i] = sig if sig != -1 else -2
        else: a[i] = ant if ant != -1 else -2
    segs = []
    for i in range(n):
        s, e, _ = toks[i]
        if a[i] < 0: continue
        if segs and segs[-1][2] == a[i] and not re.search(r"[.;:!?«»()]", texto[segs[-1][1]:s]):
            segs[-1][1] = e
        else:
            segs.append([s, e, a[i]])
    return segs

def main():
    print("leyendo textos…", flush=True)
    SIN = sinaitico()
    libros = {}
    pares_h, pares_g = [], []
    for li, (lid, info) in enumerate(LIBROS):
        datos = json.load(open(os.path.join(DATOS, f"{lid}.json")))
        at = li < 39
        if at:
            kjv, nat = hebreo(OSIS[li])
        caps = []
        for ci, cap in enumerate(datos["caps"]):
            c = ci + 1
            fuente_c = None
            if at:
                def ajuste(m):
                    r = [math.log((len(v["t"]) + 20) / (len(m.get((c, v["v"]), [])) * 6 + 20)) for v in cap["versos"]]
                    med = sum(r) / len(r); return sum(abs(x - med) for x in r) / len(r)
                a1, a2 = ajuste(kjv), ajuste(nat)
                fuente_c = nat if a2 < a1 - 0.01 else kjv
                n_orig = len({v for (cc, v) in fuente_c if cc == c})
                ok = min(a1, a2) <= 0.2 and n_orig == len(cap["versos"]) and all(v["t"].strip() for v in cap["versos"])
            versos = []
            for v in cap["versos"]:
                if at:
                    ws = fuente_c.get((c, v["v"]), []) if ok else []
                else:
                    ws = SIN.get(lid, {}).get((c, v["v"]), [])
                textos = {"t": v.get("t", "")}
                if v.get("m"): textos["m"] = v["m"]
                fuente = []
                for wi, x in enumerate(ws):
                    for tk in (fuente_heb(x) if at else ["G" + x["n"] if x["n"] else "G?"]):
                        fuente.append((tk, wi))
                versos.append((v["v"], ws, textos, fuente))
                if fuente:
                    for k, tx in textos.items():
                        es = [raiz_es(m.group()) for m in PALABRA.finditer(tx)]
                        (pares_h if at else pares_g).append(([f for f, _ in fuente], es))
            caps.append(versos)
        libros[lid] = (at, caps)
        print(" ", lid, flush=True)
    print("entrenando hebreo…", len(pares_h), flush=True)
    th = entrenar(pares_h); thi = entrenar([(e, f) for f, e in pares_h])
    print("entrenando griego…", len(pares_g), flush=True)
    tg = entrenar(pares_g); tgi = entrenar([(e, f) for f, e in pares_g])
    # traducciones más usadas de cada palabra (para el diccionario)
    usos = {"h": collections.defaultdict(collections.Counter), "g": collections.defaultdict(collections.Counter)}
    formas = {"h": {}, "g": {}}
    cuenta = {"h": collections.Counter(), "g": collections.Counter()}
    print("alineando y escribiendo…", flush=True)
    for lid, (at, caps) in libros.items():
        tabla, inv = (th, thi) if at else (tg, tgi)
        salida = []
        for versos in caps:
            vs = []
            for vnum, ws, textos, fuente in versos:
                if not fuente:
                    vs.append([vnum]); continue
                usadas = {}
                segs_txt = {}
                rv_toks, rv_asign = [], []
                for k, tx in textos.items():
                    toks = [(m.start(), m.end(), m.group()) for m in PALABRA.finditer(tx)]
                    if not toks: continue
                    fsrc = {wi for wi, x in enumerate(ws) if ((clave_heb(x) in FUNC_SRC_H) if at else (("G" + x["n"]) in FUNC_SRC_G or not x["n"]))}
                    asign = alinear(tabla, fuente, [raiz_es(t[2]) for t in toks], lam=2.0, inv=inv, n_pal=len(ws), func_src=fsrc)
                    if k == "t":
                        rv_toks, rv_asign = toks, asign
                    elif k == "m" and "t" in textos and rv_asign:
                        # versión moderna: si la misma palabra está en la Reina-Valera, usar la alineación de esa palabra
                        rv_r = [raiz_es(x[2]) for x in rv_toks]
                        for i2, tk in enumerate(toks):
                            r = raiz_es(tk[2])
                            if norm_es(tk[2]) in FUNC_ES: continue
                            cands = [j for j, rr in enumerate(rv_r) if rr == r and rv_asign[j] >= 0]
                            if cands:
                                j = min(cands, key=lambda j: abs(j / len(rv_r) - i2 / len(toks)))
                                asign[i2] = rv_asign[j]
                    if k == "t":
                        for (s, e, w), a in zip(toks, asign):
                            if a >= 0:
                                key = (clave_heb(ws[a]) if at else ("G" + ws[a]["n"] if ws[a]["n"] else ""))
                                if key: usos["h" if at else "g"][key][w if w != "{YHWH}" else "YHWH"] += 1
                    man = MANUAL.get(f"{lid}.{len(salida)+1}.{vnum}.{k}")
                    if man:
                        formas_n = [quitar(x["raw"] if at else (x["norm"] or x["raw"])) for x in ws]
                        for pal, oc, orig, oc2 in man:
                            ii = [i2 for i2, tk in enumerate(toks) if tk[2] == pal]
                            jj = [j2 for j2, f2 in enumerate(formas_n) if f2 == quitar(orig)]
                            if not orig and len(ii) >= oc: asign[ii[oc - 1]] = -2
                            elif len(ii) >= oc and len(jj) >= oc2: asign[ii[oc - 1]] = jj[oc2 - 1]
                    segs = segmentar(tx, asign, toks)
                    for sg in segs: usadas.setdefault(sg[2], len(usadas))
                    segs_txt[k] = segs
                orden = sorted(usadas, key=lambda w: usadas[w])
                nuevo = {w: i for i, w in enumerate(orden)}
                lista = []
                for w in orden:
                    x = ws[w]
                    if at:
                        forma = CANT.sub("", x["raw"]); key = clave_heb(x)
                        pr = pronuncia.heb(x["raw"])
                        if key in ("H3068", "H3069"):
                            pre = [p.strip() for p in x["lemma"].split("/") if re.fullmatch(r"[a-z]", p.strip())]
                            pr = "-".join([{"b": "be", "l": "le", "m": "me", "c": "ve", "k": "ke", "d": "ha"}.get(p, "") for p in pre] + ["Yahweh"])
                        aram = x["morph"].startswith("A")
                        lista.append([forma, pr, key] + ([1] if aram else []))
                        cuenta["h"][key] += 1
                        if key and key not in formas["h"]: formas["h"][key] = aram
                    else:
                        key = "G" + x["n"] if x["n"] else ""
                        forma = x["norm"] or x["raw"]
                        lista.append([forma, pronuncia.gr(forma), key, x["raw"]])
                        cuenta["g"][key] += 1
                fila = [vnum, lista, [[s, e, nuevo[w]] for s, e, w in segs_txt.get("t", [])]]
                if "m" in segs_txt: fila.append([[s, e, nuevo[w]] for s, e, w in segs_txt["m"]])
                vs.append(fila)
            salida.append(vs)
        json.dump({"c": salida}, open(os.path.join(OUT, f"{lid}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump({"usos": {k: {kk: vv.most_common(12) for kk, vv in v.items()} for k, v in usos.items()},
               "cuenta": cuenta, "aram": formas["h"]}, open(os.path.join(F, "usos.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("listo")

if __name__ == "__main__":
    main()
