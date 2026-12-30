# Extra Time — i video costruiti (in chat con GG)

Video verticali di 60-90 secondi, montati con clip, foto e grafica: una persona o una partita famosa fa da gancio, un'idea è il contenuto. Si fanno **in chat, uno alla volta, quando GG scrive "Extra Time: <idea>"**. Nessuna attività pianificata li produce, e non sostituiscono il reel del giorno: quello segue `reel.md`.

| | Reel del giorno | Extra Time |
|---|---|---|
| Da dove parte | la notizia scelta dalla Ricerca | un'idea di GG (scheda `Idee video` dell'archivio) |
| Immagini | grafica, loghi, foto d'archivio | clip vere, foto, metafore, grafica |
| Ritmo | capitoli | un'inquadratura ogni 1,5-2 secondi |
| Strumento | `strumenti/reel/` | `strumenti/extra/` |

Valgono `REGOLE.md` e, di `comuni.md`, solo Lingua e Fact-check. Il video è in inglese; con GG si parla in italiano.

## 1. La ricetta
1. **Gancio (0-5 s).** Si entra nella storia, senza sigla e senza presentazioni. Un numero o un fatto che sorprende, leggibile già dal primo fotogramma ("28 missed shots").
2. **La storia (5-25 s).** Un solo personaggio, una sola sera o una sola scelta. Frasi corte. Finisce nel momento più forte, se possibile con l'audio originale.
3. **La svolta.** "Now forget basketball for a second": si cambia mondo e arriva la spiegazione (uno studio, un meccanismo).
4. **Il concetto (circa 20 s).** Un esperimento o un esempio mostrato con la grafica, poi il nome del concetto su una schermata KEY TERM.
5. **Ritorno alla storia**: il personaggio, riletto con il concetto.
6. **Un esempio pratico** per chi lavora nello sport (allenamento, club, tifosi), con le animazioni della libreria.
7. **Chiusura**: una frase che si può usare domani, poi il logo. Mai inviti a salvare, seguire o condividere.

Testo: 25-40 frasi, 3-12 parole l'una, numeri in lettere. Un concetto solo. Le parole a schermo sono quelle chiave della frase, mai la frase intera: i sottotitoli li mette GG con Instagram Edits.

**Opinione:** quella che GG ha scritto nell'idea. Se manca, la si chiede. Quando il video dice "must" e nessuno studio lo prova, si dice a GG nella consegna che è la sua opinione e non un dato.

## 2. Lo stile
- **Colori:** navy, arancio, carta; blu solo per una schermata. Niente rosso.
- **Scritte:** Inter 900 minuscolo, bianche, la parola che conta in arancio; compaiono una alla volta a scaletta (ogni riga spostata a destra di 60-100 px).
- **Schermate piene** (arancio, nero) con una frase sola nei 3-4 punti chiave: sono le pause.
- **Clip a tutto schermo** quando c'è una persona vicina; **nel riquadro** quando l'azione è larga, con il testo sopra.
- **Metafore:** non si mostra sempre ciò che si dice (acqua, orologio, canestro vuoto).
- **Zone:** testo fra x 80-1000 e y 180-1450; in basso a sinistra resta libero per i sottotitoli.
- **Suoni:** solo quelli di `suono.py`. La musica la mette GG da Instagram. L'audio originale di una clip si usa una volta sola, nel momento chiave.

## 3. Regole sulle immagini
- **Clip e foto le procura GG.** Le clip di partite e trasmissioni sono di altri: GG ha scelto di usarle sapendo che il video può essere bloccato o tolto. Per ridurre il rischio: 1-3 secondi ciascuna, senza audio originale (tranne il momento chiave), senza scritte di altre pagine.
- **Mai clip, foto o voci nei repository**: `gg-agenti` è pubblico. Qui stanno solo strumenti, testi e tempi.
- **Una persona vera non si altera.** Se lo scontorno taglia capelli, orecchie o mani, la foto si usa intera.
- **Niente bambini riconoscibili**: nel pubblico si scelgono inquadrature di adulti. I ragazzi si mostrano con la grafica.
- Un'immagine non deve far credere un fatto falso: un canestro realizzato non illustra un errore.

## 4. Come si lavora
**A. Idea → testo.** Verifica ogni fatto con 2 fonti (`comuni.md`). Se i dati di GG sono vecchi o non confermati, dillo prima di scrivere. Poi manda a GG, in un messaggio solo: il testo in un blocco di codice, la voce sintetica, la lista del materiale. Aspetta il suo ok sul testo prima che cerchi le clip.

**La lista del materiale** la prepari tu, con i link diretti: GG scarica e basta. Clip della partita: un video unico di highlights da 5-15 minuti, i momenti li cerchi tu. Atmosfera: link precisi da Pixabay, Mixkit, Pexels o Uppbeat, scelti con il browser; se la scena esatta non esiste, un'immagine che dà la stessa sensazione. Foto: 4-6, in alta qualità, fra cui un primo piano e una di spalle o a figura intera con sfondo scuro (per lo scontorno). Quello che si può disegnare non si chiede.

**Consegna del materiale:** trascinato in chat (500 MB a file, 20 file a chat, foto in uno zip). Non su Drive: il connettore non carica file oltre circa 7 MB, e lo scaricamento di quelli pesanti non è mai stato provato.

**B. Cartella di lavoro** (fuori dal repository), con `X=<repository>/strumenti/extra`:
```
mkdir -p ~/extra/<nome>/materiale            # copia qui clip e foto con nomi corti
python3 $X/fogli.py clip.mp4 foglio.jpg       # guarda la clip; poi 2-3 fotogrammi al secondo sui tratti buoni
python3 $X/scontorno.py foto.jpg materiale/nome.png x y l a    # e GUARDA nome_controllo.jpg
python3 $X/voce.py <cartella piper>           # da frasi.json a voce.wav e tempi.json (Piper: reel.md, punto 4b)
python3 $X/voce.py --intera registrazione.mp3  # al posto della riga sopra: voce registrata da GG o fatta con ElevenLabs, in un file solo
python3 lib.py $X                             # solo se usi la libreria dei reel (vedi l'esempio)
EXTRA=$X python3 film.py prova 0.1 3 8 15 ... # guarda prova.jpg PRIMA del render
EXTRA=$X python3 film.py video                # video.mp4, circa 5 minuti per 85 secondi: timeout di Bash 600000
```
**Voce definitiva:** con il video approvato, manda a GG anche l'audio con la sola voce: lui la rifà e la rimanda in un file unico. `voce.py --intera` riconosce le frasi dalle pause: controlla la tabella che stampa, poi rilancia `lib.py` e `film.py`. Il montaggio si adatta da solo.

Servono `opencv-python`, `numpy`, `Pillow`, `ffmpeg` e, per la libreria, `playwright`. L'audio originale di una clip si trova misurando il volume parola per parola (`pocketsphinx` aiuta): Claude non sente i suoni, quindi lo dice a GG.

**C. Il film.** Parti da `strumenti/extra/esempi/kobe-60/` (`frasi.json`, `lib.py`, `film.py`): copia e cambia. **I tempi si agganciano sempre alle frasi** (`inizio(n)`, `fine(n)`, `w(n)`), mai numeri scritti a mano: così, se cambia la voce o si aggiunge una frase, il montaggio si sposta da solo. Mattoni pronti in `motore.py`: `pieno`, `quadro`, `fotografia`, `dietro` (numero dietro la persona), `cartello`, `scaletta`, `numero`, `partitella`, `giri_di_campo`, `libreria`, `finale`; tutto il resto si disegna con `@scena`. Un mattone nuovo che serve due volte si aggiunge a `motore.py`.

**D. Controllo.** `film.py` stampa `ERRORE` (buchi fra le scene: da correggere sempre) e `AVVISO` (scritte fuori zona o troppo brevi). Poi guarda un foglio del video finito, un fotogramma ogni 1,5-2 secondi: scritte leggibili sullo sfondo, inizio di ogni clip senza lo stacco della scena prima, niente facce coperte. Audio: circa -14 LUFS, picco sotto -1 dB.

**E. Consegna.** Il video con `SendUserFile`, poi in poche righe: cosa c'è, cosa non hai potuto verificare (sincronia, passaggi audio), quali affermazioni sono opinione. Con il video vanno anche la caption in un blocco di codice (2-3 righe più 3-5 hashtag) e 3 hook per i Trial Reels, massimo 12 parole l'uno, come in `reel.md`. Alla prima versione chiedi in che secondo si è annoiato. Quando GG approva: riga della scheda `Idee video` a `fatto` con la data, `frasi.json` e `film.py` in `strumenti/extra/esempi/<nome>/` solo se insegnano qualcosa di nuovo.
