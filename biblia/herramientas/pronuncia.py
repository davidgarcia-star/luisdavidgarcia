"""Pronunciación en letras españolas del hebreo vocalizado (con acentos de cantilación) y del griego politónico."""
import unicodedata, re

# ----------------------------------------------------------------- utilidades de acento español
VOC = "aeiou"
TILDE = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}

def acentuar(silabas, tonica):
    """silabas: lista de cadenas; tonica: índice de la sílaba tónica. Pone tilde según las reglas del español."""
    if not silabas: return ""
    pal = "".join(silabas)
    n = len(silabas)
    if n == 1 or tonica is None: return pal
    tonica = max(0, min(n - 1, tonica))
    ult = pal[-1]
    llana_def = ult in VOC or ult in "ns"
    defecto = n - 2 if llana_def else n - 1
    if tonica == defecto: return pal
    s = silabas[tonica]
    # tilde en la vocal núcleo (la última vocal fuerte o la vocal)
    idx = None
    for k in range(len(s) - 1, -1, -1):
        if s[k] in "aeo": idx = k; break
    if idx is None:
        for k in range(len(s) - 1, -1, -1):
            if s[k] in "iu": idx = k; break
    if idx is None: return pal
    silabas = silabas[:]
    silabas[tonica] = s[:idx] + TILDE[s[idx]] + s[idx + 1:]
    return "".join(silabas)

# ----------------------------------------------------------------- HEBREO
SHVA, HPATAJ, HSEGOL, HQAMETS = "ְ", "ֲ", "ֱ", "ֳ"
HIRIQ, TSERE, SEGOL, PATAJ, QAMETS, HOLAM, HOLAMV, QUBUTS, QQATAN = "ִ", "ֵ", "ֶ", "ַ", "ָ", "ֹ", "ֺ", "ֻ", "ׇ"
DAGESH, METEG, RAFE, SHIN, SIN = "ּ", "ֽ", "ֿ", "ׁ", "ׂ"
VOCALES = {PATAJ: "a", QAMETS: "a", HPATAJ: "a", TSERE: "e", SEGOL: "e", HSEGOL: "e", HIRIQ: "i", HOLAM: "o", HOLAMV: "o",
           QUBUTS: "u", HQAMETS: "o", QQATAN: "o"}
ACENTOS = set(chr(c) for c in range(0x0591, 0x05AF + 1))
POSPOSITIVOS = {"֙", "֠", "֒", "֮"}  # pashta, telisha gedola, segolta, zinor
PREPOSITIVOS = {"֩", "֚"}  # telisha qetana, yetiv

def letras_heb(palabra):
    """Agrupa cada consonante con sus marcas."""
    palabra = palabra.replace("\u034f", "")
    grupos = []
    for ch in unicodedata.normalize("NFD", palabra):
        if "א" <= ch <= "ת":
            grupos.append([ch, ""])
        elif grupos and ("֑" <= ch <= "ׇ"):
            grupos[-1][1] += ch
    return grupos

def heb(palabra):
    """Devuelve la pronunciación aproximada en español (sefardí moderna)."""
    partes = re.split(r"[־\s]+", palabra.strip())
    return "-".join(heb1(p) for p in partes if p)

def heb1(palabra):
    g = letras_heb(palabra)
    if not g: return ""
    # sílaba tónica: consonante con acento (no pos/prepositivo)
    ton_cons = None
    pos = []
    for i, (c, m) in enumerate(g):
        acs = [x for x in m if x in ACENTOS]
        if any(a not in POSPOSITIVOS and a not in PREPOSITIVOS for a in acs):
            ton_cons = i
        if any(a in POSPOSITIVOS for a in acs): pos.append(i)
    if ton_cons is None and len(pos) > 1: ton_cons = pos[0]
    if ton_cons is None:
        for i, (c, m) in enumerate(g):
            if METEG in m: ton_cons = i
    silabas = []   # (texto, indice_consonante_de_la_vocal)
    actual = ""
    n = len(g)
    prev_shva = False
    for i, (c, m) in enumerate(g):
        final = i == n - 1
        dag = DAGESH in m
        voc = ""
        for x in m:
            if x in VOCALES: voc = VOCALES[x]
        if PATAJ in m and HIRIQ in m: voc = "ayi"
        # consonante
        if c == "א": cons = ""
        elif c == "ב": cons = "b" if dag else "v"
        elif c == "ג": cons = "g"
        elif c == "ד": cons = "d"
        elif c == "ה": cons = "h" if (voc or not final or dag) else ""
        elif c == "ו":
            if HOLAM in m and not voc.replace("o", ""):
                # holam male
                if actual or silabas:
                    actual += "o"; silabas.append((actual, i - 1)); actual = ""; prev_shva = False; continue
                cons, voc = "v", "o"
            elif dag and not any(x in VOCALES for x in m):
                actual += "u"; silabas.append((actual, i - 1 if (actual or silabas) else i)); actual = ""; prev_shva = False; continue
            else: cons = "v"
        elif c == "ז": cons = "z"
        elif c == "ח": cons = "j"
        elif c == "ט": cons = "t"
        elif c == "י":
            if not voc and SHVA not in m and silabas and (silabas[-1][0][-1:] in "ie") and not actual:
                continue  # mater lectionis
            cons = "i" if (final and not voc and silabas and not actual and silabas[-1][0][-1:] in "aou") else "y"
        elif c in "כך": cons = "k" if dag else "j"
        elif c == "ל": cons = "l"
        elif c in "מם": cons = "m"
        elif c in "נן": cons = "n"
        elif c == "ס": cons = "s"
        elif c == "ע": cons = ""
        elif c in "פף": cons = "p" if dag else "f"
        elif c in "צץ": cons = "ts"
        elif c == "ק": cons = "k"
        elif c == "ר": cons = "r"
        elif c == "ש": cons = "s" if SIN in m else "sh"
        elif c == "ת": cons = "t"
        else: cons = ""
        # pátaj furtivo (final de palabra en ח ע ה con mappiq)
        if final and voc == "a" and PATAJ in m and c in "חעה" and (silabas or actual):
            if actual:
                silabas.append((actual, i - 1)); actual = ""
            silabas[-1] = (silabas[-1][0] + "a" + cons, silabas[-1][1]); continue
        if voc:
            if cons == "g" and voc in "ei": cons = "gu"
            actual += cons + voc
            silabas.append((actual, i)); actual = ""
            prev_shva = False
        elif SHVA in m:
            vocal = (i == 0) or prev_shva or (dag and i > 0)
            if vocal and not final:
                actual += cons + "e"; silabas.append((actual, i)); actual = ""; prev_shva = False
            else:
                # cierra la sílaba anterior
                if silabas and not actual: silabas[-1] = (silabas[-1][0] + cons, silabas[-1][1])
                else: actual += cons
                prev_shva = True
        else:
            if silabas and not actual: silabas[-1] = (silabas[-1][0] + cons, silabas[-1][1])
            else: actual += cons
            prev_shva = False
    if actual:
        if silabas: silabas[-1] = (silabas[-1][0] + actual, silabas[-1][1])
        else: silabas.append((actual, n - 1))
    if not silabas: return ""
    textos = [s for s, _ in silabas]
    if ton_cons is None:
        tonica = len(textos) - 1
    else:
        tonica = len(textos) - 1
        for k, (_, ci) in enumerate(silabas):
            if ci <= ton_cons: tonica = k
    out = acentuar(textos, tonica)
    out = out.replace("aa", "aá") if False else out
    return out

# ----------------------------------------------------------------- GRIEGO
GR = {"α": "a", "β": "b", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "e", "θ": "th", "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n",
      "ξ": "x", "ο": "o", "π": "p", "ρ": "r", "σ": "s", "ς": "s", "ϲ": "s", "τ": "t", "υ": "i", "φ": "f", "χ": "j", "ψ": "ps", "ω": "o"}
VOCG = set("αεηιουω")
DIPT = {"αι": "ai", "ει": "ei", "οι": "oi", "υι": "ui", "αυ": "au", "ευ": "eu", "ηυ": "eu", "ου": "u"}

def gr(palabra):
    p = unicodedata.normalize("NFD", palabra.strip())
    mayus = p[:1].isupper()
    # unidades: letra base + marcas
    u = []
    for ch in p:
        if unicodedata.combining(ch):
            if u: u[-1][1] += ch
        elif ch.lower() in GR:
            u.append([ch.lower(), ""])
    if not u: return ""
    # agrupar diptongos (si la segunda no lleva diéresis)
    unidades = []  # (texto_es, es_vocal, acentuada, aspirada)
    i = 0
    while i < len(u):
        c, m = u[i]
        if c in VOCG and i + 1 < len(u) and (c + u[i + 1][0]) in DIPT and "̈" not in u[i + 1][1]:
            mm = m + u[i + 1][1]
            unidades.append([DIPT[c + u[i + 1][0]], True, any(x in mm for x in "́̀͂"), "̔" in mm])
            i += 2; continue
        es = GR[c]
        if c == "γ" and i + 1 < len(u) and u[i + 1][0] in "γκξχ": es = "n"
        unidades.append([es, c in VOCG, any(x in m for x in "́̀͂"), "̔" in m])
        i += 1
    # aspiración inicial
    if unidades and unidades[0][3]: unidades[0][0] = "j" + unidades[0][0]
    if u[0][0] == "ρ" and "̔" in u[0][1]: unidades[0][0] = "r"
    # sílabas: cada vocal (o diptongo) es núcleo
    silabas, actual, ton = [], "", None
    for es, voc, ac, _ in unidades:
        if voc:
            if actual.endswith("g") and es[:1] in "ei": actual = actual[:-1] + "gu"
            silabas.append(actual + es); actual = ""
            if ac: ton = len(silabas) - 1
        else:
            actual += es
    if actual:
        if silabas: silabas[-1] += actual
        else: silabas.append(actual)
    out = acentuar(silabas, ton if ton is not None else len(silabas) - 1)
    return out[:1].upper() + out[1:] if mayus else out

if __name__ == "__main__":
    for w in ["בְּרֵאשִׁ֖ית", "בָּרָ֣א", "אֱלֹהִ֑ים", "אֵ֥ת", "הַשָּׁמַ֖יִם", "וְאֵ֥ת", "הָאָֽרֶץ", "חַיָּ֖ה", "וַיֹּ֥אמֶר", "רוּחַ", "יְהוָ֖ה", "נֶ֫פֶשׁ", "מֶ֫לֶךְ", "יְהוֹשָׁפָט", "שָׁל֑וֹם", "תֹּ֙הוּ֙", "וָבֹ֔הוּ"]:
        print(w, heb(w))
    for w in ["λόγος", "ζωή", "θεός", "Κύριος", "Ἰησοῦς", "ἀρχῇ", "ἐγένετο", "οὐρανῶν", "ἡμέρα", "εὐαγγέλιον", "Χριστῷ", "ἄγγελος", "πνεῦμα", "υἱός", "ἀγάπη"]:
        print(w, gr(w))
