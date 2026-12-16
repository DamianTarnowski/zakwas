#!/usr/bin/env python3
"""Dane treningowe do zadań „napisz metodę” (od E03) i kontrola przecieku z testu.

    dane_kod.py z-wzorcow --pula P.wzorce.jsonl --test-skroty T.txt --test-szablony S.txt --out UG.dane.jsonl
    dane_kod.py z-prob    --pula P.wzorce.jsonl --odp PROBY.jsonl --oceny OCENY.jsonl --test-skroty T.txt
                          --test-szablony S.txt --out SW.dane.jsonl --bez-filtra BW.dane.jsonl
                          --decyzja decyzja.json --ziarno 1 --oczekiwane-proby 4 --min-przykladow 90
                          (--bez-filtra można pominąć: wtedy powstają tylko dane z weryfikatorem;
                          --tylko-z INNE.dane.jsonl: zostają tylko zadania obecne w tamtym pliku)
    dane_kod.py polacz    --dane A.dane.jsonl --dane B.dane.jsonl --test-skroty T.txt --test-szablony S.txt
                          --out D.dane.jsonl
    dane_kod.py kontrola  --dane D.jsonl --test-skroty T.txt --test-szablony S.txt

z-wzorcow: każde zadanie puli z rozwiązaniem wzorcowym w bloku ```csharp (postać, o którą prosi polecenie).
z-prob:    SW („z weryfikatorem”): każde zadanie puli, które nauczyciel rozwiązał choć raz; odpowiedzią
           jest pierwsza próba, która przeszła ukryte testy. Jedno zadanie to jeden przykład.
           BW („bez weryfikatora”): tyle samo zadań, wylosowanych z całej puli; odpowiedzią jest próba
           numer 0, bez względu na to, czy przeszła testy.
           W obu wariantach z próby zostaje sam kod, wycięty tak samo jak przy ocenie, w bloku ```csharp
           (ta sama postać co w danych z rozwiązań wzorcowych). Tryb działa tylko na R620, obok sprawdz.py.
polacz:    sklejenie kilku gotowych plików danych w jeden (od E05: jedna runda na dwóch pulach).
           Zadanie nie może się powtórzyć.
kontrola:  sama kontrola przecieku gotowego pliku danych (uruchamiana na Macu przed każdym treningiem).

Kontrola przecieku (konstytucja 3.3): żadne zadanie w danych nie może mieć skrótu z listy testowej ani
pochodzić z szablonu zarezerwowanego dla testu. Skrót liczymy z sygnatury i opisu, zamiast ufać polu
w pliku. Przy naruszeniu skrypt kończy się błędem i nie zapisuje danych.
"""
import argparse
import collections
import hashlib
import json
import random
import sys


def skrot_zadania(sygnatura, opis):
    """Ten sam wzór co w zadania_kod.py (przygotowanie zadań sprawdza zgodność). Powtórzony tutaj, żeby
    kontrola na Macu nie potrzebowała generatora, w którym są rozwiązania wzorcowe."""
    return hashlib.sha256((sygnatura + "\n" + opis).encode()).hexdigest()


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def kontrola_przecieku(zadania, test_skroty, test_szablony):
    with open(test_skroty, encoding="utf-8") as f:
        skroty = {linia.strip() for linia in f if linia.strip()}
    with open(test_szablony, encoding="utf-8") as f:
        szablony = {linia.strip() for linia in f if linia.strip()}
    if not skroty or not szablony:
        sys.exit("lista skrótów albo szablonów testu jest pusta — kontrola przecieku nie ma sensu")
    zle = [z["id"] for z in zadania if skrot_zadania(z["sygnatura"], z["opis"]) in skroty or z["szablon"] in szablony]
    if zle:
        sys.exit(f"PRZECIEK: {len(zle)} zadań treningowych pokrywa się z testem, np. {zle[:5]}")
    print(f"kontrola przecieku: {len(zadania)} zadań, 0 wspólnych z testem ({len(skroty)} skrótów, {len(szablony)} szablonów testowych)")


def zapisz(zadania, odpowiedzi, sciezka):
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        for z in zadania:
            rekord = {"id": z["id"], "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"], "odpowiedz": odpowiedzi[z["id"]]}
            f.write(json.dumps(rekord, ensure_ascii=False) + "\n")
    print(f"{len(zadania)} przykładów -> {sciezka}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tryb", choices=["z-wzorcow", "z-prob", "polacz", "kontrola"])
    ap.add_argument("--pula")
    ap.add_argument("--dane", action="append")
    ap.add_argument("--tylko-z")
    ap.add_argument("--odp")
    ap.add_argument("--oceny")
    ap.add_argument("--test-skroty", required=True)
    ap.add_argument("--test-szablony", required=True)
    ap.add_argument("--out")
    ap.add_argument("--bez-filtra")
    ap.add_argument("--decyzja")
    ap.add_argument("--ziarno", type=int)
    ap.add_argument("--oczekiwane-proby", type=int)
    ap.add_argument("--min-przykladow", type=int)
    args = ap.parse_args()

    if args.tryb == "kontrola":
        if not args.dane or len(args.dane) != 1:
            sys.exit("kontrola: potrzebny dokładnie jeden plik --dane")
        kontrola_przecieku(wczytaj(args.dane[0]), args.test_skroty, args.test_szablony)
        return
    if args.tryb == "polacz":
        if not args.dane or len(args.dane) < 2 or not args.out:
            sys.exit("polacz: potrzebne co najmniej dwa pliki --dane i --out")
        razem = [d for p in args.dane for d in wczytaj(p)]
        skroty = collections.Counter(skrot_zadania(d["sygnatura"], d["opis"]) for d in razem)
        if len({d["id"] for d in razem}) != len(razem) or max(skroty.values()) > 1:
            sys.exit("polacz: to samo zadanie w dwóch plikach danych")
        kontrola_przecieku(razem, args.test_skroty, args.test_szablony)
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            for d in razem:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
        print(f"{len(razem)} przykładów z {len(args.dane)} plików -> {args.out}")
        return

    pula = wczytaj(args.pula)
    kontrola_przecieku(pula, args.test_skroty, args.test_szablony)
    if args.tryb == "z-wzorcow":
        zapisz(pula, {z["id"]: "```csharp\n" + z["wzorzec_kod"] + "\n```" for z in pula}, args.out)
        return

    from sprawdz import wytnij_kod  # ten sam sposób wycinania kodu co przy ocenie
    po_id = {z["id"]: z for z in pula}
    teksty = {(o["id"], o["proba"]): "```csharp\n" + wytnij_kod(o["tekst"]) + "\n```" for o in wczytaj(args.odp)}
    oceny = {(o["id"], o["proba"]): o["dobrze"] for o in wczytaj(args.oceny)}
    if set(teksty) != set(oceny):
        sys.exit("plik ocen nie pokrywa dokładnie pliku prób")
    proby = collections.Counter(i for i, _ in teksty)
    if set(proby) != set(po_id) or set(proby.values()) != {args.oczekiwane_proby}:
        sys.exit(f"każde zadanie puli ma mieć dokładnie {args.oczekiwane_proby} prób (budżet nauczyciela)")

    # SW: pierwsza próba, która przeszła ukryte testy.
    sw = {}
    for (i, proba) in sorted(teksty, key=lambda k: k[1]):
        if oceny[(i, proba)]:
            sw.setdefault(i, teksty[(i, proba)])
    wszystkich_sw = len(sw)
    if args.tylko_z:
        # Od E05: rozwiązania tego nauczyciela, ale tylko dla zadań obecnych w innym pliku danych
        # (zadania, które rozwiązał też drugi nauczyciel).
        dozwolone = {d["id"] for d in wczytaj(args.tylko_z)}
        if not dozwolone <= set(po_id):
            sys.exit("--tylko-z: plik zawiera zadania spoza tej puli")
        sw = {i: t for i, t in sw.items() if i in dozwolone}
    # BW: tyle samo zadań, wylosowanych z całej puli; próba numer 0 bez sprawdzania.
    # Bez --bez-filtra (od E04) wariantu BW nie składamy.
    bw = {}
    if args.bez_filtra:
        wylosowane = set(random.Random(f"e03-bw:{args.ziarno}").sample(sorted(po_id), len(sw)))
        bw = {i: teksty[(i, 0)] for i in wylosowane}

    trafione = sum(oceny.values())
    decyzja = {
        "pula": len(pula), "prob_na_zadanie": args.oczekiwane_proby,
        "trafnosc_pojedynczej_proby_proc": round(100 * trafione / len(oceny), 1),
        "rozwiazane_choc_raz_proc": round(100 * wszystkich_sw / len(pula), 1),
        "sw_przykladow": len(sw), "bw_przykladow": len(bw),
        "bw_przykladow_poprawnych": sum(oceny[(i, 0)] for i in bw),
        "trenuj_SW": len(sw) >= args.min_przykladow,
    }
    decyzja["trenuj_BW"] = decyzja["trenuj_SW"] and bool(args.bez_filtra)
    zapisz([z for z in pula if z["id"] in sw], sw, args.out)
    if args.bez_filtra:
        zapisz([z for z in pula if z["id"] in bw], bw, args.bez_filtra)
    with open(args.decyzja, "w", encoding="utf-8") as f:
        json.dump(decyzja, f, ensure_ascii=False, indent=1)
    print("decyzja:", json.dumps(decyzja, ensure_ascii=False))


if __name__ == "__main__":
    main()
