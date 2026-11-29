#!/usr/bin/env python3
"""Test di controllo.py. Si lancia da qualsiasi cartella:

    python3 strumenti/test_controllo.py

Verifica il capitolo finale del reel: "My take." quando un articolo del Codice
copre il tema, "Your call." quando gli appunti dicono "nessun articolo → Your call".
"""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controllo  # noqa: E402


def reel(finale):
    """Un reel minimo e valido; 'finale' e' il titolo del capitolo prima dell'outro."""
    def cap(titolo, els, say):
        return {"title": titolo, "steps": [{"say": say, "els": els}]}
    return {
        "lang": "en",
        "cover": {"title": "Who pays the bill"},
        "chapters": [
            cap("What happened.", [{"type": "text", "lines": ["A club sold a stake"]},
                                   {"type": "logos", "items": ["A", "B"]}],
                "A club sold a minority stake this week"),
            cap("How it works.", [{"type": "term", "term": "Minority stake",
                                   "def": "You own a *slice*, someone else decides."},
                                  {"type": "logos", "items": ["A"]}],
                "Your slice of the pizza is yours but somebody else picks the toppings"),
            cap("Who wins, who loses.", [{"type": "ledger",
                                          "wins": [{"text": "The owner: cash"}, {"text": "The club: debt paid"}],
                                          "loses": [{"text": "Fans: less say"}, {"text": "Rivals: a richer club"}]}],
                "The owner gets cash and the fans get less say"),
            cap(finale, [{"type": "text", "lines": ["Two readings"]}],
                "One side says it saves the club the other says it sells it"),
        ],
        "outro": {"title": "Your take?"},
    }


def finali(d):
    """Gli ERRORI e gli AVVISI di controllo.py che parlano del capitolo finale."""
    controllo.ERRORI.clear()
    controllo.AVVISI.clear()
    controllo.controlla_reel("reel.json", copy.deepcopy(d))
    tutto = controllo.ERRORI + controllo.AVVISI
    return [r for r in tutto if "my take" in r.lower() or "your call" in r.lower()]


class CapitoloFinaleReel(unittest.TestCase):
    def test_your_call_basta(self):
        # Il bug del 28 nov 2026: con "Your call." il controllo chiedeva comunque "My take."
        self.assertEqual(finali(reel("Your call.")), [])

    def test_my_take_basta(self):
        self.assertEqual(finali(reel("My take.")), [])

    def test_nessuno_dei_due_e_un_errore(self):
        righe = finali(reel("The end."))
        self.assertTrue(any(r.startswith("ERRORE") for r in righe), righe)

    def test_tutti_e_due_e_un_errore(self):
        d = reel("My take.")
        d["chapters"].insert(3, copy.deepcopy(d["chapters"][3]))
        d["chapters"][3]["title"] = "Your call."
        righe = finali(d)
        self.assertTrue(any(r.startswith("ERRORE") and "sia" in r for r in righe), righe)

    def test_your_call_lontano_dalla_fine_e_un_avviso(self):
        d = reel("Your call.")
        d["chapters"].append({"title": "What next.", "steps": [
            {"say": "Next season the rule changes again", "els": [{"type": "text", "lines": ["2027"]}]}]})
        d["chapters"].append({"title": "One more thing.", "steps": [
            {"say": "And the league is watching closely", "els": [{"type": "text", "lines": ["Watch"]}]}]})
        righe = finali(d)
        self.assertTrue(righe and all(r.startswith("AVVISO") for r in righe), righe)


class CarosselloYourCall(unittest.TestCase):
    """Nei caroselli 'Your call' era gia' accettato: resta cosi'."""
    def test_tag_your_call_accettato(self):
        controllo.ERRORI.clear()
        controllo.AVVISI.clear()
        d = {"slides": [
            {"type": "cover", "title": "x"},
            {"type": "text", "title": "What happened", "body": "x"},
            {"type": "text", "title": "How it works", "body": "x"},
            {"type": "versus", "tag": "Your call", "title": "Two ways to read it"},
            {"type": "end"}]}
        controllo.controlla_carosello("n1.json", d)
        self.assertFalse([r for r in controllo.ERRORI if "manca la slide 'my take'" in r.lower()])


if __name__ == "__main__":
    unittest.main(verbosity=2)
