"""Arregla la numeración de versículos de la Reina-Valera 1909 (archivo SpaRV.json de scrollmapper),
que en algunos capítulos tiene versículos vacíos, versículos unidos o versículos pasados al capítulo siguiente.
Se toma como guía la numeración de la Reina-Valera 1865 (SpaRV1865.json), que es la numeración normal en español.
El texto sigue siendo el de 1909; solo se reparte de nuevo entre los versículos correctos."""
import json, re, unicodedata, difflib

def _n(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("j", "h").replace("z", "s").replace("c", "s").replace("v", "b").replace("y", "i").replace("th", "t").replace("ph", "f")
    return re.sub(r"[^a-z ]", " ", t)

def _palabras(t):
    return [(m.start(), m.group()) for m in re.finditer(r"\S+", t)]

def _sim(a, b):
    return difflib.SequenceMatcher(None, _n(" ".join(a.split()[:7])), _n(" ".join(b.split()[:7]))).ratio()

def partir(texto, guias):
    """Parte un versículo que en 1909 quedó unido: un trozo por cada guía (versículos de 1865), cortando donde mejor empiece cada guía."""
    if len(guias) == 1: return [texto.strip()]
    pal = _palabras(texto); cortes = [0]; desde = 1
    for gi, g in enumerate(guias[1:], 1):
        resto = len(guias) - gi
        mejor, mi = -1, None
        for k in range(desde, len(pal) - resto + 1):
            prev = texto[:pal[k][0]].rstrip()
            bonus = 0.2 if prev[-1:] in ".;:?!" else (0.05 if prev[-1:] == "," else -0.1)
            r = _sim(" ".join(w for _, w in pal[k:k + 7]), g) + bonus
            if r > mejor: mejor, mi = r, k
        if mi is None: return None
        cortes.append(pal[mi][0]); desde = mi + 1
    trozos = [texto[a:b].strip() for a, b in zip(cortes, cortes[1:] + [len(texto)])]
    return trozos if all(trozos) else None

def repartir(slots, guias):
    """Alinea los versículos de 1909 (slots) con los de 1865 (guias): cada versículo de 1909 cubre 1 a 4 de 1865."""
    I, J = len(slots), len(guias)
    NEG = -1e9
    dp = [[NEG] * (J + 1) for _ in range(I + 1)]; de = [[0] * (J + 1) for _ in range(I + 1)]
    dp[0][0] = 0
    for i in range(1, I + 1):
        for j in range(1, J + 1):
            for m in range(1, 13):
                if j - m < 0 or dp[i - 1][j - m] == NEG: continue
                lg = sum(len(g) for g in guias[j - m:j]); ls = len(slots[i - 1])
                sc = _sim(slots[i - 1], guias[j - m]) + 1.3 * min(ls, lg) / max(ls, lg, 1) - 0.05 * (m - 1)
                if dp[i - 1][j - m] + sc > dp[i][j]: dp[i][j] = dp[i - 1][j - m] + sc; de[i][j] = m
    if dp[I][J] == NEG: return None
    trozos = []; i, j = I, J; pasos = []
    while i > 0:
        m = de[i][j]; pasos.append((i - 1, j - m, j)); i -= 1; j -= m
    for si, a, b in reversed(pasos):
        t = partir(slots[si], guias[a:b])
        if not t: return None
        trozos += t
    return trozos

# capítulos que se reparten juntos (el texto de 1909 corre de un capítulo a otro)
GRUPOS = {("Job", 38): [38, 39, 40, 41]}
# versículos que quedaron unidos también en 1865: se cortan donde empieza esta frase
CORTES = [("II Chronicles", 33, "por lo cual Jehová trajo contra ellos")]

def cortes_manuales(rv):
    hechos = []
    B = {b["name"]: b for b in rv}
    for libro, c, frase in CORTES:
        vs = B[libro]["chapters"][c - 1]["verses"]
        for i, v in enumerate(vs):
            k = v["text"].find(frase)
            if k > 0:
                a, z = v["text"][:k].strip().rstrip(":;,") + ".", v["text"][k:].strip()
                z = z[:1].upper() + z[1:]
                textos = [x["text"] for x in vs[:i]] + [a, z] + [x["text"] for x in vs[i + 1:]]
                while textos and not textos[-1].strip(): textos.pop()
                B[libro]["chapters"][c - 1]["verses"] = [{"verse": n + 1, "text": t} for n, t in enumerate(textos)]
                hechos.append(f"{libro} {c}: cortado en «{frase}»"); break
    return hechos

def job_39_40(rv):
    """Job 39:30 de 1909 trae pegados Job 40:1-2; se separan y se ordenan 40:1-5 como en la numeración normal."""
    B = {b["name"]: b for b in rv}
    c39 = B["Job"]["chapters"][38]["verses"]; c40 = B["Job"]["chapters"][39]["verses"]
    t = c39[-1]["text"]; k = t.find("A más de eso"); q = t.find("¿Es sabiduría")
    if k < 0 or q < k or not c40[0]["text"].startswith("Y respondió Job"): return []
    c39[-1]["text"] = t[:k].strip()
    nuevos = [t[k:q].strip(), t[q:].strip(), c40[0]["text"], c40[1]["text"] + " " + c40[2]["text"], c40[3]["text"] + " " + c40[4]["text"]]
    resto = [v["text"] for v in c40[5:]]
    B["Job"]["chapters"][39]["verses"] = [{"verse": i + 1, "text": x} for i, x in enumerate(nuevos + resto)]
    return ["Job 39:30 y 40:1-5 separados"]

def arreglar(rv, rv65):
    nombres65 = {b["name"]: b for b in rv65}
    cambios = []
    for b in rv:
        b65 = nombres65.get(b["name"])
        if not b65: continue
        caps = b["chapters"]
        for ci, cap in enumerate(caps):
            vacios = [v for v in cap["verses"] if not v["text"].strip()]
            if not vacios or ci >= len(b65["chapters"]): continue
            # trozo a repartir: este capítulo y, si el siguiente empieza con los versículos que faltan aquí, también el siguiente
            grupo = [ci]
            fijo = GRUPOS.get((b["name"], ci + 1))
            if fijo is not None:
                if fijo == "hecho": continue
                grupo = [g - 1 for g in fijo]
                for g in fijo[1:]: GRUPOS[(b["name"], g)] = "hecho"
            elif ci + 1 < len(caps) and ci + 1 < len(b65["chapters"]):
                ult = b65["chapters"][ci]["verses"][-1]["text"]
                sig1 = caps[ci + 1]["verses"][0]["text"]
                if difflib.SequenceMatcher(None, _n(" ".join(ult.split()[:7])), _n(" ".join(sig1.split()[:7]))).ratio() > 0.5 or \
                   difflib.SequenceMatcher(None, _n(" ".join(b65["chapters"][ci]["verses"][-len(vacios)]["text"].split()[:7])), _n(" ".join(sig1.split()[:7]))).ratio() > 0.5:
                    grupo.append(ci + 1)
            slots = [v["text"].strip() for g in grupo for v in caps[g]["verses"] if v["text"].strip()]
            guias = [v["text"] for g in grupo for v in b65["chapters"][g]["verses"]]
            while guias and not guias[-1].strip(): guias.pop()   # 1865 también trae algún versículo vacío al final
            trozos = repartir(slots, guias)
            if not trozos:
                cambios.append(f"NO SE PUDO: {b['name']} {ci+1}"); continue
            k = 0
            for gi, g in enumerate(grupo):
                n = len(b65["chapters"][g]["verses"]) if gi < len(grupo) - 1 else len(trozos) - k
                caps[g]["verses"] = [{"verse": i + 1, "text": trozos[k + i]} for i in range(n)]
                k += n
            cambios.append(f"{b['name']} {', '.join(str(g+1) for g in grupo)}")
    return cambios + cortes_manuales(rv) + job_39_40(rv)

if __name__ == "__main__":
    import sys
    rv = json.load(open(sys.argv[1]))["books"]; rv65 = json.load(open(sys.argv[2]))["books"]
    for c in arreglar(rv, rv65): print(c)
