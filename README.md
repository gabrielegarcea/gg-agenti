# gg-agenti

Istruzioni e strumenti degli agenti automatici di GG on Sport (@ggonsport).

- `REGOLE.md` — regole dei contenuti, valide per tutti
- `agenti/` — istruzioni di ogni agente:
  - `comuni.md` — le regole che leggono tutti gli agenti della giornata (linea, lingua, Codice GG, fact-check, loghi, foto)
  - `ricerca.md` — primo turno (6:45): trova e verifica le 4 notizie, scrive gli Appunti del giorno
  - `caroselli.md` — secondo turno (7:45): i 3 caroselli con caption e hook
  - `reel.md` — terzo turno (8:45): il reel di domani in due tempi: prima il testo, poi un solo render con la voce di GG
  - `full-time.md` — newsletter del sabato, più le due scorte riportate ad almeno 3 righe `pronto`
  - `analista.md` — report della domenica (prima del lancio: solo il conteggio delle esecuzioni)
  - `mini-tesi.md` — approfondimenti, in chat
  - `extra-time.md` — i video costruiti con clip e foto, in chat, uno alla volta (diversi dal reel del giorno)
- `strumenti/` — script per caroselli (`prepara.py reel|caroselli` prepara la cartella di lavoro senza installare niente e copia anche `costruisci.py` e `logo.py`; i font sono in `strumenti/fonts`, licenza OFL; lo schema del reel.json è in `strumenti/reel/SCHEMA.md`), loghi, tempi della voce e reel, più `controllo.py` (controllo automatico dei JSON prima del render; con `--timeline` misura i buchi sullo schermo del reel; test in `test_controllo.py`, si lanciano con `python3 strumenti/test_controllo.py`) e `reel/zone.py` (zone morte di Instagram disegnate sulle anteprime); `reel/pacchetto.py`, `reel/coda.py`, `reel/monta.sh` e il workflow `.github/workflows/monta-reel.yml` montano il reel su GitHub: l'agente carica un pacchetto su Drive e aggiunge una riga al foglio Coda reel, GitHub lo monta e pubblica una release `reel-AAAA-MM-GG-tN` con `esito.txt`, `zone.png` e `reel.mp4`
- `strumenti/extra/` — strumento degli Extra Time: `voce.py`, `motore.py`, `suono.py`, `libreria.py`, `fogli.py`, `scontorno.py` e un esempio completo in `esempi/kobe-60/` (senza clip né foto). Le attività pianificate non lo usano
- `loghi/` — archivio loghi
- `test/` — 2 caroselli e 1 reel veri, con `collaudo.sh` che li fa passare per tutta la catena (vedi `test/README.md`)

Gli agenti clonano il ramo **`stabile`** e lo usano in sola lettura. `stabile` lo aggiorna solo il workflow `.github/workflows/collaudo.yml`: a ogni push su `main` fa girare `test/collaudo.sh` e, se passa, porta `stabile` su quel commit. Un push che rompe qualcosa resta su `main` e non arriva agli agenti.

**Identità dei contenuti (18 nov 2026):** radici europee, sguardo internazionale. Calcio europeo al centro, poi il basket (europeo e NBA); la NFL solo per le storie di business enormi. Le regole sono in `REGOLE.md`, le quote per sport e area in `agenti/ricerca.md` (sezione 3).

**Memoria fra un giorno e l'altro:** nell'archivio ci sono cinque schede che restano, `Coda idee`, `Scorta`, `Scorta reel`, `Fonti web` e `Temi scoperti`. Le aggiorna la Ricerca; le due scorte le riempie Full Time il sabato. Chi scrive cosa è in `agenti/comuni.md`.

**La giornata è spezzata in tre turni** (10 nov 2026) perché una sessione unica ri-paga tutto il contesto accumulato a ogni chiamata: tre sessioni pulite che si passano un file di appunti su Drive consumano molto meno. Ogni turno legge `comuni.md` + il proprio file, non gli altri. Le ricerche e i controlli pesanti si fanno fare a dei sotto-agenti, così articoli e immagini non entrano nel contesto principale.
