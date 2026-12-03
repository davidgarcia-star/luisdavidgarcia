"""Trazador de rayos sencillo (numpy) para la portada: un rollo abierto y un códice abierto sobre una mesa invisible.
Salida: PNG con transparencia (la sombra queda en el canal alfa)."""
import numpy as np, cv2, sys, time
from PIL import Image
import tex

EPS = 1e-3
INF = np.float32(1e9)

def nrm(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-9)

def muestrear(t, u, v):
    """Lectura bilineal de una textura en las coordenadas de píxel (u,v)."""
    n = u.size; W = 4096; m = (n + W - 1) // W
    U = np.zeros(m * W, np.float32); V = np.zeros(m * W, np.float32)
    U[:n] = u; V[:n] = v
    r = cv2.remap(t, U.reshape(m, W), V.reshape(m, W), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return r.reshape(m * W, -1)[:n] if t.ndim == 3 else r.reshape(-1)[:n]

def mip(t, f):
    if f >= 0.999: return t
    return cv2.resize(t, (max(2, int(t.shape[1] * f)), max(2, int(t.shape[0] * f))), interpolation=cv2.INTER_AREA)

def tabla1d(n, semilla, amp):
    r = np.random.default_rng(semilla).standard_normal(n)
    r = np.convolve(np.r_[r, r, r], np.ones(5) / 5, "same")[n:2 * n]
    return (r / r.std() * amp).astype(np.float32)

# ---------------------------------------------------------------- objetos
class Rollo:
    def __init__(s, cx, y0, abierto=56.0, R=4.0, alto=26.0, semilla=11, ppc=24):
        s.cx, s.y0, s.R, s.alto = cx, y0, R, alto
        s.xL, s.xR = cx - abierto / 2, cx + abierto / 2
        s.zs = 0.05
        T = tex.textura_rollo(semilla=semilla)
        f = ppc / T["px_cm"]
        s.alb = mip(T["alb"], f); s.rel = mip(T["rel"], f); s.alfa = mip(T["alfa"], f); s.tinta = mip(T["tinta"], f)
        s.ppc = s.alb.shape[1] / T["w_cm"]; s.wcm = T["w_cm"]
        s.gx = cv2.Sobel(s.rel, cv2.CV_32F, 1, 0, ksize=3) / 8; s.gy = cv2.Sobel(s.rel, cv2.CV_32F, 0, 1, ksize=3) / 8
        V = tex.textura_vuelta(semilla=semilla + 10)
        fv = ppc / V["px_cm"]
        s.valb = mip(V["alb"], fv); s.vrel = mip(V["rel"], fv); s.vppc = s.valb.shape[1] / 27.0
        s.vgx = cv2.Sobel(s.vrel, cv2.CV_32F, 1, 0, ksize=3) / 8; s.vgy = cv2.Sobel(s.vrel, cv2.CV_32F, 0, 1, ksize=3) / 8
        s.borde = [tabla1d(512, semilla + k, 1.0) for k in range(4)]
        g = np.linspace(0, 2 * np.pi, 512, endpoint=False)
        rg = np.random.default_rng(semilla + 7)
        s.rim = [sum(rg.uniform(.2, 1) * np.sin(f * g + rg.uniform(0, 6)) for f in (1, 2, 3, 5)).astype(np.float32) / 1.6 for k in range(2)]
        s.capas = np.random.default_rng(semilla + 3).random(64).astype(np.float32)

    def ejes(s):
        return [(s.xL, 0), (s.xR, 1)]

    def ya(s, k, ang):
        i = ((ang / (2 * np.pi) % 1) * 512).astype(int) % 512
        return s.y0 + 0.15 + 0.28 * (s.borde[2 * k][i] * 0.5 + 0.5), s.y0 + s.alto - 0.15 - 0.28 * (s.borde[2 * k + 1][i] * 0.5 + 0.5)

    def cruzar(s, O, D, sombra=False):
        """Devuelve t y datos del impacto más cercano con la hoja y los dos rollos."""
        n = O.shape[0]
        t = np.full(n, INF, np.float32); tipo = np.zeros(n, np.int8)  # 1 hoja, 2 rollo, 3 tapa
        cual = np.zeros(n, np.int8)
        # hoja
        with np.errstate(divide="ignore", invalid="ignore"):
            th = (s.zs - O[:, 2]) / D[:, 2]
        P = O + D * th[:, None]
        ok = (th > EPS) & (P[:, 0] >= s.xL) & (P[:, 0] <= s.xR) & (P[:, 1] >= s.y0 - 1) & (P[:, 1] <= s.y0 + s.alto + 1)
        if ok.any():
            u = (P[ok, 0] - (s.cx - s.wcm / 2)) * s.ppc; v = (P[ok, 1] - s.y0) * s.ppc
            a = muestrear(s.alfa, u, s.alb.shape[0] - 1 - v)
            o2 = ok.copy(); o2[ok] = a > 0.5; ok = o2
        t = np.where(ok, th, t); tipo[ok] = 1
        R = s.R; zc = s.zs + R
        for xc, k in s.ejes():
            ox = O[:, 0] - xc; oz = O[:, 2] - zc
            a = D[:, 0] ** 2 + D[:, 2] ** 2; b = 2 * (ox * D[:, 0] + oz * D[:, 2]); c = ox ** 2 + oz ** 2 - R * R
            disc = b * b - 4 * a * c
            sq = np.sqrt(np.maximum(disc, 0))
            t1 = (-b - sq) / (2 * a + 1e-12)
            P = O + D * t1[:, None]
            ang = np.arctan2(P[:, 0] - xc, -(P[:, 2] - zc))
            y1, y2 = s.ya(k, ang)
            okc = (disc > 0) & (t1 > EPS) & (P[:, 1] >= y1) & (P[:, 1] <= y2) & (t1 < t)
            t = np.where(okc, t1, t); tipo[okc] = 2; cual[okc] = k
            # tapa cercana (y = y0+0.15), mirando hacia la cámara (-y)
            yc = s.y0 + 0.15
            with np.errstate(divide="ignore", invalid="ignore"):
                tc = (yc - O[:, 1]) / D[:, 1]
            P = O + D * tc[:, None]
            rx = P[:, 0] - xc; rz = P[:, 2] - zc
            rr = np.sqrt(rx * rx + rz * rz); an = np.arctan2(rz, rx)
            i = ((an / (2 * np.pi) % 1) * 512).astype(int) % 512
            rmax = R * (1 - 0.03 * (1 + s.rim[k][i]))
            okt = (D[:, 1] > 0) & (tc > EPS) & (rr <= rmax) & (tc < t)
            t = np.where(okt, tc, t); tipo[okt] = 3; cual[okt] = k
        return t, tipo, cual

    def sombrea(s, P, tipo, cual, sel):
        """albedo, normal, especular, oclusión para los impactos de este objeto."""
        m = sel.sum()
        alb = np.zeros((m, 3), np.float32); N = np.zeros((m, 3), np.float32); ks = np.zeros(m, np.float32); ao = np.ones(m, np.float32)
        Ps = P[sel]; ti = tipo[sel]; cu = cual[sel]
        R = s.R; zc = s.zs + R
        h = ti == 1
        if h.any():
            Q = Ps[h]
            u = (Q[:, 0] - (s.cx - s.wcm / 2)) * s.ppc; v = s.alb.shape[0] - 1 - (Q[:, 1] - s.y0) * s.ppc
            alb[h] = muestrear(s.alb, u, v)
            gx = muestrear(s.gx, u, v); gy = muestrear(s.gy, u, v); tn = muestrear(s.tinta, u, v)
            k = 2.2
            N[h] = nrm(np.stack([-gx * k, gy * k, np.ones_like(gx)], 1))
            ks[h] = 0.05 + 0.10 * tn
            a = np.ones(h.sum(), np.float32)
            for xc in (s.xL, s.xR):
                d = np.sqrt((Q[:, 0] - xc) ** 2 + (Q[:, 2] - zc) ** 2) - R
                a *= 1 - 0.62 * np.exp(-np.maximum(d, 0) / (0.45 * R))
            ao[h] = a
        r = ti == 2
        if r.any():
            Q = Ps[r]; xc = np.where(cu[r] == 0, s.xL, s.xR)
            ang = np.arctan2(Q[:, 0] - xc, -(Q[:, 2] - zc))
            u = (ang / (2 * np.pi) % 1) * 27.0 * s.vppc; v = s.valb.shape[0] - 1 - (Q[:, 1] - s.y0) * s.vppc
            alb[r] = muestrear(s.valb, u, v)
            gx = muestrear(s.vgx, u, v); gy = muestrear(s.vgy, u, v)
            n0 = np.stack([(Q[:, 0] - xc) / R, np.zeros(len(Q)), (Q[:, 2] - zc) / R], 1)
            Tn = np.stack([-n0[:, 2], np.zeros(len(Q)), n0[:, 0]], 1)  # tangente alrededor
            Bn = np.tile([0, 1, 0], (len(Q), 1)).astype(np.float32)
            N[r] = nrm(n0 - 0.8 * (gx[:, None] * Tn - gy[:, None] * Bn))
            ks[r] = 0.06
            # oscurecer abajo, donde toca la hoja
            ao[r] = 1 - 0.55 * np.exp(-np.maximum(Q[:, 2] - s.zs, 0) / (0.35 * R))
            # cerca del borde rasgado: el canto se ve más oscuro
            y1, y2 = s.ya(0, ang)
            de = np.minimum(Q[:, 1] - y1, y2 - Q[:, 1])
            alb[r] *= (1 - 0.35 * np.exp(-np.maximum(de, 0) / 0.35))[:, None]
        c = ti == 3
        if c.any():
            Q = Ps[c]; k = cu[c]; xc = np.where(k == 0, s.xL, s.xR)
            rx = Q[:, 0] - xc; rz = Q[:, 2] - zc
            rr = np.sqrt(rx * rx + rz * rz); an = np.arctan2(rz, rx)
            thk = R / 10.5; r0 = 0.5
            i5 = ((an / (2 * np.pi) % 1) * 512).astype(int) % 512
            ond = 0.3 * thk * (s.rim[0][i5] + 0.5 * s.rim[1][i5])
            q = (rr + ond - r0) / thk + an / (2 * np.pi)
            capa = np.floor(q).astype(int)
            fr = q - capa
            idx = np.clip(capa, 0, 63)
            # brillo de cada vuelta, con variación a lo largo de la vuelta (bordes rasgados)
            var = 0.85 + 0.25 * np.sin(an * (2 + idx % 3) + idx * 1.7) * s.capas[(idx * 7) % 64]
            brillo = (0.62 + 0.38 * s.capas[idx]) * var
            canto = tex.suave(fr, 0.0, 0.18) * (1 - tex.suave(fr, 0.62, 0.95))
            ed = tex.lin((198, 168, 122)) * brillo[:, None]
            gap = tex.lin((92, 64, 38))
            mezcla = canto[:, None]
            alb[c] = gap * (1 - mezcla) + ed * mezcla
            alb[c] *= (0.82 + 0.18 * (rr / R))[:, None]
            alb[c] *= np.where(rr < r0, 0.15, 1.0)[:, None]
            # cada capa sobresale un poco distinto: sombrear con el borde
            N[c] = nrm(np.stack([0.25 * np.cos(an) * (s.capas[idx] - 0.5), -np.ones(len(Q)), 0.25 * np.sin(an) * (s.capas[idx] - 0.5)], 1))
            ks[c] = 0.03
            ao[c] = (0.7 + 0.3 * mezcla[:, 0]) * (1 - 0.5 * np.exp(-(Q[:, 2] - s.zs) / 1.2))
        return alb, N, ks, ao

    def ao_mesa(s, P):
        a = np.ones(len(P), np.float32)
        zc = s.zs + s.R
        dentro = (P[:, 1] > s.y0 - 0.5) & (P[:, 1] < s.y0 + s.alto + 0.5)
        for xc in (s.xL, s.xR):
            d = np.sqrt((P[:, 0] - xc) ** 2 + (P[:, 2] - zc) ** 2) - s.R
            a *= 1 - dentro * 0.7 * np.exp(-np.maximum(d, 0) / (0.5 * s.R))
        # bajo la hoja
        hj = (P[:, 0] > s.xL) & (P[:, 0] < s.xR)
        dy = np.minimum(np.abs(P[:, 1] - s.y0), np.abs(P[:, 1] - s.y0 - s.alto))
        a *= 1 - hj * 0.35 * np.exp(-dy / 0.25)
        return a


class Codice:
    def __init__(s, cx, cy, ang_deg, Wp=24.0, Hp=27.0, semilla=31, ppc=26):
        s.cx, s.cy = cx, cy
        a = np.radians(ang_deg); s.ca, s.sa = np.cos(a), np.sin(a)
        s.Wp, s.Hh = Wp, Hp / 2
        s.m = 1.0; s.tc = 0.8
        # perfil de las hojas (altura sobre la tapa) según la distancia al lomo
        uu = np.array([0, .03, .09, .2, .35, .55, .75, .9, 1.0]) * Wp
        zz = np.array([0.35, 1.25, 2.25, 2.85, 2.95, 2.7, 2.35, 2.05, 1.85])
        from scipy.interpolate import PchipInterpolator
        f = PchipInterpolator(uu, zz)
        s.tu = np.linspace(0, Wp, 2048).astype(np.float32); s.tz = f(s.tu).astype(np.float32); s.tdz = f.derivative()(s.tu).astype(np.float32)
        s.zmax = s.tc + s.tz.max()
        s.pag = {}
        for lado in ("izq", "der"):
            T = tex.textura_pagina(lado, semilla=semilla)
            fct = ppc / T["px_cm"]
            al = mip(T["alb"], fct); re = mip(T["rel"], fct)
            s.pag[lado] = dict(alb=al, gx=cv2.Sobel(re, cv2.CV_32F, 1, 0, ksize=3) / 8, gy=cv2.Sobel(re, cv2.CV_32F, 0, 1, ksize=3) / 8,
                               ppc=al.shape[1] / Wp)
        C = tex.textura_cuero(ancho_cm=2 * (Wp + s.m), alto_cm=Hp + 2 * s.m)
        s.cue = C["alb"]; cr = C["rel"]; s.cppc = s.cue.shape[1] / (2 * (Wp + s.m))
        s.cgx = cv2.Sobel(cr, cv2.CV_32F, 1, 0, ksize=3) / 8; s.cgy = cv2.Sobel(cr, cv2.CV_32F, 0, 1, ksize=3) / 8
        s.ruido_canto = tabla1d(1024, semilla + 5, 1.0)

    def zp(s, u):
        return s.tc + np.interp(u, s.tu, s.tz)

    def a_local(s, V, punto=True):
        x = V[:, 0] - (s.cx if punto else 0); y = V[:, 1] - (s.cy if punto else 0)
        return np.stack([s.ca * x + s.sa * y, -s.sa * x + s.ca * y, V[:, 2]], 1)

    def a_mundo(s, V):
        return np.stack([s.ca * V[:, 0] - s.sa * V[:, 1], s.sa * V[:, 0] + s.ca * V[:, 1], V[:, 2]], 1)

    @staticmethod
    def caja(O, D, lo, hi):
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = 1.0 / np.where(np.abs(D) < 1e-9, 1e-9, D)
            t0 = (lo - O) * inv; t1 = (hi - O) * inv
        tmin = np.minimum(t0, t1); tmax = np.maximum(t0, t1)
        te = tmin.max(1); ts = tmax.min(1); eje = tmin.argmax(1)
        return te, ts, eje

    def cruzar(s, O, D, pasos=44):
        Ol = s.a_local(O); Dl = s.a_local(D, False)
        n = len(O)
        t = np.full(n, INF, np.float32); tipo = np.zeros(n, np.int8)
        W, H, m = s.Wp, s.Hh, s.m
        # tapas
        te, ts, eje = s.caja(Ol, Dl, np.array([-W - m, -H - m, 0.0]), np.array([W + m, H + m, s.tc]))
        okb = (te <= ts) & (ts > EPS)
        tb = np.where(te > EPS, te, INF)
        okb &= tb < INF
        t = np.where(okb, tb, t); tipo[okb] = 10 + eje[okb]
        # bloque de hojas
        te, ts, eje = s.caja(Ol, Dl, np.array([-W, -H, s.tc]), np.array([W, H, s.zmax]))
        cand = (te <= ts) & (ts > EPS)
        if cand.any():
            idx = np.nonzero(cand)[0]
            o = Ol[idx]; d = Dl[idx]; a = np.maximum(te[idx], EPS); b = ts[idx]
            Pa = o + d * a[:, None]
            ha = Pa[:, 2] - s.zp(np.abs(Pa[:, 0]))
            cara = ha < 0  # entra por una cara lateral
            tt = np.full(len(idx), INF, np.float32); ti = np.zeros(len(idx), np.int8)
            tt[cara] = a[cara]; ti[cara] = np.where(eje[idx][cara] == 1, 21, 22)
            rest = ~cara
            if rest.any():
                o2, d2, a2, b2 = o[rest], d[rest], a[rest], b[rest]
                hit = np.full(len(o2), INF, np.float32)
                prev_t = a2.copy(); prev_h = np.ones(len(o2), np.float32)
                for k in range(1, pasos + 1):
                    tk = a2 + (b2 - a2) * (k / pasos)
                    Pk = o2 + d2 * tk[:, None]
                    hk = Pk[:, 2] - s.zp(np.abs(Pk[:, 0]))
                    cruza = (hk < 0) & (hit == INF)
                    if cruza.any():
                        lo, hi = prev_t[cruza], tk[cruza]
                        for _ in range(7):
                            mid = (lo + hi) / 2
                            Pm = o2[cruza] + d2[cruza] * mid[:, None]
                            hm = Pm[:, 2] - s.zp(np.abs(Pm[:, 0]))
                            dentro = hm < 0
                            hi = np.where(dentro, mid, hi); lo = np.where(dentro, lo, mid)
                        hit[cruza] = (lo + hi) / 2
                    prev_t = tk
                okh = hit < INF
                tr = np.full(len(o2), INF, np.float32); tr[okh] = hit[okh]
                tt[rest] = tr; ti[rest] = np.where(okh, 20, 0)
            mejor = tt < t[idx]
            t[idx[mejor]] = tt[mejor]; tipo[idx[mejor]] = ti[mejor]
        return t, tipo

    def sombrea(s, P, tipo, sel):
        Pl = s.a_local(P[sel]); ti = tipo[sel]; m = len(Pl)
        alb = np.zeros((m, 3), np.float32); N = np.zeros((m, 3), np.float32); ks = np.zeros(m, np.float32); ao = np.ones(m, np.float32)
        W, H = s.Wp, s.Hh
        top = ti == 20
        if top.any():
            Q = Pl[top]; u = np.abs(Q[:, 0]); der = Q[:, 0] >= 0
            dz = np.interp(u, s.tu, s.tdz) * np.sign(Q[:, 0])
            a = np.zeros((len(Q), 3), np.float32); gx = np.zeros(len(Q), np.float32); gy = np.zeros(len(Q), np.float32)
            for lado, msk in (("der", der), ("izq", ~der)):
                if not msk.any(): continue
                pg = s.pag[lado]
                x_cm = u[msk] if lado == "der" else (W - u[msk])
                uu = x_cm * pg["ppc"]; vv = (H - Q[msk, 1]) * pg["ppc"]
                a[msk] = muestrear(pg["alb"], uu, vv)
                gx[msk] = muestrear(pg["gx"], uu, vv); gy[msk] = muestrear(pg["gy"], uu, vv)
            nl = np.stack([-dz, np.zeros(len(Q)), np.ones(len(Q))], 1)
            nl = nrm(nl + 0.5 * np.stack([-gx * np.where(der, 1, -1), gy, np.zeros(len(Q))], 1))
            alb[top] = a; N[top] = nl; ks[top] = 0.035
            ao[top] = (1 - 0.6 * np.exp(-u / 1.1)) * (1 - 0.15 * np.exp(-(W - u) / 0.6))
        cara = (ti == 21) | (ti == 22)
        if cara.any():
            Q = Pl[cara]; u = np.abs(Q[:, 0]); es21 = ti[cara] == 21
            ztop = s.zp(np.where(es21, u, W))
            f = np.clip((Q[:, 2] - s.tc) / np.maximum(ztop - s.tc, 1e-3), 0, 1)
            nh = 150
            i = ((Q[:, 1] * 37 + u * 41).astype(int)) % 1024
            ondas = 0.86 + 0.14 * np.sin(f * nh * 2 * np.pi + 0.7 * s.ruido_canto[i])
            base = tex.lin((214, 196, 160)) * (0.82 + 0.18 * f)[:, None]
            alb[cara] = base * ondas[:, None] * (1 - 0.25 * np.exp(-(1 - f) / 0.1))[:, None]
            nl = np.where(es21[:, None], np.array([[0, -1, 0]], np.float32), np.stack([np.sign(Q[:, 0]), np.zeros(len(Q)), np.zeros(len(Q))], 1))
            N[cara] = nl; ks[cara] = 0.02; ao[cara] = 0.75 + 0.25 * f
        tap = ti >= 10
        tap &= ti <= 12
        if tap.any():
            Q = Pl[tap]; e = ti[tap] - 10
            uu = np.where(e == 2, (Q[:, 0] + W + s.m), np.where(e == 1, (Q[:, 0] + W + s.m), (Q[:, 1] + H + s.m))) * s.cppc
            vv = np.where(e == 2, (H + s.m - Q[:, 1]) * s.cppc, 4 + Q[:, 2] * s.cppc * 3)
            alb[tap] = muestrear(s.cue, uu, vv)
            gx = muestrear(s.cgx, uu, vv); gy = muestrear(s.cgy, uu, vv)
            nl = np.zeros((len(Q), 3), np.float32)
            nl[e == 2] = [0, 0, 1]
            nl[e == 1] = [0, -1, 0]
            nl[e == 0] = np.stack([np.sign(Q[e == 0, 0]), np.zeros((e == 0).sum()), np.zeros((e == 0).sum())], 1)
            nl = nrm(nl + 0.6 * np.stack([-gx, gy, np.zeros(len(Q))], 1) * (e == 2)[:, None])
            N[tap] = nl; ks[tap] = 0.16
            # sombra del bloque sobre la tapa
            dx = np.maximum(np.abs(Q[:, 0]) - W, 0); dy = np.maximum(np.abs(Q[:, 1]) - H, 0)
            ao[tap] = 1 - 0.55 * np.exp(-np.sqrt(dx * dx + dy * dy) / 0.35) * (e == 2)
        N = s.a_mundo(N)
        return alb, nrm(N), ks, ao

    def ao_mesa(s, P):
        Q = s.a_local(P)
        dx = np.maximum(np.abs(Q[:, 0]) - (s.Wp + s.m), 0); dy = np.maximum(np.abs(Q[:, 1]) - (s.Hh + s.m), 0)
        d = np.sqrt(dx * dx + dy * dy)
        return 1 - 0.6 * np.exp(-d / 0.9)

# ---------------------------------------------------------------- objeto vacío
class Nada:
    """Sustituye al códice cuando la escena lleva solo el rollo (modo «rollo»)."""
    def cruzar(s, O, D, pasos=0):
        n = O.shape[0]
        return np.full(n, INF, np.float32), np.zeros(n, np.int8)
    def sombrea(s, P, tipo, sel):
        raise RuntimeError("Nada no se dibuja")
    def ao_mesa(s, P):
        return np.ones(len(P), np.float32)

# ---------------------------------------------------------------- escena
class Escena:
    def __init__(s, rollo, codice, luz=(-0.55, -0.45, 0.70), centro=(0, 0), radio_foco=70):
        s.rollo, s.codice = rollo, codice
        s.L = nrm(np.array([luz], np.float32))[0]
        s.centro = np.array(centro, np.float32); s.rf = radio_foco
        # muestras de luz suave (luz de área)
        k = 10; s.Ls = []
        up = np.array([0, 0, 1.0]); T = nrm(np.cross(s.L, up)[None])[0]; B = np.cross(T, s.L)
        for i in range(k):
            r = np.sqrt((i + 0.5) / k) * 0.075; a = i * 2.39996
            s.Ls.append(nrm((s.L + r * np.cos(a) * T + r * np.sin(a) * B)[None])[0].astype(np.float32))

    def cruzar(s, O, D, sombra=False):
        t1, ti1, cu1 = s.rollo.cruzar(O, D)
        t2, ti2 = s.codice.cruzar(O, D, pasos=22 if sombra else 48)
        return t1, ti1, cu1, t2, ti2

    def visible(s, P, N):
        vis = np.zeros(len(P), np.float32)
        Pq = P + N * 0.02
        for Ld in s.Ls:
            D = np.tile(Ld, (len(P), 1))
            t1, _, _, t2, _ = s.cruzar(Pq, D, True)
            vis += ((t1 >= INF) & (t2 >= INF)).astype(np.float32)
        return vis / len(s.Ls)

    def foco(s, P):
        d = np.sqrt(((P[:, :2] - s.centro) ** 2).sum(1))
        return 0.35 + 0.65 * (1 - tex.suave(d, s.rf * 0.55, s.rf * 1.25))

def camara(W, H, objetivo, dist, elev, azim, fov_h):
    e, a = np.radians(elev), np.radians(azim)
    T = np.array(objetivo, np.float32)
    C = T + dist * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], np.float32)
    f = nrm((T - C)[None])[0]; r = nrm(np.cross(f, [0, 0, 1])[None])[0]; u = np.cross(r, f)
    fx = (W / 2) / np.tan(np.radians(fov_h) / 2)
    return C, f, r, u, fx

def render(esc, W, H, cam, exposicion=1.0, trozo=350_000):
    C, f, r, u, fx = cam
    rgb = np.zeros((H * W, 3), np.float32); alfa = np.zeros(H * W, np.float32)
    ys, xs = np.mgrid[0:H, 0:W]
    px = ((xs + 0.5) - W / 2).ravel().astype(np.float32); py = (H / 2 - (ys + 0.5)).ravel().astype(np.float32)
    keycol = np.array([1.0, 0.84, 0.64], np.float32) * 1.75
    ambcol = np.array([0.20, 0.24, 0.36], np.float32) * 0.42
    fillL = nrm(np.array([[0.7, -0.3, 0.45]], np.float32))[0]; fillcol = np.array([0.45, 0.55, 0.85], np.float32) * 0.22
    t0 = time.time()
    for a in range(0, H * W, trozo):
        b = min(a + trozo, H * W)
        D = nrm(f[None] * fx + r[None] * px[a:b, None] + u[None] * py[a:b, None]).astype(np.float32)
        O = np.tile(C, (b - a, 1)).astype(np.float32)
        t1, ti1, cu1, t2, ti2 = esc.cruzar(O, D)
        with np.errstate(divide="ignore", invalid="ignore"):
            tm = np.where(D[:, 2] < 0, (0 - O[:, 2]) / D[:, 2], INF)
        obj = np.where(t1 <= t2, 1, 2); tt = np.minimum(t1, t2)
        hayobj = tt < INF
        hm = (~hayobj) & (tm < INF)
        n = b - a
        col = np.zeros((n, 3), np.float32); al = np.zeros(n, np.float32)
        P = O + D * np.where(hayobj, tt, np.where(hm, tm, 0))[:, None]
        # objetos
        alb = np.zeros((n, 3), np.float32); N = np.zeros((n, 3), np.float32); ks = np.zeros(n, np.float32); ao = np.ones(n, np.float32)
        s1 = hayobj & (obj == 1); s2 = hayobj & (obj == 2)
        if s1.any():
            A, Nn, K, Ao = esc.rollo.sombrea(P, ti1, cu1, s1); alb[s1] = A; N[s1] = Nn; ks[s1] = K; ao[s1] = Ao
        if s2.any():
            A, Nn, K, Ao = esc.codice.sombrea(P, ti2, s2); alb[s2] = A; N[s2] = Nn; ks[s2] = K; ao[s2] = Ao
        if hayobj.any():
            Ps = P[hayobj]; Ns = N[hayobj]
            # oclusión cruzada: cerca de la mesa y de los otros objetos
            ao_extra = np.where(s1[hayobj], esc.codice.ao_mesa(Ps) ** 0.5, esc.rollo.ao_mesa(Ps) ** 0.5)
            vis = esc.visible(Ps, Ns)
            fo = esc.foco(Ps)
            V = -D[hayobj]
            ndl = np.clip((Ns * esc.L).sum(1), 0, 1)
            Hh = nrm(esc.L[None] + V)
            spec = np.clip((Ns * Hh).sum(1), 0, 1) ** 22 * ks[hayobj]
            ndf = np.clip((Ns * fillL).sum(1), 0, 1)
            cielo = 0.55 + 0.45 * np.clip(Ns[:, 2], -1, 1)
            A = alb[hayobj]; Ao = ao[hayobj] * ao_extra
            luz = keycol[None] * (ndl * vis * fo)[:, None] + ambcol[None] * (cielo * Ao)[:, None] + fillcol[None] * (ndf * Ao * 0.8)[:, None]
            c = A * luz + keycol[None] * (spec * vis * fo)[:, None] * 0.6
            col[hayobj] = c; al[hayobj] = 1
        if hm.any():
            Pm = P[hm]; Nm = np.tile(np.array([0, 0, 1], np.float32), (hm.sum(), 1))
            vis = esc.visible(Pm, Nm); fo = esc.foco(Pm)
            aom = esc.rollo.ao_mesa(Pm) * esc.codice.ao_mesa(Pm)
            som = (1 - vis) * (0.25 + 0.75 * fo)
            al[hm] = np.clip(0.78 * som + 0.75 * (1 - aom), 0, 0.92)
        rgb[a:b] = col; alfa[a:b] = al
        print(f"  {b}/{H*W}  {time.time()-t0:.0f}s", flush=True)
    rgb = rgb.reshape(H, W, 3) * exposicion; alfa = alfa.reshape(H, W)
    # tono fílmico (ACES aproximado) y sRGB
    x = rgb
    rgb = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    srgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
    return srgb.astype(np.float32), alfa

def guardar(srgb, alfa, ruta, escala):
    pm = np.dstack([srgb * alfa[..., None], alfa])
    H, W = alfa.shape
    w, h = int(W / escala), int(H / escala)
    pm = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA)
    a = pm[..., 3:4]
    c = np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0)
    out = np.dstack([c, a])
    img = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    img.save(ruta)
    return img

def ajustar_fov(objetivo, dist, elev, azim, puntos, W, H, margen=0.04):
    C, f, r, u, _ = camara(W, H, objetivo, dist, elev, azim, 40)
    v = np.asarray(puntos, np.float32) - C
    z = v @ f; x = (v @ r) / z; y = (v @ u) / z
    tx = np.abs(x).max() * (1 + margen); ty = np.abs(y).max() * (1 + margen) * W / H
    return 2 * np.degrees(np.arctan(max(tx, ty)))

if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "prueba"
    SS = 1.5
    if modo in ("ancho", "prueba"):
        Wf, Hf = (1800, 900) if modo == "ancho" else (900, 450)
        rollo = Rollo(cx=-17, y0=-21, ppc=30 if modo == "ancho" else 14)
        cod = Codice(cx=25, cy=15, ang_deg=-15, ppc=30 if modo == "ancho" else 15)
        obj, elev, azim, dist = (4, 0, 0), 37, 5, 260
        pts = [(-50, -22, 0), (-50, 6, 9), (16, -22, 0), (16, 6, 9), (-2, 26, 3), (54, 0, 3), (40, 36, 3), (0, 6, 3)]
    elif modo.startswith("rollo"):
        # solo el rollo (portada desde diciembre de 2026): mismo rollo y misma cámara que la escena alta, sin el códice
        Wf, Hf = (1500, 640) if modo == "rollo" else (600, 256)
        rollo = Rollo(cx=0, y0=-24, ppc=30 if modo == "rollo" else 12)
        cod = Nada()
        obj, elev, azim, dist = (0, -11, 2), 52, 3, 300
        pts = [(-34, -25, 0), (34, -25, 0), (-34, 3, 9), (34, 3, 9)]
    else:
        Wf, Hf = 1000, 1150
        rollo = Rollo(cx=0, y0=-24, ppc=24)
        cod = Codice(cx=0, cy=24, ang_deg=6, ppc=24)
        obj, elev, azim, dist = (0, 4, 0), 52, 3, 300
        pts = [(-34, -25, 0), (34, -25, 0), (-34, 3, 9), (34, 3, 9), (-27, 40, 3), (27, 40, 3)]
    W, H = int(Wf * SS), int(Hf * SS)
    fov = ajustar_fov(obj, dist, elev, azim, pts, W, H)
    esc = Escena(rollo, cod, centro=obj[:2], radio_foco=75)
    cam = camara(W, H, obj, dist, elev, azim, fov)
    srgb, alfa = render(esc, W, H, cam, exposicion=1.0)
    guardar(srgb, alfa, f"/home/claude/portada/escena_{modo}.png", SS)
    print("listo", modo)
