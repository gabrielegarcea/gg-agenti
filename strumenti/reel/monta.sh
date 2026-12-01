#!/usr/bin/env bash
# GG on Sport — monta il reel da un pacchetto (render su GitHub Actions, workflow monta-reel.yml).
#
# Uso:  bash strumenti/reel/monta.sh pacchetto.zip cartella-uscita
#
# Fa quello che l'agente Reel faceva in locale al secondo tempo, in una HOME temporanea con lo
# stesso schema delle attivita' (~/gg-agenti, ~/gg, ~/ggm): prepara.py reel, estrae il pacchetto,
# align.py (parola per parola se ci sono librosa ed espeak-ng, altrimenti timing.py),
# controllo.py --timeline, anteprime + zone.py, render.js, controllo del file finale.
# In uscita: esito.txt sempre (prima riga OK oppure ERRORE <passo>), zone.png e reel.mp4 se ci arriva.
set -uo pipefail

REPO="$(cd "$(dirname "$0")/../.." && pwd)"
PAC="$(realpath "$1")"
mkdir -p "$2"; OUT="$(realpath "$2")"
LOG="$OUT/log.txt"; : > "$LOG"
export HOME="$(mktemp -d)"
ln -s "$REPO" "$HOME/gg-agenti"

fallito() {
  { echo "ERRORE $1"; echo; tail -n 30 "$LOG"; } > "$OUT/esito.txt"
  echo "ERRORE $1"; exit 1
}
passo() { echo; echo "=== $*" | tee -a "$LOG"; }

passo "prepara.py reel"
python3 "$REPO/strumenti/prepara.py" reel >> "$LOG" 2>&1
tail -n 1 "$LOG" | grep -q '^PRONTO' || fallito "prepara.py"

passo "estrai il pacchetto"
python3 -I "$REPO/strumenti/reel/pacchetto.py" estrai "$PAC" "$HOME" >> "$LOG" 2>&1 || fallito "pacchetto"
cd "$HOME/ggm"

passo "align.py (sottotitoli sulla voce)"
python3 align.py lavoro/reel.json lavoro/timeline.json >> "$LOG" 2>&1 || fallito "align.py"
if grep -q 'uso timing.py' "$LOG"; then SOTT="frase per frase (timing.py: librosa o espeak-ng mancanti)"
else SOTT="parola per parola (align.py)"; fi

passo "controllo.py --timeline"
python3 controllo.py lavoro/reel.json --timeline lavoro/timeline.json > lavoro/controllo.txt 2>&1; rc=$?
cat lavoro/controllo.txt >> "$LOG"
if [ "$rc" -ne 0 ] || grep -q '^ERRORE' lavoro/controllo.txt; then fallito "controllo.py --timeline"; fi

passo "anteprime e zone"
ISTANTI=$(python3 - <<'PY'
import json
s = json.load(open("lavoro/timeline.json"))["segments"]
t = []
for i, x in enumerate(s):
    ultimo = i + 1 == len(s) or s[i + 1]["kind"] != x["kind"] or s[i + 1].get("ci") != x.get("ci")
    if ultimo:   # fine della cover, di ogni capitolo e dell'outro: lo schermo piu' pieno
        fine = x["end"] - 0.25
        if i + 1 < len(s):   # render.js apre la transizione 0.8 s prima del capitolo dopo: l'anteprima va prima
            fine = min(fine, s[i + 1]["start"] - 0.9)
        t.append(max(x["start"] + 0.1, fine))
passi = [x for x in s if x["kind"] == "step"]
for k in (len(passi) // 4, len(passi) // 2, 3 * len(passi) // 4):   # 3 istanti a meta' frase per i sottotitoli
    if passi:
        x = passi[min(k, len(passi) - 1)]; t.append((x["start"] + x["end"]) / 2)
print(",".join("%.2f" % v for v in sorted(set(round(v, 2) for v in t))))
PY
) || fallito "istanti delle anteprime"
node render.js lavoro/reel.json lavoro/timeline.json lavoro/p --preview "$ISTANTI" >> "$LOG" 2>&1 || fallito "anteprime"
python3 zone.py $(ls lavoro/p_*.png | sort -t_ -k2 -g) --out "$OUT/zone.png" >> "$LOG" 2>&1 || fallito "zone.py"

passo "render.js"
node render.js lavoro/reel.json lavoro/timeline.json lavoro/reel.mp4 >> "$LOG" 2>&1 || fallito "render.js"
grep -q 'ATTENZIONE: testo troppo lungo' "$LOG" && fallito "render.js (testo troppo lungo)"
[ -s lavoro/reel.mp4 ] || fallito "render.js (reel.mp4 non creato)"

passo "controllo del video"
INFO=$(ffprobe -v error -show_entries stream=codec_type,width,height:format=duration -of compact lavoro/reel.mp4)
echo "$INFO" >> "$LOG"
echo "$INFO" | grep -q 'width=1080|height=1920' || fallito "video non 1080x1920"
echo "$INFO" | grep -q 'codec_type=audio' || fallito "video senza audio"
DUR=$(echo "$INFO" | sed -n 's/.*duration=\([0-9.]*\).*/\1/p')
cp lavoro/reel.mp4 "$OUT/reel.mp4"

AVVISI=$(grep -c '^AVVISO' lavoro/controllo.txt || true)
{
  echo "OK"
  echo "durata: ${DUR%.*} s"
  echo "sottotitoli: $SOTT"
  echo "controllo: 0 errori, $AVVISI avvisi"
  echo "anteprime in zone.png: $ISTANTI"
  grep '^AVVISO' lavoro/controllo.txt || true
} > "$OUT/esito.txt"
echo "OK (${DUR%.*} s, sottotitoli $SOTT)"
