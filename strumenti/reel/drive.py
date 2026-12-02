#!/usr/bin/env python3
"""drive.py - legge un file da Google Drive con l'account di servizio (workflow monta-reel.yml).

Uso (workflow):
    GG_DRIVE_KEY='<JSON della chiave>' python3 -I drive.py <ID> <uscita>        # file com'e'
    GG_DRIVE_KEY='<JSON della chiave>' python3 -I drive.py <ID> <uscita> csv    # foglio Google, primo foglio, in CSV

Uso (collaudo, senza rete):
    python3 -I drive.py --prova

La chiave si legge SOLO dalla variabile GG_DRIVE_KEY (il secret GDRIVE_SA_KEY del repository),
mai da un file del repository ne' dagli argomenti. Il JWT si firma con openssl (niente pacchetti
da installare) e il token chiesto a Google e' di sola lettura (drive.readonly): l'account di
servizio vede solo quello che GG ha condiviso con lui (la cartella Appunti del giorno).
Nessun file deve essere condiviso con chi ha il link.
Chiude con "OK: <byte> byte" oppure "ERRORE: <cosa>" (codice 1). Non stampa mai ID ne' token.
"""
import base64, json, os, shutil, subprocess, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request

SCOPE = "https://www.googleapis.com/auth/drive.readonly"
TOKEN_URI = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/drive/v3/files/"


def errore(msg):
    print("ERRORE: " + msg)
    sys.exit(1)


def b64(dati):
    return base64.urlsafe_b64encode(dati).rstrip(b"=")


def firma(pem, dati):
    """Firma RS256 con openssl. La chiave sta in un file 0600 in una cartella temporanea, poi si cancella."""
    cartella = tempfile.mkdtemp()
    try:
        chiave = os.path.join(cartella, "k.pem")
        fd = os.open(chiave, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(pem)
        r = subprocess.run(["openssl", "dgst", "-sha256", "-sign", chiave],
                           input=dati, capture_output=True)
        if r.returncode != 0 or not r.stdout:
            errore("firma con openssl non riuscita (chiave privata non valida?)")
        return r.stdout
    finally:
        shutil.rmtree(cartella, ignore_errors=True)


def jwt(chiave, adesso=None):
    adesso = int(adesso or time.time())
    testa = {"alg": "RS256", "typ": "JWT"}
    if chiave.get("private_key_id"):
        testa["kid"] = chiave["private_key_id"]
    corpo = {"iss": chiave["client_email"], "scope": SCOPE,
             "aud": chiave.get("token_uri") or TOKEN_URI, "iat": adesso, "exp": adesso + 3600}
    da_firmare = b64(json.dumps(testa).encode()) + b"." + b64(json.dumps(corpo).encode())
    return da_firmare + b"." + b64(firma(chiave["private_key"], da_firmare))


def leggi_chiave():
    testo = os.environ.get("GG_DRIVE_KEY", "").strip()
    if not testo:
        errore("manca la chiave dell'account di servizio (secret GDRIVE_SA_KEY)")
    try:
        chiave = json.loads(testo)
    except ValueError:
        errore("il secret GDRIVE_SA_KEY non e' un JSON valido (va incollato il file .json intero)")
    if chiave.get("type") != "service_account" or not chiave.get("client_email") or not chiave.get("private_key"):
        errore("il secret GDRIVE_SA_KEY non e' la chiave JSON di un account di servizio")
    return chiave


def motivo(e):
    try:
        dati = json.loads(e.read().decode("utf-8", "replace"))
        err = dati.get("error")
        if isinstance(err, dict):
            return err.get("message") or str(err.get("status"))
        return dati.get("error_description") or str(err)
    except Exception:
        return "risposta senza dettagli"


def token(chiave):
    corpo = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                    "assertion": jwt(chiave).decode()}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(chiave.get("token_uri") or TOKEN_URI, corpo),
                                    timeout=60) as r:
            return json.loads(r.read())["access_token"]
    except urllib.error.HTTPError as e:
        errore("Google non da' il token (HTTP %d: %s): chiave revocata o account di servizio cancellato?"
               % (e.code, motivo(e)))
    except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
        errore("token non ottenuto: %s" % e)


def scarica(id_file, uscita, csv=False):
    if not id_file.replace("-", "").replace("_", "").isalnum():
        errore("ID non valido")
    chiave = leggi_chiave()
    tok = token(chiave)
    if csv:
        url = API + id_file + "/export?mimeType=text%2Fcsv"
    else:
        url = API + id_file + "?alt=media&supportsAllDrives=true"
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
    for tentativo in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=300) as r, open(uscita, "wb") as f:
                shutil.copyfileobj(r, f)
            break
        except urllib.error.HTTPError as e:
            m = motivo(e)
            if e.code == 404:
                errore("file non trovato: cestinato, oppure la cartella Appunti del giorno non e' "
                       "condivisa con %s" % chiave["client_email"])
            if e.code == 403 and ("has not been used" in m or "disabled" in m):
                errore("Google Drive API non attiva nel progetto dell'account di servizio (%s)" % m)
            if e.code >= 500 and tentativo == 1:
                time.sleep(10)
                continue
            errore("Drive risponde HTTP %d: %s" % (e.code, m))
        except (urllib.error.URLError, OSError) as e:
            if tentativo == 1:
                time.sleep(10)
                continue
            errore("scarico non riuscito: %s" % e)
    print("OK: %d byte" % os.path.getsize(uscita))


def prova():
    """Collaudo senza rete: chiave finta generata al volo, JWT firmato e verificato con openssl."""
    cartella = tempfile.mkdtemp()
    try:
        priv, pub, dati, sig = (os.path.join(cartella, n) for n in ("p.pem", "q.pem", "d", "s"))
        subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048",
                        "-out", priv], check=True, capture_output=True)
        subprocess.run(["openssl", "pkey", "-in", priv, "-pubout", "-out", pub], check=True, capture_output=True)
        chiave = {"type": "service_account", "client_email": "prova@progetto.iam.gserviceaccount.com",
                  "private_key": open(priv).read(), "private_key_id": "abc"}
        t = jwt(chiave, 1764600000).split(b".")
        if len(t) != 3:
            errore("JWT con %d parti" % len(t))
        pad = lambda s: s + b"=" * (-len(s) % 4)
        testa = json.loads(base64.urlsafe_b64decode(pad(t[0])))
        corpo = json.loads(base64.urlsafe_b64decode(pad(t[1])))
        if testa != {"alg": "RS256", "typ": "JWT", "kid": "abc"}:
            errore("testa del JWT sbagliata: %s" % testa)
        if corpo["scope"] != SCOPE or corpo["aud"] != TOKEN_URI or corpo["exp"] - corpo["iat"] != 3600:
            errore("corpo del JWT sbagliato: %s" % corpo)
        open(dati, "wb").write(t[0] + b"." + t[1])
        open(sig, "wb").write(base64.urlsafe_b64decode(pad(t[2])))
        r = subprocess.run(["openssl", "dgst", "-sha256", "-verify", pub, "-signature", sig, dati],
                           capture_output=True, text=True)
        if "Verified OK" not in r.stdout:
            errore("firma del JWT non valida")
    finally:
        shutil.rmtree(cartella, ignore_errors=True)
    os.environ["GG_DRIVE_KEY"] = "{non json"
    r = subprocess.run([sys.executable, "-I", __file__, "1AbCdEfGhIjKlMnOpQrStUvWxYz012345", os.devnull],
                       capture_output=True, text=True, env=os.environ)
    if r.returncode != 1 or "non e' un JSON valido" not in r.stdout:
        errore("una chiave rotta non viene segnalata: %s" % r.stdout.strip())
    print("DRIVE OK: JWT firmato e verificato, chiave rotta segnalata")


if __name__ == "__main__":
    if sys.argv[1:] == ["--prova"]:
        prova()
    elif len(sys.argv) in (3, 4) and (len(sys.argv) == 3 or sys.argv[3] == "csv"):
        scarica(sys.argv[1], sys.argv[2], csv=len(sys.argv) == 4)
    else:
        print(__doc__)
        sys.exit(2)
