"""Scrive lib.json (tempi presi da tempi.json) e rende lib.mp4. Si lancia dopo voce.py, prima di film.py."""
import json, subprocess, sys
T = json.load(open('tempi.json')); i = lambda n: T[n][0]; Z = i(25) - .15; t = lambda n: round(i(n) - Z, 3)   # Z = secondo zero di lib.mp4
o = t(32); passi = lambda **k: k
json.dump({"durata": t(35) + .3, "capitoli": [
    {"titolo": "The usual session", "passi": [{"da": 0, "a": o - .1, "segni": {"a": t(26), "b": t(27), "c": t(28), "d": t(29)}, "els": [{"type": "steps", "items": [
        {"title": "Warm-up", "at": "a"}, {"title": "Drills", "at": "b"}, {"title": "A game", "at": "c"}, {"title": "Laps", "detail": "then everybody goes home", "at": "d"}]}]}]},
    {"titolo": "Change the order", "passi": [
        {"da": o - .1, "a": t(34), "segni": {"e": o + .1, "f": o + .22, "g": o + .34, "h": o + .7}, "els": [{"type": "rank", "hero": 1, "from": 4, "items": [
            {"label": "Warm-up", "display": "", "at": "e"}, {"label": "Laps", "display": "", "at": "f"}, {"label": "Drills", "display": "", "at": "g"}, {"label": "A game", "display": "", "at": "h"}]}]},
        {"da": t(34), "a": t(35) + .3, "els": [{"type": "stamp", "text": "PLAY LAST", "rot": -5}]}]}]}, open('lib.json', 'w'), indent=1)
sys.exit(subprocess.run([sys.executable, sys.argv[1] + '/libreria.py', 'lib.json', 'lib.mp4']).returncode)
