# Caroselli — secondo turno della giornata (7:45)

Leggi prima `agenti/comuni.md`, poi questo file. Non leggere `ricerca.md` né `reel.md`.

Il tuo lavoro: dai 3 caroselli degli Appunti del giorno (o della Scorta, se mancano) ai PNG consegnati a GG, con caption e hook. Il reel non è tuo.

## 0. Prendi gli appunti e leggi la riga STATO (primo passo)
Calcola con Bash `TZ=Europe/Rome date +%d.%m.%Y` (giorno, mese, anno: il 23 novembre 2026 dà `23.11.2026`, è la data dei nomi dei file; nelle etichette come `usato GG.MM` si usano solo giorno e mese) e `TZ=Europe/Rome date +%F` (dà `2026-11-23`). Cerca su Drive con `search_files` il file `appunti-<GG.MM.AAAA>.md` nella cartella `{APPUNTI_DEL_GIORNO}` (mai i file che iniziano con `bozza-`: sono la copia di lavoro della Ricerca) e leggilo con `read_file_content`. La sua prima riga è la riga STATO.
- **`STATO: PRONTO – <data di oggi AAAA-MM-GG>`** → lavori sui 3 caroselli degli appunti.
- **La riga manca** (file non trovato, o prima riga che non inizia con `STATO:`) → aspetta 10 minuti con `sleep 600` (timeout di Bash 660000 ms, altrimenti il comando viene interrotto a 2 minuti) e rifai la ricerca e la lettura UNA volta sola. Se manca ancora, ripiego con tutti e 3 i caroselli mancanti.
- **Data diversa da oggi** → ripiego con tutti e 3 i caroselli mancanti.
- **`STATO: INCOMPLETO – <data di oggi> – <cosa manca>`** → lavori sui caroselli che ci sono negli appunti e fai il ripiego solo per quelli che la riga dà come mancanti (`manca carosello 3`, `mancano caroselli 2 e 3`). Se manca solo il reel, per te è una giornata normale.

**Non rifare le ricerche:** i fatti degli appunti sono già verificati con 2 fonti. Se ti serve un dato che non c'è (es. il numero di contesto per un grafico), fai cercare SOLO quel dato a un sotto-agente (`comuni.md`, sezione "Sotto-agenti") e sul suo referto applichi tu la regola delle 2 fonti.

## 0b. Il ripiego: la Scorta
I caroselli mancanti si prendono dalla scheda `Scorta` dell'archivio (`{ARCHIVIO}`), e da nient'altro.
1. Leggi `Scorta!A:H` con `get_values` e `Antiripetizione!A1:F80`.
2. Prendi, dall'alto, le righe con stato `pronto` (colonna G) che non ripetono un tema o un soggetto principale degli ultimi 14 giorni, una per ogni carosello mancante (fino a 3). Solo `pronto`: le righe `da approvare` e `da preparare` non sono verificate e non si usano.
3. Per ognuna leggi gli appunti completi nella colonna I (`get_values` su quella sola cella) e lavorala come un carosello degli appunti, senza rifare niente.
4. Dopo la consegna, nella colonna G di ogni riga usata scrivi `usato GG.MM` e nella H la data AAAA-MM-GG (`update_values`).
5. Nel messaggio a GG, sopra il blocco azioni, UNA riga: `📦 Scorta: <②③> dalla Scorta (appunti <mancanti | del GG.MM | INCOMPLETO – <cosa manca>>)`.
Se le righe `pronto` non bastano, consegni quelli che hai e la stessa riga dice quanti mancano. Se non ce n'è nessuna e non hai caroselli dagli appunti, ti fermi come dice `comuni.md` ("Quando uno strumento si rompe"), con il messaggio `⚠️ Caroselli: appunti <...> e nessun pronto in Scorta, oggi niente caroselli`.

**Non costruisci un carosello da solo:** niente ricerche di notizie nuove, niente ripescaggi dall'archivio, niente fatti a fonte unica, niente righe nuove nella Scorta. Nel blocco delle pubblicazioni metti solo i caroselli che esistono davvero, numerati ① ② ③ nell'ordine in cui escono.

## 1. Testo dei caroselli

**Prima di tutto prepara la cartella:** `python3 ~/gg-agenti/strumenti/prepara.py caroselli` (punto 4a: copia in `~/gg` anche `costruisci.py` e `logo.py`; fino al 19 nov 2026 `costruisci.py` copiato da solo si fermava con `ModuleNotFoundError: logo`).

**Non scrivi il JSON delle slide: scrivi una "voce" (GG, 16 nov 2026).** Per ogni notizia scrivi `~/gg/voceN.json` (N = 1, 2, 3) con il solo CONTENUTO — cosa e' successo, come funziona, il grafico, l'opinione, la domanda — e poi:

```
cd ~/gg && python3 costruisci.py voce1.json n1.json --loghi
```

Nei `soggetti` (e nei `"soggetto"` dentro schemi e grafici) scrivi il tipo di logo dopo una sbarra: `"Benfica|club"`, `"Liga Portugal|lega"`, `"DAZN|tv"`, `"Aperol|marchio"`. Per club e leghe mettilo sempre: senza, un nome di città può diventare il logo di un canale TV.

**L'opinione (GG, 19 nov 2026): solo da un articolo del Codice.** Se negli appunti c'è `Art. N`, la voce ha `"la_mia": {"titolo", "testo", "articolo": "Art. N"}`. Se c'è `nessun articolo → Your call`, la voce NON ha `la_mia` ma `"aperta"`: le due posizioni degli appunti in un `versus` (`a` e `b` con `name`, `label` tipo "says"/"argues", `text` max 20 parole, `soggetto`), che il motore mette al posto di "My take" con il tag "Your call". `costruisci.py` rifiuta una `la_mia` senza articolo.

Lo script costruisce le slide: ordine, tipi, `theme`, la `source` su ogni slide con dei fatti, i `logos` sulle slide giuste, la copertina (foto se c'e', loghi se no), la slide finale senza loghi. Scarica anche i loghi dei soggetti con `logo.py` e ti dice quali non ha trovato: quelli vanno nell'elenco "🏷️ Loghi mancanti" per GG.

Se dice ERRORE non ha scritto niente, e il messaggio dice cosa fare (`"My take: 41 parole, il massimo e' 35"`). Correggi la voce e rilancia. **Perche':** prima si scriveva il JSON intero — 36 campi per carosello invece di 12 — e meta' di quello che `controllo.py` segnalava erano errori meccanici su campi che adesso non scrivi piu'. Ogni giro di correzione ripaga tutto il contesto, ed e' li' che se ne andavano i token.

Il formato della voce e' documentato in cima a `strumenti/costruisci.py`. **Se una notizia vuole una forma che la voce non prevede, scrivi `nN.json` a mano** con lo schema qui sotto: lo script e' una scorciatoia, non una gabbia.

**PIÙ SCHEMI, MENO TESTO (decisione di GG, 19 nov 2026).** "I caroselli sono ancora troppo scritti e poco schematici: servono grafici, schemi, infografiche." Chi scorre Instagram non legge un paragrafo di 40 parole: guarda una figura e legge 3 righe. Quindi:
- **"What happened" è una lista di 2-4 punti** da max 12 parole (`successo` è una lista), mai un paragrafo.
- **"How it works" è SEMPRE uno schema `flow`**: il meccanismo in 2-4 passi numerati (`head` max 4 parole + `text` max 14). Se serve un secondo blocco, è un altro schema o un grafico (`facts`, `versus`, `split`...), non un paragrafo.
- **Almeno 3 slide visive** (grafici + schemi) per carosello, di solito 4: flow + grafico principale + 1-2 extra.
- **Al massimo UNA slide di solo paragrafo** (max 25 parole) oltre a "My take" (max 30). Tutto il resto o è a punti o è una figura.
- **Ogni volta che stai per scrivere un paragrafo, chiediti che figura è:** due posizioni opposte → `versus`; 2-4 numeri sparsi → `facts`; una lista di club/proprietari/soggetti → `roster`; una sequenza → `timeline` o `flow`; una cifra prima/dopo → `compare`. Il 19 nov "Both sides tell it differently" era un paragrafo e doveva essere un `versus`; "How it works, cont." di Porto (+0.15, +0.10, max 0.25, 0.75) erano quattro numeri in una frase e dovevano essere `facts`; "A Portuguese habit" (Porto 70, Benfica 65, Porto 2021 64.8) era un `bars` scritto a parole.
`costruisci.py` e `controllo.py` bloccano i caroselli che non rispettano queste regole.

LUNGHEZZA LIBERA: da 6 a 10 slide, decise dalla notizia. Una notizia piccola ne ha 6; una importante, con tanti dati, 8-10. Non tagliare mai informazioni utili per stare corto: trasformale in figure. Ordine:
1. **cover** — tag Money/Power/Culture, titolo max 10 parole con `*una parte evidenziata*`, sottotitolo max 18 parole. Niente grafici in copertina. **L'immagine della copertina (decisione di GG, 16 nov 2026):** se il soggetto della notizia è già nell'archivio foto di Drive, usa la foto (`image` e `focus`); **altrimenti metti `logos` con gli stemmi dei soggetti** (club, lega, federazione, broadcaster, azienda) e il motore costruisce la copertina con i loghi grandi. Il primo logo è il soggetto principale ed esce più grande, gli altri (massimo 3 in tutto) fanno da contesto. **La copertina non si chiede mai a GG**: in archivio ci sono 401 loghi, una copertina si fa sempre.
2. **text "What happened"** — 2-4 punti (`points`), solo fatti, con `source` e `logos` dei soggetti coinvolti.
3. **flow "How it works"** (SEMPRE) — è la LEZIONE del carosello: il meccanismo dietro la notizia in 2-4 passi numerati (come si vendono i diritti TV, cosa prevede la regola, come guadagna quel tipo di proprietario), con nomi, cifre e date precise. L'ultimo passo è evidenziato: è quello che spiega la notizia. Facoltativo un secondo blocco "How it works, cont." come schema o grafico.
4. **GRAFICO** — obbligatorio in ogni carosello (tipi e schema sotto).
5. **extra** — 1-2 slide in più, di preferenza figure: un secondo grafico, `versus` ("Both sides", "Who wins, who loses"), `facts` (i numeri chiave), `roster` (i club coinvolti, i precedenti), `timeline` ("What happens next"). Se proprio serve testo: `punti` (tema "paper"); un solo paragrafo ammesso.
6. **text tag "My take"** (penultima) — l'opinione di GG da un articolo del Codice: tesi chiara in prima persona, titolo forte, max 30 parole. **Oppure "Your call"** (versus con le due posizioni) se nessun articolo copre il tema.
7. **end** (ultima) — solo una domanda per i commenti, collegata all'opinione.

`date` = giorno e mese di oggi, formato GG.MM (es. 29.10).

### Tipi di grafico
- `compare`: prima/dopo, oggi/obiettivo, A contro B (2 numeri)
- `bars`: 3-6 voci confrontabili
- `line`: andamento nel tempo (3-6 anni o stagioni)
- `donut`: una quota o percentuale sul totale
- `h2h`: testa a testa, due soggetti a specchio su 2-4 voci
- `timeline`: 3-5 date e tappe in fila
- `split`: barra di ripartizione al 100% in 2-5 fette
- `dots`: griglia di pallini, alcuni colorati (max 100)
- `stat`: un solo numero gigante (ultima scelta)

### Schemi (v6, 19 nov 2026): non contano come "grafico principale", ma sostituiscono i paragrafi
- `flow`: i passi di un meccanismo, numerati e collegati (OBBLIGATORIO in "How it works")
- `versus`: due posizioni o due soggetti a confronto, con logo e 1 frase ciascuno
- `facts`: 2-4 numeri chiave in griglia, ognuno con la sua etichetta
- `roster`: 2-6 soggetti con logo, nome e una nota (club coinvolti, proprietà di un gruppo, precedenti)

REGOLE: i 3 caroselli del giorno usano 3 TIPI DIVERSI, possibilmente non la stessa combinazione del giorno prima. Scegli il tipo che racconta meglio il dato (tempo → line; parte di un tutto → donut o split; due soggetti → h2h; più soggetti → bars; prima/dopo → compare; sequenza → timeline; quanti su quanti → dots). STESSO LIVELLO (GG, 10 nov 2026): nello stesso grafico solo entità dello stesso livello (es. le 6 confederazioni, oppure le sotto-unioni di una sola, mai UEFA accanto ai Caraibi), con l'unità scritta nel titolo o nella frase di lettura.

### Schema delle slide
E' quello che `costruisci.py` produce. Serve per leggerlo e per i casi scritti a mano.
```json
{"rubrica":"Explained","date":"29.10","slides":[
 {"type":"cover","tag":"Money","title":"...","sub":"...","image":"foto/1.jpg","focus":"center"},
 {"type":"text","title":"What happened","points":["...","...","..."],"source":"Outlet, outlet (dd/mm/yyyy)","logos":["foto/logo_x.png"]},
 {"type":"flow","title":"How it works","steps":[{"head":"Fans lend money","text":"Minimum ticket €2,500, sold to savers not banks","logo":"foto/a.png"},{"head":"The coupon moves","text":"..."}],"source":"..."},
 {"type":"versus","title":"Both sides","a":{"name":"Real Madrid","label":"says","text":"...","logo":"foto/a.png"},"b":{"name":"LaLiga","label":"says","text":"..."},"source":"..."},
 {"type":"facts","title":"...","items":[{"value":"+0.15","label":"points per Champions League phase"},{"value":"0.75","label":"maximum rise in total"}],"highlight":0,"source":"..."},
 {"type":"roster","title":"...","items":[{"name":"Southampton","note":"England, Championship","logo":"foto/a.png"}],"highlight":0,"source":"..."},
 {"type":"compare","title":"The *doubling*","a":{"label":"Today","value":250,"display":"€250m"},"b":{"label":"Target","value":500,"display":"€500m"},"body":"frase di lettura (max 20 parole)","source":"..."},
 {"type":"bars","title":"...","items":[{"label":"Item A","value":20,"display":"20","logo":"foto/a.png"},{"label":"Item B","value":14,"display":"14"}],"highlight":1,"body":"...","source":"..."},
 {"type":"line","title":"...","points":[{"label":"2019","value":1.2,"display":"1.2bn"},{"label":"2025","value":3.9,"display":"3.9bn"}],"highlight":1,"body":"...","source":"..."},
 {"type":"donut","title":"...","value":62,"display":"62%","label":"of revenue comes from *TV rights*","body":"...","source":"..."},
 {"type":"h2h","title":"...","a":{"name":"Lakers"},"b":{"name":"Warriors"},"rows":[{"label":"Value","a":7.1,"b":8.8,"da":"7.1bn","db":"8.8bn"}],"body":"...","source":"..."},
 {"type":"timeline","title":"...","events":[{"date":"2018","text":"..."},{"date":"Oct 2026","text":"..."}],"highlight":1,"source":"..."},
 {"type":"split","title":"...","parts":[{"label":"TV rights","value":45,"display":"45%"},{"label":"Sponsors","value":30,"display":"30%"},{"label":"Other","value":25,"display":"25%"}],"highlight":0,"body":"...","source":"..."},
 {"type":"dots","title":"...","n":20,"hi":7,"cols":5,"display":"7 of 20","label":"clubs with *US owners*","body":"...","source":"..."},
 {"type":"stat","stat":"+54%","body":"...","source":"..."},
 {"type":"text","theme":"paper","title":"...","points":["...","..."]},
 {"type":"text","tag":"My take","title":"...","body":"..."},
 {"type":"end","title":"Final *question?*","body":"..."}]}
```
`value` è un numero (stessa unità per tutte le voci: le lunghezze sono proporzionali), `display` (o `da`/`db` nell'h2h) è il testo mostrato, max 9 caratteri. Nel `compare` la colonna b è evidenziata; nell'`h2h` il lato b è arancione. In `bars` e `split` `highlight` è l'indice (da 0) della voce evidenziata; le fette dello `split` sommano il totale. Nel `line` i punti sono in ordine di tempo. Nella `timeline` `text` max 10 parole. Nel `donut` `value` è la percentuale 0-100. Nei `dots` `n` è il totale, `hi` quanti colorati. Etichette max 5 parole, `label` max 8. Nel `flow` `head` max 4 parole e `text` max 14; nel `versus` `text` max 20; nei `facts` `value` max 9 caratteri e `label` max 8 parole; nel `roster` `name` max 3 parole e `note` max 6. Nella voce di `costruisci.py`, dentro schemi e grafici, `"soggetto": "Nome"` diventa il logo da solo.

### Loghi nelle slide (in copertina sì, MAI nell'ultima)
- `logos`: `["foto/logo_x.png", ...]` su una slide text/stat/grafico mostra una fila di 1-4 loghi tondi sopra il titolo.
- Dentro i grafici: `logo` su ogni voce dei `bars` (`items[].logo`), su `a`/`b` di `h2h` e `compare`, sugli eventi della `timeline`.
- Almeno 2-3 slide con loghi per carosello. Quelli che `logo.py` non trova vanno nell'elenco "🏷️ Loghi mancanti".

## 2. Caption (approfondimento, non riassunto)
In inglese. Chi ha letto le slide deve uscirne sapendo qualcosa in più: non ripetere le slide. Testo semplice con a capo e un'emoji per sezione (niente markdown, Instagram non lo legge).
1. Prima riga: hook forte, max 125 caratteri (è quello che si vede prima di "altro").
2. 🧭 Context (4-6 frasi): da dove nasce la storia, i precedenti, un caso simile in un'altra lega o paese, cifre di confronto non presenti nelle slide.
3. 🔎 The lesson (4-6 frasi): il concetto di sport management spiegato bene, poi chi ci guadagna, chi ci perde, quali rischi, cosa succede adesso e cosa guardare nei prossimi mesi (date, voti, scadenze).
4. 🎯 My take (3-4 frasi): l'opinione di GG da un articolo del Codice, in prima persona, più sviluppata della slide. **Se il carosello ha "Your call"**, questa sezione si chiama 🤔 Your call: le due posizioni in 3-4 frasi, attribuite a chi le sostiene, senza nessuna opinione di GG.
5. 📖 Key terms: esattamente 3 termini economici o di business presenti nella storia (media rights, minority stake, valuation, EBITDA, private equity, sovereign fund, soft power, naming rights, salary cap, break-even...). Per ciascuno: nome, cosa significa in una frase semplice come a un amico, e cosa vuol dire concretamente in questa notizia. Varia i termini da un giorno all'altro: è un glossario che cresce.
6. Domanda per i commenti ("where do you stand?").
7. Riga `Sources: outlet, outlet` e 4-6 hashtag in inglese. Se la copertina usa una foto di stadio dall'archivio, metti prima degli hashtag la riga del credito.

**Caroselli `[7 gg]` (GG, 24 nov 2026):** se negli appunti il titolo ha `[7 gg]`, il fatto può avere fino a 7 giorni: titolo, slide e caption non dicono mai today, yesterday, breaking, just, this morning.

**Fatti a fonte unica (GG, 19 nov 2026):** in caption possono entrare solo quelli marcati `1 fonte` negli appunti, e solo attribuiti ("according to <testata>"). Mai nell'hook.

**Scoop (GG, 30 nov 2026):** se negli appunti la notizia ha la riga `Scoop: <testata>`, il fatto principale si dice sempre attribuito, mai come accertato: la voce ha `"scoop": "<testata>"` (o una lista con la sigla, `["Financial Times", "FT"]`), e il nome della testata sta nel titolo o nel sottotitolo della copertina, in un punto di "What happened" ("The Athletic reports..."), in `fonti` e nella prima riga della caption. `costruisci.py` e `controllo.py` si rifiutano di andare avanti se manca. Nel grafico solo i numeri che gli appunti danno come scritti da 2 riprese.

Lunghezza 1.900-2.150 caratteri, mai oltre 2.200. Salva ogni caption in `~/gg/captionN.txt` (N = 1, 2, 3): le controlla `controllo.py` insieme alle slide (lunghezza, prima riga, Key terms, riga Sources, 4-6 hashtag, parole italiane, inviti vietati).

## 3. L'immagine della copertina
**Una sola ricerca in archivio, poi si va avanti.** Cerca nell'archivio Drive il soggetto suggerito negli appunti (la persona al centro della notizia, oppure lo stadio) seguendo `comuni.md`.
- **Foto anche dentro il carosello (GG, 18 nov 2026):** se il soggetto è in archivio, oltre alla copertina metti la foto anche sullo sfondo di UNA slide interna (di solito "What happened": campo `image` + `focus` sulla slide, il motore aggiunge l'ombra per il testo), usando una foto diversa da quella di copertina se ce n'è più di una.
- **Se c'è:** scarica, guarda con Read, scegli la migliore (foto normale, non `_cut`, soggetto grande e ben visibile, meglio verticale) e imposta `image` e `focus` così che il soggetto stia nella **metà alta** (il testo è in basso). Non usare la stessa foto per due contenuti dello stesso giorno.
- **Se non c'è:** non cercare altrove e non chiedere niente a GG. Metti `logos` con gli stemmi dei soggetti della notizia, presi con `logo.py`, e la copertina è fatta. L'archivio ne ha 401: club di tutte le grandi leghe, Championship, MLS, NBA, NFL, federazioni, broadcaster.
- **Perché (GG, 16 nov 2026):** le notizie di sport management hanno per protagonista un'istituzione, non una faccia. I loghi sono l'asset giusto per questo brand; le facce in archivio sono 46 e non copriranno mai le storie che facciamo.

## 4. Grafica
a) **Prepara la cartella, senza installare niente** (l'hai già fatto all'inizio del punto 1): `python3 ~/gg-agenti/strumenti/prepara.py caroselli`. Copia `render.js`, `controllo.py`, `costruisci.py` e `logo.py` in `~/gg`, verifica font, Chromium e Python e chiude con `PRONTO` o `NON PRONTO: <cosa>`. **Non lanciare mai `npm`, `pip` o `apt-get`** (17 nov 2026: nelle attività pianificate i registri dei pacchetti rispondono 403): i font stanno in `strumenti/fonts` e Playwright è già installato. Se dice `NON PRONTO`, fermati con il messaggio di una riga riportando quella riga.
b) (fatto da `prepara.py`)
c) **CONTROLLO AUTOMATICO prima di renderizzare.** Prima scrivi `~/gg/numeri.txt`: copia dagli appunti (o dalla colonna I della Scorta, per i caroselli di scorta), così come sono, le righe "Numeri per il grafico" dei tre caroselli e i fatti verificati con numeri che usi nelle slide (date comprese). Poi:
`cd ~/gg && python3 controllo.py n1.json n2.json n3.json caption1.txt caption2.txt caption3.txt --numeri numeri.txt`
Un numero nelle slide che non sta in `numeri.txt` è un ERRORE (19 nov 2026): o non è verificato, o è arrotondato (es. €64.8m invece di 64,832 milioni). Non aggiungere a `numeri.txt` numeri che non sono negli appunti per far passare il controllo: è esattamente l'errore che deve fermare. Lo script controlla anche le lunghezze dei testi, le slide obbligatorie, i 3 tipi di grafico diversi, i loghi dove si nominano soggetti, la coerenza tra `value` e `display`, le parole italiane rimaste e i limiti delle caption. Correggi tutto quello che segnala (`ERRORE` = da correggere sempre; `AVVISO` = guardalo e decidi) e rilancialo finché è pulito.
d) `node render.js n1.json out1` (poi n2/out2, n3/out3). Se una riga dice "ATTENZIONE: testo troppo lungo", accorcia quel testo e rigenera.
e) **CONTROLLO VISIVO (economico, collaudo del 10 nov 2026):** guarda con Read a grandezza piena **solo le 3 copertine** (soggetto visibile e non coperto dal testo, titolo leggibile) e **solo le slide che `controllo.py` ha segnalato con un AVVISO**. Per tutte le altre monta un foglio di miniature per carosello (`python3 -c` con Pillow, 3 colonne) e guarda quello: se in una miniatura qualcosa non torna (testo che sembra tagliato, logo sbagliato, grafico strano), apri quella singola slide a grandezza piena. Non guardare mai tutti i PNG a grandezza piena uno per uno: costa circa 1.900 token per immagine e il controllo automatico prende già i refusi di lunghezza.
f) **Prova dello sguardo (GG, 19 nov 2026):** nel foglio di miniature, ogni slide interna deve far capire il suo punto in 3 secondi senza leggere il corpo. Se una slide è un blocco di testo, trasformala in una figura. Poi controlla che ogni carosello abbia la sua lezione e passi il test dei sei mesi, che ogni slide "My take" contenga davvero un'opinione (non un riassunto) e che niente sia generico: se una slide è generica, riscrivila con un dato o un dettaglio specifico.

## 5. Consegna
Per ogni carosello chiama `SendUserFile` con **tutti i PNG dalla 01** (status "proactive", display "attach"). Il carosello è sempre completo: la copertina c'è sempre, con la foto o con i loghi.
- copertina con foto: caption `Notizia N – titolo (foto archivio: <nome file>)`;
- copertina coi loghi: caption `Notizia N – titolo (copertina loghi: <soggetti>)`.
Se `SendUserFile` non esiste in questa sessione, carica i PNG su Drive (`create_file` con base64Content, contentMimeType image/png, `disableConversionToGoogleType` true) in una nuova sottocartella `GG.MM titolo` dentro "Pronti da pubblicare" (`{PRONTI_DA_PUBBLICARE}`).

### Il messaggio finale
Vale la regola di `comuni.md`: **solo materiale e azioni.** Niente lezione, niente opinione, niente fonti, niente hook (i caroselli non li usano, decisione di GG del 10 nov 2026), niente introduzioni, niente riepilogo dei passaggi. Tutto il resto è già nell'archivio.

Struttura esatta, in italiano, con le caption in inglese:

```
① <titolo corto in italiano> — 8 slide, copertina foto
<la caption completa in un blocco di codice>

② <titolo corto> — 7 slide, copertina loghi
<la caption completa in un blocco di codice>

③ <titolo corto> — 9 slide, copertina loghi
<la caption completa in un blocco di codice>

━━━━━━━━━━━━━━━━━━
🔴 COSA DEVI FARE
━━━━━━━━━━━━━━━━━━
ORA, mandami qui:
• logo FanDuel + logo DraftKings (mancano nel ③)

OGGI, pubblica (ora italiana):
13:00  ① <titolo corto>  → caption ①
18:00  ② <titolo corto>  → caption ②
20:00  🎙️ il reel di IERI su Instagram e TikTok
22:00  ③ <titolo corto>  → caption ③
```

- Se non manca niente, la prima parte del blocco è una riga sola: `Nulla da mandare, è tutto pronto.`
- **Nel blocco ORA non si chiedono MAI le copertine** (decisione di GG, 16 nov 2026): i caroselli sono già pubblicabili così. Ci vanno solo i loghi che `logo.py` non ha trovato da nessuna parte. Se per una copertina una foto la migliorerebbe davvero, si scrive UNA riga sotto il blocco azioni, come opzione e non come richiesta: `💡 Se vuoi, la ② viene meglio con una foto di <soggetto>` — e il carosello resta pubblicabile anche senza.
- La riga delle 20:00 c'è sempre: il reel che si pubblica oggi è quello preparato ieri, e la sua caption sta nel messaggio di ieri dell'agente Reel.
- L'ordine di pubblicazione: ① il carosello più forte alle 13:00, ③ quello più "da conversazione" alle 22:00. Non spiegare perché: assegna e basta.
- I loghi nuovi presi dagli archivi pubblici si elencano DOPO il blocco, in una riga sola: `🆕 Loghi nuovi da archiviare: <nome> (fonte)`. È l'unica cosa che può stare sotto il blocco azioni.

## 6. Scrivi nell'archivio
Dopo la consegna, aggiungi le 3 righe dei caroselli nel foglio "Archivio Sport Management" (`{ARCHIVIO}`) come dice `comuni.md`: una sola chiamata `append_values` su `Contenuti!A1` con le 3 righe, 19 colonne (A-S) ciascuna, data di oggi in formato AAAA-MM-GG. I contenuti delle colonne li prendi dagli appunti o dalla colonna I della Scorta (lezione, meccanismo, numeri, opinione, Codice, tema, soggetti, fonti) e dal tuo lavoro (titolo EN, key terms della caption, tipo di grafico). Se la chiamata non riesce, riprova una volta e aggiungi una riga al messaggio: `⚠️ archivio non aggiornato`.

## 6b. Riga del Log (ultima chiamata)
Come dice `comuni.md`, sezione "Il Log": `Caroselli`, esito `OK` se hai consegnato 3 caroselli (anche con la Scorta: la nota dice quali, es. `③ dalla Scorta, appunti INCOMPLETO`), `PARZIALE` se ne hai consegnati 1 o 2 (nota: quanti e perché), `FERMO` se non ne hai consegnato nessuno. Il lavoro sulle risposte di GG (sezione 7) non scrive nel Log.

## 7. Quando GG manda foto o loghi (nella tua chat)
**Se GG scrive che un carosello non l'ha pubblicato** ("il ② non l'ho messo"): scrivi `no` nella colonna Q (`Pubblicato`) di quella riga dell'archivio con `update_values` e rispondi con una riga. Vuoto = pubblicato (GG, 19 nov 2026).

Gli allegati sono in `/mnt/user-data/uploads/`. Distingui: loghi (PNG/SVG/JPG di stemmi e marchi, o quelli che GG indica come loghi) → nelle slide dove mancavano; immagini → foto delle copertine. I file audio NON sono tuoi: sono la voce del reel, la gestisce l'agente Reel.
- LOGHI: salva in `~/gg/foto/`, aggiungili alle slide e ai grafici dove servivano, rigenera i caroselli interessati, rimanda tutti i loro PNG. Elencali in "🆕 Loghi nuovi" (fonte: "mandato da GG").
- FOTO: sono un miglioramento, non un completamento (i caroselli sono già pubblicabili con la copertina a loghi). Associale alle copertine che hanno i loghi, nell'ordine in cui GG le manda (1, 2, 3 saltando quelle che hanno già una foto), salvo indicazioni diverse. Copia in `~/gg/foto/N.<estensione>`, guarda con Read, scegli `focus` così che il soggetto stia nella metà alta, aggiungi `image` e `focus` alla cover e rigenera tutto il carosello. Ricontrolla la copertina con Read.
- Poi `SendUserFile` con tutti i PNG di ogni carosello completato, caption `Notizia N – pronta`. Messaggio finale: una riga, più il blocco `🔴 COSA DEVI FARE` aggiornato se manca ancora qualcosa (altrimenti solo gli orari di pubblicazione). Se una copertina nuova cambia il titolo o le slide, aggiorna anche la riga dell'archivio di quel carosello con `update_values`.
