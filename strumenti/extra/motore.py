"""Extra Time: motore dei video costruiti (1080x1920, 30 fps). Istruzioni: agenti/extra-time.md.

Un video = una cartella di lavoro con materiale/ (clip e foto), frasi.json, tempi.json (li fa voce.py) e film.py.
film.py fa `from motore import *`, dichiara scene, scritte e suoni, e finisce con avvia(durata).
    python3 film.py prova 1.2 5 9.8     foglio di fotogrammi prova.jpg, da guardare PRIMA del render
    python3 film.py video               video.mp4 completo (due processi) con voce e suoni
I tempi si agganciano alle frasi: w(n) = inizi stimati delle parole della frase n, inizio(n), fine(n).
"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(QUI))
W, H, F = 1080, 1920, 30
# colori in BGR
NAVY, ORA, PAP, BLU, WHT, NERO = (58,31,11), (19,106,255), (234,241,244), (209,79,31), (255,255,255), (10,7,5)
MAT = 'materiale'
TEMPI = json.load(open('tempi.json')) if os.path.exists('tempi.json') else []
_o = [0.0]                                   # spostamento: numeri di una parte gia' montata che scivola piu' avanti

def sposta(s): _o[0] = s
def inizio(n): return TEMPI[n][0] - _o[0]
def fine(n): return TEMPI[n][1] - _o[0]
def w(n):
    if len(TEMPI[n]) > 3 and TEMPI[n][3]: return [x - _o[0] for x in TEMPI[n][3]]
    a, b, s = TEMPI[n][:3]; L = [len(x) + 1.5 for x in s.split()]; c = np.cumsum([0] + L[:-1]) / sum(L)
    return [a + (b - a) * x - _o[0] for x in c]
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3

# ---------------------------------------------------------------- immagini
def crop(im, cx, cy, cw, ow=W, oh=H, z=1.):
    """Ritaglio centrato in (cx, cy), largo cw pixel della sorgente, portato a ow x oh. z = zoom."""
    s = ow / (cw / z); M = np.float32([[s,0,ow/2-cx*s],[0,s,oh/2-cy*s]])
    return cv2.warpAffine(im, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
_c = {}
def vid(nome, t):
    """Fotogramma al secondo t di materiale/<nome>.mp4 (o di un percorso con estensione)."""
    if nome not in _c:
        p = nome if nome.endswith('.mp4') else f'{MAT}/{nome}.mp4'
        assert os.path.exists(p), 'manca ' + p
        _c[nome] = [cv2.VideoCapture(p), -9, None]
    c = _c[nome]; k = int(t * c[0].get(cv2.CAP_PROP_FPS))
    if k != c[1]:
        if not (c[1] < k < c[1] + 12): c[0].set(cv2.CAP_PROP_POS_FRAMES, k); c[1] = k - 1
        while c[1] < k:
            ok, fr = c[0].read(); c[1] += 1
            if ok: c[2] = fr
    assert c[2] is not None, f'{nome}: nessun fotogramma a {t:.2f}'
    return c[2]
_f = {}
def foto(nome, alfa=False):
    k = (nome, alfa)
    if k not in _f:
        p = f'{MAT}/{nome}'; _f[k] = cv2.imread(p, -1 if alfa else 1); assert _f[k] is not None, 'manca ' + p
    return _f[k]
_y, _x = np.mgrid[0:H, 0:W]
_VG = (1 - .67 * np.clip(np.hypot((_x - W/2) / W * 1.15, (_y - H/2) / H * 1.15) - .18, 0, 1) ** 1.1)[..., None].astype(np.float32)
_r = np.random.default_rng(3)
_GR = [cv2.GaussianBlur(_r.normal(0, 11, (H + 64, W + 64)).astype(np.float32), (0, 0), .8)[..., None] * 1.5 for _ in range(3)]
def grade(f, k, sat=.86, con=1.12, lift=0, grain=1, vig=True):
    """Colore unico per tutto il video: saturazione, contrasto, bordi scuri e grana."""
    f = f.astype(np.float32); g = f.mean(2, keepdims=True); f = g + (f - g) * sat; f = (f - 118) * con + 112 + lift
    if vig: f *= _VG
    a, b = (k * 37) % 64, (k * 23) % 64
    return np.clip(f + _GR[k % 3][a:a+H, b:b+W] * grain, 0, 255).astype(np.uint8)
def piatto(f, k): return grade(f, k, sat=1, con=1, lift=6, grain=.65)          # schermate e grafica
def nitido(f): return cv2.addWeighted(f, 1.45, cv2.GaussianBlur(f, (0, 0), 3), -.45, 0)
def tinta(c): return np.full((H, W, 3), c, np.uint8)
FONDO = (np.array(NAVY) * (1.25 - .75 * np.linspace(0, 1, H))[:, None, None] * np.ones((H, W, 1))).clip(0, 255).astype(np.uint8)
def sopra(bg, c, x, y, s):
    """Mette un ritaglio con trasparenza (scontorno.py) sul fondo: angolo in (x, y), scala s."""
    q = cv2.warpAffine(c, np.float32([[s,0,x],[0,s,y]]), (W, H), flags=cv2.INTER_CUBIC, borderValue=(0,0,0,0)); a = q[..., 3:] / 255.
    return (q[..., :3] * a + bg * (1 - a)).astype(np.uint8)
_m = {}
def riquadro(fr, x, y, cw, ch, z=1., by=670):
    """Ritaglio (x, y, cw, ch) della sorgente in un riquadro largo 1000 con angoli tondi, dal pixel by in giu'."""
    bw, r = 1000, 34; bh = int(bw * ch / cw); k = (bw, bh)
    if k not in _m:
        m = np.zeros((bh, bw), np.uint8); cv2.rectangle(m, (r, 0), (bw - r, bh), 255, -1); cv2.rectangle(m, (0, r), (bw, bh - r), 255, -1)
        for p in ((r, r), (bw - r, r), (r, bh - r), (bw - r, bh - r)): cv2.circle(m, p, r, 255, -1, cv2.LINE_AA)
        _m[k] = (m / 255.)[..., None]
    f = nitido(crop(fr, x + cw/2, y + ch/2, cw, bw, bh, z)); o = FONDO.copy(); o[by:by+bh, 40:1040] = f * _m[k] + o[by:by+bh, 40:1040] * (1 - _m[k]); return o

# ---------------------------------------------------------------- scritte
_FT = {'i': 'inter-latin-900-normal', 's': 'inter-latin-700-normal', 'a': 'anton-latin-400-normal'}; _s = {}
def _spr(tx, sz, fo):
    k = (tx, sz, fo)
    if k not in _s:
        ft = ImageFont.truetype(os.path.join(REPO, 'strumenti', 'fonts', _FT[fo] + '.woff2'), sz); ls = -.045 * sz if fo == 'i' else 0
        ad = [ft.getlength(c) + ls + (.07 * sz if c == ' ' and fo == 'i' else 0) for c in tx]; im = Image.new('L', (int(sum(ad) + 80 + sz * .1), int(sz * 1.5) + 80)); d = ImageDraw.Draw(im); x = 40
        for c, a in zip(tx, ad): d.text((x, 40), c, font=ft, fill=255); x += a
        a = np.array(im).astype(np.float32) / 255; _s[k] = (a, cv2.GaussianBlur(a, (0, 0), 14) * .6, int(sum(ad)))
    return _s[k]
def larghezza(tx, sz, fo='i'): return _spr(tx, sz, fo)[2]
def scrivi(f, tx, x, y, sz, col=WHT, al=1., fo='i', ombra=1, an='l'):
    """Scrive su f. fo: i = Inter 900 stretto, s = Inter 700, a = Anton. an: l = da x, c = centrato su x."""
    a, s, tw = _spr(tx, sz, fo); x = int(x - 40 - (tw / 2 if an == 'c' else 0)); y = int(y - 40); h, wd = a.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + wd, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    A = a[y0-y:y1-y, x0-x:x1-x, None] * al; S = s[y0-y:y1-y, x0-x:x1-x, None] * al * ombra; r = f[y0:y1, x0:x1].astype(np.float32)
    f[y0:y1, x0:x1] = r * (1 - S) * (1 - A) + np.float32(col) * A
TESTI, SCENE, NUMERI = [], [], []
def scaletta(fine_, *righe, **k):
    """Parole che compaiono una alla volta e spariscono insieme a fine_. Riga: (t, testo, x, y, corpo[, colore])."""
    for r in righe: TESTI.append((r[0] + _o[0], fine_ + _o[0], *r[1:5], r[5] if len(r) > 5 else WHT, k))

def numero(a, b, da, fino, dur, x, y, corpo, col=ORA, an='l'):
    """Numero intero che sale da `da` a `fino` in dur secondi e resta fino a b."""
    NUMERI.append((a + _o[0], b + _o[0], da, fino, dur, x, y, corpo, col, an))

# ---------------------------------------------------------------- scene: fn(u, k) -> immagine; u = secondi dall'inizio scena, k = numero fotogramma
def scena(a, b):
    def d(fn): SCENE.append((a + _o[0], b + _o[0], fn)); return fn
    return d
def _zoom(u, d, z): return 1 + z * u / d + .05 * (1 - ease(u / .2))
def pieno(a, b, nome, s0, c0, c1=None, h=565, cy=None, vel=1., z=.05, **g):
    """Clip a tutto schermo: da s0, centro orizzontale da c0 a c1, h = altezza usata della sorgente (565 taglia la grafica TV in basso)."""
    c1 = c0 if c1 is None else c1
    scena(a, b)(lambda u, k: grade(nitido(crop(vid(nome, s0 + u * vel), c0 + (c1 - c0) * u / (b - a), cy or h/2, h * 9/16, z=_zoom(u, b - a, z))), k, **g))
def quadro(a, b, nome, s0, r, vel=1., by=670, z=.05):
    """Clip nel riquadro: per le azioni larghe. r = (x, y, larghezza, altezza) nella sorgente."""
    scena(a, b)(lambda u, k: grade(riquadro(vid(nome, s0 + u * vel), *r, _zoom(u, b - a, z), by), k, grain=.6, sat=.95, con=1.05))
def fotografia(a, b, nome, cx, cy, cw, z=.1, **g):
    scena(a, b)(lambda u, k: grade(crop(foto(nome), cx, cy, cw, z=_zoom(u, b - a, z)), k, **g))
def cartello(a, b, c=ORA): scena(a, b)(lambda u, k: piatto(tinta(c), k))
def dietro(a, b, nome, numero, corpo, y, x0, y0, s, fondo=None, z=.05):
    """Numero gigante dietro una persona scontornata (materiale/<nome>, png con trasparenza)."""
    def fn(u, k):
        f = piatto(FONDO if fondo is None else tinta(fondo), k); scrivi(f, numero, W/2, y, corpo, ORA, an='c', ombra=0); c = foto(nome, True); q = s * _zoom(u, b - a, z)
        return sopra(f, c, x0 - (q - s) * c.shape[1] / 2, y0 - (q - s) * c.shape[0], q)
    scena(a, b)(fn)
def finale(a, b, nome='@ggonsport'):
    L = cv2.imread(os.path.join(REPO, 'brand', 'gg-simbolo-chiaro.png'), -1); s = 420 / L.shape[0]
    def fn(u, k):
        p = ease(u / .35); c = L.copy(); c[..., 3] = (c[..., 3] * p).astype(np.uint8); f = sopra(piatto(FONDO, k), c, W/2 - L.shape[1] * s / 2, 690, s)
        scrivi(f, nome, W/2, 1160, 64, WHT, p, 's', 0, 'c'); return f
    scena(a, b)(fn)

# ---------------------------------------------------------------- campetto
CX0, CX1, CY0, CY1 = 170, 910, 690, 1450
def campo(col=(150,130,110)):
    f = FONDO.copy(); m = (CY0 + CY1) // 2; cv2.rectangle(f, (CX0, CY0), (CX1, CY1), (72,44,20), -1); cv2.rectangle(f, (CX0, CY0), (CX1, CY1), col, 6, cv2.LINE_AA)
    cv2.line(f, (CX0, m), (CX1, m), col, 5); cv2.circle(f, (540, m), 95, col, 5, cv2.LINE_AA)
    for y, s in ((CY0, 1), (CY1, -1)):
        cv2.rectangle(f, (400, min(y, y + 110*s)), (680, max(y, y + 110*s)), col, 5); cv2.rectangle(f, (455, min(y, y - 42*s)), (625, max(y, y - 42*s)), PAP, 5)
    return f
def pedina(f, x, y, r=33, c=ORA):
    q = (int(x * 16), int(y * 16)); cv2.circle(f, (q[0] + 48, q[1] + 112), r * 16, (30,16,6), -1, cv2.LINE_AA, 4); cv2.circle(f, q, r * 16, c, -1, cv2.LINE_AA, 4)
def giri_di_campo(a, b):
    P = np.array([(CX0-62, CY0-62), (CX1+62, CY0-62), (CX1+62, CY1+62), (CX0-62, CY1+62)], float); L = [np.hypot(*(P[(i+1) % 4] - P[i])) for i in range(4)]
    def fn(u, k):
        f = campo((95,78,62))
        for j in range(9):
            d = (u * 330 + 3000 - j * 92) % sum(L); i = 0
            while d > L[i]: d -= L[i]; i += 1
            p = P[i] + (P[(i+1) % 4] - P[i]) * d / L[i]; pedina(f, p[0], p[1] + 4 * np.sin(u * 14 + j), 27, (150,138,128))
        pedina(f, 540, (CY0 + CY1) / 2, 17, (130,120,110)); return piatto(f, k)
    scena(a, b)(fn)
def partitella(a, b, gol=2.33):
    """4 contro 4, cinque passaggi e gol dopo `gol` secondi (almeno 2.2)."""
    A = [(540,1370), (300,1180), (790,1150), (560,960)]; B = [(540,745), (350,890), (740,900), (470,1080)]; e = gol - 2.33
    PS = [(0, 0), (.45, 1), (.9, 3), (1.3, 2), (1.72 + e, 3), (2.05 + e, 'g')]
    def fn(u, k):
        f = campo(); av = ease(u / 2.4) * 120
        P = [[x + 34 * np.sin(u*2.1 + j*1.9), y - (av if j else 20) + 22 * np.cos(u*2.5 + j)] for j, (x, y) in enumerate(A)]; P[3][0] += 70 * ease((u - 1.2) / .7); P[3][1] -= 40 * ease((u - 1.3) / .6)
        Q = [(x + 40 * np.sin(u*1.8 + j*2.3 + 1), y + 24 * np.cos(u*2.2 + j)) for j, (x, y) in enumerate(B)]
        if u > gol:
            for j in (1, 2, 3): v = .45 * ease((u - gol) / .6); P[j] = [P[j][0] + (540 - P[j][0]) * v, P[j][1] + (890 - P[j][1]) * v - 26 * abs(np.sin((u - gol) * 9 + j))]
        pos = lambda q: (585, CY0 - 22) if q == 'g' else (P[q][0] + 26, P[q][1] - 22); bl = pos('g')
        for i, (t0, q) in enumerate(PS):
            if t0 <= u < (PS[i+1][0] if i + 1 < len(PS) else 99):
                s, g = pos(PS[i-1][1] if i else 0), pos(q); p = 1 if not i else min(1, (u - t0) / .28) if q == 'g' else ease((u - t0) / .26); bl = (s[0] + (g[0]-s[0])*p, s[1] + (g[1]-s[1])*p)
        if u > gol:
            p = (u - gol) / .5
            if p < 1: cv2.circle(f, (540, CY0 - 10), int(60 + 520 * ease(p)), ORA, max(1, int(22 * (1 - p))), cv2.LINE_AA)
            cv2.rectangle(f, (455, CY0 - 42), (625, CY0), ORA, -1)
        for p in Q: pedina(f, *p, c=PAP)
        for p in P: pedina(f, *p)
        pedina(f, *bl, 17, WHT); return piatto(f, k)
    scena(a, b)(fn)

# ---------------------------------------------------------------- libreria dei reel
def libreria(a, b, file, s0=0.):
    """Pezzo di un video fatto con libreria.py (animazioni dei reel giornalieri), dal secondo s0."""
    def fn(u, k): x = (k * 37) % 64; return np.clip(vid(file, s0 + u).astype(np.float32) + _GR[k % 3][x:x+H, x:x+W] * .35, 0, 255).astype(np.uint8)
    scena(a, b)(fn)

# ---------------------------------------------------------------- render
def fotogramma(k):
    t = k / F
    for a, b, fn in SCENE:
        if a - 1e-6 <= t < b - 1e-6: f = fn(t - a, k).copy(); break
    else: sys.exit(f'ERRORE: nessuna scena al secondo {t:.2f}')
    for a, b, da, fi, d, x, y, sz, col, an in NUMERI:
        if a <= t < b: scrivi(f, str(int(round(da + (fi - da) * ease((t - a) / d)))), x, y, sz, col, an=an, ombra=0)
    for a, b, tx, x, y, sz, col, o in TESTI:
        if a <= t < b: p = ease((t - a) / .16); scrivi(f, tx, x, y + (1 - p) * 26, sz, col, p, o.get('fo', 'i'), o.get('ombra', 1), o.get('an', 'l'))
    return f
def controlla(durata):
    """Buchi fra le scene, scritte fuori dalle zone sicure, scritte che escono prima di comparire."""
    err = []; t = 0.
    for a, b, _ in sorted(SCENE, key=lambda s: s[0]):
        if a > t + .5 / F: err.append(f'buco senza scena da {t:.2f} a {a:.2f}')
        t = max(t, b)
    if t < durata - .5 / F: err.append(f'le scene finiscono a {t:.2f}, il video dura {durata:.2f}')
    for a, b, tx, x, y, sz, col, o in TESTI:
        l = larghezza(tx, sz, o.get('fo', 'i')); x0 = x - l/2 if o.get('an') == 'c' else x
        if x0 < 80 or x0 + l > 1000: err.append(f'"{tx}" a {a:.1f}s esce ai lati: da {x0:.0f} a {x0 + l:.0f} (80-1000)')
        if y < 180 or y + sz * 1.2 > 1600: err.append(f'"{tx}" a {a:.1f}s fuori in altezza: y {y} (180-1600)')
        if b - a < .3: err.append(f'"{tx}" resta {b - a:.2f}s')
    return err
def _ff(a, b, out):
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-crf','22','-maxrate','9M','-bufsize','18M','-preset','fast','-pix_fmt','yuv420p',out], stdin=subprocess.PIPE)
    for k in range(a, b): p.stdin.write(fotogramma(k).tobytes())
    p.stdin.close(); sys.exit(p.wait())
def avvia(durata, suoni=None):
    c = sys.argv[1] if len(sys.argv) > 1 else ''; N = int(round(durata * F))
    if c == '_pezzo': _ff(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    for e in controlla(durata): print('ERRORE' if 'buco' in e or 'finiscono' in e else 'AVVISO', e)
    if c == 'prova':
        o = [cv2.resize(fotogramma(min(N - 1, int(float(t) * F))), (270, 480), interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]
        while len(o) % 8: o.append(np.zeros((480, 270, 3), np.uint8))
        cv2.imwrite('prova.jpg', np.vstack([np.hstack(o[i:i+8]) for i in range(0, len(o), 8)])); print('prova.jpg')
    elif c == 'video':
        import suono
        suono.mix(durata, suoni or {}, [s[0] for s in SCENE]); m = N // 2
        P = [subprocess.Popen([sys.executable, sys.argv[0], '_pezzo', str(a), str(b), n]) for a, b, n in ((0, m, '_1.mp4'), (m, N, '_2.mp4'))]
        if any([p.wait() for p in P]): sys.exit('ERRORE: render fallito')
        open('_l.txt', 'w').write('file _1.mp4\nfile _2.mp4\n')
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','_l.txt','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-17:TP=-4:LRA=11,pan=stereo|c0=c0|c1=c0','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','video.mp4'], check=True)
        print('video.mp4', durata, 'secondi')
    elif c != '_pezzo': print(__doc__)
