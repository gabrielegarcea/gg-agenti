#!/usr/bin/env python3
"""GG on Sport — elenco delle notizie del giorno dai feed delle testate.

Lo lancia la GitHub Action `.github/workflows/notizie.yml` ogni mattina prima della
Ricerca. Scrive SOLO titolo, data, testata e link: mai il testo degli articoli
(il repository e' pubblico).

Uso:
    python3 strumenti/notizie.py strumenti/feed.txt notizie/2026-12-01.md [notizie/2026-11-30.md]

L'Action gira ogni 3 ore. Ogni giro ACCUMULA: tiene le voci gia' nel file del giorno
(o, al primo giro del giorno, quelle del file di ieri passato come terzo argomento),
aggiunge le nuove, toglie i doppioni (stesso link) e quelle piu' vecchie di 7 giorni.
Cosi' un feed corto (Calcio e Finanza da' solo le ultime 6 voci) non perde niente fra un giro e l'altro.

`feed.txt`: una riga per feed, `Testata | indirizzo`; le righe che iniziano con # sono note.
Esce sempre con 0: un feed che non risponde e' una riga "errore" nel file, non un blocco.
"""

import datetime as dt
import email.utils
import re
import sys
import urllib.request

try:
    from defusedxml import ElementTree as ET  # nella Action si installa
except ImportError:  # in locale basta la libreria standard
    import xml.etree.ElementTree as ET

ORE_RECENTI = 36
GIORNI = 7
UA = "Mozilla/5.0 (compatible; GGonSport-notizie/1.0; +https://github.com/gabrielegarcea/gg-agenti)"


def leggi_feed_txt(path):
    out = []
    for riga in open(path, encoding="utf-8"):
        riga = riga.strip()
        if not riga or riga.startswith("#") or "|" not in riga:
            continue
        nome, url = [x.strip() for x in riga.split("|", 1)]
        out.append((nome, url))
    return out


def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def senza_ns(tag):
    return tag.split("}", 1)[-1].lower()


def figlio(el, *nomi):
    for c in el:
        if senza_ns(c.tag) in nomi:
            return c
    return None


def data_di(testo):
    if not testo:
        return None
    testo = testo.strip()
    try:
        d = email.utils.parsedate_to_datetime(testo)
    except (TypeError, ValueError):
        d = None
    if d is None:
        try:
            d = dt.datetime.fromisoformat(testo.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def pulisci(t):
    return re.sub(r"\s+", " ", (t or "")).strip()


def voci(xml):
    """(titolo, data, link) da un feed RSS o Atom. Niente descrizioni."""
    radice = ET.fromstring(xml)
    out = []
    for el in radice.iter():
        tag = senza_ns(el.tag)
        if tag not in ("item", "entry"):
            continue
        t = figlio(el, "title")
        titolo = pulisci(t.text if t is not None else "")
        d = figlio(el, "pubdate", "published", "updated", "date")
        quando = data_di(d.text if d is not None else None)
        link = ""
        for c in el:
            if senza_ns(c.tag) == "link":
                link = (c.get("href") or c.text or "").strip()
                if link and c.get("rel") in (None, "alternate"):
                    break
        if titolo and link:
            out.append((titolo, quando, link))
    return out


RIGA = re.compile(r"^- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC · \*\*(.+?)\*\* · (.*) · (\S+)$")


def leggi_precedenti(path):
    """Le voci gia' scritte in un file del giorno: {link: (data, testata, titolo)} e i giri fatti."""
    voci_vecchie, giri = {}, []
    try:
        testo = open(path, encoding="utf-8").read()
    except (FileNotFoundError, TypeError):
        return voci_vecchie, giri
    for riga in testo.splitlines():
        m = RIGA.match(riga.strip())
        if m:
            quando = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
            voci_vecchie[m.group(4)] = (quando, m.group(2), m.group(3))
        elif riga.startswith("Giri di oggi (UTC):"):
            giri = [g.strip() for g in riga.split(":", 1)[1].split(",") if g.strip()]
    return voci_vecchie, giri


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    feed, dest = argv[1], argv[2]
    ieri = argv[3] if len(argv) > 3 else None
    adesso = dt.datetime.now(dt.timezone.utc)
    stato = []
    tutte, giri = leggi_precedenti(dest)       # {link: (data, testata, titolo)}
    if not tutte and not giri:                 # primo giro del giorno: si parte da ieri
        tutte, _ = leggi_precedenti(ieri)
    prima = len(tutte)
    giri.append(adesso.strftime("%H:%M"))
    for nome, url in leggi_feed_txt(feed):
        try:
            lista = voci(scarica(url))
        except Exception as e:  # noqa: BLE001 — un feed rotto non ferma gli altri
            stato.append("| %s | errore | %s |" % (nome, pulisci(str(e))[:80]))
            continue
        nuove = senza_data = 0
        for titolo, quando, link in lista:
            if quando is None:
                senza_data += 1
                continue
            if link not in tutte:
                nuove += 1
            tutte[link] = (quando, nome, titolo.replace("|", "/").replace(" · ", " - "))
        stato.append("| %s | ok | %d voci nel feed · %d nuove in questo giro%s |" % (
            nome, len(lista), nuove, " · %d senza data (scartate)" % senza_data if senza_data else ""))

    recenti, settimana = [], []
    for link, (quando, nome, titolo) in tutte.items():
        eta = adesso - quando
        riga = (quando, "- %s UTC · **%s** · %s · %s" % (
            quando.strftime("%Y-%m-%d %H:%M"), nome, titolo, link))
        if eta <= dt.timedelta(hours=ORE_RECENTI):
            recenti.append(riga)
        elif eta <= dt.timedelta(days=GIORNI):
            settimana.append(riga)
    recenti.sort(reverse=True)
    settimana.sort(reverse=True)
    righe = [
        "# Notizie dai feed — %s" % adesso.strftime("%Y-%m-%d"),
        "",
        "Aggiornato alle %s UTC. Solo titolo, data, testata e link: nessun testo degli articoli." % adesso.strftime("%H:%M"),
        "Giri di oggi (UTC): %s" % ", ".join(giri),
        "Le date sono quelle dichiarate dal feed: la data vera si controlla nell'articolo.",
        "",
        "## Ultime %d ore (%d)" % (ORE_RECENTI, len(recenti)),
    ] + [r for _, r in recenti] + [
        "",
        "## Da %d ore a %d giorni (%d)" % (ORE_RECENTI, GIORNI, len(settimana)),
    ] + [r for _, r in settimana] + [
        "",
        "## Stato dei feed (ultimo giro)",
        "| Testata | Stato | Dettaglio |",
        "|---|---|---|",
    ] + stato + [""]
    with open(dest, "w", encoding="utf-8") as f:
        f.write("\n".join(righe))
    print("%s: %d voci nelle 36 ore, %d fino a 7 giorni (%d nuove), %d feed (%d in errore)" % (
        dest, len(recenti), len(settimana), len(recenti) + len(settimana) - prima if prima else len(recenti) + len(settimana),
        len(stato), sum(1 for s in stato if "| errore |" in s)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
