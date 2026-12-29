#!/usr/bin/env python3
"""Animazioni della libreria dei reel (strumenti/reel) dentro un Extra Time.   python3 libreria.py lib.json lib.mp4

lib.json = {"durata": 15.6, "capitoli": [
  {"titolo": "The usual session", "passi": [{"da": 2.05, "a": 11.55, "segni": {"a": 4.0, "b": 4.95}, "els": [{"type": "steps", "items": [{"title": "Warm-up", "at": "a"}, ...]}]}]}, ...]}
da, a e segni sono secondi del video che esce. Ogni passo comincia dove finisce il precedente. Elenco degli elementi: strumenti/reel/effetti/EFFETTI.md.
I motori originali non si toccano: si lavora su una copia, con testi piu' grandi per steps e rank. Serve NODE_PATH con playwright (npm root -g)."""
import json, os, shutil, subprocess, sys, tempfile
if len(sys.argv) < 3: sys.exit(__doc__)
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L = json.load(open(sys.argv[1])); T = tempfile.mkdtemp(); R = T + '/strumenti/reel'
shutil.copytree(S, T + '/strumenti'); shutil.copytree(os.path.dirname(S) + '/brand', T + '/brand')
def cambia(p, coppie, da=None, a=None):
    s = open(p).read(); i = s.index(da) if da else 0; j = s.index(a, i) if a else len(s); b = s[i:j]
    for x, y in coppie:
        if x not in b: sys.exit(f'ERRORE: {os.path.basename(p)} e\' cambiato, non trovo: {x}')
        b = b.replace(x, y)
    open(p, 'w').write(s[:i] + b + s[j:])
cambia(R + '/render.js', [('.chn{font:', '.chn{visibility:hidden;font:'), ('max-width:715px;transform-origin', 'max-width:840px;transform-origin')])
cambia(R + '/effetti/numeri.js', [('rh = 86', 'rh = 156'), ('rh - 12', 'rh - 18'), ('width:64px', 'width:90px'), ('400 46px Anton', '400 84px Anton'), ('left:72px', 'left:104px'), ('800 34px Inter', '800 62px Inter'), ('padding:0 22px', 'padding:0 34px')], "FX.add('els', 'rank'", '// ---------- breakdown')
cambia(R + '/effetti/testo-b.js', [('gap:30px;padding-left:44px', 'gap:62px;padding-left:44px'), ('grid-template-columns:96px 1fr;column-gap:22px;align-items:start;position:relative', 'grid-template-columns:150px 1fr;column-gap:34px;align-items:start;position:relative'), ('400 104px/0.9 Anton', '400 176px/0.9 Anton'), ('800 48px/1.1 Inter;letter-spacing:-.02em;color:${C.ink};padding-top:4px', '800 88px/1.1 Inter;letter-spacing:-.03em;color:${C.ink};padding-top:22px'), ('500 30px/1.3 Inter;color:${C.mute};margin-top:8px', '600 42px/1.3 Inter;color:${C.mute};margin-top:6px')], '.fx-steps{', "FX.add('els', 'qa'")
cap, seg = [], []
for ci, c in enumerate(L['capitoli']):
    cap.append({'title': c['titolo'], 'sub': '', 'steps': [{'say': 'x', 'els': p['els']} for p in c['passi']]})
    for si, p in enumerate(c['passi']):
        ws = [{'w': n, 'start': t, 'end': t + .3, 'hi': False, 'm': [n]} for n, t in p.get('segni', {}).items()] or [{'w': 'x', 'start': p['da'], 'end': p['da'] + .3, 'hi': False, 'm': []}]
        seg.append({'kind': 'step', 'ci': ci, 'si': si, 'start': p['da'], 'end': p['a'], 'vend': p['a'], 'words': ws})
json.dump({'lang': 'en', 'audio': 'v.wav', 'sfx': False, 'style': {'titles': 'rise', 'transition': 'ring', 'drift': True}, 'chapters': cap}, open(T + '/reel.json', 'w')); json.dump({'duration': L['durata'], 'segments': seg}, open(T + '/tl.json', 'w'))
subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t',str(L['durata']),T + '/v.wav'], check=True)
env = dict(os.environ); env.setdefault('NODE_PATH', subprocess.run(['npm','root','-g'], capture_output=True, text=True).stdout.strip())
r = subprocess.run(['node', R + '/render.js', T + '/reel.json', T + '/tl.json', os.path.abspath(sys.argv[2])], env=env, capture_output=True, text=True); shutil.rmtree(T)
if r.returncode or 'ERRORE' in r.stdout + r.stderr: sys.exit((r.stdout + r.stderr)[-1500:])
print(sys.argv[2])
