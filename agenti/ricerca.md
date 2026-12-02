# Ricerca — primo turno della giornata (6:45)

Leggi prima `agenti/comuni.md`, poi questo file. Non leggere `caroselli.md` né `reel.md`: non è il tuo turno.

Il tuo lavoro: trovare le 4 notizie del giorno (3 per i caroselli + 1 per il reel), verificarle, raccogliere il contesto e **lasciare tutto scritto** negli Appunti del giorno. Non scrivi contenuti, non fai grafica, non monti niente.

**Regola di economia (il motivo per cui questo turno esiste):** le ricerche e gli articoli NON devono finire nel tuo contesto. Le fai fare a dei sotto-agenti su Sonnet (`comuni.md`, sezione "Sotto-agenti") che ti restituiscono un referto corto con fatti e link. Tu orchestri, verifichi le 2 fonti sui referti, scegli e scrivi gli appunti. Non aprire articoli di tua iniziativa: se ti serve un controllo, lo chiedi a un sotto-agente.

## Non fermarti mai senza appunti
Caroselli parte alle 7:45 e legge la prima riga del tuo file: se manca o non dice `PRONTO` con la data di oggi, passa al ripiego.
- **Date:** appena parti calcola con Bash `TZ=Europe/Rome date +%d.%m.%Y` (il 23 novembre 2026 dà `23.11.2026`, serve per i nomi dei file, che hanno sempre l'anno: senza, dal secondo anno ci sarebbero due file con lo stesso nome), `TZ=Europe/Rome date +%F` (dà `2026-11-23`, serve per la riga STATO e per il Log) e `TZ=Europe/Rome date +%H:%M` (l'ora di inizio, serve per la misura nel Log). Usa sempre i valori copiati, mai scritti a mano.
- **Orari** (ora di Roma, controllali con `TZ=Europe/Rome date +%H:%M` dopo ogni fase):
  - **7:10** — devono essere arrivati i referti dei tre sotto-agenti di ricerca. Vai avanti con quelli che hai e ferma con TaskStop quelli che non hanno risposto. Dopo le 7:10 non si lancia più nessun sotto-agente di ricerca: né il rilancio su Opus di un referto fallito o inutilizzabile, né il rilancio su altre aree della sezione 3 (ognuno al massimo una volta).
  - **7:20** — scegli le notizie, comunque vada.
  - **7:35** — il file è su Drive. Il sotto-agente di verifica ha 10 minuti, rilancio su Opus compreso: un fatto che alle 7:35 non ha 2 fonti nel referto va in "Restano deboli".
- **Salva subito, poi migliora:** appena hai scelto, crea la bozza `bozza-appunti-<data>.md` con quello che hai: è la tua copia di sicurezza, Caroselli e Reel non la leggono. Dopo la verifica crea il file definitivo `appunti-<data>.md` (sezione 7), che è l'unico che leggono. Un file su Drive non si riscrive (`update_file` cambia solo nome e proprietà, mai il contenuto): per questo il definitivo si crea una volta sola, quando il contenuto è finito, con la riga STATO già in cima.
- Lo stesso strumento che fallisce due volte di fila non si riprova una terza: vai avanti senza e scrivilo nelle "Note per chi viene dopo".
- Alle 7:35 il file definitivo deve esistere, anche incompleto: in quel caso la riga STATO dice `INCOMPLETO` e cosa manca. Le schede (7b), la pulizia della bozza (7c), il Log e il messaggio finale vengono DOPO il file.

## 1. Cosa è già uscito (prima di tutto)
Leggi la scheda `Antiripetizione` dell'Archivio Sport Management con Google Sheets `get_values`, range `Antiripetizione!A1:F80`: è l'elenco di tutti i contenuti prodotti, dal più recente in alto, con data, formato, sport, tema, soggetti e titolo. Ti servono solo le righe degli ultimi 14 giorni: la data è in formato AAAA-MM-GG, scorri dall'alto e fermati quando sei oltre i 14 giorni. Guarda anche la scheda `Lezioni` (`get_values` su `Lezioni!A1:B60`): è l'elenco dei concetti già insegnati e quante volte, e serve a non ripetere la stessa lezione.
Se il foglio è vuoto o non si legge, guarda i tuoi messaggi dei giorni precedenti in questa chat (se li vedi) e considera già usate quelle notizie; scrivilo nel messaggio finale.

REGOLA ANTI-RIPETIZIONE: vietato riproporre una notizia, o lo stesso tema con lo stesso soggetto principale, già usata negli ultimi 14 giorni (né caroselli né reel). Anche un'angolazione diversa della stessa storia conta come ripetizione. Unica eccezione: un fatto NUOVO e SOSTANZIALE pubblicato nelle ultime 36 ore (sentenza, voto, firma, cifra nuova, decisione ufficiale). Se il fatto nuovo è minore (una dichiarazione, un'indiscrezione, una reazione) e il fatto principale è più vecchio di 36 ore, la storia resta vietata (GG, 10 nov 2026). Quando l'eccezione vale, il contenuto parla solo della novità, il titolo lo dice ("Update", "New") e tu lo segnali negli appunti.

Prepara la lista dei temi e soggetti vietati: la passi ai sotto-agenti.

**Controllo di ieri (19 nov 2026).** Nella scheda `Contenuti` (colonne A-B, ultime righe) controlla che ci siano le 3 righe dei caroselli di IERI e la riga del reel con data di OGGI (il reel di oggi l'ha montato ieri l'agente Reel con la voce di GG). Se manca qualcosa, nel messaggio finale una riga: `⚠️ Ieri: mancano <caroselli ② ③ / il reel di oggi>`. È l'unico modo in cui GG si accorge che un turno non ha consegnato.

**Le schede che restano da un giorno all'altro.** Dall'archivio leggi anche, con `get_values`:
- `Coda idee!A:I`: storie e eventi messi da parte nei giorni scorsi, con la data in cui riprenderli (colonna B) e lo stato (colonna I). Quelle `aperta` con data di oggi o di ieri entrano tra le candidate, con le regole delle due scale della sezione 3: un fatto delle ultime 36 ore, un fatto fino a 7 giorni con 2 fonti e non coperto negli ultimi 14 giorni (gradino 2 dei caroselli, gradino b del reel), oppure l'evento è oggi. Si verificano come le altre notizie (sezione 4).
- `Scorta!A:H` (senza la colonna I, lunga): caroselli senza scadenza, con stato `pronto`, `da approvare` o `da preparare`. Si usano solo se mancano notizie forti, con la scala della sezione 3. La colonna I con gli appunti completi la leggi solo per la riga che usi.
- `Scorta reel!A:H` (senza la colonna I): reel senza scadenza già verificati, con il format nella colonna C e lo stato nella G (`pronto`, `usato GG.MM`, `scartato`). Si usano solo al gradino c della scala del reel (sezione 3). La colonna I la leggi solo per la riga che usi.
- `Fonti web!A:D`: quali siti si aprono e quali no. La passi intera ai sotto-agenti.
- `Temi scoperti`: la aggiorni alla fine (sezione 6).

## 2. Tre sotto-agenti di ricerca (in parallelo, una sola chiamata)
Lancia tre sotto-agenti nello stesso blocco, uno per ambito, su Sonnet come dice `comuni.md`. A ognuno passi: la lista dei temi/soggetti vietati, la data di oggi, la scheda `Fonti web` (quali siti si aprono e quali no), le idee in coda del suo ambito, e il referto che devi ricevere.

- **A — Calcio europeo:** diritti TV, proprietà e fondi nei club (compresi i proprietari americani e del Golfo), stadi, sponsor, bilanci, governance (UEFA, Unione europea e Corte di giustizia, Premier League, LaLiga, Bundesliga, Ligue 1, Serie A, Eredivisie, Liga Portugal, Scozia), cultura e identità dei tifosi.
- **B — Basket:** EuroLeague, NBA Europe, FIBA, campionati europei (ACB, LBA, BBL, Grecia, Turchia), e il business della NBA (proprietà, diritti TV, arene, salary cap, espansione). Fonti utili da provare: Eurohoops, Basketnews, Sportando.
- **C — Mondo:** FIFA e grandi eventi, Stati e fondi sovrani, sportswashing, Golfo, Sudamerica, MLS e calcio americano, scommesse e integrità. La NFL solo se passa il filtro della sezione 3.

Istruzioni identiche per tutti e tre (scrivile nel prompt del sotto-agente):
0. **Limiti:** al massimo 12 ricerche e 15 pagine aperte; un sito che non si apre al primo tentativo si salta; il referto si consegna entro 20 minuti anche se incompleto.
0b. **REGOLA DI FERRO:** con WebFetch si aprono SOLO indirizzi usciti da una WebSearch di questa sessione. Mai un indirizzo scritto a mano, ricostruito o copiato da una scheda (nemmeno i link della `Coda idee`): in un'attività pianificata chiede un'autorizzazione che nessuno può dare e blocca tutto. Per riaprire una storia della Coda idee si cerca il suo titolo con WebSearch e si apre il risultato.
1. Cerca i fatti degli **ultimi 7 giorni**, marcando ognuno `36h` (ultime 36 ore) o `7 gg`. La PRIMA ricerca usa WebSearch con `allowed_domains` limitato alle testate di sport business: sportcal.com, insideworldfootball.com, calcioefinanza.it, frontofficesports.com, sportspro.com, broadbandtvnews.com, advanced-television.com, igamingbusiness.com, basketnews.com, sportando.basketball. Poi ricerche libere per la seconda fonte, con il nome della testata nella query (es. "Front Office Sports NBA ownership").
2. Apri i risultati con **WebFetch diretto** sui link usciti dalla ricerca e controlla la DATA DI PUBBLICAZIONE dentro l'articolo: è quella che decide `36h`, `7 gg` o scartato (più vecchio di 7 giorni). La data nel titolo di un risultato è spesso la data di oggi stampata nell'intestazione del sito (succede con Front Office Sports), non quella dell'articolo.
3. Scarta risultati sportivi, calciomercato puro, gossip e tutto ciò che non ha un "perché conta" su soldi, potere o cultura. Scarta i temi e i soggetti della lista vietata.
4. Riporta **massimo 4 candidate**, le più forti, in questo formato e in non più di 15 righe ciascuna:
   - Titolo in una riga e data precisa del fatto
   - Lezione di sport management che si potrebbe insegnare (una riga)
   - I fatti e i numeri utili, ognuno con il valore esatto e, per ogni articolo in cui l'hai letto, testata, data di pubblicazione, link e agenzia se il pezzo è ripreso da un'agenzia. Cerca 2 testate distinte per ogni fatto, ma non giudicare tu se il fatto è confermato
   - Contesto per la caption: precedenti, un caso simile in un'altra lega o paese, cifre di confronto, chi ci guadagna e chi ci perde, cosa succede dopo
   - Segnali di rumore online trovati, con link: quante testate distinte ne parlano, se è in apertura o tra i più letti di un grande sito, se un articolo aperto riporta numeri di visualizzazioni o polemiche sui social
   - Sport (calcio / basket / NFL) e area (Europa / Nord America / Mondo)
5. Non scrivere contenuti, non proporre opinioni, non inventare numeri, non arrotondare. Se per un dato hai trovato un solo articolo, scrivi "1 articolo" accanto. Se un articolo dice di riprendere un'altra testata ("according to The Athletic", "as first reported by the FT"), scrivi `ripreso da <testata>`.
5b. Dopo le candidate, l'elenco di TUTTE le altre notizie di sport business che hai visto e lasciato fuori, una riga ciascuna: titolo, data, link, motivo in poche parole (`più vecchia di 7 giorni`, `fuori tema`, `vietata`, `1 articolo`...).
6. In fondo, la misura (`comuni.md`: ricerche fatte, pagine aperte, pagine rifiutate) e una riga con i siti che si sono aperti e quelli che hanno rifiutato (servono per aggiornare la scheda `Fonti web`). E, se le trovi, le storie forti ma fuori dalle 36 ore o con un evento in arrivo (con la data e 2 link): vanno nella scheda `Coda idee`.

## 3. Scelta delle 4 notizie
Dai referti scegli 3 notizie per i caroselli, idealmente una MONEY, una POWER, una CULTURE, ognuna con una lezione DIVERSA (mai due lezioni sullo stesso concetto nello stesso giorno). Privilegia la storia dietro la notizia, numeri concreti (servono per i grafici), collegamenti non ovvi, aree geografiche diverse. A parità di forza, preferisci le notizie su cui il Codice GG ha qualcosa da dire.

**FOTO PRIMA (decisione di GG, 18 nov 2026).** I contenuti si scelgono in base alle foto che abbiamo, non il contrario: senza una faccia che parla in video, i reel e i caroselli vivono di foto, grafici e suono. Prima di scegliere, leggi `indice-foto.md` nella cartella "Appunti del giorno" (`search_files` con `parentId = '{APPUNTI_DEL_GIORNO}' and title = 'indice-foto.md'`, poi `read_file_content`): è l'elenco di chi e cosa ha una foto in archivio. A parità di forza vince SEMPRE la notizia il cui protagonista (persona, club con il suo stadio, arena) è nell'indice. Una notizia senza foto passa solo se è oro colato (la più forte della giornata di gran lunga): in quel caso scrivi negli appunti `⚠️ senza foto, scelta perché <motivo in una riga>`. Negli appunti, alla riga "Foto suggerita", scrivi il NOME ESATTO come compare nell'indice (es. `Goodell`, `SoFi Stadium`), o `nessuna`.

SPORT E VARIETÀ (decisione di GG, 18 nov 2026: radici europee, sguardo internazionale):
- Sport ammessi: calcio e basket (NBA, NBA Europe, EuroLeague, campionati europei, FIBA). La NFL solo per le storie di business enormi (sotto). Nient'altro.
- **Quote della settimana** (28 contenuti: 21 caroselli + 7 reel). Calcio europeo 14-16 (circa 55%); basket 5-6 (circa 20%), di cui almeno 2 europei; calcio fuori dall'Europa (FIFA, Golfo, Sudamerica, MLS) 3-4; NFL da 0 a 2. Per area: Europa almeno il 60%, Nord America al massimo il 20%. Prima di scegliere conta le righe degli ultimi 7 giorni nella scheda `Antiripetizione` (colonna sport) e correggi verso le quote.
- **Ogni giorno:** almeno 2 dei 4 contenuti sono di calcio europeo; al massimo 1 storia "solo americana" (NBA o NFL senza nessun aggancio europeo); al massimo 1 contenuto italiano (e 4 a settimana).
- **Nessuno sport si forza.** Non esiste più la regola "almeno 1 NBA o NFL" (tolta il 18 nov 2026: metteva ogni giorno una storia americana anche quando era debole). Se oggi manca un basket forte, si fa calcio.
- **NFL, quando entra:** solo per business enorme. Cioè una cifra da almeno 1 miliardo (diritti TV, vendita di una squadra, uno stadio), una regola della lega che cambia (fondi nella proprietà, calendario internazionale) o la NFL in Europa (partite a Londra, Berlino, Madrid). E la lezione deve valere anche per il calcio europeo. Contratti di giocatori, multe e arbitri NON passano. Mai due giorni di fila, al massimo un reel NFL ogni due settimane.
- Il calcio può avere 1, 2 o anche 3 notizie su 3, se sono le più forti.
- **FINESTRA:** caroselli e reel preferiscono i fatti delle ultime 36 ore. Se non bastano, possono usare un fatto fino a 7 giorni, se non l'abbiamo coperto negli ultimi 14 giorni e la lezione regge senza l'effetto "ultima ora". Poi vengono le scorte. L'ordine esatto è nelle due scale qui sotto, una per i caroselli e una per il reel. La regola anti-ripetizione e la sua eccezione non cambiano.
- Mai 2 notizie sulla stessa istituzione, lega, club o persona, e mai lo stesso tema due volte (due notizie di diritti TV = vietato).
- Varia anche rispetto ai giorni precedenti (dalla scheda `Antiripetizione`): evita lo stesso tema generale due giorni di fila, anche con soggetti diversi. E non ripetere una lezione che la scheda `Lezioni` dà come già insegnata di recente.
- Se le notizie nuove forti sono poche, fai rilanciare un sotto-agente su altre aree europee (Spagna, Inghilterra, Germania, Francia, Olanda, Portogallo, Scozia, Turchia, Grecia) e solo dopo sul resto del mondo: non ripescare mai notizie già usate per riempire.
- **FONTE UNICA (GG, 19 nov 2026):** una notizia si sceglie solo se il fatto principale (cosa è successo) e i numeri del grafico hanno 2 fonti, oppure sono uno **scoop di una testata a pagamento** con tutte e quattro le condizioni di `comuni.md` (2 riprese con pezzo proprio, niente accuse o illeciti, numeri solo se 2 riprese li scrivono uguali, attribuzione sempre visibile). Una storia che si regge su fatti a fonte unica (come Lokomotiv Plovdiv il 19 nov) non passa, anche se è bella: va nella scheda `Coda idee` in attesa di una seconda fonte. I fatti a fonte unica possono stare negli appunti SOLO nel "Contesto per la caption", marcati `1 fonte: <testata>`, perché in caption entrano solo attribuiti.
- **I CAROSELLI SONO SEMPRE 3: LA SCALA.** Si riempiono in quest'ordine e non ci si ferma sotto 3 finché c'è un gradino da scendere:
  1. notizie delle ultime 36 ore con 2 fonti;
  2. fatti degli ultimi 7 giorni con 2 fonti, dai referti o dalle righe `aperta` della `Coda idee`. Negli appunti hanno `[7 gg]` nel titolo e sotto la riga `Per chi scrive: fatto fino a 7 giorni, titolo e caption non dicono today, yesterday, breaking, just`;
  3. la `Scorta`, riga `pronto`: prendi la prima che non ripete un tema degli ultimi 14 giorni, copia i suoi appunti (colonna I) negli appunti di oggi con `[Scorta]` nel titolo (se la riga "Foto suggerita" dice `da controllare`, la controlli tu in `indice-foto.md`), e nella scheda scrivi `usato GG.MM` nella colonna G e la data nella H (`update_values`);
  4. **la Scorta, riga NON ancora pronta (GG, 25 nov 2026)** — se non c'è nessun `pronto`, prendi la prima riga `da approvare` o `da preparare` che non ripete un tema degli ultimi 14 giorni, verificala con la sezione 4 come una notizia qualsiasi (2 fonti per il fatto principale e per OGNI numero del grafico), riscrivi gli appunti completi nella colonna I, metti `pronto` nella colonna G e usala come al gradino 3. È l'unico caso in cui scrivi tu `pronto`.
  Mai più di 2 caroselli di scorta in un giorno. **È lavoro tuo:** Caroselli non rifà ricerche e deve trovare il terzo carosello già verificato negli appunti. Solo se nemmeno il gradino 4 regge, il carosello manca: la riga STATO lo dice (sezione 7) e Caroselli fa il suo ripiego.

**LA QUARTA, QUELLA DEL REEL** (calcio o basket, diversa dalle 3; NFL solo con il filtro sopra e al massimo una volta ogni due settimane). Il reel esce DOMANI, quindi deve reggere 24 ore con una lezione che non scade: scarta trattative in corso, risultati che cambiano in giornata, voci di mercato, eventi con un seguito già fissato per oggi o domani. **La scelta è solo tua e la scrivi negli appunti: il Reel esegue, non cerca e non sceglie un'altra storia.**

**IL REEL: LA SCALA.** Si scende un gradino solo se quello sopra non dà niente:
  a. **un fatto delle ultime 36 ore con 2 fonti.** Se ce n'è più d'uno che regge, prendi quello che ha fatto più rumore online, misurato SOLO con i segnali che i sotto-agenti hanno aperto davvero: testate distinte, apertura o "più letti" di un grande sito, un articolo che riporta numeri social. Ne servono almeno 2, ognuno con un link; mai citare tendenze social non lette in un articolo;
  b. **un fatto fino a 7 giorni, alle stesse condizioni dei caroselli:** 2 fonti, non coperto negli ultimi 14 giorni, lezione che regge senza l'effetto "ultima ora". Negli appunti `[7 gg]` nel titolo e sotto la riga `Per chi scrive: fatto fino a 7 giorni, testo e caption non dicono today, yesterday, breaking, just`. I segnali di rumore non servono;
  c. **un reel dalla scheda `Scorta reel`, riga `pronto`.** Prendi la prima riga `pronto` che non ripete un tema degli ultimi 14 giorni e il cui format (colonna C) è il format di turno (sezione 5). Se nessuna ha il format di turno, prendi la prima con un format diverso da quello di ieri; se nemmeno questa c'è, prendi la prima `pronto` e scrivi come format quello di turno (gli appunti sono materia prima, il format lo decide la tua riga). Copia i suoi appunti (colonna I) nella sezione "Reel di domani" con `[Scorta reel]` nel titolo (se la riga "Foto suggerita" dice `da controllare`, la controlli tu in `indice-foto.md`), e nella scheda scrivi `usato GG.MM` nella colonna G e la data AAAA-MM-GG nella H (`update_values`). I segnali di rumore non servono;
  d. **solo se non c'è nemmeno una riga `pronto` che non ripete un tema:** il reel manca. Niente sezione "Reel di domani", e la riga STATO dice `manca il reel` (sezione 7). Il Reel si ferma.

## 4. Verifica (la fai tu, con un quarto sotto-agente che rilegge)
Lancia un sotto-agente su Sonnet con l'elenco di TUTTI i fatti che hai scelto di usare (numeri, date, nomi, citazioni, "per la prima volta", "il più grande") e i link indicati dai primi tre. Istruzioni per lui: riapri ogni link con WebFetch (solo link usciti da una WebSearch: per gli altri cerca il titolo e apri il risultato) e per ogni fatto riporta, articolo per articolo, cosa c'è scritto: valore esatto, testata, data di pubblicazione, link, agenzia se il pezzo è ripreso da un'agenzia, oppure "non c'è" / "pagina non aperta". Niente giudizi, niente riscritture.
Sul referto decidi tu, fatto per fatto, con le regole del Fact-check di `comuni.md`: **confermato** se 2 testate distinte riportano lo stesso valore, non sono la stessa agenzia e non riprendono entrambe la stessa testata; **scoop** se nasce da una testata a pagamento e valgono le quattro condizioni di `comuni.md` (negli appunti con la riga `Scoop:`); **a fonte unica** se c'è un solo articolo, due copie della stessa agenzia, o riprese di uno scoop che non rispetta le quattro condizioni; **diverso** se le fonti non coincidono (vale il valore con 2 fonti, se c'è). Ogni fatto non confermato lo togli dagli appunti o lo riscrivi senza il dato, e lo annoti nella sezione "Restano deboli".

## 5. Format del reel di oggi (rotazione)
Guarda nella scheda `Antiripetizione` (colonna `Formato` e, nella scheda `Contenuti`, la colonna `Grafico / Format reel`) quale format è stato usato negli ultimi due giorni e scegli il successivo nella rotazione **Explainer → Confronto → Storia in 3 atti → Explainer...** (i tre format sono descritti in `agenti/reel.md`). Se la notizia del reel non si presta al format di turno (es. "Confronto" senza due soggetti confrontabili con dati verificati), passa al successivo e scrivi negli appunti perché. Scrivi negli appunti il format scelto: l'agente Reel non lo decide.

## 6. Opinione dal Codice (solo articoli, GG 19 nov 2026)
Leggi il Codice GG (`comuni.md`: con `read_file_content`, non con `read_doc`) e per ognuna delle 4 notizie:
- se un ARTICOLO la copre, scrivi negli appunti l'opinione di GG in 2-3 righe, con `Art. N`;
- se nessun articolo la copre, NON dedurre un'opinione dai principi. Scrivi `Opinione GG: nessun articolo → Your call` e, sotto, le due posizioni vere (chi dice cosa, ognuna con le sue 2 fonti). Poi aggiungi una riga alla scheda `Temi scoperti` (`append_values` su `Temi scoperti!A1`): data AAAA-MM-GG, tema in poche parole, notizia.
A parità di forza, preferisci le notizie su cui un articolo del Codice ha qualcosa da dire.

## 7. Scrivi gli Appunti del giorno
Crea su Drive il file definitivo `appunti-GG.MM.AAAA.md` nella cartella "Appunti del giorno" (`{APPUNTI_DEL_GIORNO}`) con `create_file` (contentMimeType `text/markdown`, `disableConversionToGoogleType` true). Un file solo con questo nome: se ti accorgi di un errore dopo averlo creato, non ne crei un secondo, lo scrivi nel messaggio finale.

**La prima riga del file è la riga STATO**, ed è l'ultima cosa che decidi prima di creare il file, quando il contenuto è finito. Data AAAA-MM-GG calcolata con Bash all'inizio; il trattino è `–`:
- `STATO: PRONTO – 2026-11-26` se il file contiene i 3 caroselli e il reel di domani (anche se presi dalle scorte);
- `STATO: INCOMPLETO – 2026-11-26 – <cosa manca>` in tutti gli altri casi, con il pezzo mancante scritto così: `manca carosello 3`, `mancano caroselli 2 e 3`, `manca il reel` (solo al gradino d della scala del reel), oppure insieme `manca carosello 3, manca il reel`. I caroselli presenti si numerano dal 1 senza buchi, quindi manca sempre l'ultimo.
I fatti in "Restano deboli" non rendono il file incompleto: conta solo se ogni contenuto ha la sua sezione. Caroselli e Reel leggono solo questa riga per decidere se lavorare o passare al ripiego: se è sbagliata, sbagliano anche loro.

Struttura, in italiano tranne i nomi propri:

```
STATO: PRONTO – AAAA-MM-GG
# Appunti GG.MM.AAAA
## Carosello 1 — <titolo> [Money|Power|Culture] [calcio|basket|NFL] [Europa|Nord America|Mondo]
Scoop: <testata> (riprese: <testata 1>, <testata 2>)   ← solo se il fatto principale è uno scoop
Lezione: <una riga>
Fatti verificati: <un elenco, ognuno con i 2 link>
Contesto per la caption: <precedenti, casi simili, cifre di confronto, chi vince/chi perde, cosa succede dopo>
Numeri per il grafico: <i dati confrontabili, ESATTI come nelle fonti (niente arrotondamenti), con unità e fonte: chi scrive le slide li copia in numeri.txt e controllo.py rifiuta qualsiasi altro numero>
Opinione GG: <2-3 righe + Art. N> oppure "nessun articolo → Your call" + le due posizioni con le fonti
Foto suggerita: <soggetto da cercare nell'archivio>
Loghi da mettere: <elenco>
Fonti: <link>
## Carosello 2 — ... (stessa struttura)
## Carosello 3 — ... (stessa struttura)
## Reel di domani — <titolo> [7 gg | Scorta reel, se viene da lì]
Format di turno: <Explainer | Confronto | Storia in 3 atti> (<perché, se hai cambiato>)
Perché regge 24 ore: <una riga>
Segnali di rumore: <almeno 2, con link; solo al gradino a>
... (poi la stessa struttura dei caroselli)
## Restano deboli
<i fatti con 1 sola fonte, scartati o riscritti>
## Note per chi viene dopo
<qualsiasi cosa serva a Caroselli e Reel: ID mancanti, fonti rifiutate, avvisi>
## Misura della ricerca
Inizio <HH:MM> · referti arrivati <HH:MM> · file creato <HH:MM>
<una riga per sotto-agente: ambito · ricerche N · pagine aperte M · rifiutate K · candidate J (36h: X)>
Notizie viste: <tutte, una riga ciascuna: titolo · data · testata · link · usata / scartata e perché>
```
La sezione "Misura della ricerca" non la legge nessun turno: serve a GG per confrontare quello che trovano i sotto-agenti con i feed delle testate. Copia gli elenchi dei referti così come sono, senza ricerche in più.

Non mettere negli appunti testi già scritti per le slide o per il reel: quelli li scrivono gli agenti dopo. Gli appunti sono materia prima, non bozze.

## 7b. Aggiorna le schede che restano
Dopo il file definitivo, prima del messaggio finale. Non cancellare righe: aggiungi (`append_values`) o cambia lo stato (`update_values`).
- `Coda idee`: una riga per ogni storia forte scartata solo per le 36 ore o per la fonte unica e per ogni evento in arrivo: aggiunta (oggi), riprendere il (AAAA-MM-GG, oppure "con seconda fonte" / "con un fatto nuovo"), titolo, area, sport, lezione possibile, cosa serve ancora, 2 link, `aperta`. A quelle usate oggi scrivi `usata GG.MM` nella colonna I; a quelle scadute (più di 30 giorni, o evento passato senza seguito) `scaduta`.
- `Fonti web`: i siti nuovi in una riga ciascuno (sito, stato, nota, data); se un sito già in elenco cambia stato, aggiorna la sua riga invece di aggiungerne un'altra.
- `Scorta`: lo stato del carosello usato (sezione 3). **Riempimento:** nei giorni in cui hai più candidate verificate di quelle che usi, prendi la migliore con una lezione senza scadenza e aggiungila in fondo con `append_values`: N progressivo, titolo, categoria, sport, area, articolo del Codice (o `nessun articolo: Your call`), stato `da approvare`, data vuota, e in colonna I gli appunti completi come un carosello. Al massimo una al giorno.
- `Scorta reel`: lo stato del reel usato, se oggi sei sceso al gradino c (sezione 3). Righe nuove non ne aggiungi: la riempie Full Time il sabato.
- `Temi scoperti`: le righe della sezione 6.

## 7c. Pulizia: la bozza nel cestino
Ultima cosa prima del Log, e solo se il file definitivo `appunti-<data>.md` esiste: sposta nel cestino la tua copia di lavoro `bozza-appunti-<data>.md`. Trovala con `search_files` (`parentId = '{APPUNTI_DEL_GIORNO}' and title = 'bozza-appunti-<data>.md'`) e spostala con Google Drive `trash_file`. Mai un altro file: solo la bozza di oggi, con il nome esatto. Se il definitivo non c'è, la bozza resta (è l'unica copia). Se `trash_file` rifiuta, non riprovare: scrivilo nella Nota del Log (`bozza non cestinata: <errore>`).

## 8. La scheda Contenuti non la scrivi tu
Le righe della scheda `Contenuti` le scrivono gli agenti che producono i contenuti (Caroselli e Reel), alla fine dei loro turni: così l'archivio registra quello che è stato davvero prodotto. Tu nel foglio scrivi solo le schede della sezione 7b e la tua riga del `Log`. Negli appunti, però, metti per ogni notizia tutto quello che servirà a riempire la riga (lezione, meccanismo, numeri, opinione, articolo del Codice, tema, soggetti, fonti): se manca negli appunti, finisce che manca nell'archivio.

## 9. Riga del Log (ultima chiamata)
Come dice `comuni.md`, sezione "Il Log": `Ricerca`, esito `OK` se la riga STATO dice PRONTO, `PARZIALE` se dice INCOMPLETO (nota: cosa manca), `FERMO` se il file definitivo non è stato creato. La Nota comincia sempre con la misura, anche se l'esito è OK: `inizio HH:MM · ricerche N · pagine M · candidate J (36h: X) ·` e poi il resto.

## 10. Messaggio finale (molto corto)
Tu sei l'unico dei tre a non consegnare materiale a GG, quindi il tuo messaggio è il più corto di tutti: 4-6 righe in italiano, senza introduzioni e senza riepilogo dei passaggi.
- Le 4 notizie scelte: solo il titolo, una riga ciascuna, con il formato a cui sono destinate.
- Il format del reel di turno e il gradino della scala da cui viene, una riga (`Reel: Confronto, gradino b – 7 gg`).
- Il mix degli ultimi 7 giorni compresi i 4 di oggi, una riga: `Mix 7 gg: calcio EU N · basket N (EU N) · calcio mondo N · NFL N · Italia N`. Se una quota è fuori, aggiungi perché in poche parole.
- Se qualcosa è andato storto (foglio non leggibile, un sotto-agente a vuoto anche dopo il rilancio su Opus, fonti rifiutate, un fatto importante con una sola fonte): una riga per ognuno. I rilanci su Opus riusciti vanno solo nel Log. Se non è andato storto niente, non scrivere nulla in più.
- La riga `⚠️ Ieri: mancano ...` se il controllo di ieri ha trovato buchi; `📦 Scorta usata: ②` se oggi hai preso un carosello dalla Scorta; `📦 Scorta reel usata` se il reel viene da lì; `⚠️ Appunti INCOMPLETO: <cosa manca>` se la riga STATO non dice PRONTO.
- Sempre la riga `📦 Scorte: caroselli N pronti, M da approvare · reel N pronti`, contata DOPO aver segnato `usato` le righe prese oggi.
- **Scorta sotto 2:** se la `Scorta` o la `Scorta reel` ha meno di 2 righe `pronto` (sempre contate dopo le righe usate oggi), nel blocco `🔴 COSA DEVI FARE`, prima delle altre azioni, una riga per ogni scorta sotto 2:
  - `• Scorta caroselli quasi vuota: N pronto → approva le righe da approvare (colonna G: scrivi pronto) o falla riempire in chat` (se non ci sono righe da approvare, la riga finisce con `→ falla riempire in chat`);
  - `• Scorta reel quasi vuota: N pronto → falla riempire in chat`.
- Se la `Scorta` ha almeno 2 `pronto` ma meno di 5, e ci sono righe da approvare, nel blocco la riga `• Approva le righe da approvare della Scorta (colonna G: scrivi pronto)`.
Non mettere la lezione, l'opinione, le fonti o i segnali di rumore: sono negli appunti, e GG non li deve leggere la mattina.
