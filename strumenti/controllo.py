#!/usr/bin/env python3
"""controllo.py - controllo automatico dei contenuti GG on Sport prima del render.

Uso:
    python3 controllo.py n1.json n2.json n3.json      # caroselli (anche uno solo)
    python3 controllo.py reel/reel.json               # reel
    python3 controllo.py n1.json caption1.txt         # anche le caption (.txt)
    python3 controllo.py reel.json --timeline timeline.json
                                                      # reel + ritmo sui tempi veri:
                                                      # buchi sullo schermo, pagine vuote

Stampa ERRORE (da correggere sempre) e AVVISO (da guardare e decidere).
Esce con codice 1 se c'e' almeno un ERRORE: cosi' si vede subito se e' pulito.

Serve a non guardare tutti i PNG a grandezza piena: prende i refusi di
lunghezza, le slide mancanti, i loghi, i numeri incoerenti, i marker doppi
e le parole italiane rimaste. Il controllo visivo resta solo sulle copertine
e su quello che questo script segnala con un AVVISO.
"""

import json
import os
import re
import sys

ERRORI = []
AVVISI = []


def err(dove, msg):
    ERRORI.append("ERRORE   %-28s %s" % (dove, msg))


def avv(dove, msg):
    AVVISI.append("AVVISO   %-28s %s" % (dove, msg))


# ---------------------------------------------------------------- italiano
# Parole italiane che in un testo inglese non compaiono mai. Niente parole
# corte ambigue ("la" sta in "La Liga", "e" e "in" stanno in inglese).
ITALIANE = {
    "della", "delle", "degli", "dello", "dei", "dal", "dalla", "dalle",
    "nel", "nella", "nelle", "nello", "sul", "sulla", "sulle",
    "perche", "perché", "piu", "più", "cosi", "così", "anche", "quindi",
    "oppure", "invece", "mentre", "questo", "questa", "quello", "quella",
    "sono", "abbiamo", "hanno", "essere", "fare", "dice", "dire",
    "verdetto", "dipende", "dimmelo", "soldi", "squadra", "partita",
    "allenatore", "dirigente", "scommesse", "proprieta", "proprietà",
    "miliardi", "milioni", "stagione", "societa", "società",
}
# Nomi propri che contengono parole italiane: si togliono prima di cercare.
ECCEZIONI = [
    "la liga", "serie a", "lega serie a", "il sole", "la gazzetta",
    "calcio e finanza", "la casa", "della valle", "dei rossoneri",
]


def testo_slide(d):
    """Tutte le stringhe di una slide/capitolo, concatenate."""
    out = []

    def giu(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ("image", "focus", "logo", "logos", "photo",
                             "at", "type", "audio", "source"):
                    giu(v)
        elif isinstance(x, list):
            for v in x:
                giu(v)

    giu(d)
    return " ".join(out)


def cerca_italiano(dove, testo):
    t = testo.lower()
    for e in ECCEZIONI:
        t = t.replace(e, " ")
    trovate = sorted({w for w in re.findall(r"[a-zà-ù]+", t) if w in ITALIANE})
    if trovate:
        err(dove, "parole italiane nel testo inglese: %s" % ", ".join(trovate))


def parole(s):
    return len(re.findall(r"\S+", s or ""))


INVITI = ("save this", "send this", "share this", "tag a friend",
          "follow for more", "double tap")


def cerca_inviti(dove, testo):
    for invito in INVITI:
        if invito in testo.lower():
            err(dove, "invito vietato nel testo: %r" % invito)


def asterischi(dove, testo):
    n = testo.count("*")
    if n % 2:
        err(dove, "asterischi dispari: un *evidenziato* non si chiude")
    elif n > 4:
        avv(dove, "%d evidenziati: il massimo e' 2 per slide" % (n // 2))


# ---------------------------------------------------------------- grafici
GRAFICI = {"compare", "bars", "line", "donut", "h2h", "timeline", "split",
           "dots", "stat", "bignum", "cards"}


def controlla_grafico(dove, s):
    t = s.get("type")
    if t == "donut":
        v = s.get("value")
        if not isinstance(v, (int, float)) or not 0 <= v <= 100:
            err(dove, "donut: 'value' deve essere una percentuale 0-100 (ora: %r)" % v)
        d = str(s.get("display", ""))
        m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*%\s*", d)
        if m and isinstance(v, (int, float)):
            if abs(float(m.group(1).replace(",", ".")) - float(v)) > 0.01:
                err(dove, "donut: 'display' %s non corrisponde a 'value' %s "
                          "(il numero sale fino a value)" % (d, v))
    if t == "split":
        parts = s.get("parts") or []
        tot = sum(p.get("value", 0) for p in parts if isinstance(p.get("value"), (int, float)))
        if parts and abs(tot - 100) > 1.5:
            avv(dove, "split: le fette sommano %g, non 100" % tot)
        if not 2 <= len(parts) <= 5:
            err(dove, "split: servono da 2 a 5 fette (ora: %d)" % len(parts))
    if t == "bars":
        items = s.get("items") or []
        if not 3 <= len(items) <= 6:
            avv(dove, "bars: previste 3-6 voci (ora: %d)" % len(items))
    if t == "line":
        pts = s.get("points") or []
        if not 3 <= len(pts) <= 6:
            avv(dove, "line: previsti 3-6 punti (ora: %d)" % len(pts))
    if t == "timeline":
        for i, e in enumerate(s.get("events") or []):
            if parole(e.get("text")) > 10:
                err("%s ev.%d" % (dove, i + 1), "timeline: testo di %d parole, max 10"
                    % parole(e.get("text")))
    if t == "dots":
        n, hi = s.get("n"), s.get("hi")
        if isinstance(n, int) and n > 100:
            err(dove, "dots: 'n' e' %d, il massimo e' 100" % n)
        if isinstance(n, int) and isinstance(hi, int) and hi > n:
            err(dove, "dots: 'hi' (%d) e' maggiore di 'n' (%d)" % (hi, n))
    if t == "h2h":
        rows = s.get("rows") or []
        if not 2 <= len(rows) <= 4:
            avv(dove, "h2h: previste 2-4 voci (ora: %d)" % len(rows))
        for i, r in enumerate(rows):
            for lato in ("a", "b"):
                if not isinstance(r.get(lato), (int, float)):
                    err("%s voce %d" % (dove, i + 1),
                        "h2h: '%s' deve essere un numero (ora: %r)" % (lato, r.get(lato)))
    # display corti
    for chiave in ("display", "da", "db"):
        v = s.get(chiave)
        if isinstance(v, str) and len(v) > 9:
            err(dove, "'%s' = %r: %d caratteri, il massimo e' 9" % (chiave, v, len(v)))
    for gruppo in ("items", "points", "parts"):
        for i, it in enumerate(s.get(gruppo) or []):
            if not isinstance(it, dict):
                continue
            d = it.get("display")
            if isinstance(d, str) and len(d) > 9:
                err("%s voce %d" % (dove, i + 1),
                    "'display' = %r: %d caratteri, il massimo e' 9" % (d, len(d)))
            if parole(it.get("label")) > 5:
                err("%s voce %d" % (dove, i + 1),
                    "etichetta di %d parole, il massimo e' 5" % parole(it.get("label")))
    for lato in ("a", "b"):
        o = s.get(lato)
        if isinstance(o, dict) and parole(o.get("label")) > 5:
            err(dove, "etichetta '%s' di %d parole, il massimo e' 5"
                % (lato, parole(o.get("label"))))
    if t == "donut" and parole(s.get("label")) > 8:
        err(dove, "'label' di %d parole, il massimo e' 8" % parole(s.get("label")))
    if s.get("body") and parole(s["body"]) > 20:
        avv(dove, "frase di lettura di %d parole, consigliate max 20" % parole(s["body"]))


SCHEMI = {"flow", "versus", "facts", "roster"}  # solo caroselli (GG, 19 nov 2026)


def controlla_schema(dove, s):
    t = s.get("type")
    if t == "flow":
        st = s.get("steps") or []
        if not 2 <= len(st) <= 4:
            err(dove, "flow: servono 2-4 passi (ora: %d)" % len(st))
        for i, x in enumerate(st):
            if parole(x.get("head")) > 4:
                err("%s passo %d" % (dove, i + 1), "head di %d parole, max 4" % parole(x.get("head")))
            if parole(x.get("text")) > 14:
                err("%s passo %d" % (dove, i + 1), "text di %d parole, max 14" % parole(x.get("text")))
    if t == "versus":
        for lato in ("a", "b"):
            x = s.get(lato) or {}
            if not (x.get("name") and x.get("text")):
                err(dove, "versus: al lato '%s' servono name e text" % lato)
            if parole(x.get("text")) > 20:
                err(dove, "versus lato %s: %d parole, max 20" % (lato, parole(x.get("text"))))
    if t == "facts":
        it = s.get("items") or []
        if not 2 <= len(it) <= 4:
            err(dove, "facts: servono 2-4 numeri (ora: %d)" % len(it))
        for i, x in enumerate(it):
            if len(str(x.get("value", ""))) > 9:
                err("%s numero %d" % (dove, i + 1), "'value' %r oltre 9 caratteri" % x.get("value"))
            if parole(x.get("label")) > 8:
                err("%s numero %d" % (dove, i + 1), "label di %d parole, max 8" % parole(x.get("label")))
    if t == "roster":
        it = s.get("items") or []
        if not 2 <= len(it) <= 6:
            err(dove, "roster: servono 2-6 voci (ora: %d)" % len(it))
        for i, x in enumerate(it):
            if parole(x.get("note")) > 6:
                err("%s voce %d" % (dove, i + 1), "note di %d parole, max 6" % parole(x.get("note")))


# ---------------------------------------------------------------- carosello
def nomi_scoop(d):
    sc = d.get("scoop")
    if not sc:
        return []
    return [str(x) for x in (sc if isinstance(sc, list) else [sc]) if str(x).strip()]


def cita(testo, nomi):
    t = str(testo or "").lower()
    return any(n.lower() in t for n in nomi)


def controlla_scoop_carosello(nome, d, nomi):
    """Scoop di una testata a pagamento (GG, 30 nov 2026): attribuzione sempre visibile."""
    chi = " / ".join(nomi)
    slides = d.get("slides") or []
    if slides and not cita(testo_slide(slides[0]), nomi):
        err(nome + " sl.01", "scoop: la copertina deve nominare %s" % chi)
    wh = [s for s in slides if "what happened" in str(s.get("title", "")).lower()]
    if wh and not any(cita(testo_slide(s), nomi) for s in wh):
        err(nome, "scoop: la slide What happened deve dire chi lo riporta (%s)" % chi)
    for i, s in enumerate(slides):
        if s.get("source") and not cita(s.get("source"), nomi):
            err("%s sl.%02d" % (nome, i + 1), "scoop: la riga delle fonti deve contenere %s" % chi)


def controlla_scoop_caption(nome, testo, nomi):
    prima = testo.strip().split("\n")[0]
    if not cita(prima, nomi):
        err(nome, "scoop: la prima riga della caption deve nominare %s" % " / ".join(nomi))


def controlla_scoop_reel(nome, d, nomi):
    caps = d.get("chapters") or d.get("capitoli") or []
    inizio = [d.get("cover") or {}] + caps[:1]
    if not any(cita(json.dumps(x, ensure_ascii=False), nomi) for x in inizio):
        err(nome, "scoop: la cover o il primo capitolo (testo o voce) deve nominare %s"
            % " / ".join(nomi))


def numero_file(p):
    m = re.findall(r"\d+", p.split("/")[-1])
    return m[-1] if m else None


def controlla_carosello(path, d):
    nome = path.split("/")[-1]
    slides = d.get("slides") or []
    if not slides:
        err(nome, "nessuna slide")
        return []

    if not re.fullmatch(r"\d{2}\.\d{2}", str(d.get("date", ""))):
        err(nome, "'date' deve essere GG.MM (ora: %r)" % d.get("date"))

    n = len(slides)
    if not 6 <= n <= 10:
        err(nome, "%d slide: il carosello ne vuole da 6 a 10" % n)

    if slides[0].get("type") != "cover":
        err(nome, "la prima slide deve essere 'cover'")
    if slides[-1].get("type") != "end":
        err(nome, "l'ultima slide deve essere 'end'")

    titoli = [str(s.get("title", "")).lower() for s in slides]
    if not any("what happened" in t for t in titoli):
        err(nome, "manca la slide 'What happened'")
    if not any("how it works" in t for t in titoli):
        err(nome, "manca la slide 'How it works' (e' la lezione, obbligatoria)")
    # (GG, 19 nov 2026) opinioni solo dal Codice: se nessun articolo copre il tema, al posto
    # di "My take" c'e' "Your call", le due posizioni in un versus, senza opinione di GG
    finali = ("my take", "your call")
    if not any(str(s.get("tag", "")).lower() in finali for s in slides):
        err(nome, "manca la slide 'My take' (opinione da un articolo del Codice) o 'Your call' "
            "(le due posizioni, quando nessun articolo copre il tema)")
    if len(slides) >= 2 and str(slides[-2].get("tag", "")).lower() not in finali:
        avv(nome, "'My take' / 'Your call' dovrebbe essere la penultima slide")

    tipi_grafico = [s.get("type") for s in slides if s.get("type") in GRAFICI]
    if not tipi_grafico:
        err(nome, "nessun grafico: ne serve almeno uno per carosello")

    con_loghi = 0
    for i, s in enumerate(slides):
        dove = "%s sl.%02d" % (nome, i + 1)
        t = s.get("type")
        testo = testo_slide(s)
        cerca_italiano(dove, testo)
        cerca_inviti(dove, testo)
        asterischi(dove, testo)

        if t == "cover":
            if parole(s.get("title")) > 10:
                err(dove, "titolo di copertina di %d parole, il massimo e' 10"
                    % parole(s.get("title")))
            if parole(s.get("sub")) > 18:
                err(dove, "sottotitolo di %d parole, il massimo e' 18" % parole(s.get("sub")))
            if str(s.get("tag", "")) not in ("Money", "Power", "Culture"):
                err(dove, "tag di copertina: serve Money, Power o Culture (ora: %r)"
                    % s.get("tag"))
            if not s.get("image") and not s.get("logos"):
                avv(dove, "copertina senza foto: mettici i loghi dei soggetti (GG, 16 nov 2026). La foto si usa solo se il soggetto e' gia' in archivio")
        mytake = str(s.get("tag", "")).lower() == "my take"
        if t == "text" and parole(s.get("body")) > (30 if mytake else 25):
            err(dove, "corpo di %d parole, il massimo e' %d (GG, 19 nov 2026: troppo testo; "
                "usa 'points' o uno schema)" % (parole(s.get("body")), 30 if mytake else 25))
        if t == "text":
            for k, p in enumerate(s.get("points") or []):
                if parole(p) > 12:
                    err(dove, "punto %d di %d parole, max 12" % (k + 1, parole(p)))
        if t in GRAFICI:
            controlla_grafico(dove, s)
        if t in SCHEMI:
            controlla_schema(dove, s)
        if (t not in ("cover", "end") and t in {"text", "stat"} | GRAFICI | SCHEMI
                and str(s.get("tag", "")).lower() != "my take"):
            if not s.get("source"):
                avv(dove, "manca 'source'")

        ha_loghi = bool(s.get("logos")) or bool(s.get("logo"))
        for gruppo in ("items", "events"):
            if any(x.get("logo") for x in (s.get(gruppo) or [])):
                ha_loghi = True
        for lato in ("a", "b"):
            if isinstance(s.get(lato), dict) and s[lato].get("logo"):
                ha_loghi = True
        if ha_loghi:
            con_loghi += 1
            if i == n - 1:
                err(dove, "loghi sull'ultima slide: non si fa mai")

    if con_loghi < 2:
        err(nome, "solo %d slide con loghi: ne servono almeno 2-3" % con_loghi)

    # piu' schemi, meno testo (GG, 19 nov 2026)
    visive = sum(1 for s in slides if s.get("type") in GRAFICI | SCHEMI)
    if visive < 3:
        err(nome, "solo %d slide visive (grafici o schemi): ne servono almeno 3" % visive)
    paragrafi = sum(1 for s in slides if s.get("type") == "text" and s.get("body")
                    and not s.get("points") and str(s.get("tag", "")).lower() != "my take")
    if paragrafi > 1:
        err(nome, "%d slide di solo paragrafo oltre a My take: max 1. Usa 'points' o uno schema"
            % paragrafi)
    if not any(s.get("type") == "flow" for s in slides):
        avv(nome, "'How it works' non e' un flow: la lezione si spiega a passi, non a paragrafi")

    return tipi_grafico


# ---------------------------------------------------------------- numeri verificati
# (GG, 19 nov 2026) Ogni numero nelle slide deve venire dagli appunti verificati.
# L'agente copia in numeri.txt le righe "Numeri per il grafico" e "Fatti verificati"
# che usa, e lo passa con --numeri numeri.txt: un numero che non c'e' blocca il render.
def chiavi_numero(tok):
    """'1,994' '1.994' '1994' -> '1994'; '5,25%' e '5.25' -> '525'; '€70m' -> '70'."""
    return re.sub(r"[^\d]", "", tok).lstrip("0") or "0"


def numeri_in(testo):
    return {chiavi_numero(t) for t in re.findall(r"\d+(?:[.,]\d+)*", testo or "")}


def controlla_numeri(nome, d, permessi):
    slides = d.get("slides") or []
    for i, sl in enumerate(slides):
        dove = "%s sl.%02d" % (nome, i + 1)
        testo = testo_slide({k: v for k, v in sl.items() if k not in ("value", "n", "hi", "highlight", "cols", "a", "b", "rows", "items", "points", "parts", "events", "steps")})
        # nelle voci dei grafici contano i testi mostrati (display, da, db, label, text), non i "value"
        for gruppo in ("items", "points", "parts", "events", "steps", "rows"):
            for x in sl.get(gruppo) or []:
                if isinstance(x, dict):
                    testo += " " + " ".join(str(x.get(k, "")) for k in ("display", "da", "db", "label", "text", "head", "value" if sl.get("type") == "facts" else "_", "date", "note", "name"))
        for lato in ("a", "b"):
            x = sl.get(lato)
            if isinstance(x, dict):
                testo += " " + " ".join(str(x.get(k, "")) for k in ("display", "label", "text", "name"))
        fuori = sorted(n for n in numeri_in(testo) if len(n) >= 2 and n not in permessi)
        if fuori:
            err(dove, "numeri che non sono in --numeri (non verificati o arrotondati): %s. "
                "Toglili o usa il numero esatto degli appunti" % ", ".join(fuori))


# ---------------------------------------------------------------- reel
def catalogo_effetti():
    """Nomi degli effetti (strumenti/reel/effetti/catalogo.json, generato da catalogo.js)."""
    import json as _j
    for c in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "reel", "effetti", "catalogo.json"),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "effetti", "catalogo.json"),
              os.path.expanduser("~/gg-agenti/strumenti/reel/effetti/catalogo.json")):
        if os.path.exists(c):
            return _j.load(open(c, encoding="utf-8"))
    return None


ELEMENTI_MOTORE = {"bignum", "bars", "h2h", "split", "donut", "line", "timeline", "dots", "cards",
                   "text", "note", "logos", "term", "ledger", "photo"}


def controlla_effetti(nome, d):
    """Ogni nome di effetto deve esistere: un nome sbagliato non da' errore nel motore, torna muto allo standard."""
    cat = catalogo_effetti()
    if cat is None:
        return
    def chk(dove, kind, val, extra=()):
        if val and val not in cat.get(kind, {}) and val not in extra:
            err(dove, "%s '%s' non esiste (vedi strumenti/reel/effetti/EFFETTI.md)" % (kind, val))
    st = d.get("style") or {}
    chk(nome + " style.titles", "text", st.get("titles"), ("rise",))
    chk(nome + " style.transition", "trans", st.get("transition"), ("cut", "iris", "ring", "wipe", "rise"))
    chk(nome + " style.camera", "cam", st.get("camera"))
    chk(nome + " style.bg", "bg", st.get("bg"))
    chk(nome + " style.kar", "kar", st.get("kar"))
    chk(nome + " cover.anim", "text", (d.get("cover") or {}).get("anim"))
    for i, c in enumerate(d.get("chapters") or []):
        dove = "%s cap.%d" % (nome, i + 1)
        chk(dove, "text", c.get("titleAnim"), ("rise",))
        chk(dove, "trans", c.get("transition"), ("cut", "iris", "ring", "wipe", "rise"))
        chk(dove, "cam", c.get("camera"))
        chk(dove, "kar", c.get("kar"))
        for st_ in c.get("steps") or []:
            for e in st_.get("els") or []:
                t = e.get("type")
                if t not in ELEMENTI_MOTORE and t not in cat.get("els", {}):
                    err(dove, "elemento '%s' sconosciuto" % t)
                chk(dove, "enter", e.get("enter"))
                if t == "text": chk(dove, "text", e.get("anim"))
                if t == "bignum": chk(dove, "num", e.get("anim"))


def controlla_reel(path, d):
    nome = path.split("/")[-1]
    controlla_effetti(nome, d)
    controlla_loghi_reel(nome, d)
    _cat = catalogo_effetti() or {}
    GRAFICI_R = GRAFICI | {k for k, v in _cat.get("els", {}).items() if v.get("grafico")}
    if d.get("lang") != "en":
        err(nome, "manca \"lang\": \"en\" (ora: %r)" % d.get("lang"))

    caps = d.get("chapters") or d.get("capitoli") or []
    if not caps:
        err(nome, "nessun capitolo trovato ('chapters')")
        return

    # marker: unici fra elementi diversi (dentro un elemento lo stesso marker
    # si puo' ripetere, es. due righe di 'text' che compaiono insieme)
    proprietario = {}
    doppi = set()
    testo_tutto = [testo_slide(d.get("cover") or {}), testo_slide(d.get("outro") or {})]

    def marker_di(x, out):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("at", "id", "hiAt"):
                    for m in ([v] if isinstance(v, str) else (v or [])):
                        if isinstance(m, str) and m:
                            out.add(m)
                else:
                    marker_di(v, out)
        elif isinstance(x, list):
            for v in x:
                marker_di(v, out)

    def elementi(c):
        """gli els stanno dentro gli steps; accetta anche le forme vecchie"""
        out = list(c.get("elements") or []) + list(c.get("els") or [])
        for st in (c.get("steps") or []):
            out += list(st.get("els") or [])
        return out

    tipi = []
    ha_term = ha_ledger = False
    titoli = []
    for i, c in enumerate(caps):
        dove = "%s cap.%d" % (nome, i + 1)
        titoli.append(str(c.get("title", "")).strip().lower())
        testo_tutto.append(testo_slide(c))
        for j, e in enumerate(elementi(c)):
            chiave = "%s el.%d" % (dove, j + 1)
            miei = set()
            marker_di(e, miei)
            for m in miei:
                if m in proprietario and proprietario[m] != chiave:
                    doppi.add(m)
                proprietario.setdefault(m, chiave)
            t = e.get("type")
            if t == "term":
                ha_term = True
                if i == 0:
                    err(dove, "il 'term' non va nel primo capitolo (mai nel primo secondo)")
                if parole(e.get("term")) > 4:
                    err(dove, "'term' di %d parole, il massimo e' 4" % parole(e.get("term")))
                if parole(e.get("def")) > 20:
                    err(dove, "'def' di %d parole, il massimo e' 20" % parole(e.get("def")))
            elif t == "ledger":
                ha_ledger = True
                for col in ("wins", "loses"):
                    voci = e.get(col) or []
                    if not 2 <= len(voci) <= 3:
                        err(dove, "ledger '%s': %d voci, servono 2 o 3" % (col, len(voci)))
                    for v in voci:
                        if parole(v.get("text")) > 6:
                            err(dove, "ledger '%s': voce di %d parole, il massimo e' 6"
                                % (col, parole(v.get("text"))))
            elif t in GRAFICI_R:
                tipi.append(t)
                controlla_grafico(dove, e)

    visti = proprietario
    if doppi:
        err(nome, "marker usati da due elementi diversi (uno non apparira'): %s"
            % ", ".join(sorted(doppi)))
    controlla_step_deboli(nome, d)
    if not ha_term:
        err(nome, "manca l'elemento 'term' (key term): obbligatorio in ogni reel")
    if not ha_ledger:
        err(nome, "manca l'elemento 'ledger': obbligatorio in ogni reel")
    if not any("who wins" in t for t in titoli):
        err(nome, "manca il capitolo 'Who wins, who loses.'")
    # Capitolo finale: "My take." se un articolo del Codice copre il tema, altrimenti
    # "Your call." (le due posizioni, nessuna opinione di GG). Uno dei due, mai entrambi.
    finali = [i for i, t in enumerate(titoli) if "my take" in t or "your call" in t]
    ha_my = any("my take" in t for t in titoli)
    ha_your = any("your call" in t for t in titoli)
    if not finali:
        err(nome, "manca il capitolo finale: 'My take.' (opinione da un articolo del Codice) "
            "oppure 'Your call.' (negli appunti: nessun articolo → Your call)")
    elif ha_my and ha_your:
        err(nome, "ci sono sia 'My take.' sia 'Your call.': ne va uno solo, quello che dicono gli appunti")
    elif finali[-1] < len(titoli) - 2:
        avv(nome, "'%s' dovrebbe essere l'ultimo capitolo prima dell'outro"
            % ("My take." if ha_my else "Your call."))
    for t in set(tipi):
        if tipi.count(t) > 1:
            err(nome, "il grafico '%s' e' usato %d volte: nello stesso reel mai due volte"
                % (t, tipi.count(t)))

    outro = d.get("outro") or {}
    tit = outro.get("title")
    righe = tit if isinstance(tit, list) else str(tit or "").split("\n")
    if len(righe) > 2:
        err(nome + " outro", "titolo su %d righe: il massimo e' 2" % len(righe))
    for riga in righe:
        if len(str(riga)) > 18:
            avv(nome + " outro", "riga di %d caratteri: oltre ~18 rischia di coprire il sondaggio (%r)"
                % (len(str(riga)), riga))

    cerca_italiano(nome, " ".join(testo_tutto))
    cerca_inviti(nome, " ".join(testo_tutto))

    says = []
    for c in caps:
        for s in (c.get("steps") or []):
            if s.get("say"):
                says.append(s["say"])
    if not says:
        avv(nome, "nessun 'say' trovato: senza testo parlato i sottotitoli non si allineano")
    for s in says:
        if parole(re.sub(r"\{\w+\}", "", s)) > 26:
            avv(nome, "un 'say' di %d parole: una frase per step, corta (%r)"
                % (parole(s), s[:60]))
    # ogni {marker} dentro un 'say' deve corrispondere a un id o a un at
    citati = set()
    for s in says + [str((d.get("cover") or {}).get("say", "")),
                     str((d.get("outro") or {}).get("say", ""))]:
        citati |= set(re.findall(r"\{(\w+)\}", s))
    orfani = sorted(citati - set(visti))
    if orfani:
        err(nome, "marker citati in un 'say' ma senza elemento (non appariranno): %s"
            % ", ".join(orfani))
    # un elemento va segnalato solo se NESSUNO dei suoi marker e' citato
    per_elemento = {}
    for m, chi in visti.items():
        per_elemento.setdefault(chi, set()).add(m)
    muti = sorted(min(ms) for chi, ms in per_elemento.items() if not (ms & citati))
    if muti:
        avv(nome, "elementi senza marker nel 'say' (compaiono all'inizio dello step): %s"
            % ", ".join(muti))


# ---------------------------------------------------------------- ritmo del reel
# Un elemento "debole" (logo, nota a mano, foto) da solo non tiene lo schermo:
# lo spettatore vede una pagina quasi vuota e scorre via (GG, 10 nov 2026).
DEBOLI = {"logos", "note", "photo"}
BUCO_MAX = 4.0          # secondi massimi senza un elemento forte nuovo
INIZIO_CAP_MAX = 1.5    # secondi massimi di pagina con il solo titolo


def elementi_reel(c):
    out = list(c.get("elements") or []) + list(c.get("els") or [])
    for st in (c.get("steps") or []):
        out += list(st.get("els") or [])
    return out


def controlla_step_deboli(nome, d):
    for i, c in enumerate(d.get("chapters") or []):
        for j, st in enumerate(c.get("steps") or []):
            els = st.get("els") or []
            if els and all(e.get("type") in DEBOLI for e in els):
                err("%s cap.%d step %d" % (nome, i + 1, j + 1),
                    "lo step ha solo %s: da soli non tengono lo schermo, serve un "
                    "elemento vero (testo, grafico, numero)"
                    % "/".join(sorted({e.get("type") for e in els})))


def controlla_loghi_reel(nome, d):
    """Loghi obbligatori in 2-3 capitoli quando si nominano soggetti (reel.md)."""
    def ha_logo(x):
        if isinstance(x, dict):
            if x.get("type") == "logos" or x.get("logo") or x.get("logos"):
                return True
            return any(ha_logo(v) for v in x.values())
        if isinstance(x, list):
            return any(ha_logo(v) for v in x)
        return False
    caps = d.get("chapters") or []
    con = sum(1 for c in caps if ha_logo(c))
    if caps and con < 2:
        avv(nome, "loghi in %d capitoli: se il reel nomina club, leghe o aziende ne servono "
            "in 2-3 (reel.md). Se non ne nomina, ignora" % con)


DURATA_MIN, DURATA_MAX = 45, 90   # i format vanno da 50-70 a 60-85 secondi (reel.md)


def controlla_ritmo(nome, d, tl):
    """Misura, sui tempi veri, quanto resta lo schermo senza niente di nuovo."""
    dur = tl.get("duration")
    if isinstance(dur, (int, float)) and not DURATA_MIN <= dur <= DURATA_MAX:
        avv(nome, "durata %.0f secondi: i format vanno da 50 a 85. Controlla che sia voluto" % dur)
    segs = tl.get("segments") or []
    mark = {}
    for s in segs:
        for w in s.get("words") or []:
            for m in w.get("m") or []:
                mark[m] = w["start"]
            for m in w.get("m_after") or []:
                mark[m] = w["end"]

    def inizio_step(ci, si):
        for s in segs:
            if s.get("kind") == "step" and s.get("ci") == ci and s.get("si") == si:
                return s["start"]
        return None

    eventi = []      # (tempo, capitolo)
    inizi_cap = {}
    for ci, c in enumerate(d.get("chapters") or []):
        inizi_cap[ci] = inizio_step(ci, 0)
        for si, st in enumerate(c.get("steps") or []):
            t_step = inizio_step(ci, si)
            if t_step is None:
                continue
            for e in st.get("els") or []:
                tipo = e.get("type")
                if tipo in DEBOLI:
                    continue
                t0 = mark.get(e.get("id"), t_step)
                voci, passo = [], 0.6
                if tipo == "timeline":
                    voci, passo = e.get("events") or [], 0.9
                elif tipo == "bars":
                    voci, passo = e.get("items") or [], 0.35
                elif tipo in ("split",):
                    voci, passo = e.get("parts") or [], 0.5
                elif tipo == "cards":
                    voci, passo = e.get("items") or [], 0.5
                elif tipo == "h2h":
                    voci, passo = e.get("rows") or [], 0.6
                elif tipo == "ledger":
                    voci, passo = (e.get("wins") or []) + (e.get("loses") or []), 0.5
                elif isinstance(e.get("items"), list):
                    voci, passo = [v for v in e["items"] if isinstance(v, dict)], 0.5
                if tipo == "text":
                    ats = e.get("at") or []
                    for k, _ in enumerate(e.get("lines") or []):
                        a = ats[k] if k < len(ats) else None
                        eventi.append((mark.get(a, t0 + k * 0.6), ci))
                elif voci:
                    for k, v in enumerate(voci):
                        eventi.append((mark.get(v.get("at"), t0 + k * passo), ci))
                else:
                    eventi.append((t0, ci))
                if tipo == "dots" and e.get("hiAt") in mark:
                    eventi.append((mark[e["hiAt"]], ci))   # il pallino che si accende

    cover = next((s for s in segs if s.get("kind") == "cover"), None)
    outro = next((s for s in segs if s.get("kind") == "outro"), None)
    t_da = cover["vend"] if cover else 0.0
    t_a = outro["start"] if outro else tl.get("duration", 0)

    # pagina con il solo titolo all'inizio di ogni capitolo
    for ci, t_cap in inizi_cap.items():
        if t_cap is None:
            continue
        primi = [t for t, c in eventi if c == ci]
        if not primi:
            err("%s cap.%d" % (nome, ci + 1),
                "nessun elemento forte in tutto il capitolo: solo titolo per tutta la durata")
            continue
        vuoto = min(primi) - t_cap
        if vuoto > INIZIO_CAP_MAX:
            err("%s cap.%d" % (nome, ci + 1),
                "%.1fs di pagina con il solo titolo (da %.1fs a %.1fs): metti il primo "
                "elemento all'inizio della prima frase" % (vuoto, t_cap, min(primi)))

    # buchi fra un elemento forte e il successivo
    tempi = sorted({round(t, 2) for t, _ in eventi if t_da - 0.01 <= t <= t_a + 0.01})
    punti = [t_da] + tempi + [t_a]
    for a, b in zip(punti, punti[1:]):
        if b - a > BUCO_MAX:
            err(nome, "%.1fs senza niente di nuovo sullo schermo (da %.1fs a %.1fs): "
                "lo spettatore scorre via. Aggiungi un elemento o un marker in quel tratto"
                % (b - a, a, b))


# ---------------------------------------------------------------- caption
def controlla_caption(path, testo):
    nome = path.split("/")[-1]
    n = len(testo)
    if n > 2200:
        err(nome, "%d caratteri: Instagram taglia a 2.200" % n)
    elif not 1900 <= n <= 2150:
        avv(nome, "%d caratteri: la caption sta tra 1.900 e 2.150" % n)
    prima = testo.strip().split("\n")[0]
    if len(prima) > 125:
        err(nome, "prima riga di %d caratteri: oltre 125 non si vede prima di \"altro\"" % len(prima))
    cerca_inviti(nome, testo)
    cerca_italiano(nome, testo)
    if testo.count("📖") == 0:
        avv(nome, "non trovo la sezione 📖 Key terms")
    if "Sources:" not in testo:
        err(nome, "manca la riga 'Sources: testata, testata'")
    h = len(re.findall(r"(?<!\w)#\w+", testo))
    if not 4 <= h <= 6:
        avv(nome, "%d hashtag: la caption ne vuole 4-6" % h)


# ---------------------------------------------------------------- main
def main(paths):
    if not paths:
        print(__doc__)
        return 2
    timeline = None
    if "--timeline" in paths:
        k = paths.index("--timeline")
        timeline = paths[k + 1] if k + 1 < len(paths) else None
        paths = paths[:k] + paths[k + 2:]
    permessi = None
    if "--numeri" in paths:
        k = paths.index("--numeri")
        f_num = paths[k + 1] if k + 1 < len(paths) else ""
        paths = paths[:k] + paths[k + 2:]
        try:
            with open(f_num, encoding="utf-8") as f:
                permessi = numeri_in(f.read())
        except FileNotFoundError:
            err(f_num or "--numeri", "file dei numeri verificati non trovato")
    captions = [p for p in paths if p.endswith(".txt")]

    grafici_caroselli = {}
    testi_caption = {}
    scoop_per_numero = {}
    for p in paths:
        try:
            if p.endswith(".txt"):
                with open(p, encoding="utf-8") as f:
                    testi_caption[p] = f.read()
                controlla_caption(p, testi_caption[p])
                continue
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except FileNotFoundError:
            err(p, "file non trovato")
            continue
        except json.JSONDecodeError as e:
            err(p, "JSON non valido: %s" % e)
            continue

        if "chapters" in d or "capitoli" in d:
            controlla_reel(p, d)
            if nomi_scoop(d):
                controlla_scoop_reel(p.split("/")[-1], d, nomi_scoop(d))
            if timeline:
                try:
                    with open(timeline, encoding="utf-8") as f:
                        controlla_ritmo(p.split("/")[-1], d, json.load(f))
                except (FileNotFoundError, json.JSONDecodeError) as e:
                    err(timeline, "timeline non leggibile: %s" % e)
        elif "slides" in d:
            grafici_caroselli[p] = controlla_carosello(p, d)
            if nomi_scoop(d):
                controlla_scoop_carosello(p.split("/")[-1], d, nomi_scoop(d))
                scoop_per_numero[numero_file(p)] = nomi_scoop(d)
            if permessi is not None:
                controlla_numeri(p.split("/")[-1], d, permessi)
        else:
            err(p, "non riconosciuto: manca 'slides' (carosello) o 'chapters' (reel)")

    for p, testo in testi_caption.items():
        nomi = scoop_per_numero.get(numero_file(p))
        if nomi:
            controlla_scoop_caption(p.split("/")[-1], testo, nomi)

    if len(grafici_caroselli) == 3:
        primi = [g[0] for g in grafici_caroselli.values() if g]
        if len(set(primi)) < 3:
            err("i 3 caroselli", "i grafici principali sono %s: servono 3 tipi DIVERSI"
                % ", ".join(primi))
    elif grafici_caroselli and len(grafici_caroselli) < 3:
        avv("i 3 caroselli", "controllati solo %d caroselli: la regola dei 3 tipi "
            "diversi si verifica passandoli tutti e tre insieme" % len(grafici_caroselli))

    if grafici_caroselli and permessi is None:
        err("numeri", "manca --numeri numeri.txt: i numeri delle slide non sono stati confrontati "
            "con quelli verificati negli appunti (caroselli.md, punto 4c)")
    if grafici_caroselli and len(captions) < len(grafici_caroselli):
        err("caption", "controllate %d caption per %d caroselli: passale tutte (caption1.txt ...)"
            % (len(captions), len(grafici_caroselli)))

    for r in ERRORI:
        print(r)
    for r in AVVISI:
        print(r)
    print("\n%d ERRORE/I, %d AVVISO/I" % (len(ERRORI), len(AVVISI)))
    if not ERRORI and not AVVISI:
        print("Tutto pulito: puoi renderizzare.")
    return 1 if ERRORI else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
