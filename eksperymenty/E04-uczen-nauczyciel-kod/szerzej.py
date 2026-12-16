#!/usr/bin/env python3
"""E04: kontrola wyniku ostrzejszym sędzią (uruchamiać na R620 w /mnt/ssd/zakwas, jako kod/e04-szerzej.py).

    python3 kod/e04-szerzej.py [--json wyniki/E04/szerzej/zestawienie.json]

Napisany 16.12.2026 PO poznaniu wyniku E04, poza kartą. Niczego nie rozstrzyga: rozstrzygnięcie daje
analiza.py według karty. Odpowiada na dwa pytania opisowe:
1. czy różnica U1 − U0 zostaje, gdy odpowiedź przyjętą przez 12 testów z karty sprawdzimy jeszcze na
   szerszych wejściach (narzędzie z E03b; pliki wyniki/E04/szerzej/z<S>-<U>-test-<część>.szerzej.jsonl),
2. jak ta różnica rozkłada się na szablony znane i zarezerwowane (osobne przedziały).
"""
import argparse
import json
import pathlib
import statistics
import sys

sys.path.insert(0, "kod")
from porownanie import porownaj, przedzial  # noqa: E402

W = pathlib.Path("wyniki/E04")
T = pathlib.Path("dane/e03")
ZIARNA = [1, 2, 3]
CZESCI = ["znane", "nowe"]


def wczytaj(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def trafienia(s, u, zadania):
    """({id: bool} według karty, {id: bool} przy ostrzejszym sędzim, błędnie przyjęte po częściach)."""
    karta, ostro, bledne = {}, {}, {}
    for c in CZESCI:
        oceny = wczytaj(W / f"z{s}" / u / f"test-{c}.oceny.jsonl")
        szerzej = {x["id"]: x for x in wczytaj(W / "szerzej" / f"z{s}-{u}-test-{c}.szerzej.jsonl")}
        if {o["id"] for o in oceny} != set(zadania[c]):
            sys.exit(f"ziarno {s} {u} {c}: oceny nie pokrywają zadań testu")
        if set(szerzej) != {o["id"] for o in oceny if o["dobrze"]}:
            sys.exit(f"ziarno {s} {u} {c}: kontrola nie pokrywa dokładnie odpowiedzi przyjętych przez sędziego z karty")
        for o in oceny:
            karta[o["id"]] = bool(o["dobrze"])
            ostro[o["id"]] = bool(o["dobrze"]) and bool(szerzej[o["id"]]["dobrze_szerzej"])
        bledne[c] = sum(not x["dobrze_szerzej"] for x in szerzej.values())
    return karta, ostro, bledne


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    args = ap.parse_args()
    zadania = {c: {z["id"]: z for z in wczytaj(T / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    warstwy = [list(zadania[c]) for c in CZESCI]
    ids = warstwy[0] + warstwy[1]
    t = {(u, s): trafienia(s, u, zadania) for u in ("U0", "U1") for s in ZIARNA}

    wynik = {"skutecznosc": {}, "roznice": {}}
    print("skuteczność na teście: sędzia z karty → ostrzejszy; błędnie przyjęte (znane + zarezerwowane)")
    for s in ZIARNA:
        for u in ("U0", "U1"):
            k, o, b = t[(u, s)]
            a, c = 100 * sum(k.values()) / len(ids), 100 * sum(o.values()) / len(ids)
            wynik["skutecznosc"][f"{u} z{s}"] = {"karta": round(a, 1), "ostrzejszy": round(c, 1), "blednie_przyjete": b}
            print(f"  ziarno {s} {u}: {a:.1f}% → {c:.1f}%; {b['znane']} + {b['nowe']}")

    for ktory, nr in (("sędzia z karty", 0), ("ostrzejszy sędzia", 1)):
        pary = [(t[("U1", s)][nr], t[("U0", s)][nr]) for s in ZIARNA]
        wynik["roznice"][ktory] = porownaj(f"U1 − U0, {ktory} (te same cztery warunki co w karcie, tu tylko opisowo)", pary, warstwy, 3.0, True)
        # Osobno szablony znane: różnice po ziarnach i przedział z losowania zadań tej części.
        znane = warstwy[0]
        po = [100 * sum(a[i] - b[i] for i in znane) / len(znane) for a, b in pary]
        lo, hi = przedzial({i: statistics.mean(a[i] - b[i] for a, b in pary) for i in znane}, [znane])
        wynik["roznice"][ktory]["na_szablonach_znanych"] = {"po_ziarnach": [round(x, 1) for x in po], "srednia": round(statistics.mean(po), 1),
                                                           "odchylenie_ziaren": round(statistics.stdev(po), 1), "przedzial95": [round(lo, 1), round(hi, 1)]}
        nowe = warstwy[1]
        pn = [100 * sum(a[i] - b[i] for i in nowe) / len(nowe) for a, b in pary]
        wynik["roznice"][ktory]["na_szablonach_nowych_po_ziarnach"] = [round(x, 1) for x in pn]
        print(f"  na szablonach znanych: po ziarnach {[round(x, 1) for x in po]}, średnia {statistics.mean(po):+.1f}, "
              f"odchylenie {statistics.stdev(po):.1f}, 95% przedział [{lo:+.1f}; {hi:+.1f}]")
        print(f"  na szablonach zarezerwowanych po ziarnach: {[round(x, 1) for x in pn]}, odchylenie {statistics.stdev(pn):.1f}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
