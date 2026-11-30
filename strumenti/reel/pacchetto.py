#!/usr/bin/env python3
"""pacchetto.py - il pacchetto del reel da montare su GitHub (render su GitHub Actions).

Uso (agente Reel, secondo tempo):
    python3 -I ~/gg-agenti/strumenti/reel/pacchetto.py crea ~/ggm/lavoro/reel.json ~/pacchetto.zip

    Mette nello zip il reel.json e tutti i file che nomina (voce, foto, loghi), con i percorsi
    relativi alla HOME (ggm/lavoro/..., gg/foto/...), cosi' su GitHub i "../../gg/foto/x.png"
    del reel.json funzionano uguali. I percorsi assoluti nel reel.json diventano relativi.
    Chiude con "PACCHETTO OK: <n> file, <MB> MB" oppure "ERRORE: <cosa>" (codice 1).

Uso (workflow monta-reel.yml):
    python3 -I pacchetto.py estrai pacchetto.zip <HOME>

    Estrae solo dentro <HOME>/ggm/lavoro e <HOME>/gg, niente percorsi assoluti, niente "..".
"""
import json, os, sys, zipfile

MAX_MB = 60
AMMESSI = ("ggm/lavoro/", "gg/")


def errore(msg):
    print("ERRORE: " + msg)
    sys.exit(1)


def crea(reel_json, uscita):
    home = os.path.realpath(os.path.expanduser("~"))
    reel_json = os.path.realpath(reel_json)
    base = os.path.dirname(reel_json)
    if os.path.relpath(base, home) != os.path.join("ggm", "lavoro"):
        errore("il reel.json deve stare in ~/ggm/lavoro (e' in %s)" % base)
    cfg = json.load(open(reel_json, encoding="utf-8"))
    audio = cfg.get("audio", "")
    if not audio:
        errore("manca il campo audio nel reel.json")
    if os.path.basename(audio).startswith("voce-guida"):
        errore("audio = voce guida (sono solo blocchi di suono): metti la voce di GG o voce-GG.MM.m4a")

    file = {}  # nome nello zip -> percorso vero

    def visita(v):
        if isinstance(v, dict):
            return {k: visita(x) for k, x in v.items()}
        if isinstance(v, list):
            return [visita(x) for x in v]
        if isinstance(v, str) and v and len(v) < 400 and "\n" not in v:
            p = v if os.path.isabs(v) else os.path.join(base, v)
            if os.path.isfile(p):
                vero = os.path.realpath(p)
                rel = os.path.relpath(vero, home).replace(os.sep, "/")
                if rel.startswith("..") or not rel.startswith(AMMESSI):
                    errore("file fuori da ~/ggm/lavoro e ~/gg: %s (copialo in ~/ggm/lavoro)" % v)
                file[rel] = vero
                return os.path.relpath(vero, base).replace(os.sep, "/")
        return v

    nuovo = visita(cfg)
    a = nuovo["audio"]
    if not os.path.isfile(os.path.join(base, a)):
        errore("file audio non trovato: %s" % audio)
    tot = sum(os.path.getsize(p) for p in file.values())
    if tot > MAX_MB * 1024 * 1024:
        errore("pacchetto di %.0f MB, oltre %d MB: controlla le foto" % (tot / 1048576, MAX_MB))
    with zipfile.ZipFile(uscita, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ggm/lavoro/reel.json", json.dumps(nuovo, ensure_ascii=False, indent=1))
        for rel, vero in sorted(file.items()):
            if rel != "ggm/lavoro/reel.json":
                z.write(vero, rel)
    print("audio: " + a)
    for rel in sorted(file):
        print("  " + rel)
    print("PACCHETTO OK: %d file, %.1f MB -> %s" % (len(file) + 1, os.path.getsize(uscita) / 1048576, uscita))


def estrai(zip_path, home):
    home = os.path.realpath(home)
    if not zipfile.is_zipfile(zip_path):
        errore("il file scaricato non e' uno zip (Drive ha risposto con una pagina? link non condiviso?)")
    with zipfile.ZipFile(zip_path) as z:
        tot = 0
        for m in z.infolist():
            n = m.filename
            if m.is_dir():
                continue
            if n.startswith("/") or "\\" in n or ".." in n.split("/") or not n.startswith(AMMESSI):
                errore("percorso non ammesso nel pacchetto: %s" % n)
            if (m.external_attr >> 16) & 0o170000 == 0o120000:
                errore("link simbolico nel pacchetto: %s" % n)
            tot += m.file_size
            if tot > MAX_MB * 1024 * 1024 * 2:
                errore("pacchetto troppo grande")
            dest = os.path.realpath(os.path.join(home, n))
            if not dest.startswith(home + os.sep):
                errore("percorso non ammesso nel pacchetto: %s" % n)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(m) as src, open(dest, "wb") as out:
                out.write(src.read())
            print("  " + n)
    if not os.path.isfile(os.path.join(home, "ggm", "lavoro", "reel.json")):
        errore("nel pacchetto manca ggm/lavoro/reel.json")
    print("ESTRATTO")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "crea":
        crea(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "estrai":
        estrai(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
