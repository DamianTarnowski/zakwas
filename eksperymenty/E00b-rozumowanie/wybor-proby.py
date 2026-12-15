#!/usr/bin/env python3
"""Pierwsza czy najkrótsza poprawna próba? Zliczenie na zapisanych próbach, bez nowych przebiegów.

    python3 wybor-proby.py --wzorce WZORCE.jsonl --odp PROBY.jsonl

Pomiar poza kartą E00b, do oceny pomysłu P1 z recenzji Codexa (recenzje/2026-12-15-codex-kierunki-po-e1.md).
Dla zadań rozwiązanych choć raz porównuje dwie reguły wyboru przykładu treningowego: pierwsza poprawna
próba (tak działa zakwas/dane.py) i najkrótsza poprawna (przy remisie wcześniejsza). Długość liczymy
w znakach, bo starsze pliki prób nie mają liczby tokenów; jeśli pole „tokeny” jest, podajemy też tokeny.
"""
import argparse
import collections
import statistics
import sys

sys.path.insert(0, "kod")
from sedzia import wczytaj, wynik_z_odpowiedzi  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wzorce", required=True)
    ap.add_argument("--odp", required=True)
    args = ap.parse_args()
    wz = {z["id"]: z for z in wczytaj(args.wzorce)}
    proby = collections.defaultdict(list)
    for o in sorted(wczytaj(args.odp), key=lambda o: o["proba"]):
        proby[o["id"]].append(o)
    k = max(len(v) for v in proby.values())
    ma_tokeny = all("tokeny" in o for v in proby.values() for o in v)
    dl = (lambda o: o["tokeny"]) if ma_tokeny else (lambda o: len(o["tekst"].strip()))
    jedn = "tokenów" if ma_tokeny else "znaków"

    rozw = wiele = inna = komplet = mieszane = same_output = 0
    suma_pierwsza = suma_najkrotsza = 0
    skrocenia = []
    po_poziomie = collections.defaultdict(lambda: [0, 0, 0])  # rozwiązane, inna odpowiedź, wszystkie
    trafienia = wszystkie = 0
    for i, v in proby.items():
        dobre = [o for o in v if wynik_z_odpowiedzi(o["tekst"], "rozumowanie") == wz[i]["wzorzec"]]
        trafienia += len(dobre)
        wszystkie += len(v)
        p = po_poziomie[wz[i]["poziom"]]
        p[2] += 1
        if not dobre:
            continue
        rozw += 1
        p[0] += 1
        wiele += len(dobre) > 1
        komplet += len(dobre) == len(v)
        mieszane += len(dobre) < len(v)
        pierwsza = dobre[0]
        najkrotsza = min(dobre, key=dl)  # min zwraca pierwszą z równych, czyli wcześniejszą próbę
        suma_pierwsza += dl(pierwsza)
        suma_najkrotsza += dl(najkrotsza)
        same_output += len([linia for linia in najkrotsza["tekst"].strip().split("\n") if linia.strip()]) == 1
        if najkrotsza is not pierwsza:
            inna += 1
            p[1] += 1
            skrocenia.append(100 * (1 - dl(najkrotsza) / dl(pierwsza)))

    n = len(proby)
    print(f"zadań {n}, prób na zadanie {k}, trafień {trafienia} z {wszystkie} ({100 * trafienia / wszystkie:.1f}%)")
    print(f"rozwiązane choć raz: {rozw} ({100 * rozw / n:.1f}%); bez żadnego trafienia: {n - rozw}")
    print(f"  z co najmniej dwiema poprawnymi próbami: {wiele} ({100 * wiele / rozw:.1f}% rozwiązanych)")
    print(f"  z kompletem trafień: {komplet}; z trafieniem i porażką jednocześnie: {mieszane}")
    print(f"  najkrótsza poprawna to inna próba niż pierwsza poprawna: {inna} ({100 * inna / rozw:.1f}% rozwiązanych)")
    if skrocenia:
        print(f"  w tych zadaniach odpowiedź jest krótsza średnio o {statistics.mean(skrocenia):.1f}% (mediana {statistics.median(skrocenia):.1f}%)")
    print(f"suma długości przykładów: pierwsza poprawna {suma_pierwsza} {jedn}, najkrótsza poprawna {suma_najkrotsza} {jedn} "
          f"({100 * (1 - suma_najkrotsza / suma_pierwsza):.1f}% mniej)")
    print(f"najkrótsza poprawna składa się z samej linii OUTPUT (bez toku liczenia): {same_output} zadań")
    for poziom in sorted(po_poziomie):
        r, i2, w = po_poziomie[poziom]
        print(f"  poziom {poziom}: rozwiązane {r} z {w}, zmiana wyboru w {i2}")


if __name__ == "__main__":
    main()
