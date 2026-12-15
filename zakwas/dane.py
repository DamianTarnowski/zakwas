#!/usr/bin/env python3
"""Składa dane treningowe i przed każdym treningiem sprawdza, czy nie pokrywają się z testem.

    dane.py z-prob    --wzorce PULA.jsonl --odp PROBY.jsonl --test-skroty T.txt --test-szablony S.txt
                      --out DANE.jsonl --trafienia TRAFIENIA.json [--oczekiwane-proby 4]
    dane.py z-wzorcow --wzorce PULA.jsonl --test-skroty T.txt --test-szablony S.txt --out DANE.jsonl

z-prob:    do danych idzie każde zadanie z puli, które nauczyciel rozwiązał choć raz. Jedno zadanie to
           jeden przykład, bez względu na liczbę trafień. W trybie „wynik” odpowiedzią jest poprawny
           wynik. W trybie „rozumowanie” odpowiedzią jest cały tekst pierwszej poprawnej próby
           nauczyciela (tok liczenia i linia OUTPUT), czyli to nauczyciel dostarcza treść.
z-wzorcow: wszystkie zadania puli z odpowiedzią wzorcową (w trybie „rozumowanie” sama linia OUTPUT,
           bez toku liczenia).

Tryb „kroki” (od E02): odpowiedź to ślad pętli i linia OUTPUT. W z-prob filtr wybiera, co uznajemy za
poprawną próbę: --filtr wynik (wystarczy poprawna linia OUTPUT) albo --filtr kroki (także cały ślad
równy wzorcowemu). W z-wzorcow odpowiedzią jest ślad wzorcowy z kompilatora i linia OUTPUT.

Kontrola przecieku (konstytucja 3.3): żaden program z puli nie może mieć skrótu z listy testowej
ani pochodzić z szablonu zarezerwowanego dla testu. Sprawdzamy całą pulę, a nie tylko zadania
rozwiązane, i liczymy skrót z kodu, zamiast ufać polu w pliku. Przy naruszeniu skrypt kończy się
błędem i nie zapisuje danych.
"""
import argparse
import collections
import hashlib
import json
import sys

from sedzia import TRYBY, ZNACZNIK, kroki_dobre, wczytaj, wynik_z_odpowiedzi


def kontrola_przecieku(zadania, test_skroty, test_szablony):
    with open(test_skroty, encoding="utf-8") as f:
        skroty = {linia.strip() for linia in f if linia.strip()}
    with open(test_szablony, encoding="utf-8") as f:
        szablony = {linia.strip() for linia in f if linia.strip()}
    if not skroty or not szablony:
        sys.exit("lista skrótów albo szablonów testu jest pusta — kontrola przecieku nie ma sensu")
    for z in zadania:
        if hashlib.sha256(z["kod"].encode()).hexdigest() != z["skrot"]:
            sys.exit(f"zadanie {z['id']}: pole „skrot” nie zgadza się z kodem")
    zle = [z["id"] for z in zadania if z["skrot"] in skroty or z["szablon"] in szablony]
    if zle:
        sys.exit(f"PRZECIEK: {len(zle)} zadań treningowych pokrywa się z testem, np. {zle[:5]}")
    print(f"kontrola przecieku: {len(zadania)} zadań, 0 wspólnych z testem ({len(skroty)} skrótów, {len(szablony)} szablonów testowych)")


def zapisz(zadania, odpowiedzi, sciezka):
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        for z in zadania:
            rekord = {"id": z["id"], "kod": z["kod"], "odpowiedz": odpowiedzi[z["id"]]}
            if "zmienne" in z:
                rekord["zmienne"] = z["zmienne"]
            f.write(json.dumps(rekord, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tryb", choices=["z-prob", "z-wzorcow"])
    ap.add_argument("--wzorce", required=True)
    ap.add_argument("--odp")
    ap.add_argument("--test-skroty", required=True)
    ap.add_argument("--test-szablony", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--trafienia")
    ap.add_argument("--oczekiwane-proby", type=int, help="wymagana liczba prób na zadanie (budżet nauczyciela)")
    ap.add_argument("--tryb", dest="tryb_odp", choices=TRYBY, default="wynik")
    ap.add_argument("--filtr", choices=["wynik", "kroki"], default="wynik",
                    help="z-prob w trybie „kroki”: czy poprawna próba musi mieć też poprawny ślad")
    args = ap.parse_args()
    if args.filtr == "kroki" and args.tryb_odp != "kroki":
        sys.exit("--filtr kroki ma sens tylko z --tryb kroki")

    pula = wczytaj(args.wzorce)
    kontrola_przecieku(pula, args.test_skroty, args.test_szablony)
    przedrostek = ZNACZNIK + " " if args.tryb_odp in ("rozumowanie", "kroki") else ""
    if args.tryb == "z-wzorcow":
        wybrane = pula
        if args.tryb_odp == "kroki":
            odpowiedzi = {z["id"]: "\n".join([*z["slad"], przedrostek + z["wzorzec"]]) for z in pula}
        else:
            odpowiedzi = {z["id"]: przedrostek + z["wzorzec"] for z in pula}
    else:
        po_id = {z["id"]: z for z in pula}
        trafienia = collections.Counter({z["id"]: 0 for z in pula})
        proby = collections.Counter()
        odpowiedzi = {}
        widziane = set()
        for o in sorted(wczytaj(args.odp), key=lambda o: o["proba"]):
            z = po_id[o["id"]]
            if (o["id"], o["proba"]) in widziane:
                sys.exit(f"powtórzona próba {o['proba']} zadania {o['id']}")
            widziane.add((o["id"], o["proba"]))
            proby[o["id"]] += 1
            if args.filtr == "kroki":
                dobrze = kroki_dobre(o["tekst"], z)
            else:
                dobrze = wynik_z_odpowiedzi(o["tekst"], args.tryb_odp) == z["wzorzec"]
            if dobrze:
                trafienia[o["id"]] += 1
                # pierwsza poprawna próba; w trybie „wynik” jej treść to po prostu wzorzec
                odpowiedzi.setdefault(z["id"], z["wzorzec"] if args.tryb_odp == "wynik" else o["tekst"].strip())
        if set(proby) != set(po_id) or len(set(proby.values())) != 1:
            sys.exit("liczba prób nie jest równa dla wszystkich zadań puli")
        k = next(iter(proby.values()))
        if args.oczekiwane_proby and k != args.oczekiwane_proby:
            sys.exit(f"plik ma {k} prób na zadanie, a budżet to {args.oczekiwane_proby}")
        wybrane = [z for z in pula if trafienia[z["id"]] > 0]
        if args.trafienia:
            with open(args.trafienia, "w", encoding="utf-8") as f:
                json.dump(dict(trafienia), f)
        print(f"pula {len(pula)} zadań, {k} prób na zadanie, rozwiązane choć raz: {len(wybrane)} ({100 * len(wybrane) / len(pula):.1f}%)")

    zapisz(wybrane, odpowiedzi, args.out)
    print(f"{len(wybrane)} przykładów -> {args.out}")


if __name__ == "__main__":
    main()
