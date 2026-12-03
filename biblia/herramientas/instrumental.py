#!/usr/bin/env python3
"""Instrumental hebreo original para leer la Biblia (música propia, sin derechos de terceros).

Escala: re Ahavá Rabá (o «freygish»): re, mi♭, fa♯, sol, la, si♭, do — la de muchos cantos judíos.
Instrumentos sintetizados aquí mismo: bordón grave (re + la), cuerdas suaves, arpa (como un kinor), flauta ney y un tof
(tambor de marco) muy suave. Pulso lento (66 por minuto), 40 compases (~2:25) que se repiten sin corte.
Salida: audio/instrumental-hebreo.mp3   ·   Uso: python3 herramientas/instrumental.py   (desde la carpeta biblia; necesita numpy, scipy y ffmpeg)
"""
import os, subprocess, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
BPM = 66
BEAT = 60 / BPM
BAR = 4 * BEAT
NBARS = 40
L = int(round(NBARS * BAR * SR))          # largo del ciclo
COLA = int(4.0 * SR)                      # lo que suena después del final (se suma al principio para que el ciclo no se note)
rng = np.random.default_rng(1909)
mix = np.zeros((2, L + COLA))

# ---------- notas ----------
NOMBRES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
def hz(n):
    nom, oct_ = n[:-1], int(n[-1])
    midi = 12 * (oct_ + 1) + NOMBRES[nom]
    return 440.0 * 2 ** ((midi - 69) / 12)

def poner(sig, t0, pan=0.0, vol=1.0):
    i = int(t0 * SR)
    if i >= mix.shape[1]: return
    sig = sig[: mix.shape[1] - i] * vol
    izq = np.cos((pan + 1) * np.pi / 4); der = np.sin((pan + 1) * np.pi / 4)
    mix[0, i:i + len(sig)] += sig * izq * 1.4142
    mix[1, i:i + len(sig)] += sig * der * 1.4142

def env_ad(n, ataque, caida):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / caida)
    return e

# ---------- instrumentos ----------
def arpa(f, dur=3.0, vol=0.2):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k, (amp, cae) in enumerate([(1, 1.0), (0.5, 0.62), (0.28, 0.42), (0.16, 0.3), (0.09, 0.22), (0.05, 0.16)], start=1):
        fk = f * k * (1 + 0.0004 * k * k)          # un poquito de inarmonía, como una cuerda real
        s += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-t / (cae * dur * 0.45))
    s *= np.minimum(1, t / 0.004)
    golpe = rng.standard_normal(int(0.02 * SR)) * np.exp(-np.arange(int(0.02 * SR)) / (0.003 * SR)) * 0.25
    s[:len(golpe)] += golpe
    return s * vol

def cuerdas(fs, dur, vol=0.05):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for det in (-0.12, 0.0, 0.13):              # tres «violines» un poco desafinados entre sí = coro
            ff = f * 2 ** (det / 12)
            vib = 1 + 0.0025 * np.sin(2 * np.pi * (4.8 + det) * t)
            fase = 2 * np.pi * np.cumsum(ff * vib) / SR
            for k in range(1, 9):                   # diente de sierra suave (pocas armónicas)
                s += (1 / k) * np.sin(k * fase) * (0.75 ** k)
    a = min(1.2, dur / 3); r = min(1.4, dur / 3)
    e = np.minimum(1, t / a) * np.minimum(1, (dur - t) / r)
    sos = butter(2, 1500, "low", fs=SR, output="sos")
    return sosfilt(sos, s * e) * vol / len(fs)

def bordon(dur, vol=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for f, a in ((hz("D2"), 1.0), (hz("A2"), 0.55), (hz("D3"), 0.35)):
        trem = 1 + 0.12 * np.sin(2 * np.pi * 0.11 * t + f)
        s += a * trem * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t))
    return s * vol

def ney(notas, vol=0.11):
    """notas: [(t0, nota|None, beats)] — flauta de caña con aire, vibrato que crece y pasos ligados."""
    t_fin = notas[-1][0] + notas[-1][2] * BEAT + 0.6
    n = int(t_fin * SR) + 1; frec = np.zeros(n); amp = np.zeros(n)
    for t0, nota, beats in notas:
        i0 = int(t0 * SR); i1 = int((t0 + beats * BEAT) * SR)
        if nota is None: continue
        f = hz(nota); frec[i0:i1] = f
        largo = i1 - i0; tt = np.arange(largo) / SR
        e = np.minimum(1, tt / 0.09) * np.minimum(1, (largo / SR - tt) / 0.12 + 0.15)
        e = np.clip(e, 0, 1); amp[i0:i1] = np.maximum(amp[i0:i1], e)
    # ligado: las frecuencias se suavizan (glissando corto) y donde no hay nota se mantiene la anterior
    idx = np.maximum.accumulate(np.where(frec > 0, np.arange(n), 0))
    frec = np.where(idx == 0, frec if frec[0] > 0 else hz("D4"), frec[idx]); frec[frec == 0] = hz("D4")
    k = int(0.035 * SR); ker = np.ones(k) / k
    frec = np.convolve(frec, ker, mode="same")
    amp = np.convolve(amp, np.ones(int(0.02 * SR)) / int(0.02 * SR), mode="same")
    t = np.arange(n) / SR
    prof = 0.004 + 0.006 * np.clip(np.convolve(amp, np.ones(int(0.6 * SR)) / int(0.6 * SR), mode="same"), 0, 1)
    vib = 1 + prof * np.sin(2 * np.pi * 5.2 * t)
    fase = 2 * np.pi * np.cumsum(frec * vib) / SR
    tono = np.sin(fase) + 0.22 * np.sin(2 * fase + 0.5) + 0.07 * np.sin(3 * fase) + 0.03 * np.sin(4 * fase)
    aire = rng.standard_normal(n)
    sos = butter(2, [900, 4200], "band", fs=SR, output="sos")
    aire = sosfilt(sos, aire) * 0.16
    return (tono + aire) * amp * vol

def tof(fuerte):
    if fuerte:   # «dum»: grave con la piel que baja de tono
        n = int(0.5 * SR); t = np.arange(n) / SR
        f = 95 * np.exp(-t / 0.08) + 62
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
        s += rng.standard_normal(n) * np.exp(-t / 0.01) * 0.15
        return sosfilt(butter(2, 900, "low", fs=SR, output="sos"), s) * 0.33
    n = int(0.18 * SR); t = np.arange(n) / SR   # «tak»: el borde del tambor
    s = rng.standard_normal(n) * np.exp(-t / 0.025)
    return sosfilt(butter(2, [1200, 5000], "band", fs=SR, output="sos"), s) * 0.11

# ---------- armonía y melodía ----------
ACORDES = {"D": ["D", "F#", "A"], "Gm": ["G", "Bb", "D"], "Cm": ["C", "Eb", "G"], "Eb": ["Eb", "G", "Bb"]}
INTRO = ["D", "Gm", "Eb", "D"]
FRASE_A = ["D", "Gm", "Cm", "D", "D", "Gm", "Eb", "D"]
FRASE_B = ["Eb", "Cm", "Gm", "D", "Gm", "Gm", "Cm", "D"]
COMPASES = INTRO + FRASE_A + FRASE_B + FRASE_A + FRASE_B + INTRO       # 40

MEL_A = [("A4", 2), ("Bb4", 1), ("A4", 1), ("G4", 1), ("F#4", 1), ("G4", 1), ("A4", 1),
         ("F#4", 1.5), ("Eb4", 0.5), ("F#4", 1), ("G4", 1), ("F#4", 3), (None, 1),
         ("D4", 1), ("F#4", 1), ("A4", 1), ("D5", 1), ("C5", 1.5), ("Bb4", 0.5), ("A4", 1), ("G4", 1),
         ("F#4", 1), ("Eb4", 1), ("F#4", 1), ("G4", 0.5), ("F#4", 0.5), ("Eb4", 1), ("D4", 3)]
MEL_B = [("D5", 2), ("Eb5", 1), ("D5", 1), ("C5", 1), ("Bb4", 1), ("C5", 1), ("D5", 1),
         ("Bb4", 1.5), ("A4", 0.5), ("G4", 1), ("A4", 1), ("A4", 3), (None, 1),
         ("G4", 1), ("A4", 1), ("Bb4", 1), ("C5", 1), ("D5", 1), ("C5", 0.5), ("Bb4", 0.5), ("A4", 1), ("G4", 1),
         ("F#4", 1.5), ("G4", 0.5), ("A4", 1), ("F#4", 1), ("Eb4", 1), ("D4", 3)]
# variación de la frase A (segunda vez): adornos típicos (nota de arriba rápida) y final en la octava
MEL_A2 = [("A4", 1.5), ("Bb4", 0.25), ("A4", 0.25), ("Bb4", 1), ("A4", 1), ("G4", 1), ("F#4", 1), ("G4", 1), ("A4", 1),
          ("F#4", 1.5), ("Eb4", 0.5), ("F#4", 1), ("A4", 1), ("G4", 3), (None, 1),
          ("D4", 1), ("F#4", 1), ("A4", 1), ("D5", 1), ("Eb5", 1), ("D5", 0.5), ("C5", 0.5), ("Bb4", 1), ("A4", 1),
          ("G4", 1), ("F#4", 1), ("Eb4", 1), ("F#4", 0.5), ("G4", 0.5), ("F#4", 1), ("D4", 3)]

def melodia(compas0, mel):
    out = []; t = compas0 * BAR
    for nota, b in mel:
        out.append((t, nota, b)); t += b * BEAT
    return out

def main():
    # bordón todo el tiempo (y un poco más para la cola)
    poner(bordon(NBARS * BAR + 4), 0, 0, 1.0)
    # cuerdas y arpa por compás
    for i, ac in enumerate(COMPASES):
        t0 = i * BAR
        notas = ACORDES[ac]
        poner(cuerdas([hz(n + "3") for n in notas] + [hz(notas[0] + "4")], BAR + 0.9, vol=0.05), t0, 0.0, 0.9 if i >= 4 else 0.55)
        raiz, ter, qui = notas
        patron = [raiz + "3", qui + "3", raiz + "4", ter + "4", qui + "4", ter + "4", raiz + "4", qui + "3"]
        for k, n in enumerate(patron):
            v = 0.13 if k == 0 else 0.09
            poner(arpa(hz(n), dur=2.8, vol=v), t0 + k * BEAT / 2 + rng.uniform(0, 0.012), -0.35 + 0.1 * (k % 3), 1.0)
    # melodía: A (5-12), B (13-20), A2 (21-28), B (29-36)
    notas = melodia(4, MEL_A) + melodia(12, MEL_B) + melodia(20, MEL_A2) + melodia(28, MEL_B)
    poner(ney(notas, vol=0.12), 0, 0.15, 1.0)
    # eco de la melodía en el arpa, una octava arriba, en la segunda vuelta (más brillo)
    for t, nota, b in melodia(20, MEL_A2):
        if nota and b >= 1:
            poner(arpa(hz(nota[:-1] + str(int(nota[-1]) + 1)), dur=2.0, vol=0.035), t + 0.02, 0.45, 1.0)
    # tof (tambor de marco) en los compases 13 a 36: dum tak · tak dum · tak ·
    for i in range(12, 36):
        t0 = i * BAR
        for k, golpe in enumerate(["D", "T", None, "T", "D", None, "T", None]):
            if golpe: poner(tof(golpe == "D"), t0 + k * BEAT / 2 + rng.uniform(-0.006, 0.006), -0.1, 0.8 if i < 34 else 0.5)

    # ---- eco de templo (convolución estéreo)
    n = int(3.2 * SR); t = np.arange(n) / SR
    ir = np.zeros((2, n))
    for c in range(2):
        r = rng.standard_normal(n) * np.exp(-t / 0.75) * np.minimum(1, t / 0.02)
        ir[c] = sosfilt(butter(1, 6000, "low", fs=SR, output="sos"), r)
    ir /= np.max(np.abs(ir))
    seco = mix.copy()
    mojado = np.stack([fftconvolve(seco[c], ir[c])[: seco.shape[1]] for c in range(2)])
    mojado *= 0.2 * np.max(np.abs(seco)) / max(1e-9, np.max(np.abs(mojado)))
    total = seco + mojado
    # ciclo sin corte: lo que suena después del final se suma al principio
    ciclo = total[:, :L].copy()
    ciclo[:, :COLA] += total[:, L:L + COLA]
    ciclo /= np.max(np.abs(ciclo)) * 1.12
    wav = os.path.join("/tmp", "instrumental-hebreo.wav")
    from scipy.io import wavfile
    wavfile.write(wav, SR, (ciclo.T * 32767).astype(np.int16))
    salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "instrumental-hebreo.mp3")
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-21:TP=-2:LRA=11",
                    "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "96k",
                    "-metadata", "title=Instrumental hebreo — Biblia Rollo y Códice",
                    "-metadata", "artist=MIPROAA", "-metadata", "comment=Música original (Ahavá Rabá). Libre para usar.", salida], check=True)
    print("listo:", salida, round(L / SR, 1), "s")

if __name__ == "__main__":
    main()
