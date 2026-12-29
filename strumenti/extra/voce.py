#!/usr/bin/env python3
"""Extra Time: dalla lista delle frasi a voce.wav e tempi.json.   python3 voce.py [cartella_piper]

frasi.json = lista in ordine. Ogni voce e' una di queste:
  {"s": "Kobe Bryant missed twenty-eight shots.", "dopo": 0.35}    frase, numeri in lettere, pausa dopo in secondi
  {"clip": "mamba", "da": 157.72, "dur": 3.6, "dopo": 0.1}          audio originale di materiale/mamba.mp4 (solo se e' il momento chiave)
  {"file": "gg-03.wav", "s": "...", "dopo": 0.3}                    frase registrata da GG
Le frasi gia' fatte (voci/) si tengono finche' il testo non cambia: Piper non rifa' mai due volte la stessa durata.
cartella_piper = cartella con piper/piper e con en-us-ryan-high.onnx (come si scaricano: agenti/reel.md, punto 4b).
"""
import array, glob, hashlib, json, os, subprocess, sys, wave
import numpy as np
SR = 48000
def leggi(p):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar',str(SR),'-f','s16le','-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.int16) / 32768.
def main():
    pp = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/piper'); L = json.load(open('frasi.json')); os.makedirs('voci', exist_ok=True); o = []; T = []; t = 0.; clip = []
    for v in L:
        if 'clip' in v:
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(v['da']),'-t',str(v['dur']),'-i',f"materiale/{v['clip']}.mp4",'-vn','-ac','1','-ar',str(SR),'_c.wav'], check=True)
            y = leggi('_c.wav').copy(); q = np.sort(np.abs(y))[int(len(y) * .9)] + 1e-6; y = np.tanh(y * .3 / q * 1.2) / 1.2; n = len(y); y *= np.interp(np.arange(n) / SR, [0, .08, max(.1, n/SR - .5), n/SR], [0, 1, 1, 0]); clip.append([t, t + n/SR])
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
    x = np.concatenate(o); f = wave.open('voce.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); f.close()
    json.dump(T, open('tempi.json', 'w'), ensure_ascii=False, indent=0)
    for i, a in enumerate(T): print(i, *a)
    print('durata voce', round(t, 2))
if __name__ == '__main__': main()
