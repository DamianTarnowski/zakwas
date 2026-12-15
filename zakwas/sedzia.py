#!/usr/bin/env python3
"""Sędzia: porównuje odpowiedzi modelu ze wzorcem z kompilatora. Program, nie model.

Wejście:
    --wzorce   plik zadań z polem „wzorzec” (z wzorzec.py)
    --odp      plik odpowiedzi modelu: {"id", "proba", "tekst"} na linię
Wyjście:
    --out      (opcjonalnie) te same odpowiedzi z polem „dobrze”
    na ekran   tabela skuteczności w podziale na rodzinę i poziom

Zasada oceny: z odpowiedzi zdejmujemy białe znaki z brzegów i ewentualny blok kodu albo odwrócone
apostrofy, po czym napis musi być identyczny ze wzorcem. Wyjaśnienia obok wyniku to błąd.

Obok skuteczności podajemy „format”: odsetek odpowiedzi, które po oczyszczeniu są jedną linią
nie dłuższą niż 40 znaków (czyli wyglądają jak wynik programu, a nie jak wyjaśnienie).
"""
import argparse
import collections
import json
import re

BLOK = re.compile(r"^```[a-zA-Z#]*\n(.*?)\n?```$", re.S)


def oczysc(tekst):
    t = tekst.strip()
    m = BLOK.match(t)
    if m:
        t = m.group(1).strip()
    elif len(t) >= 2 and t[0] == "`" and t[-1] == "`":
        t = t[1:-1].strip()
    return t


def w_formacie(tekst):
    t = oczysc(tekst)
    return t != "" and "\n" not in t and len(t) <= 40


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wzorce", required=True)
    ap.add_argument("--odp", required=True)
    ap.add_argument("--out")
    ap.add_argument("--json", help="zapisz podsumowanie do pliku JSON")
    args = ap.parse_args()

    zadania = {z["id"]: z for z in wczytaj(args.wzorce)}
    odpowiedzi = wczytaj(args.odp)

    proby = collections.defaultdict(list)  # id -> [dobrze, ...]
    format_ok = 0
    for o in odpowiedzi:
        format_ok += w_formacie(o["tekst"])
        z = zadania.get(o["id"])
        if z is None:
            raise SystemExit(f"odpowiedź do nieznanego zadania: {o['id']}")
        o["dobrze"] = oczysc(o["tekst"]) == z["wzorzec"]
        proby[o["id"]].append(o["dobrze"])
    brak = [i for i in zadania if i not in proby]
    if brak:
        raise SystemExit(f"brak odpowiedzi do {len(brak)} zadań, np. {brak[:3]}")

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            for o in odpowiedzi:
                f.write(json.dumps(o, ensure_ascii=False) + "\n")

    komorki = collections.defaultdict(lambda: [0, 0.0, 0])  # (rodzina, poziom) -> [zadań, suma trafień, choć raz]
    for i, wyniki in proby.items():
        z = zadania[i]
        for klucz in [(z["rodzina"], z["poziom"]), (z["rodzina"], 0), ("razem", z["poziom"]), ("razem", 0)]:
            k = komorki[klucz]
            k[0] += 1
            k[1] += sum(wyniki) / len(wyniki)
            k[2] += any(wyniki)

    rodziny = sorted({k[0] for k in komorki if k[0] != "razem"}) + ["razem"]
    ile_prob = max(len(w) for w in proby.values())
    print(f"zadań: {len(proby)}, prób na zadanie: {ile_prob}, w formacie: {100 * format_ok / len(odpowiedzi):.1f}%")
    print(f"{'rodzina':10s} {'poz.1':>7s} {'poz.2':>7s} {'poz.3':>7s} {'razem':>7s}" + ("   choć raz (razem)" if ile_prob > 1 else ""))
    podsumowanie = {}
    for rodzina in rodziny:
        wiersz = f"{rodzina:10s}"
        for poziom in (1, 2, 3, 0):
            n, trafienia, raz = komorki[(rodzina, poziom)]
            wartosc = 100 * trafienia / n if n else float("nan")
            wiersz += f" {wartosc:6.1f}%"
            podsumowanie[f"{rodzina}:{poziom}"] = {"n": n, "skutecznosc": trafienia / n if n else None, "choc_raz": raz / n if n else None}
        if ile_prob > 1:
            n, _, raz = komorki[(rodzina, 0)]
            wiersz += f"   {100 * raz / n:6.1f}%"
        print(wiersz)
    szablony = collections.defaultdict(lambda: [0, 0.0, 0])
    for i, wyniki in proby.items():
        k = szablony[zadania[i].get("szablon", "-")]
        k[0] += 1
        k[1] += sum(wyniki) / len(wyniki)
        k[2] += any(wyniki)
    podsumowanie["format"] = format_ok / len(odpowiedzi)
    podsumowanie["szablony"] = {n: {"n": k[0], "skutecznosc": k[1] / k[0], "choc_raz": k[2] / k[0]} for n, k in sorted(szablony.items())}
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(podsumowanie, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
