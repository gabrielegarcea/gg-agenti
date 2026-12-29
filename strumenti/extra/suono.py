"""Extra Time: suoni creati da zero (nessuna licenza) e mix con la voce. Lo chiama motore.avvia(..., suoni={...}).

Chiavi di suoni (tempi in secondi del video):
  accordi  [(da, a, "cupo"|"teso"|"caldo"|"aperto")]   tappeto; di solito cupo all'inizio, aperto nel finale
  battito  [(da, a)]          polso basso per le parti di racconto
  colpi    [t, ...]           colpo basso sui momenti chiave (6-12 in tutto)
  tic      [(da, a)]          ticchettio
  folla    [(da, a)]          boato sintetico
  note     [(da, quante)]     pizzicato che sale, per il finale o la soluzione
  muto     [(da, a)]          niente letto: sotto l'audio originale di una clip
I passaggi (soffio a ogni cambio di scena distante almeno 1 s dal precedente) si aggiungono da soli.
"""
import wave
import numpy as np
SR = 48000
ACC = {'cupo': (55, 82.4, 110), 'teso': (49, 98, 146.8), 'caldo': (43.65, 87.3, 130.8, 174.6), 'aperto': (65.4, 98, 130.8, 164.8)}
def lp(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def mix(durata, S, cambi):
    N = int(round(durata * SR)); t = np.arange(N) / SR; r = np.random.default_rng(5); mu = np.zeros(N)
    def add(y, at, g=1.):
        i = int(at * SR)
        if i < 0: y = y[-i:]; i = 0
        if i < N: j = min(N, i + len(y)); mu[i:j] += y[:j - i] * g
    def colpo(d=1.6, a=95, b=38): x = np.arange(int(d * SR)) / SR; return np.sin(2*np.pi*np.cumsum(b + (a - b) * np.exp(-x * 14)) / SR) * np.exp(-x * 3.2) + .25 * lp(r.normal(0, 1, len(x)), 900) * np.exp(-x * 16)
    def soffio(d=.35): n = int(d * SR); x = np.linspace(0, 1, n); y = r.normal(0, 1, n); return (lp(y, 3500) - lp(y, 500)) * np.sin(np.pi * x ** 1.7) ** 2
    def nota(f, d=2.6): x = np.arange(int(d * SR)) / SR; return sum(np.sin(2*np.pi*f*k*x) * np.exp(-x * (1.5 + k * 1.1)) / k ** 1.6 for k in (1, 2, 3, 4)) * np.minimum(1, x / .008)
    def inv(a, b, s=.6): return np.clip((t - a) / s, 0, 1) * np.clip((b - t) / .5, 0, 1)
    for a, b, n in S.get('accordi', []):
        fs = ACC[n]; y = sum(np.sin(2*np.pi*(f + de)*t + r.random()*6) + .35 * np.sin(4*np.pi*(f + de)*t + r.random()*6) for f in fs for de in (-.4, 0, .5)); mu += .3 * y / len(fs) / 3 * inv(a, b) * (.85 + .15 * np.sin(2*np.pi*.17*t))
    b0 = 60 / 92
    for a, b in S.get('battito', []):
        for k in range(int((b - a) / b0)): add(colpo(.5, 80, 45), a + k * b0, .3 if k % 2 == 0 else .15)
    for c in S.get('colpi', []): add(colpo(), c, .8)
    x = np.arange(int(.05 * SR)) / SR; tk = np.sin(2*np.pi*2100*x) * np.exp(-x * 130)
    for a, b in S.get('tic', []):
        for k in range(int((b - a) / .24)): add(tk, a + k * .24, .5 if k % 2 else .7)
    for a, b in S.get('folla', []): y = r.normal(0, 1, N); mu += .2 * (lp(y, 1700) - lp(y, 370)) * inv(a, b, .4)
    sc = (261.6, 329.6, 392, 523.3, 440, 523.3, 587.3, 659.3, 784)
    for a, n in S.get('note', []):
        for k in range(n): add(nota(sc[k % 9]), a + k * .33, .18)
    u = -9
    for c in sorted(cambi):
        if c > .3 and c - u >= 1: add(soffio(), c - .2, .4); u = c
    for a, b in S.get('muto', []): mu *= 1 - np.clip((t - a + .05) / .05, 0, 1) * np.clip((b - t) / .2, 0, 1)
    f = wave.open('voce.wav'); v = np.frombuffer(f.readframes(-1), np.int16) / 32768.; vo = np.zeros(N); n = min(N, len(v)); vo[:n] = v[:n]
    o = vo * .95 + mu * .34 * (1 - .5 * np.clip(lp(np.abs(vo), 6) / .05, 0, 1)); o = np.tanh(o * 1.15) / 1.15; o *= np.minimum(1, (durata - t) / .5); o *= .89 / max(1e-6, np.abs(o).max())
    w = wave.open('mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype(np.int16).tobytes()); w.close()
