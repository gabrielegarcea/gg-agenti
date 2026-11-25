# Cronologia delle decisioni (gli agenti NON leggono questo file)

- **25 nov 2026** — Tutte le regole tornano nei file del repository. Erano ferme dal 20 nov: le decisioni del 23-25 nov stavano solo nei prompt delle attività pianificate o in file mai caricati.
  - `ricerca.md`: orari 7:10 / 7:20 / 7:35 e "salva subito" (ex punto 10 del prompt); finestra di 7 giorni per i caroselli, scala dei 3 caroselli, limiti e regola di ferro dei sotto-agenti, riempimento della Scorta (ex punto 11); se non c'è nessun `pronto`, la Ricerca verifica una riga `da approvare`/`da preparare` e la mette `pronto` (decisione del 25 nov, prevale sul "non scrivi mai pronto" del 24 nov).
  - `caroselli.md`: quanti sono (2 solo se gli appunti lo spiegano), data calcolata con Bash, `verifica in corso`, divieto di today/yesterday nei caroselli `[7 gg]`.
  - `reel.md`: voce sintetica Piper nel primo tempo e render con "vai" (ex punti 4 e 10 del prompt); il reel si guarda, non si legge: uno schema per capitolo, testo solo per numeri ed etichette, niente reel senza numeri, `term` sempre presente.
  - `REGOLE.md`: 36 ore per il reel, 7 giorni per i caroselli.
  - I prompt delle attività pianificate ridotti a: clona, leggi, sicurezza, ID.
- **25 nov 2026 (pomeriggio)** — Bug: la Ricerca "aggiornava" gli appunti con `update_file`, che su Drive cambia solo nome e proprietà. Dal 23 nov gli appunti restavano alla bozza con `verifica in corso`. Ora la Ricerca crea un file nuovo con gli appunti verificati e rinomina la bozza `bozza-appunti-<data>.md`; Caroselli e Reel prendono il file più recente che non inizia con `bozza-`.
- **25 nov 2026 (sera)** — Passaggio di consegne sicuro e Log delle esecuzioni (GG).
  - `ricerca.md`: la prima riga del file definitivo è `STATO: PRONTO – AAAA-MM-GG` oppure `STATO: INCOMPLETO – AAAA-MM-GG – <cosa manca>`; la bozza nasce già come `bozza-appunti-<data>.md` (tolta la rinomina); tolto `nessuna notizia: il Reel sceglie`.
  - `caroselli.md` / `reel.md`: primo passo la riga STATO; se manca, 10 minuti di attesa e una rilettura; poi ripiego. Caroselli: Scorta `pronto` per i caroselli mancanti, fino a 3, riga `📦 Scorta` nel messaggio. Reel: si ferma solo se manca il reel (o appunti mancanti / di un altro giorno). Tolte le "ricerche da soli" e l'attesa su `verifica in corso`.
  - `comuni.md`: sezione "Il Log" (scheda `Log` dell'archivio: Data, Agente, Ora fine, Esito OK/PARZIALE/FERMO, Nota), ultima chiamata di ogni attività pianificata; Caroselli può segnare `usato` nella Scorta.
  - `full-time.md`, `analista.md`: riga del Log; l'Analista conta le 22 esecuzioni attese della settimana (OK / PARZIALE / FERMO / mancanti).
