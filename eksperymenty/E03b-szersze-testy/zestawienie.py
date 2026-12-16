#!/usr/bin/env python3
"""Zestawienie E03b (uruchamiać na R620 w /mnt/ssd/zakwas, jako kod/e03b-zestawienie.py).

    python3 kod/e03b-zestawienie.py [--czastkowe] [--json wyniki/E03b/zestawienie.json]

Część 1: z plików wyniki/E03b/z<S>-pula.{podsumowanie.json,szerzej.jsonl} i ocen prób M0 wypisuje, ile
przyjętych prób M0 na pulach odpada na szerszych wejściach (wszystkie przyjęte próby i przykłady SW,
czyli pierwsza przyjęta próba każdego zadania).

Część 2: dla M0 i uczniów E03 łączy oceny sędziego z karty (wyniki/E03/.../test-*.oceny.jsonl)
z kontrolą na szerszych wejściach (wyniki/E03b/*-test-*.szerzej.jsonl). Przy ostrzejszym sędzim
odpowiedź jest dobra, gdy przeszła 12 testów z karty i nie odpadła na szerszych wejściach. Różnice
SW − M0, SW − BW i UG − M0 liczy ten sam kod co w E03 (kod/porownanie.py), raz dla każdego sędziego.

To zestawienie jest opisowe: rozstrzygnięcia E03 wynikają z jego karty i z kod/e03-analiza.py.
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, "kod")
from porownanie import porownaj  # noqa: E402

W03 = pathlib.Path("wyniki/E03")
W = pathlib.Path("wyniki/E03b")
D = pathlib.Path("dane/e03")
ZIARNA = [1, 2, 3]
WARIANTY = ["SW", "BW", "UG"]
CZESCI = ["znane", "nowe"]
POROWNANIA = [("SW − M0", "SW", "M0", 5.0), ("SW − BW", "SW", "BW", 3.0), ("UG − M0", "UG", "M0", 5.0)]


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def trafienia(katalog_ocen, przedrostek, zadania):
    """({id: dobrze wg karty}, {id: dobrze wg ostrzejszego sędziego}, licznik błędnie przyjętych po części)
    albo None, gdy brakuje któregoś pliku."""
    karta, ostrzej, bledne = {}, {}, {}
    for c in CZESCI:
        p_oceny = katalog_ocen / f"test-{c}.oceny.jsonl"
        p_szerzej = W / f"{przedrostek}-test-{c}.szerzej.jsonl"
        if not p_oceny.exists() or not p_szerzej.exists():
            return None
        oceny = wczytaj(p_oceny)
        if {o["id"] for o in oceny} != set(zadania[c]) or len(oceny) != len(zadania[c]):
            sys.exit(f"{p_oceny}: oceny nie pokrywają dokładnie zadań testu")
        szerzej = {s["id"]: s for s in wczytaj(p_szerzej)}
        przyjete = {o["id"] for o in oceny if o["dobrze"]}
        if set(szerzej) != przyjete:
            sys.exit(f"{p_szerzej}: kontrola nie pokrywa dokładnie odpowiedzi przyjętych przez sędziego z karty")
        n = 0
        for o in oceny:
            karta[o["id"]] = bool(o["dobrze"])
            ok = bool(o["dobrze"]) and bool(szerzej[o["id"]]["dobrze_szerzej"])
            ostrzej[o["id"]] = ok
            n += bool(o["dobrze"]) and not ok
        bledne[c] = (n, len(przyjete))
    return karta, ostrzej, bledne


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--czastkowe", action="store_true", help="podgląd przy niepełnym komplecie ziaren")
    ap.add_argument("--json")
    args = ap.parse_args()

    wynik = {"czesc1": {}, "czesc2": {}, "roznice": {}}

    print("Część 1: próby M0 na pulach (przyjęte przez 12 testów, sprawdzone na szerszych wejściach)")
    for s in ZIARNA:
        p = W / f"z{s}-pula.podsumowanie.json"
        if not p.exists():
            continue
        d = json.load(open(p, encoding="utf-8"))
        # Przykłady SW to pierwsza przyjęta próba każdego zadania (jak w zakwas/dane_kod.py).
        szerzej = {(x["id"], x["proba"]): x["dobrze_szerzej"] for x in wczytaj(W / f"z{s}-pula.szerzej.jsonl")}
        pierwsze = {}
        for o in sorted(wczytaj(W03 / f"z{s}" / "pula-M0.proby.oceny.jsonl"), key=lambda o: o["proba"]):
            if o["dobrze"]:
                pierwsze.setdefault(o["id"], (o["id"], o["proba"]))
        if set(pierwsze) != {x["id"] for x in wczytaj(W03 / f"z{s}" / "SW.dane.jsonl")}:
            sys.exit(f"ziarno {s}: dane SW nie odpowiadają pierwszym przyjętym próbom M0")
        d["przyklady_sw"] = len(pierwsze)
        d["przyklady_sw_bledne_szerzej"] = sum(not szerzej[k] for k in pierwsze.values())
        wynik["czesc1"][f"z{s}"] = d
        print(f"  ziarno {s}: przyjęte próby {d['przyjete']}, błędnie przyjęte {d['bledne_szerzej']} "
              f"({100 * d['bledne_szerzej'] / d['przyjete']:.1f}%); przykłady SW {d['przyklady_sw']}, "
              f"błędnie przyjęte {d['przyklady_sw_bledne_szerzej']} "
              f"({100 * d['przyklady_sw_bledne_szerzej'] / d['przyklady_sw']:.1f}%); kategorie {d['kategorie']}")

    zadania = {c: {z["id"]: z for z in wczytaj(D / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    warstwy = [list(zadania[c]) for c in CZESCI]
    n = sum(len(w) for w in warstwy)

    m0 = trafienia(W03 / "m0", "m0", zadania)
    if m0 is None:
        sys.exit("brak ocen albo kontroli M0")
    dane = {("M0", s): m0 for s in ZIARNA}
    gotowe = []
    for s in ZIARNA:
        komplet = True
        for u in WARIANTY:
            t = trafienia(W03 / f"z{s}" / u, f"z{s}-{u}", zadania)
            if t is None:
                komplet = False
                break
            dane[(u, s)] = t
        if komplet:
            gotowe.append(s)
    if gotowe != ZIARNA and not args.czastkowe:
        sys.exit(f"gotowe ziarna: {gotowe} z {ZIARNA}; podgląd tylko z --czastkowe")

    print("\nCzęść 2: odpowiedzi na teście")
    print(f"{'wariant':8s} {'wg karty':>9s} {'ostrzej':>9s} {'błędnie przyjęte':>17s} {'na znanych':>12s} {'na nowych':>12s}")
    wiersze = [("M0", None)] + [(u, s) for s in gotowe for u in WARIANTY]
    for u, s in wiersze:
        karta, ostrzej, bledne = dane[(u, s or ZIARNA[0])]
        a, b = sum(karta.values()), sum(ostrzej.values())
        nazwa = u if s is None else f"{u} z{s}"
        print(f"{nazwa:8s} {100 * a / n:8.1f}% {100 * b / n:8.1f}% {a - b:8d} z {a:4d}"
              f" {bledne['znane'][0]:5d} z {bledne['znane'][1]:3d} {bledne['nowe'][0]:5d} z {bledne['nowe'][1]:3d}")
        wynik["czesc2"][nazwa] = {
            "wg_karty": a, "ostrzej": b, "zadan": n, "bledne_znane": list(bledne["znane"]),
            "bledne_nowe": list(bledne["nowe"]),
        }

    rozstrzygaj = gotowe == ZIARNA
    for nazwa, x, y, prog in POROWNANIA:
        for ktory, indeks in (("sędzia z karty", 0), ("ostrzejszy sędzia", 1)):
            pary = [(dane[(x, s)][indeks], dane[(y, s)][indeks]) for s in gotowe]
            wynik["roznice"][f"{nazwa} | {ktory}"] = porownaj(
                f"{nazwa}, {ktory}", pary, warstwy, prog, rozstrzygaj)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)
            f.write("\n")


if __name__ == "__main__":
    main()
