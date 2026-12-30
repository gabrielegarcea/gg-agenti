#!/usr/bin/env python3
"""Extra Time: dalla lista delle frasi a voce.wav e tempi.json.   python3 voce.py [cartella_piper]

frasi.json = lista in ordine. Ogni voce e' una di queste:
  {"s": "Kobe Bryant missed twenty-eight shots.", "dopo": 0.35}    frase, numeri in lettere, pausa dopo in secondi
  {"clip": "mamba", "da": 157.72, "dur": 3.6, "dopo": 0.1}          audio originale di materiale/mamba.mp4 (solo se e' il momento chiave)
  {"file": "gg-03.wav", "s": "...", "dopo": 0.3}                    frase registrata da GG
Le frasi gia' fatte (voci/) si tengono finche' il testo non cambia: Piper non rifa' mai due volte la stessa durata.
Registrazione unica (GG o ElevenLabs):   python3 voce.py --intera registrazione.mp3
Le frasi si riconoscono dalle pause, nell'ordine di frasi.json; tempi.json prende anche gli inizi delle parole. Si CONTROLLA la tabella stampata.
Una clip va nella pausa dopo la frase che la precede: se la pausa e' troppo corta, si allarga.
cartella_piper = cartella con piper/piper e con en-us-ryan-high.onnx (come si scaricano: agenti/reel.md, punto 4b).
"""
import glob, hashlib, json, os, re, subprocess, sys, wave
import numpy as np
SR = 48000
def leggi(p):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar',str(SR),'-f','s16le','-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.int16) / 32768.
def salva(x, T):
    f = wave.open('voce.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); f.close()
    json.dump(T, open('tempi.json', 'w'), ensure_ascii=False, indent=0)
    for i, a in enumerate(T): print(i, *a[:3])
    print('durata voce', round(len(x) / SR, 2))
def clip(v):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(v['da']),'-t',str(v['dur']),'-i',f"materiale/{v['clip']}.mp4",'-vn','-ac','1','-ar',str(SR),'_c.wav'], check=True)
    y = leggi('_c.wav').copy(); q = np.sort(np.abs(y))[int(len(y) * .9)] + 1e-6; y = np.tanh(y * .3 / q * 1.2) / 1.2; n = len(y); return y * np.interp(np.arange(n) / SR, [0, .08, max(.1, n/SR - .5), n/SR], [0, 1, 1, 0])
def intera(p):
    L = json.load(open('frasi.json')); x = leggi(p); m = SR // 100; e = np.array([np.sqrt(np.mean(x[i:i+m] ** 2)) for i in range(0, len(x) - m, m)])
    on = e > 10 ** (-38 / 20); P = []; i = 0                              # tratti di parlato, uniti se la pausa e' sotto 0,13 s
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j:j+13].any(): j += 1
            if j - i > 4: P.append((i / 100, j / 100))
            i = j
        else: i += 1
    S = [v for v in L if 's' in v]; N, M = len(S), len(P); peso = [len(v['s']) + 4 for v in S]; k = sum(b - a for a, b in P) / sum(peso)
    if M < N: sys.exit(f'ERRORE: {N} frasi ma solo {M} tratti di parlato: mancano pause o frasi')
    pezzi = [len([q for q in re.split(r'[,.!?;:]+', v['s']) if q.strip()]) for v in S]
    D = np.full((N + 1, M + 1), 1e9); B = np.zeros((N + 1, M + 1), int); D[0, 0] = 0
    for n in range(1, N + 1):
        for j in range(n, M + 1):
            for g in range(1, min(4, j) + 1):
                a, b = P[j-g][0], P[j-1][1]; dentro = [P[h+1][0] - P[h][1] for h in range(j - g, j - 1)]; fuori = P[j][0] - b if j < M else 1
                c = D[n-1, j-g] + (np.log((b - a) / (peso[n-1] * k)) * 3) ** 2 + 6 * sum(max(0, d - .3) for d in dentro) - 2 * min(fuori, .5) + .5 * abs(g - pezzi[n-1])
                if c < D[n, j]: D[n, j], B[n, j] = c, g
    G = []; j = M
    for n in range(N, 0, -1): G.append(P[j - B[n, j]:j]); j -= B[n, j]
    G = G[::-1]; rms = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)); x = x * min(.16 / rms, .97 / np.abs(x).max()); T = []; sp = 0.; h = 0; pos = 0; o = []
    for v in L:
        if 'clip' in v:
            y = clip(v); a = G[h-1][-1][1] if h else 0.; z = G[h][0][0] if h < N else len(x) / SR; serve = len(y) / SR + .1 + v.get('dopo', .1); piu = max(0., serve - (z - a))
            o += [x[pos:int((a + .05) * SR)], np.zeros(int(piu * SR))]; pos = int((a + .05) * SR); T.append((round(a + sp + .1, 3), round(a + sp + .1 + len(y) / SR, 3), '[' + v['clip'] + ']', None, y)); sp += int(piu * SR) / SR; continue
        g = G[h]; h += 1; ws = v['s'].split(); gr = [[]]
        for q in ws:
            gr[-1].append(q)
            if re.search(r'[,.!?;:]$', q) and q is not ws[-1]: gr.append([])
        if len(gr) != len(g): gr, g2 = [ws], [(g[0][0], g[-1][1])]
        else: g2 = g
        W = []
        for q, (a, b) in zip(gr, g2):
            l = [len(z) + 1.5 for z in q]; W += [round(a + (b - a) * c / sum(l) + sp, 3) for c in np.cumsum([0] + l[:-1])]
        T.append((round(g[0][0] + sp, 3), round(g[-1][1] + sp, 3), v['s'], W, None))
    x = np.concatenate(o + [x[pos:]]).copy()
    for t in T:
        if t[4] is not None: i = int(t[0] * SR); x[i:i+len(t[4])] += t[4][:len(x) - i]
    salva(x[:int((T[-1][1] + .3) * SR)], [t[:4] for t in T])
def main():
    if sys.argv[1:2] == ['--intera']: return intera(sys.argv[2])
    pp = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/piper'); L = json.load(open('frasi.json')); os.makedirs('voci', exist_ok=True); o = []; T = []; t = 0.
    for v in L:
        if 'clip' in v:
            y = clip(v)
        else:
            if 'file' in v: p = v['file']
            else:
                p = 'voci/' + hashlib.md5(v['s'].encode()).hexdigest()[:12] + '.wav'
                if not os.path.exists(p):
                    ex = (glob.glob(pp + '/**/piper/piper', recursive=True) + [None])[0]; mo = (glob.glob(pp + '/**/en-us-ryan-high.onnx', recursive=True) + [None])[0]
                    if not ex or not mo: sys.exit('ERRORE: piper o la voce non trovati in ' + pp)
                    subprocess.run([ex, '-m', mo, '--sentence_silence', '0.15', '-f', p], input=v['s'].encode(), check=True, capture_output=True)
            y = leggi(p); k = np.where(np.abs(y) > .0032)[0]; y = y[k[0]:k[-1] + 1]
        d = len(y) / SR; T.append((round(t, 3), round(t + d, 3), v.get('s', '[' + v.get('clip', '') + ']'))); o += [y, np.zeros(int(v.get('dopo', .3) * SR))]; t += d + int(v.get('dopo', .3) * SR) / SR
    salva(np.concatenate(o), T)
if __name__ == '__main__': main()
