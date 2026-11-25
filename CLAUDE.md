# Per chi modifica il workflow di GG on Sport

Questo file lo legge Claude quando lavora in una sessione collegata a questo repository. Gli agenti delle attività pianificate NON lo seguono: loro leggono `agenti/comuni.md` e il proprio file.

## Dove stanno le regole
- **Unica fonte:** i file di `agenti/`, `REGOLE.md` e `strumenti/` di QUESTO repository. Le attività pianificate fanno `git clone` ogni mattina e leggono solo quello.
- **I prompt delle attività pianificate** (GG – Ricerca, Caroselli, Reel, Full Time, Analista) contengono solo: clona, leggi `comuni.md` + il tuo file, sicurezza, ID. **Mai una regola di lavoro nei prompt.** Se GG chiede un cambiamento, va nei file qui.
- Una modifica che resta in chat, in un allegato o in un prompt **non esiste**: domani l'agente non la vede.

## Come si fa una modifica (sempre così)
1. **Si riscrive, non si rattoppa.** La regola nuova sostituisce quella vecchia nel punto giusto del file. Se contraddice qualcosa altrove (altri file, `REGOLE.md`, `comuni.md`), si corregge anche lì. Mai "il punto X ha la precedenza su...".
2. **Niente storia nelle istruzioni.** Il "perché" e le date servono solo se cambiano il comportamento dell'agente. La cronologia delle decisioni va in fondo a `CHANGELOG.md`, che gli agenti non leggono.
3. **Commit e push su `main`** nella stessa sessione.
4. **Verifica con un clone pulito**, come alle 6:45: `git clone --depth 1 https://github.com/gabrielegarcea/gg-agenti /tmp/verifica && grep -n "<frase nuova>" /tmp/verifica/agenti/<file>.md`. Solo allora si dice a GG "fatto".
5. Se il push non riesce, lo si dice a GG subito, in una riga, con l'errore esatto e la cosa da fare. Non si lavora un'ora per poi consegnare file da caricare a mano.
