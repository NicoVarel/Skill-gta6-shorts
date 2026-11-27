"""Paso 2: música de fondo original, generada con código (sin derechos de terceros).

Uso: python herramientas/musica.py proyecto/guion.json

Estilo synthwave ochentero (Am F C G a 100 BPM): pad, bajo, arpegio y batería.
Dura lo mismo que la voz más segundo y medio y termina con un fundido.
"""
import os
import sys
import wave

import numpy as np

from comun import carpeta_salida, duracion

salida = carpeta_salida(sys.argv[1])
DUR = duracion(os.path.join(salida, "voz.mp3")) + 1.5
SR, BPM = 44100, 100
beat = 60 / BPM
N = int(SR * DUR)
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(7)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(n, a, d, s, r):
    e = np.ones(n)
    ia, idd, ir = int(a * SR), int(d * SR), int(r * SR)
    e[:ia] = np.linspace(0, 1, max(ia, 1))[:n]
    if n > ia:
        k = min(idd, n - ia)
        e[ia:ia + k] = np.linspace(1, s, max(idd, 1))[:k]
    if n > ia + idd:
        e[ia + idd:] = s
    if 0 < ir < n:
        e[-ir:] *= np.linspace(1, 0, ir)
    return e


def saw(f, n, ph=0):
    t = np.arange(n) / SR
    return 2 * ((f * t + ph) % 1) - 1


def sq(f, n, pw=0.5):
    t = np.arange(n) / SR
    return np.where(((f * t) % 1) < pw, 1.0, -1.0)


def lp(x, k):
    k = max(1, int(k))
    return np.convolve(x, np.ones(k) / k, mode="same")


def add(sig, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    s = sig[: j - i] * g
    L[i:j] += s * (1 - max(0, pan))
    R[i:j] += s * (1 + min(0, pan))


acordes = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
for b in range(int(DUR / (4 * beat)) + 1):
    raiz, ac = acordes[b % 4]
    t0 = b * 4 * beat
    n = int(4 * beat * SR)
    pad = sum(saw(hz(m + 12 * o), n, ph=rng.random()) for m in ac for o in (0, 1)) * 0.5
    add(lp(pad, 40) * env(n, 0.5, 0.5, 0.8, 0.6), t0, 0.0, 0.07)
    for k in range(8):  # bajo en corcheas
        n = int(beat * 0.5 * SR)
        add(lp(saw(hz(raiz - 12), n) * env(n, 0.005, 0.15, 0.5, 0.03), 8), t0 + k * beat * 0.5, 0.0,
            0.28 if k % 2 == 0 else 0.2)
    arp = [ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[1] + 12]
    for k in range(16):  # arpegio en semicorcheas
        n = int(beat * 0.45 * SR)
        m = arp[k % 4] + (12 if (k // 8) % 2 else 0)
        nota = (sq(hz(m), n, 0.35) * 0.6 + saw(hz(m) * 1.005, n) * 0.4) * env(n, 0.003, 0.18, 0.15, 0.05)
        add(lp(nota, 3), t0 + k * beat * 0.25, 0.4 if k % 2 else -0.4, 0.07)
    for k in range(4):  # bombo
        n = int(0.35 * SR)
        tt = np.arange(n) / SR
        f = 45 + 120 * np.exp(-tt * 30)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9), t0 + k * beat, 0.0, 0.55)
    for k in (1, 3):  # caja
        n = int(0.25 * SR)
        tt = np.arange(n) / SR
        caja = lp(rng.standard_normal(n), 2) * np.exp(-tt * 18) * 0.7 + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 25) * 0.4
        add(caja, t0 + k * beat, 0.0, 0.32)
    for k in range(8):  # platillo
        n = int(0.06 * SR)
        tt = np.arange(n) / SR
        add((rng.standard_normal(n) - lp(rng.standard_normal(n), 6)) * np.exp(-tt * 70), t0 + k * beat * 0.5, 0.15,
            0.12 if k % 2 else 0.08)

# eco estéreo suave, normalizado y con fundidos
d = int(beat * 0.75 * SR)
R = R + np.concatenate([np.zeros(d), L[:-d] * 0.35])
L = L + np.concatenate([np.zeros(d * 2), R[:-d * 2] * 0.2])
m = max(np.abs(L).max(), np.abs(R).max())
L, R = L / m, R / m
fi, fo = int(0.5 * SR), int(1.5 * SR)
for canal in (L, R):
    canal[:fi] *= np.linspace(0, 1, fi)
    canal[-fo:] *= np.linspace(1, 0, fo)
pcm = (np.stack([L, R], 1) * 0.9 * 32767).astype("<i2")
w = wave.open(os.path.join(salida, "musica.wav"), "wb")
w.setnchannels(2)
w.setsampwidth(2)
w.setframerate(SR)
w.writeframes(pcm.tobytes())
w.close()
print(f"Música lista: {DUR:.1f} s.")
