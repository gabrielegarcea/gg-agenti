#!/usr/bin/env bash
# GG on Sport — collaudo della catena di produzione sugli esempi di test/.
#
# Lo lancia il workflow .github/workflows/collaudo.yml a ogni push su main: se esce con 0,
# il ramo "stabile" (quello che clonano le attivita' pianificate) passa al commit nuovo.
# Si lancia anche a mano:  bash test/collaudo.sh
#
# Lavora in una HOME temporanea, con lo stesso schema delle attivita' pianificate:
# ~/gg-agenti (il repository), ~/gg (caroselli), ~/ggm (reel). Non tocca la HOME vera.
# Servono: python3 con numpy/scipy/Pillow, node con playwright (NODE_PATH) e Chromium,
# ffmpeg. Per i loghi che non sono nell'archivio, logo.py clona archivi pubblici da GitHub.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
T="$REPO/test"
export HOME="$(mktemp -d)"
ln -s "$REPO" "$HOME/gg-agenti"
FALLITI=0

passo() { echo; echo "=== $*"; }
ko() { echo "FALLITO: $*"; FALLITI=$((FALLITI + 1)); }

# Esegue un comando, mostra l'uscita e fallisce se esce con errore
# o se stampa una riga che comincia con ERRORE o contiene ATTENZIONE (render.js e costruisci.py).
esegui() {
  local out rc=0
  out="$("$@" 2>&1)" || rc=$?
  echo "$out"
  if [ "$rc" -ne 0 ]; then ko "$* (codice $rc)"; return 0; fi
  if echo "$out" | grep -qE '^ERRORE|ATTENZIONE: testo troppo lungo'; then ko "$* (vedi le righe sopra)"; fi
}

passo "test_controllo.py"
esegui python3 "$REPO/strumenti/test_controllo.py"

# ------------------------------------------------------------------ caroselli
passo "prepara.py caroselli"
esegui python3 "$REPO/strumenti/prepara.py" caroselli
cp "$T"/caroselli/voce*.json "$T"/caroselli/caption*.txt "$T"/caroselli/numeri.txt "$HOME/gg/"
cd "$HOME/gg"
N=$(ls voce*.json | wc -l)

for i in $(seq 1 "$N"); do
  passo "costruisci.py voce$i.json"
  esegui python3 costruisci.py "voce$i.json" "n$i.json" --loghi
done

passo "controllo.py caroselli + caption + --numeri"
esegui python3 controllo.py $(for i in $(seq 1 "$N"); do echo "n$i.json"; done) \
  $(for i in $(seq 1 "$N"); do echo "caption$i.txt"; done) --numeri numeri.txt

for i in $(seq 1 "$N"); do
  passo "render.js n$i.json"
  esegui node render.js "n$i.json" "out$i"
  slide=$(python3 -c "import json;print(len(json.load(open('n$i.json'))['slides']))" 2>/dev/null || echo 0)
  png=$(ls "out$i"/*.png 2>/dev/null | wc -l)
  [ "$slide" -gt 0 ] && [ "$png" -eq "$slide" ] || ko "render n$i: $png PNG per $slide slide"
done

passo "grafici.py: una slide per ogni tipo di grafico e schema"
esegui python3 "$T/grafici.py"

# ------------------------------------------------------------------ reel
passo "prepara.py reel"
esegui python3 "$REPO/strumenti/prepara.py" reel
# Il reel.json e' quello vero (Drive, reel-28.11.json): punta a ../../gg/foto/ come in produzione.
# Logo FIFA dall'archivio; al posto della foto d'archivio (Drive, non pubblica) un riquadro neutro.
mkdir -p "$HOME/gg/foto"
cp "$REPO/loghi/leghe/fifa-uefa-e-mondiali/FIFA_logo.png" "$HOME/gg/foto/fifa_logo.png"
python3 -c "
from PIL import Image, ImageDraw
im = Image.new('RGB', (1200, 800), (200, 196, 186))
ImageDraw.Draw(im).rectangle([80, 80, 1120, 720], outline=(11, 31, 58), width=12)
im.save('$HOME/gg/foto/home_of_fifa.jpg')"
cp "$T/reel/reel.json" "$HOME/ggm/lavoro/reel.json"
cd "$HOME/ggm"

passo "controllo.py reel.json"
esegui python3 controllo.py lavoro/reel.json
passo "voce_guida.py + timing.py"
esegui python3 voce_guida.py lavoro/reel.json lavoro/voce-guida.wav
esegui python3 timing.py lavoro/reel.json lavoro/timeline.json
passo "controllo.py --timeline"
esegui python3 controllo.py lavoro/reel.json --timeline lavoro/timeline.json
passo "render.js reel"
esegui node render.js lavoro/reel.json lavoro/timeline.json lavoro/reel.mp4
if [ -s lavoro/reel.mp4 ]; then
  info=$(ffprobe -v error -show_entries stream=codec_type,width,height:format=duration -of compact lavoro/reel.mp4)
  echo "$info"
  echo "$info" | grep -q 'width=1080|height=1920' || ko "reel.mp4 non e' 1080x1920"
  echo "$info" | grep -q 'codec_type=audio' || ko "reel.mp4 senza audio"
  dur=$(echo "$info" | sed -n 's/.*duration=\([0-9.]*\).*/\1/p')
  python3 -c "import sys; sys.exit(0 if float('${dur:-0}') > 30 else 1)" || ko "reel.mp4 troppo corto (${dur:-?} s)"
else
  ko "reel.mp4 non creato"
fi

passo "pacchetto.py + coda.py (montaggio su GitHub)"
cp lavoro/voce-guida.wav lavoro/voce-prova.wav
python3 -c "import json;p='lavoro/reel.json';d=json.load(open(p));d['audio']='voce-prova.wav';json.dump(d,open(p,'w'))"
esegui python3 -I "$REPO/strumenti/reel/pacchetto.py" crea "$HOME/ggm/lavoro/reel.json" "$HOME/pacchetto.zip"
mkdir -p "$HOME/estratto"
esegui python3 -I "$REPO/strumenti/reel/pacchetto.py" estrai "$HOME/pacchetto.zip" "$HOME/estratto"
for f in ggm/lavoro/reel.json ggm/lavoro/voce-prova.wav gg/foto/home_of_fifa.jpg gg/foto/fifa_logo.png; do
  [ -s "$HOME/estratto/$f" ] || ko "pacchetto: manca $f"
done
printf 'data,tentativo,pacchetto,tipo\n2026-12-01,1,1AbCdEfGhIjKlMnOpQrStUvWxYz012345,produzione\n2026-12-01,2,id non valido,prova\n' > "$HOME/coda.csv"
echo "reel-2026-12-01-t0" > "$HOME/release.txt"
out=$(python3 -I "$REPO/strumenti/reel/coda.py" "$HOME/coda.csv" "$HOME/release.txt" 2026-11-30 2>&1); echo "$out"
echo "$out" | grep -q 'da montare: reel-2026-12-01-t1 (produzione)' || ko "coda.py non sceglie la riga giusta"
echo "reel-2026-12-01-t1" >> "$HOME/release.txt"
out=$(python3 -I "$REPO/strumenti/reel/coda.py" "$HOME/coda.csv" "$HOME/release.txt" 2026-11-30 2>&1); echo "$out"
echo "$out" | grep -q 'niente da montare' || ko "coda.py rimonta una riga gia' fatta o accetta un ID non valido"

passo "drive.py (lettura da Drive con l'account di servizio, senza rete)"
esegui python3 -I "$REPO/strumenti/reel/drive.py" --prova

echo
if [ "$FALLITI" -eq 0 ]; then
  echo "COLLAUDO OK"
else
  echo "COLLAUDO FALLITO: $FALLITI passi"
  exit 1
fi
