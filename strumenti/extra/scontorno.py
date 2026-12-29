#!/usr/bin/env python3
"""Scontorna una persona da una foto con sfondo scuro o uniforme (GrabCut, niente modelli da scaricare).
python3 scontorno.py foto.jpg uscita.png x y larghezza altezza    il rettangolo che contiene la persona
Esce un PNG alto 1400 con trasparenza e uscita_controllo.jpg su fondo blu: si GUARDA SEMPRE.
Se mancano capelli, orecchie o mani la foto si usa intera (motore.fotografia): una persona non si altera mai."""
import sys, cv2, numpy as np
a = sys.argv[1:]
if len(a) < 6: sys.exit(__doc__)
im = cv2.imread(a[0]); m = np.zeros(im.shape[:2], np.uint8)
cv2.grabCut(im, m, tuple(map(int, a[2:6])), np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_RECT)
A = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(A)
if n < 2: sys.exit('ERRORE: nessuna persona trovata nel rettangolo')
A = np.where(l == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
A = cv2.GaussianBlur(cv2.erode(cv2.morphologyEx(A, cv2.MORPH_CLOSE, np.ones((7, 7))), np.ones((2, 2))), (0, 0), 1.2); s = 1400 / im.shape[0]
g = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); A = cv2.resize(A, g.shape[1::-1], interpolation=cv2.INTER_CUBIC); cv2.imwrite(a[1], np.dstack([g, A]))
al = A[..., None] / 255.; cv2.imwrite(a[1].rsplit('.', 1)[0] + '_controllo.jpg', cv2.resize((g * al + np.array([160, 60, 30]) * (1 - al)).astype(np.uint8), None, fx=.5, fy=.5)); print(a[1])
