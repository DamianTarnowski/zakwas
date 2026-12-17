"""E07: ocena odpowiedzi na różnorodne zadania. Ten sam sprawdzacz i ta sama piaskownica co od E03, z dodatkowymi typami.

    sedzia.py ZADANIA.jsonl ODPOWIEDZI.jsonl OCENY.jsonl [--robotnikow 12]

Odpowiedź: {"id", "tekst", ...}. Dobra, gdy wszystkie wyniki równe oczekiwanym (liczby rzeczywiste z tolerancją
1e-6, względną albo bezwzględną). BIN wskazuje zmienna E07_BIN; starego sprawdzacz-bin nie ruszamy.
"""
import argparse
import collections
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.environ.get("E07_KOD", "/mnt/ssd/zakwas/kod"))
import sprawdz

STARY = sprawdz.BIN
sprawdz.BIN = os.environ["E07_BIN"]
sprawdz.BWRAP[sprawdz.BWRAP.index(STARY)] = sprawdz.BIN


def rowne(a, b):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(rowne, a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        return type(a) is type(b) and a == b
    return a == b or (isinstance(a, float) or isinstance(b, float)) and math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6)


def zgodny(napis, oczekiwane, typ):
    if not napis.startswith("="):
        return False
    s = napis[1:]
    if typ == "string":
        return s == oczekiwane
    try:
        return rowne(json.loads(s), oczekiwane)
    except ValueError:  # NaN, nieskończoność albo wynik ucięty po 2000 znaków
        return False


def ocen(zadania, odpowiedzi, robotnikow=12):
    """Zwraca listę (dobrze, kategoria, szczegół) w kolejności odpowiedzi."""
    prace, klucze = {}, []
    for o in odpowiedzi:
        kod = sprawdz.wytnij_kod(o["tekst"])
        k = hashlib.sha256((o["id"] + "\0" + kod).encode()).hexdigest()
        klucze.append(k)
        prace.setdefault(k, sprawdz.praca(k, kod, zadania[o["id"]]))
    wyniki = sprawdz.uruchom(list(prace.values()), robotnikow) if prace else {}
    oceny = []
    for o, k in zip(odpowiedzi, klucze):
        w, z = wyniki[k], zadania[o["id"]]
        if w["werdykt"] != "ok":
            kat = w["werdykt"]
        elif all(zgodny(a, b, z["zwraca"]) for a, b in zip(w["wyniki"], z["oczekiwane"], strict=True)):
            kat = "dobrze"
        elif any(x.startswith("!") and x != "!null" for x in w["wyniki"]):
            kat = "wyjatek"
        else:
            kat = "zly-wynik"
        oceny.append((kat == "dobrze", kat, w["szczegol"][:200]))
    return oceny


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("zadania")
    ap.add_argument("odpowiedzi")
    ap.add_argument("oceny")
    ap.add_argument("--robotnikow", type=int, default=12)
    a = ap.parse_args()
    zad = {z["id"]: z for z in sprawdz.wczytaj(a.zadania)}
    odp = sprawdz.wczytaj(a.odpowiedzi)
    wyn = ocen(zad, odp, a.robotnikow)
    sprawdz.zapisz([{k: v for k, v in o.items() if k != "tekst"} | {"dobrze": d, "kategoria": k2, "szczegol": s}
                    for o, (d, k2, s) in zip(odp, wyn)], a.oceny)
    print(len(odp), "odpowiedzi;", dict(collections.Counter(k for _, k, _ in wyn).most_common()))
