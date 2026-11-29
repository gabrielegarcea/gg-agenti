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

echo
if [ "$FALLITI" -eq 0 ]; then
  echo "COLLAUDO OK"
else
  echo "COLLAUDO FALLITO: $FALLITI passi"
  exit 1
fi
