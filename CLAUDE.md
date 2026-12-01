# Per chi modifica il workflow di GG on Sport

Questo file lo legge Claude quando lavora in una sessione collegata a questo repository. Gli agenti delle attività pianificate NON lo seguono: loro leggono `agenti/comuni.md` e il proprio file.

## Dove stanno le regole
- **Unica fonte:** i file di `agenti/`, `REGOLE.md` e `strumenti/` di QUESTO repository. Le attività pianificate fanno `git clone --depth 1 --branch stabile` ogni mattina e leggono solo quello.
- **Il ramo `stabile`** è l'ultimo commit di `main` che ha passato il collaudo: il workflow `.github/workflows/collaudo.yml` a ogni push su `main` fa girare `test/collaudo.sh` sugli esempi di `test/` e, solo se è verde, sposta `stabile` su quel commit. Su `stabile` non si fa mai push a mano.
- **I prompt delle attività pianificate** (GG – Ricerca, Caroselli, Reel, Full Time, Analista) contengono solo: clona, leggi `comuni.md` + il tuo file, sicurezza, ID. **Mai una regola di lavoro nei prompt.** Se GG chiede un cambiamento, va nei file qui.
- Una modifica che resta in chat, in un allegato o in un prompt **non esiste**: domani l'agente non la vede.
- **I workflow con `schedule:` (`notizie.yml`, `monta-reel.yml`) non si toccano dalla sessione.** GitHub fa partire i giri programmati a nome di chi ha modificato per ultimo la riga `cron`; i commit della sessione risultano dell'utente `claude`, che non è collaboratore del repository, e con lui i giri programmati non partono (30 nov 2026: zero giri finché GG non ha modificato lui le righe dal sito). Qualunque modifica a quei file la fa GG dal sito di GitHub, con le istruzioni esatte date dalla sessione.

## Come si fa una modifica (sempre così)
1. **Si riscrive, non si rattoppa.** La regola nuova sostituisce quella vecchia nel punto giusto del file. Se contraddice qualcosa altrove (altri file, `REGOLE.md`, `comuni.md`), si corregge anche lì. Mai "il punto X ha la precedenza su...".
2. **Niente storia nelle istruzioni.** Il "perché" e le date servono solo se cambiano il comportamento dell'agente. La cronologia delle decisioni va in fondo a `CHANGELOG.md`, che gli agenti non leggono.
3. **Prima del push, se hai toccato `strumenti/`:** `bash test/collaudo.sh` (2-3 minuti). Se cambi un formato o una regola che gli esempi di `test/` non rispettano più, aggiorna gli esempi nello stesso commit, con contenuti veri dagli appunti (`test/README.md`).
4. **Commit e push su `main`** nella stessa sessione.
5. **Aspetta il collaudo su GitHub** (3-5 minuti): `curl -s "https://api.github.com/repos/gabrielegarcea/gg-agenti/actions/runs?branch=main&per_page=1" | grep -E '"(head_sha|status|conclusion)"'` deve dire lo SHA del tuo commit, `completed` e `success`; poi `git ls-remote https://github.com/gabrielegarcea/gg-agenti refs/heads/stabile` deve dare lo stesso SHA. Se è `failure`, `stabile` non si è mosso: domattina gli agenti lavorano sulla versione di prima, senza la tua modifica. Correggi e ripusha subito, o dillo a GG.
6. **Verifica con un clone pulito di `stabile`**, come alle 6:45: `git clone --depth 1 --branch stabile https://github.com/gabrielegarcea/gg-agenti /tmp/verifica && grep -n "<frase nuova>" /tmp/verifica/agenti/<file>.md`. Solo allora si dice a GG "fatto".
7. Se il push non riesce, lo si dice a GG subito, in una riga, con l'errore esatto e la cosa da fare. Non si lavora un'ora per poi consegnare file da caricare a mano.
