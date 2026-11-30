# test/ — esempi per il collaudo

Contenuti veri e già verificati che il workflow `.github/workflows/collaudo.yml` fa passare per tutta la catena a ogni push su `main`. Se passano, il ramo `stabile` (quello che clonano le attività pianificate) si sposta sul commit nuovo; se no, resta dov'era.

Si lancia anche a mano, da qualsiasi cartella: `bash test/collaudo.sh` (circa 2-3 minuti, quasi tutto è il render del reel). Lavora in una HOME temporanea con lo stesso schema delle attività (`~/gg-agenti`, `~/gg`, `~/ggm`).

## Cosa c'è
- `caroselli/` — 2 caroselli dagli appunti del 28.11.2026, nel formato che scrivono gli agenti:
  - `voce1.json` + `caption1.txt` — Ajax e ABN AMRO (`[7 gg]`, `timeline`, **Your call**: voce `aperta`)
  - `voce2.json` + `caption2.txt` — City Football Group e Girona (Scorta n. 11, `donut` + `timeline`, **My take** con `Art. 2`)
  - `numeri.txt` — le righe "Numeri per il grafico" e i fatti verificati, copiati dagli appunti come fanno i Caroselli
- `reel/reel.json` — il reel vero del 28.11.2026 (FIFA e l'attacco informatico, Explainer, `Your call.`), copiato da `reel-28.11.json` su Drive senza modifiche. Il logo FIFA viene dall'archivio; la foto della sede FIFA (archivio Drive, non pubblico) è sostituita da un riquadro neutro creato dallo script.
- `grafici/esempi.json` — un esempio per **ogni** tipo di grafico e schema di `costruisci.py` (13: compare, bars, line, donut, h2h, timeline, split, dots, stat, flow, versus, facts, roster), con numeri dagli appunti del 28.11. Non sono contenuti da pubblicare: servono a far passare ogni tipo per `costruisci.py` e `render.js`.
- `grafici.py` — controlla che i tipi di `costruisci.py` (`TIPI_GRAFICO` + `TIPI_SCHEMA`) coincidano con le chiavi di `esempi.json`, poi monta ogni esempio come grafico del carosello `voce1.json`, lo costruisce, controlla che ci sia la slide di quel tipo e la renderizza.
- `collaudo.sh` — i passi, nell'ordine degli agenti:
  1. `strumenti/test_controllo.py`
  2. caroselli: `prepara.py caroselli` → `costruisci.py voceN.json nN.json --loghi` → `controllo.py` sui JSON e sulle caption con `--numeri numeri.txt` → `render.js` (un PNG per slide) → `grafici.py` (una slide per ogni tipo)
  3. reel: `prepara.py reel` → `controllo.py reel.json` → `voce_guida.py` + `timing.py` → `controllo.py --timeline` → `render.js` (MP4 1080x1920 con audio, più di 30 secondi)
  4. montaggio su GitHub: `reel/pacchetto.py crea` e `estrai` sul reel di prova (tutti i file tornano al loro posto), `reel/coda.py` su una coda finta (sceglie la riga giusta, salta un ID non valido e una riga già montata)

Un passo fallisce se esce con errore, se stampa una riga `ERRORE` o se `render.js` dice `ATTENZIONE: testo troppo lungo`.

## Quando si aggiornano
- **Un tipo di grafico o schema nuovo** in `costruisci.py` vuole il suo esempio in `grafici/esempi.json` nello stesso commit, altrimenti il collaudo è rosso.
- Se cambia il formato della voce, del reel.json o una regola di `controllo.py` che questi esempi non rispettano più, si aggiornano gli esempi **nello stesso commit**, con contenuti veri dagli appunti (mai numeri inventati: `numeri.txt` viene dagli appunti).
- Un collaudo rosso su `main` vuol dire che gli agenti domattina lavorano sull'ultima versione verde: si corregge subito e si ripusha.
