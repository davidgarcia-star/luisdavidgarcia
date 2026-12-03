#!/usr/bin/env python3
"""Instrumental de adoración ORIGINAL para el sitio de MIPROAA (música propia, sin derechos de terceros).

Hecha aquí mismo con síntesis (sin muestras de nadie): colchón de cuerdas cálido, piano en arpegios,
bajo suave, campanitas de brillo y un pulso muy suave que entra en la segunda mitad.
Re mayor, 70 por minuto, 40 compases (~2:17) que se repiten sin corte (el final empalma con el principio).
Salida: audio/adoracion-miproaa.mp3
Uso (desde la carpeta del sitio): python3 herramientas/musica_sitio.py   — necesita numpy, scipy y ffmpeg.
"""
import os, subprocess, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
BPM = 70
BEAT = 60 / BPM
BAR = 4 * BEAT
NBARS = 40
L = int(round(NBARS * BAR * SR))
COLA = int(5.0 * SR)
rng = np.random.default_rng(2026)
mix = np.zeros((2, L + COLA))

NOM = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
def hz(n):
    nom, o = n[:-1], int(n[-1])
    return 440.0 * 2 ** ((12 * (o + 1) + NOM[nom] - 69) / 12)

def poner(sig, t0, pan=0.0, vol=1.0):
    i = int(t0 * SR)
    if i >= mix.shape[1]: return
    sig = sig[: mix.shape[1] - i] * vol
    mix[0, i:i + len(sig)] += sig * np.cos((pan + 1) * np.pi / 4) * 1.4142
    mix[1, i:i + len(sig)] += sig * np.sin((pan + 1) * np.pi / 4) * 1.4142

def lp(x, fc, orden=2):
    return sosfilt(butter(orden, fc / (SR / 2), "low", output="sos"), x)

# ---------- instrumentos ----------
def cuerdas(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for d in (-0.11, 0.0, 0.09):              # tres voces desafinadas = coro de cuerdas
        ph = 2 * np.pi * f * (1 + d / 100) * t + rng.uniform(0, 6)
        vib = 0.0025 * np.sin(2 * np.pi * 5.1 * t + rng.uniform(0, 6))
        saw = sum(np.sin(k * (ph + vib * 2 * np.pi * f * t / max(f, 1) * 0)) / k for k in range(1, 9))
        s += saw
    s = lp(s, 1500, 2)
    a = min(1.6, dur * 0.4); r = min(1.8, dur * 0.45)
    env = np.minimum(1, t / a) * np.minimum(1, (dur - t) / r).clip(0, 1)
    return s * env / 6

def piano(f, dur=4.5, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k, (amp, dec) in enumerate(((1, 2.6), (.45, 1.6), (.25, 1.1), (.14, .8), (.08, .55), (.05, .4)), start=1):
        fk = f * k * (1 + 0.0004 * k * k)
        s += amp * np.sin(2 * np.pi * fk * t) * np.exp(-t / (dec * (220 / max(f, 110)) ** 0.3))
    ataque = np.minimum(1, t / 0.004)
    return s * ataque * vel * 0.35

def bajo(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    env = np.minimum(1, t / 0.08) * np.exp(-t / (dur * 0.9))
    return s * env * 0.45

def campana(f, dur=3.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.2) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.5)
    return s * np.minimum(1, t / 0.002) * 0.12

def golpe(dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 70 * np.exp(-t * 9) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28) * 0.5

def roce(dur=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return sosfilt(butter(2, [3000 / (SR / 2), 9000 / (SR / 2)], "band", output="sos"), rng.normal(0, 1, n)) * np.exp(-t / 0.06) * 0.18

# ---------- armonía (cada acorde = 2 compases) ----------
#            D            Bm           G            A            D/F#         Em           G            A
PROG = [("D", ["D3", "A3", "D4", "F#4"], "D2"), ("Bm", ["B2", "F#3", "B3", "D4"], "B1"),
        ("G", ["G2", "D3", "G3", "B3"], "G1"), ("A", ["A2", "E3", "A3", "C#4"], "A1"),
        ("D/F#", ["F#2", "A3", "D4", "F#4"], "F#1"), ("Em", ["E3", "G3", "B3", "E4"], "E2"),
        ("G", ["G2", "D3", "B3", "D4"], "G1"), ("Asus", ["A2", "D3", "E3", "A3"], "A1")]
ARP = {"D": ["D4", "F#4", "A4", "D5"], "Bm": ["B3", "D4", "F#4", "B4"], "G": ["G3", "B3", "D4", "G4"],
       "A": ["A3", "C#4", "E4", "A4"], "D/F#": ["F#3", "A3", "D4", "F#4"], "Em": ["E4", "G4", "B4", "E5"],
       "Asus": ["A3", "D4", "E4", "A4"]}
MELO = ["A5", "F#5", "E5", "D5", "B4", "D5", "E5", "F#5", "G5", "F#5", "E5", "D5", "C#5", "E5", "A5", "E5"]

for b in range(0, NBARS, 2):
    nombre, voces, raiz = PROG[(b // 2) % len(PROG)]
    t0 = b * BAR; dur = 2 * BAR
    seccion = b // 16                       # 0: suave, 1: con pulso, 2: final suave
    for i, n in enumerate(voces):
        poner(cuerdas(hz(n), dur + 1.2), t0, pan=(-0.5 + i / 3), vol=0.55 if seccion != 1 else 0.7)
    poner(bajo(hz(raiz), dur), t0, vol=0.8)
    # arpegio de piano en corcheas
    arp = ARP[nombre]
    patron = [0, 1, 2, 3, 2, 1, 2, 3]
    for k in range(16):
        nota = arp[patron[k % 8]]
        vel = (0.9 if k % 4 == 0 else 0.6) * (0.8 if seccion == 0 else 1.0) * rng.uniform(.9, 1.05)
        poner(piano(hz(nota)), t0 + k * BEAT / 2 + rng.normal(0, .006), pan=0.25, vol=vel)
    # melodía de campanitas (una nota por compás) en la parte central y el final
    if b >= 8:
        for k in range(2):
            m = MELO[((b + k) // 1) % len(MELO)]
            poner(campana(hz(m)), t0 + k * BAR + BEAT * 0.0, pan=-0.35, vol=0.8)
    # pulso suave en la parte central (compases 16-31)
    if 16 <= b < 32:
        for k in range(8):
            poner(golpe(), t0 + k * BEAT * 1.0 if k % 2 == 0 else t0 + k * BEAT, vol=0.55 if k % 4 == 0 else 0.0)
            poner(roce(), t0 + k * BEAT + BEAT / 2, pan=0.4, vol=0.6)

# ---------- reverberación (sala grande) ----------
n = int(3.2 * SR); t = np.arange(n) / SR
ir = rng.normal(0, 1, (2, n)) * np.exp(-t / 0.9)
ir = np.stack([lp(ir[0], 6000), lp(ir[1], 6000)])
seco = mix.copy()
hum = np.stack([fftconvolve(seco[c], ir[c])[: seco.shape[1]] for c in range(2)])
hum /= np.abs(hum).max() + 1e-9
seco /= np.abs(seco).max() + 1e-9
out = 0.62 * seco + 0.38 * hum
# empalme sin corte: lo que suena después del final se suma al principio
out[:, :COLA] += out[:, L:L + COLA]
out = out[:, :L]
out /= np.abs(out).max() + 1e-9
out *= 0.89

dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "adoracion-miproaa.mp3")
wav = "/tmp/adoracion-miproaa.wav"
from scipy.io import wavfile
wavfile.write(wav, SR, (out.T * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-18:TP=-1.5:LRA=11",
                "-ar", "44100", "-codec:a", "libmp3lame", "-b:a", "128k",
                "-metadata", "title=Adoración MIPROAA (instrumental original)",
                "-metadata", "artist=MIPROAA – Luis David Esteban García", dest], check=True)
print("listo:", os.path.normpath(dest), f"{L / SR:.1f} s")
