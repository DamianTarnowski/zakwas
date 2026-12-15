#!/usr/bin/env python3
"""Składa dane treningowe i przed każdym treningiem sprawdza, czy nie pokrywają się z testem.

    dane.py z-prob    --wzorce PULA.jsonl --odp PROBY.jsonl --test-skroty T.txt --test-szablony S.txt
                      --out DANE.jsonl --trafienia TRAFIENIA.json
    dane.py z-wzorcow --wzorce PULA.jsonl --test-skroty T.txt --test-szablony S.txt --out DANE.jsonl

z-prob:    do danych idzie każde zadanie z puli, które nauczyciel rozwiązał choć raz. Jedno zadanie to
           jeden przykład, bez względu na liczbę trafień. W trybie „wynik” odpowiedzią jest poprawny
           wynik. W trybie „rozumowanie” odpowiedzią jest cały tekst pierwszej poprawnej próby
           nauczyciela (tok liczenia i linia OUTPUT), czyli to nauczyciel dostarcza treść.
z-wzorcow: wszystkie zadania puli z odpowiedzią wzorcową (w trybie „rozumowanie” sama linia OUTPUT,
           bez toku liczenia).

Kontrola przecieku (konstytucja 3.3): żaden program z danych nie może mieć skrótu z listy testowej
ani pochodzić z szablonu zarezerwowanego dla testu. Przy naruszeniu skrypt kończy się błędem
i nie zapisuje danych.
"""
import argparse
import collections
import json
import sys

from sedzia import ZNACZNIK, wczytaj, wynik_z_odpowiedzi


def kontrola_przecieku(zadania, test_skroty, test_szablony):
    with open(test_skroty, encoding="utf-8") as f:
        skroty = {linia.strip() for linia in f if linia.strip()}
    with open(test_szablony, encoding="utf-8") as f:
        szablony = {linia.strip() for linia in f if linia.strip()}
    if not skroty:
        sys.exit("lista skrótów testu jest pusta — kontrola przecieku nie ma sensu")
    zle = [z["id"] for z in zadania if z["skrot"] in skroty or z.get("szablon") in szablony]
    if zle:
        sys.exit(f"PRZECIEK: {len(zle)} zadań treningowych pokrywa się z testem, np. {zle[:5]}")
    print(f"kontrola przecieku: {len(zadania)} zadań, 0 wspólnych z testem ({len(skroty)} skrótów, {len(szablony)} szablonów testowych)")


def zapisz(zadania, odpowiedzi, sciezka):
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        for z in zadania:
            f.write(json.dumps({"id": z["id"], "kod": z["kod"], "odpowiedz": odpowiedzi[z["id"]]}, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tryb", choices=["z-prob", "z-wzorcow"])
    ap.add_argument("--wzorce", required=True)
    ap.add_argument("--odp")
    ap.add_argument("--test-skroty", required=True)
    ap.add_argument("--test-szablony", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--trafienia")
    ap.add_argument("--tryb", dest="tryb_odp", choices=["wynik", "rozumowanie"], default="wynik")
    args = ap.parse_args()

    pula = wczytaj(args.wzorce)
    przedrostek = ZNACZNIK + " " if args.tryb_odp == "rozumowanie" else ""
    if args.tryb == "z-wzorcow":
        wybrane = pula
        odpowiedzi = {z["id"]: przedrostek + z["wzorzec"] for z in pula}
    else:
        po_id = {z["id"]: z for z in pula}
        trafienia = collections.Counter({z["id"]: 0 for z in pula})
        proby = collections.Counter()
        odpowiedzi = {}
        for o in sorted(wczytaj(args.odp), key=lambda o: o["proba"]):
            z = po_id[o["id"]]
            proby[o["id"]] += 1
            if wynik_z_odpowiedzi(o["tekst"], args.tryb_odp) == z["wzorzec"]:
                trafienia[o["id"]] += 1
                # pierwsza poprawna próba; w trybie „wynik” jej treść to po prostu wzorzec
                odpowiedzi.setdefault(z["id"], o["tekst"].strip() if args.tryb_odp == "rozumowanie" else z["wzorzec"])
        if set(proby) != set(po_id) or len(set(proby.values())) != 1:
            sys.exit("liczba prób nie jest równa dla wszystkich zadań puli")
        wybrane = [z for z in pula if trafienia[z["id"]] > 0]
        if args.trafienia:
            with open(args.trafienia, "w", encoding="utf-8") as f:
                json.dump(dict(trafienia), f)
        k = next(iter(proby.values()))
        print(f"pula {len(pula)} zadań, {k} prób na zadanie, rozwiązane choć raz: {len(wybrane)} ({100 * len(wybrane) / len(pula):.1f}%)")

    kontrola_przecieku(wybrane, args.test_skroty, args.test_szablony)
    zapisz(wybrane, odpowiedzi, args.out)
    print(f"{len(wybrane)} przykładów -> {args.out}")


if __name__ == "__main__":
    main()
