"""Extra Time 1: Kobe, i 60 punti e la peak-end rule. Esempio completo: si copia e si cambia.
Materiale (non e' nel repository): game.mp4 (highlights Lakers-Jazz 13.4.2016), mamba.mp4 (discorso), canestro.mp4, acqua.mp4, orologio.mp4,
back24.png e viso.png (scontorno.py), stanco.jpg, otto.jpg."""
import os, sys
sys.path.insert(0, os.environ.get('EXTRA', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from motore import *
i = lambda n: inizio(n) - .06                       # la scena entra un attimo prima della frase
c = [0.] + [i(n) for n in range(1, 39)]             # c[n] = cambio scena della frase n
FIN = fine(38) + 1.2; DUR = FIN + 1.55

# --- gancio
q = w(0); m = q[3]
dietro(0, m, 'back24.png', '28', 860, 150, 110, 385, 1.1)
pieno(m, c[1], 'canestro', 2.42, 790, 760, h=720, vel=.46, z=.08, sat=.5, con=1.2)
scaletta(m, (0, 'missed shots', 100, 1330, 132)); scaletta(c[1], (m, '28 shots', 120, 270, 160), (q[5], 'in his', 150, 450, 96), (q[7], 'last game', 330, 545, 130, ORA))
cartello(c[1], c[2]); q = w(1); scaletta(c[2], (q[0], 'nobody', 110, 760, 170), (q[1], 'talks', 200, 915, 170), (q[2], 'about that.', 290, 1070, 120))
# --- la serata
q = w(2); m = c[2] + 1.25
pieno(c[2], m, 'game', .4, 700, 760, h=690); pieno(m, c[3], 'game', 4.25, 560, 690, h=690); scaletta(c[3], (q[0], 'april 13', 110, 1090, 150), (q[2], '2016', 420, 1235, 200))
q = w(3); m = q[5] - .1
pieno(c[3], m, 'game', 18.75, 640, h=690, z=.1); fotografia(m, c[4], 'stanco.jpg', 880, 650, 760, z=.12, sat=.45, con=1.15, lift=-14)
scaletta(m, (q[1], 'the lakers', 120, 1180, 130)); scaletta(c[4], (m, 'the worst', 120, 300, 150, ORA), (q[6], 'season', 250, 450, 150), (q[7], 'in their history', 330, 610, 84))
q = w(4); m = q[4] - .1
dietro(c[4], m, 'viso.png', '37', 820, 160, 16, 422, 1.22, fondo=(14,10,8)); quadro(m, c[5], 'game', 8.45, (190, 10, 900, 620)); scaletta(c[5], (q[5], 'his final', 110, 330, 120), (q[7], 'night', 330, 450, 150, ORA))
d = (c[6] - c[5]) / 4
for k, (s, x) in enumerate(((28.9, 60), (103., 200), (233.6, 200), (293.6, 180))): quadro(c[5] + k*d, c[5] + (k+1)*d, 'game', s, (x, 0, 706, 565), z=.02)
quadro(c[6], c[7], 'game', 463.2, (200, 40, 860, 630), by=760, z=.12); scaletta(c[7], (w(6)[-1], 'points', 540, 590, 110), an='c')
q = w(7); m = (c[7] + c[8]) / 2
quadro(c[7], m, 'game', 295.2, (480, 0, 706, 565)); quadro(m, c[8], 'game', 352.2, (330, 0, 706, 565)); scaletta(c[8], (q[0], '23', 110, 190, 330, ORA), (q[3], 'in the', 570, 300, 96), (q[5], '4th quarter', 570, 410, 74))
q = w(8); m = q[4] - .1
quadro(c[8], m, 'game', 389.75, (0, 0, 706, 565)); pieno(m, c[9], 'game', 374.95, 700, 640); scaletta(m, (q[2] - .3, 'lakers come', 110, 330, 120), (q[3] - .15, 'back', 400, 450, 150, ORA)); scaletta(c[9], (q[4], 'and they', 120, 520, 130), (q[6], 'win.', 300, 650, 240, ORA))
q = w(9); pieno(c[9], c[10], 'game', 477., 600, 640, sat=.8); scaletta(c[10], (q[0], 'then he says', 110, 300, 110), (q[3], 'two words', 250, 415, 130, ORA))
@scena(c[10], c[11])
def _(u, k):
    s = 157.82 + u; x = np.interp(s, [157.5, 158, 158.5, 159, 159.5, 160, 161.5], [580, 560, 575, 590, 570, 580, 600]); z = 1 + .05*(1 - ease(u/.2)) + .09*ease(max(0, u - .95)/2.4)
    f = grade(nitido(crop(vid('mamba', s), x, 372, 392, z=z)), k, sat=.95, con=1.1); r = c[11] - c[10] - u; return f if r > .22 else (f * max(0, r/.22)).astype(np.uint8)
scaletta(c[11], (c[10] + .2, 'mamba', 110, 1130, 190), (c[10] + .5, 'out.', 330, 1300, 200, ORA))
# --- l'esperimento
q = w(11)
@scena(c[11], c[12])
def _(u, k): return (grade(nitido(crop(vid('canestro', min(9.3, 6.4 + u)), 700, 360, 405, z=1 + .04*u)), k, sat=.35) * (1 - .75*ease(max(0, u - .9)/1.3))).astype(np.uint8)
scaletta(c[12], (q[0], 'now forget', 110, 270, 130), (q[2], 'basketball', 190, 400, 130, ORA), (q[3], 'for a second', 290, 535, 96))
q = w(12); a, b = q[3] - .08, q[6] - .05
for x, y, s, cx, cy, l in ((c[12], a, .3, 1100, 1080, 1215), (a, b, 5.2, 2300, 1000, 900), (b, c[13], 9.5, 1500, 1100, 1100)): pieno(x, y, 'acqua', s, cx, h=l*16/9, cy=cy, vel=.7, z=.1, sat=.8, con=1.1, lift=-22)
scaletta(a, (q[0] + .1, '1993', 540, 700, 330), (q[0] + .5, 'Kahneman et al.', 540, 1080, 54), an='c'); scaletta(b, (a, 'psychologists', 110, 620, 122), (q[4] + .1, 'asked people', 210, 755, 122))
scaletta(c[13], (q[7], 'hold one hand', 110, 520, 120), (q[10], 'in painfully', 200, 660, 120), (q[12], 'cold water', 200, 800, 150, ORA), (q[13], '14°C / 57°F', 205, 1000, 70))
pieno(c[13], c[14], 'orologio', 1, 1070, h=800*16/9, cy=560, vel=2.2, z=.1, sat=.6, lift=-8)
scaletta(c[14], (c[13], 'seconds', 540, 720, 110, ORA), an='c')
q14, q16 = w(14), w(16)
@scena(c[14], c[17])
def _(u, k):
    t = u + c[14]; f = FONDO.copy(); az = (214,150,90)
    def barra(y, x0, l, col):
        if l > 4: cv2.rectangle(f, (int(x0), y), (int(x0 + l), y + 150), col, -1)
    barra(640, 110, 492*ease(u/.4), (120,96,78) if t >= q16[3] else az); barra(980, 110, 492*ease((t - q14[1])/.5), az); barra(980, 610, 246*ease((t - q14[3] + .05)/.6), ORA)
    scrivi(f, 'A', 110, 540, 70, ombra=0); scrivi(f, '60 seconds at 14°C', 190, 553, 46, PAP, fo='s', ombra=0)
    if t >= q14[0] + .1: scrivi(f, 'B', 110, 880, 70, ombra=0); scrivi(f, '60 seconds at 14°C', 190, 893, 46, PAP, fo='s', ombra=0)
    if t >= q14[3]: scrivi(f, '+30, up to 15°C', 610, 1145, 46, ORA, fo='s', ombra=0)
    if t >= q14[6]: scrivi(f, 'slightly less cold', 610, 1200, 46, PAP, fo='s', ombra=0)
    return piatto(f, k)
q = w(15); scaletta(c[16], (q[0], 'which one', 110, 290, 110), (q[2], 'would they repeat?', 110, 410, 84, ORA)); scaletta(c[17], (q16[0], 'most chose', 110, 290, 110), (q16[3], 'the longer one', 110, 410, 110, ORA))
cartello(c[17], c[18]); q = w(17); scaletta(c[18], (q[0], 'more pain.', 110, 750, 126), (q[2], 'better ending.', 110, 900, 126, NERO))
cartello(c[18], c[19], NERO); q = w(18); scaletta(c[19], (c[18], 'KEY TERM', 540, 690, 54, ORA), an='c', fo='s'); scaletta(c[19], (q[2], 'the peak-end', 540, 780, 146), (q[4], 'rule', 540, 930, 146), an='c')
X = np.linspace(0, 1, 400); Y = .28 + .07*np.sin(X*17) + .62*np.exp(-((X - .45)/.085)**2) + .36*np.exp(-((X - 1)/.1)**2); P = np.stack([110 + X*820, 1240 - Y*520], 1); q19, q20 = w(19), w(20)
@scena(c[19], c[21])
def _(u, k):
    t = u + c[19]; f = FONDO.copy(); cv2.line(f, (110, 1260), (930, 1260), (120,96,78), 4)
    cv2.polylines(f, [(P[:max(2, int(400*ease(u/1.3)))]*16).astype(np.int32)], False, (120,96,78) if t >= c[20] else PAP, 12, cv2.LINE_AA, 4)
    if t >= q19[4]:
        for x in range(110, 930, 44): cv2.line(f, (x, 1022), (x + 24, 1022), (150,130,110), 5)
    for s, (x, y), n in ((q20[3], P[180], 'peak'), (q20[-1], P[-1], 'end')):
        if t >= s: p = ease((t - s)/.2); cv2.circle(f, (int(x), int(y)), int(34*p), ORA, -1, cv2.LINE_AA); scrivi(f, n, x, y - 150, 92, ORA, p, ombra=0, an='c')
    return piatto(f, k)
scaletta(c[20], (q19[0], "we don't remember", 110, 300, 92), (q19[4] - .1, 'the average', 110, 405, 120)); scaletta(c[21], (q20[0], 'we remember', 110, 300, 110), (q20[2], 'two moments', 110, 420, 110, ORA))
# --- la lezione
q = w(21); pieno(c[21], c[22], 'game', 466.15, 560, vel=.62, z=.08); scaletta(c[22], (q[0], "kobe's", 110, 300, 130), (q[1], 'last night', 170, 430, 130), (q[4], 'was both.', 110, 570, 150, ORA))
q = w(22); fotografia(c[22], c[23], 'otto.jpg', 330, 440, 500, sat=.75); scaletta(c[23], (q[2], 'what sport', 120, 1190, 140), (q[4], 'really sells', 200, 1325, 140, ORA))
q = w(23); quadro(c[23], c[24], 'game', 474.3, (270, 0, 706, 565), by=720); scaletta(c[24], (q[0], 'not minutes.', 120, 310, 124), (q[2], 'memories.', 110, 450, 170, ORA))
q = w(24); cartello(c[24], c[25], BLU); scaletta(c[25], (q[1], 'it works on', 110, 740, 130), (q[4], 'children, too.', 110, 885, 128, ORA)); scaletta(c[25], (c[24] + 1, 'classroom experiments, ages 7 to 12', 110, 1090, 44, PAP), fo='s')
z0 = inizio(25) - .15; libreria(c[25], c[30], 'lib.mp4', c[25] - z0); q = w(30); m = c[32] - .3
giri_di_campo(c[30], c[32]); scaletta(c[32], (q[0], 'what do they', 110, 240, 110), (q[3], 'remember?', 110, 360, 110)); scaletta(c[32], (inizio(31), 'the laps.', 540, 980, 170, ORA), an='c')
libreria(c[32], c[35], 'lib.mp4', c[32] - z0)
q = w(35); cartello(c[35], c[36]); scaletta(c[36], (q[0], 'same session.', 110, 750, 126), (q[2], 'better ending.', 110, 900, 126, NERO))
q = w(36); gol = q[-1] + .15 - c[36]; partitella(c[36], c[37], max(2.2, gol)); scaletta(c[37], (q[0] + .25, 'every youth session', 110, 225, 88), (q[5], 'must end', 110, 325, 120), (q[7], 'with a game.', 110, 455, 124, ORA))
q = w(37); quadro(c[37], c[38], 'game', 457.6, (170, 20, 940, 610), z=.12); scaletta(c[38], (q[1], 'if you run a club', 110, 300, 92), (q[6], "don't just plan", 110, 410, 104), (q[9], 'the season', 110, 525, 104, ORA))
q = w(38)
@scena(c[38], FIN)
def _(u, k): f = grade(nitido(crop(vid('game', 479 + u*.75), 640, 282, 318, z=1 + .04*u)), k, sat=.8); r = FIN - c[38] - u; return f if r > .5 else (f * (r/.5)).astype(np.uint8)
scaletta(FIN - .3, (q[0], 'plan how', 120, 320, 150), (q[2], 'it ends.', 240, 470, 190, ORA)); finale(FIN, DUR)
numero(c[5], c[6], 1, 50, 1.2, 110, 215, 300); scaletta(c[6], (c[5] + .1, 'shots', 520, 390, 110))
numero(c[6], c[7], 0, 60, .95, 540, 185, 440, an='c'); numero(c[13], c[14], 0, 60, 1.55, 540, 260, 430, WHT, an='c')

avvia(DUR, suoni=dict(
    accordi=[(0, c[2], 'cupo'), (c[2], c[5], 'cupo'), (c[5], c[10], 'caldo'), (c[11], c[17], 'cupo'), (c[17], c[21], 'teso'), (c[21], c[24], 'aperto'), (c[24], c[32], 'teso'), (c[32], c[36], 'aperto'), (c[36], DUR, 'caldo')],
    battito=[(c[2], c[8]), (c[25], c[30])], colpi=[0, c[1], c[4], c[6], w(8)[4] - .1, c[12], c[18], c[21], c[36] + gol, c[38], FIN], tic=[(c[13] + .05, c[14])], folla=[(w(8)[4], c[10]), (c[36] + gol, c[37])],
    note=[(c[21], 9), (c[36], 9)], muto=[(c[10], c[11])]))
