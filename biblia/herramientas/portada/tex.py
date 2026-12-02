"""Texturas procedurales: pergamino del rollo (hebreo), páginas del códice (griego uncial), cuero y vueltas del rollo.
Todo en espacio lineal (0..1). Cada textura sabe cuántos píxeles hay por centímetro."""
import numpy as np, cv2, json, random
from PIL import Image, ImageDraw, ImageFont

CARDO = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf"
CARDOB = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
FREE = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
TX = json.load(open("/home/claude/portada/textos.json"))

def lin(c):
    c = np.asarray(c, np.float32) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def ruido(h, w, escala, oct=5, semilla=0, aniso=(1.0, 1.0), pers=0.5):
    """Ruido fractal suave en [-1,1] aprox. escala = tamaño (px) de la octava más grande."""
    rng = np.random.default_rng(semilla)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0; s = float(escala)
    for _ in range(oct):
        gh = max(2, int(h / (s * aniso[0])) + 2); gw = max(2, int(w / (s * aniso[1])) + 2)
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= pers; s /= 2.0
        if s < 1.2: break
    out /= tot
    return out / (out.std() + 1e-6) * 0.5

def suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- escritura a mano
def escribir(mask, lineas, x_der, y0, alto_linea, tam, fuente, rtl, semilla, ancho_col, justificar=True, sobre=None):
    """Dibuja letra por letra con pequeñas variaciones (como un escriba). mask: Image 'L'."""
    rng = random.Random(semilla)
    d = ImageDraw.Draw(mask)
    fuentes = {}
    def F(nombre, s):
        k = (nombre, s)
        if k not in fuentes: fuentes[k] = ImageFont.truetype(nombre, s)
        return fuentes[k]
    for li, linea in enumerate(lineas):
        y = y0 + li * alto_linea
        # medir
        glifos = []
        for ch in linea:
            if ch == " ":
                glifos.append((ch, None, tam * 0.32)); continue
            nombre = fuente
            if ch in "ЄѠ": nombre = FREE
            f = F(nombre, int(tam * rng.uniform(0.96, 1.04)))
            glifos.append((ch, f, f.getlength(ch)))
        total = sum(g[2] for g in glifos)
        extra = 0.0
        if justificar and li < len(lineas) - 1 and total < ancho_col:
            huecos = sum(1 for g in glifos if g[0] == " ")
            extra = (ancho_col - total) / huecos if huecos else 0.0
            extra = min(extra, tam * 0.9)
        x = x_der if rtl else x_der - ancho_col
        for ch, f, w in glifos:
            if f is None:
                x += (-(w + extra) if rtl else (w + extra)); continue
            jy = rng.gauss(0, tam * 0.025); jx = rng.gauss(0, tam * 0.02)
            tinta = int(rng.uniform(200, 255))
            if rtl:
                x -= w; d.text((x + jx, y + jy), ch, font=f, fill=tinta, anchor="ls")
            else:
                d.text((x + jx, y + jy), ch, font=f, fill=tinta, anchor="ls")
                if sobre and sobre.get((li, ch, int(x))):
                    pass
                x += w

def partir(tokens, max_letras, sep=" "):
    lineas, act = [], ""
    for t in tokens:
        cand = (act + sep + t) if act else t
        if len(cand) > max_letras and act:
            lineas.append(act); act = t
        else: act = cand
    if act: lineas.append(act)
    return lineas

# ---------------------------------------------------------------- pergamino base
def pergamino(h, w, semilla, base, oscuro, manchas=0.5, escala_px=40.0):
    """Devuelve albedo lineal (h,w,3) y relieve (h,w)."""
    b = lin(base); o = lin(oscuro)
    n1 = ruido(h, w, 14 * escala_px, 6, semilla)                    # moteado grande
    n2 = ruido(h, w, 3.0 * escala_px, 5, semilla + 1)               # moteado medio
    fib = ruido(h, w, 0.5 * escala_px, 3, semilla + 2, aniso=(1.0, 6.0))  # fibras alargadas
    poro = ruido(h, w, 0.12 * escala_px, 2, semilla + 3)
    t = 0.5 + 0.22 * n1 + 0.12 * n2 + 0.05 * fib
    # manchas de agua con borde más oscuro (marea)
    m = ruido(h, w, 9 * escala_px, 4, semilla + 4)
    mancha = suave(m, 0.55 - manchas * 0.3, 0.75 - manchas * 0.3)
    borde_m = np.exp(-((m - (0.6 - manchas * 0.3)) / 0.03) ** 2) * 0.6
    t = t - 0.25 * mancha - 0.18 * borde_m
    t = np.clip(t, 0, 1)[..., None]
    alb = o + (b - o) * (0.35 + 0.75 * t)
    # leve variación de tono (más rojizo en lo oscuro)
    alb[..., 0] *= 1.0 + 0.06 * n2
    alb[..., 2] *= 1.0 - 0.08 * n1
    alb *= (1.0 + 0.05 * poro)[..., None]
    rel = 0.55 * n1 + 0.35 * n2 + 0.12 * fib + 0.04 * poro
    return np.clip(alb, 0, 1).astype(np.float32), rel.astype(np.float32)

def bordes_rasgados(h, w, semilla, px_cm, arriba=True, abajo=True, izq=False, der=False, prof=0.55, mordidas=6):
    rng = np.random.default_rng(semilla)
    a = np.ones((h, w), np.float32)
    yy = np.arange(h)[:, None]; xx = np.arange(w)[None, :]
    def perfil(n, s):
        p = ruido(1, n, 2.5 * px_cm, 6, s)[0]
        p2 = ruido(1, n, 0.25 * px_cm, 3, s + 9)[0]
        return (p * 0.5 + 0.5) * prof * px_cm + np.abs(p2) * 0.18 * px_cm
    if arriba:
        a *= (yy > perfil(w, semilla)[None, :]).astype(np.float32)
    if abajo:
        a *= (yy < h - 1 - perfil(w, semilla + 1)[None, :]).astype(np.float32)
    if izq:
        a *= (xx > perfil(h, semilla + 2)[:, None]).astype(np.float32)
    if der:
        a *= (xx < w - 1 - perfil(h, semilla + 3)[:, None]).astype(np.float32)
    # mordidas (pedazos perdidos) en los bordes
    for i in range(mordidas):
        cx = rng.uniform(0.05, 0.95) * w
        cy = (rng.uniform(-0.2, 0.6) if rng.random() < 0.5 else h - rng.uniform(-0.2, 0.6) * px_cm * 2) if True else 0
        if cy < h / 2: cy = rng.uniform(-0.3, 0.5) * px_cm
        r = rng.uniform(0.5, 1.6) * px_cm
        ang = np.arctan2(yy - cy, xx - cx)
        rr = r * (1 + 0.35 * np.sin(3 * ang + rng.uniform(0, 6)) + 0.15 * np.sin(7 * ang))
        a *= ((yy - cy) ** 2 + (xx - cx) ** 2 > rr ** 2).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 0.7)
    return a

def oscurecer_bordes(alb, alfa, px_cm, ancho_cm=1.2, fuerza=0.55, color=(70, 44, 22)):
    dist = cv2.distanceTransform((alfa > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / px_cm
    k = np.exp(-dist / ancho_cm)[..., None] * fuerza
    c = lin(color)
    return alb * (1 - k) + c * k

# ---------------------------------------------------------------- ROLLO (hebreo)
def textura_rollo(px_cm=60, ancho_cm=66.0, alto_cm=26.0, semilla=11):
    w, h = int(ancho_cm * px_cm), int(alto_cm * px_cm)
    alb, rel = pergamino(h, w, semilla, (214, 186, 140), (112, 80, 48), manchas=0.55, escala_px=px_cm)
    alfa = bordes_rasgados(h, w, semilla, px_cm, prof=0.7, mordidas=7)
    # agujeros pequeños
    rng = np.random.default_rng(semilla + 5)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(3):
        cx, cy = rng.uniform(0.08, 0.92) * w, rng.uniform(0.12, 0.88) * h
        r = rng.uniform(0.12, 0.45) * px_cm
        sel = (slice(max(0, int(cy - 3 * r)), int(cy + 3 * r)), slice(max(0, int(cx - 3 * r)), int(cx + 3 * r)))
        Y, Xx = yy[sel], xx[sel]
        ang = np.arctan2(Y - cy, Xx - cx)
        rr = r * (1 + 0.18 * np.sin(3 * ang + rng.uniform(0, 6)) + 0.1 * np.sin(5 * ang + rng.uniform(0, 6)))
        dd = np.sqrt((Y - cy) ** 2 + (Xx - cx) ** 2)
        alfa[sel] *= (dd > rr)
        alb[sel] *= (1 - 0.45 * np.exp(-np.maximum(dd - rr, 0) / (0.25 * px_cm)))[..., None]
    # renglones a punta seca
    mask = Image.new("L", (w, h), 0)
    margen_sup, alto_l = 2.3 * px_cm, 0.78 * px_cm
    nl = int((alto_cm - 2.3 - 2.4) / 0.78)
    col_w, gap = 10.6 * px_cm, 1.7 * px_cm
    letras = TX["he"]
    # columnas de derecha a izquierda
    lineas_todas = partir(letras, 30)
    i = 0; x_der = w - 1.6 * px_cm; cols = []
    regla = np.zeros((h, w), np.float32)
    while x_der - col_w > 0.4 * px_cm:
        cols.append(x_der)
        for k in range(nl):
            yl = int(margen_sup + k * alto_l + 0.06 * px_cm)
            regla[yl:yl + 2, int(x_der - col_w):int(x_der)] = 1
        escribir(mask, lineas_todas[i:i + nl], x_der, margen_sup, alto_l, int(0.52 * px_cm), CARDOB, True, semilla + len(cols), col_w)
        i += nl
        x_der -= col_w + gap
    tinta = np.asarray(mask, np.float32) / 255.0
    tinta = cv2.GaussianBlur(tinta, (0, 0), 0.6)
    desv = 0.78 + 0.22 * ruido(h, w, 1.5 * px_cm, 4, semilla + 7)
    gastado = suave(ruido(h, w, 6 * px_cm, 4, semilla + 8), 0.45, 0.95)     # tinta borrada en zonas
    tinta = np.clip(tinta * desv * (1 - 0.75 * gastado), 0, 1)
    ink = lin((34, 24, 16))
    alb = alb * (1 - 0.16 * regla[..., None] * 0.35)
    alb = alb * (1 - tinta[..., None]) + ink * tinta[..., None]
    # costura entre hojas (hilo) en un hueco entre columnas
    if len(cols) > 2:
        xs = int(cols[1] + gap * 0.5 - col_w * 0 + 0)  # en el hueco a la izquierda de la 1.a columna
        xs = int(cols[1] + 0.5 * gap)
        alb[:, xs - 1:xs + 2] *= 0.72
        for yk in range(int(0.9 * px_cm), h - int(0.9 * px_cm), int(1.15 * px_cm)):
            alb[yk:yk + int(0.45 * px_cm), xs - 3:xs + 4] = lin((92, 70, 44))
            rel[yk:yk + int(0.45 * px_cm), xs - 3:xs + 4] += 1.2
        rel[:, xs - 2:xs + 3] -= 0.8
    # pliegues horizontales y grietas
    for yk in rng.uniform(0.2, 0.8, 2):
        y = int(yk * h)
        perf = (ruido(1, w, 3 * px_cm, 4, int(yk * 1000))[0] * 0.25 * px_cm).astype(np.float32)
        Y = np.arange(h)[:, None] - (y + perf[None, :])
        pl = np.exp(-(Y / (0.12 * px_cm)) ** 2)
        rel -= 0.7 * pl
        alb *= (1 - 0.05 * pl)[..., None]
    alb = oscurecer_bordes(alb, alfa, px_cm, 1.0, 0.6)
    rel = rel + 0.6 * tinta
    return dict(alb=alb, rel=rel, alfa=alfa, tinta=tinta, px_cm=px_cm, w_cm=ancho_cm, h_cm=alto_cm)

def textura_vuelta(px_cm=40, circ_cm=27.0, alto_cm=26.0, semilla=21):
    """Cara exterior del rollo (reverso del pergamino, sin texto)."""
    w, h = int(circ_cm * px_cm), int(alto_cm * px_cm)
    alb, rel = pergamino(h, w, semilla, (206, 178, 132), (104, 74, 44), manchas=0.45, escala_px=px_cm)
    # bandas horizontales sutiles por las capas de abajo
    alfa = bordes_rasgados(h, w, semilla, px_cm, prof=0.5, mordidas=0)
    alb = oscurecer_bordes(alb, alfa, px_cm, 0.8, 0.5)
    return dict(alb=alb, rel=rel, alfa=alfa, px_cm=px_cm)

# ---------------------------------------------------------------- CÓDICE (griego)
SACRA = {"θϲ", "θυ", "θω", "θν", "κϲ", "κυ", "κω", "κν", "ιϲ", "ιυ", "ιν", "χϲ", "χυ", "χω", "χν", "πνα", "πνϲ", "πνι", "υϲ", "υυ", "υν", "ανοϲ", "ανου", "ανω", "ανον", "ανοι", "ανων", "ουνου", "ουνω", "πηρ", "πρϲ", "πρι", "πρα", "ϊηλ", "ιηλ", "ιλημ", "δαδ"}

def a_uncial(tokens):
    """Convierte las palabras en letras mayúsculas seguidas (scriptio continua) y marca los nombres sagrados."""
    letras, raya = [], []
    for t in tokens:
        sac = t in SACRA
        for ch in t:
            if ch in "ὁὃ": ch = "ο"
            u = {"ϲ": "Ϲ", "ϊ": "Ϊ", "ϋ": "Ϋ", "ε": "Є", "ω": "Ѡ"}.get(ch, ch.upper())
            if not u.strip(): continue
            letras.append(u); raya.append(sac)
    return letras, raya

def columna_griega(draw, letras, raya, x0, y0, alto_l, n_lin, n_let, tam, rng, tintas):
    i = 0
    for li in range(n_lin):
        y = y0 + li * alto_l
        x = x0
        for k in range(n_let):
            if i >= len(letras): return i
            ch = letras[i]
            f = tintas[(ch in "ЄѠ")]
            jx, jy = rng.gauss(0, tam * 0.02), rng.gauss(0, tam * 0.025)
            draw.text((x + jx, y + jy), ch, font=f, fill=int(rng.uniform(205, 255)), anchor="ls")
            wch = f.getlength(ch)
            if raya[i] and (i + 1 >= len(raya) or not raya[i + 1] or True):
                draw.line([(x - wch * 0.1, y - tam * 0.95), (x + wch * 1.1, y - tam * 0.95)], fill=210, width=max(1, int(tam * 0.06)))
            x += wch * 1.02 + tam * 0.04
            i += 1
    return i

def textura_pagina(lado, px_cm=70, ancho_cm=24.0, alto_cm=27.0, semilla=31):
    w, h = int(ancho_cm * px_cm), int(alto_cm * px_cm)
    alb, rel = pergamino(h, w, semilla + (lado == "der"), (228, 210, 174), (160, 132, 94), manchas=0.3, escala_px=px_cm)
    # el pergamino del Sinaítico es claro; puntitos de folículos
    rng = np.random.default_rng(semilla)
    pts = rng.random((h, w)) > 0.9993
    fol = cv2.GaussianBlur(pts.astype(np.float32), (0, 0), 0.9) * 6
    alb *= (1 - 0.18 * np.clip(fol, 0, 1))[..., None]
    mask = Image.new("L", (w, h), 0); d = ImageDraw.Draw(mask)
    tam = int(0.39 * px_cm)
    fuentes = (ImageFont.truetype(CARDOB, tam), ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf", int(tam * 1.02)))
    exterior, interior, sup = 2.4, 1.5, 2.3
    ncol, gap = 4, 0.95
    col_cm = (ancho_cm - exterior - interior - gap * (ncol - 1)) / ncol
    alto_l = 0.43 * px_cm; n_lin = 46
    x_ini = (interior if lado == "der" else exterior) * px_cm
    r = random.Random(semilla)
    if lado == "der":
        letras, raya = a_uncial(TX["jn"])
    else:
        letras, raya = a_uncial(TX["lc"])
        letras, raya = letras[-(ncol * n_lin * 12):], raya[-(ncol * n_lin * 12):]
    i = 0; regla = np.zeros((h, w), np.float32)
    for c in range(ncol):
        x0 = x_ini + c * (col_cm + gap) * px_cm
        for li in range(n_lin):
            yl = int(sup * px_cm + li * alto_l + 0.04 * px_cm)
            regla[yl:yl + 1, int(x0):int(x0 + col_cm * px_cm)] = 1
        n_let = 12
        if lado == "izq" and c == ncol - 1:
            # final de Lucas: texto, adorno (coronis) y título en tinta roja
            i += columna_griega(d, letras[i:], raya[i:], x0, sup * px_cm, alto_l, 30, n_let, tam, r, fuentes)
            continue
        i += columna_griega(d, letras[i:], raya[i:], x0, sup * px_cm, alto_l, n_lin, n_let, tam, r, fuentes)
    tinta = np.asarray(mask, np.float32) / 255.0
    tinta = cv2.GaussianBlur(tinta, (0, 0), 0.55)
    tinta *= 0.8 + 0.2 * ruido(h, w, 2 * px_cm, 3, semilla + 3)
    ink = lin((52, 30, 16))   # tinta ferrogálica que se volvió marrón
    alb = alb * (1 - 0.05 * regla[..., None])
    alb = alb * (1 - tinta[..., None]) + ink * tinta[..., None]
    if lado == "izq":
        # suscripción en rojo: ЄΥΑΓΓЄΛΙΟΝ ΚΑΤΑ ΛΟΥΚΑΝ, con adorno
        m2 = Image.new("L", (w, h), 0); d2 = ImageDraw.Draw(m2)
        x0 = x_ini + 3 * (col_cm + gap) * px_cm; cx = x0 + col_cm * px_cm / 2
        y = sup * px_cm + 33 * alto_l
        for k in range(5):
            yy = y + k * 0.18 * px_cm
            d2.line([(cx - col_cm * px_cm * 0.42 + (k % 2) * 8, yy), (cx + col_cm * px_cm * 0.42 - (k % 2) * 8, yy)], fill=180, width=2)
        fr = ImageFont.truetype(CARDO, int(tam * 1.05))
        for k, t in enumerate(["ЄΥΑΓΓЄΛΙΟΝ", "ΚΑΤΑ", "ΛΟΥΚΑΝ"]):
            f = fr if "Є" not in t else ImageFont.truetype(FREE, int(tam * 1.05))
            d2.text((cx, y + (2.2 + k * 1.25) * alto_l), t, font=f, fill=230, anchor="ms")
        roja = cv2.GaussianBlur(np.asarray(m2, np.float32) / 255.0, (0, 0), 0.6)
        alb = alb * (1 - roja[..., None]) + lin((150, 52, 30)) * roja[..., None]
    # sombra de manoseo en la esquina inferior exterior
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ex = (w - xx) if lado == "der" else xx
    sucio = np.exp(-((ex / (5 * px_cm)) ** 2 + ((h - yy) / (6 * px_cm)) ** 2))
    alb *= (1 - 0.22 * sucio * (0.6 + 0.4 * ruido(h, w, 2 * px_cm, 3, semilla + 9)))[..., None]
    alfa = bordes_rasgados(h, w, semilla + 4, px_cm, prof=0.12, mordidas=0, izq=(lado == "izq"), der=(lado == "der"))
    alb = oscurecer_bordes(alb, alfa, px_cm, 0.6, 0.35, color=(150, 118, 80))
    rel = rel * 0.5 + 0.4 * tinta
    return dict(alb=alb.astype(np.float32), rel=rel.astype(np.float32), alfa=alfa, px_cm=px_cm)

def textura_cuero(px_cm=30, ancho_cm=56.0, alto_cm=32.0, semilla=41):
    w, h = int(ancho_cm * px_cm), int(alto_cm * px_cm)
    g1 = ruido(h, w, 6 * px_cm, 5, semilla)
    grano = ruido(h, w, 0.08 * px_cm + 1.5, 2, semilla + 1)
    celdas = ruido(h, w, 0.35 * px_cm, 2, semilla + 2)
    t = 0.5 + 0.25 * g1 + 0.08 * celdas
    c1, c2 = lin((70, 38, 18)), lin((28, 14, 7))
    alb = c2 + (c1 - c2) * np.clip(t, 0, 1)[..., None]
    # bordes gastados más claros
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / px_cm
    gast = np.exp(-dist / 0.6) * (0.6 + 0.4 * ruido(h, w, 1 * px_cm, 3, semilla + 3))
    alb = alb * (1 - gast[..., None] * 0.45) + lin((122, 82, 48)) * gast[..., None] * 0.45
    # filetes gofrados (líneas en seco) a 1.5 cm del borde
    fil = np.zeros((h, w), np.float32)
    for m in (1.4, 1.75):
        p = int(m * px_cm)
        cv2.rectangle(fil, (p, p), (w - 1 - p, h - 1 - p), 1.0, 2)
    fil = cv2.GaussianBlur(fil, (0, 0), 0.8)
    alb *= (1 - 0.35 * fil)[..., None]
    rel = 0.7 * g1 + 0.5 * celdas + 0.25 * grano - 2.2 * fil
    return dict(alb=np.clip(alb, 0, 1).astype(np.float32), rel=rel.astype(np.float32), px_cm=px_cm, w_cm=ancho_cm, h_cm=alto_cm)

if __name__ == "__main__":
    import time
    t = time.time(); r = textura_rollo(); print("rollo", r["alb"].shape, time.time() - t)
    out = (np.clip(r["alb"], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    out = np.dstack([out, (r["alfa"] * 255).astype(np.uint8)])
    Image.fromarray(out[:, :, [0, 1, 2, 3]], "RGBA").resize((out.shape[1] // 3, out.shape[0] // 3)).save("/tmp/t_rollo.png")
    t = time.time(); p = textura_pagina("der"); q = textura_pagina("izq"); print("pag", time.time() - t)
    for n, x in (("der", p), ("izq", q)):
        o = (np.clip(x["alb"], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
        Image.fromarray(o).resize((o.shape[1] // 2, o.shape[0] // 2)).save(f"/tmp/t_pag_{n}.png")
