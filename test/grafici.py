#!/usr/bin/env python3
"""GG on Sport - collaudo: una slide per ogni tipo di grafico e schema.

Lo lancia test/collaudo.sh dalla cartella ~/gg, dopo i caroselli di esempio (servono
voce1.json, costruisci.py, render.js e i loghi in foto/).

1. La lista dei tipi di costruisci.py (TIPI_GRAFICO + TIPI_SCHEMA) deve coincidere con le
   chiavi di test/grafici/esempi.json: un tipo nuovo senza esempio, o un tipo rotto nella
   lista (es. una virgola tolta: "compare" "bars" -> "comparebars"), fa fallire il collaudo.
2. Per ogni tipo monta l'esempio come "grafico" del carosello voce1.json, lo costruisce,
   controlla che nel JSON ci sia una slide di quel tipo e lo renderizza: un PNG per slide,
   nessun "ATTENZIONE: testo troppo lungo".
Esce con 1 se anche un solo tipo fallisce.
"""
import ast
import json
import os
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
ESEMPI = os.path.join(QUI, "grafici", "esempi.json")
COSTRUISCI = os.path.join(QUI, "..", "strumenti", "costruisci.py")


def tipi_di_costruisci():
    """Legge TIPI_GRAFICO e TIPI_SCHEMA dal sorgente, senza importarlo."""
    albero = ast.parse(open(COSTRUISCI, encoding="utf-8").read())
    tipi = {}
    for nodo in albero.body:
        if isinstance(nodo, ast.Assign) and len(nodo.targets) == 1:
            nome = getattr(nodo.targets[0], "id", None)
            if nome in ("TIPI_GRAFICO", "TIPI_SCHEMA"):
                tipi[nome] = list(ast.literal_eval(nodo.value))
    return tipi.get("TIPI_GRAFICO", []) + tipi.get("TIPI_SCHEMA", [])


def main():
    errori = []
    esempi = {k: v for k, v in json.load(open(ESEMPI, encoding="utf-8")).items()
              if not k.startswith("_")}
    tipi = tipi_di_costruisci()
    senza_esempio = [t for t in tipi if t not in esempi]
    senza_tipo = [t for t in esempi if t not in tipi]
    if senza_esempio:
        errori.append("tipi di costruisci.py senza esempio in test/grafici/esempi.json: %s"
                      % ", ".join(senza_esempio))
    if senza_tipo:
        errori.append("esempi senza tipo in costruisci.py (lista dei tipi rotta?): %s"
                      % ", ".join(senza_tipo))

    base = json.load(open("voce1.json", encoding="utf-8"))
    for tipo in sorted(esempi):
        voce = dict(base, grafico=esempi[tipo])
        v, n, out = "g_%s.json" % tipo, "gn_%s.json" % tipo, "gout_%s" % tipo
        json.dump(voce, open(v, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = subprocess.run([sys.executable, "costruisci.py", v, n], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(n):
            errori.append("%s: costruisci.py ha rifiutato la slide\n%s" % (tipo, (r.stdout + r.stderr).strip()))
            continue
        slides = json.load(open(n, encoding="utf-8")).get("slides", [])
        if not any(s.get("type") == tipo for s in slides):
            errori.append("%s: nel JSON costruito non c'e' una slide di tipo %s" % (tipo, tipo))
        r = subprocess.run(["node", "render.js", n, out], capture_output=True, text=True)
        uscita = (r.stdout + r.stderr).strip()
        png = len([f for f in os.listdir(out) if f.endswith(".png")]) if os.path.isdir(out) else 0
        if r.returncode != 0:
            errori.append("%s: render.js e' uscito con %d\n%s" % (tipo, r.returncode, uscita))
        elif "ATTENZIONE" in uscita:
            errori.append("%s: render.js segnala un problema\n%s" % (tipo, uscita))
        elif png != len(slides):
            errori.append("%s: %d PNG per %d slide" % (tipo, png, len(slides)))
        else:
            print("OK      %-9s %d slide, %d PNG" % (tipo, len(slides), png))

    for e in errori:
        print("ERRORE  " + e)
    print("%d tipi provati, %d ERRORE/I" % (len(esempi), len(errori)))
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
