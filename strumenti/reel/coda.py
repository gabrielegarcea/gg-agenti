#!/usr/bin/env python3
"""coda.py - sceglie il reel da montare dalla "Coda reel" (workflow monta-reel.yml).

Uso:  python3 -I coda.py coda.csv release.txt [AAAA-MM-GG di oggi]

coda.csv     il foglio "GG on Sport – Coda reel" esportato in CSV: data, tentativo, pacchetto, tipo
release.txt  i tag delle release gia' esistenti, uno per riga

Una riga e' da montare se il suo tag (reel-AAAA-MM-GG-tN per "produzione", prova-AAAA-MM-GG-tN
per "prova") non ha ancora una release e la data non e' piu' vecchia di 2 giorni.
Stampa la maschera per l'ID del pacchetto (cosi' non finisce nei log pubblici) e scrive
tag, id e tipo in $GITHUB_OUTPUT (o a schermo, senza ID, se la variabile non c'e').
Le righe con valori non validi si saltano: i valori finiscono in comandi della shell.
"""
import csv, datetime, os, re, sys

DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID = re.compile(r"^[A-Za-z0-9_-]{20,100}$")
TIPI = {"produzione": "reel", "prova": "prova"}

coda, release = sys.argv[1], sys.argv[2]
oggi = datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.date.today()
fatti = {r.strip() for r in open(release, encoding="utf-8") if r.strip()}

scelta = None
with open(coda, encoding="utf-8", newline="") as f:
    for n, riga in enumerate(csv.reader(f), 1):
        if n == 1 or not any(c.strip() for c in riga):
            continue
        riga = [c.strip() for c in riga] + [""] * 4
        data, tent, pac, tipo = riga[:4]
        if re.fullmatch(r"\d{5}", data):   # Sheets ha trasformato "AAAA-MM-GG" in un numero di serie (giorni dal 30/12/1899)
            data = (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(data))).isoformat()
        if not (DATA.match(data) and tent.isdigit() and 1 <= int(tent) <= 9 and ID.match(pac) and tipo in TIPI):
            print("riga %d saltata: valori non validi" % n, file=sys.stderr)
            continue
        try:
            giorno = datetime.date.fromisoformat(data)
        except ValueError:
            print("riga %d saltata: data non valida" % n, file=sys.stderr)
            continue
        if giorno < oggi - datetime.timedelta(days=2):
            continue
        tag = "%s-%s-t%s" % (TIPI[tipo], data, tent)
        if tag in fatti:
            continue
        scelta = (tag, pac, tipo)
        break

if not scelta:
    print("niente da montare")
    sys.exit(0)

tag, pac, tipo = scelta
print("::add-mask::" + pac)
out = os.environ.get("GITHUB_OUTPUT")
if out:
    with open(out, "a", encoding="utf-8") as f:
        f.write("tag=%s\nid=%s\ntipo=%s\n" % (tag, pac, tipo))
print("da montare: %s (%s)" % (tag, tipo))
