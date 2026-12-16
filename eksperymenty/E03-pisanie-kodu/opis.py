#!/usr/bin/env python3
"""Liczby opisowe do sekcji „Wynik” karty E03 (uruchamiać na R620 w /mnt/ssd/zakwas, jako kod/e03-opis.py).

    python3 kod/e03-opis.py

Napisany po przebiegach, poza analiza.py. Niczego nie rozstrzyga. Wypisuje:
1. po szablonach: liczbę przykładów SW w puli każdego ziarna i liczbę rozwiązanych zadań testu,
2. ile zadań testu każdy uczeń naprawia i psuje względem M0,
3. różnice na szablonach zarezerwowanych po pominięciu kolejno każdego z nich (czy wniosek o nowych
   szablonach nie wisi na jednym szablonie; pomysł z opinii Codexa z 16.12.2026).
"""
import collections
import json

ZIARNA = [1, 2, 3]
WARIANTY = ["SW", "BW", "UG"]


def wczytaj(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def trafienia(katalog):
    t = {}
    for c in ("znane", "nowe"):
        for o in wczytaj(f"{katalog}/test-{c}.oceny.jsonl"):
            t[o["id"]] = bool(o["dobrze"])
    return t


zad = {}
for c in ("znane", "nowe"):
    for z in wczytaj(f"dane/e03/test-{c}.wzorce.jsonl"):
        zad[z["id"]] = (z["szablon"], c)
m0 = trafienia("wyniki/E03/m0")
t = {(u, s): trafienia(f"wyniki/E03/z{s}/{u}") for u in WARIANTY for s in ZIARNA}
szablony = sorted({s for s, _ in zad.values()})
sw_dane = {s: collections.Counter(d["szablon"] for d in wczytaj(f"wyniki/E03/z{s}/SW.dane.jsonl")) for s in ZIARNA}
pule = {s: collections.Counter(d["szablon"] for d in wczytaj(f"dane/e03/z{s}-pula.wzorce.jsonl")) for s in ZIARNA}

print("1. Po szablonach (* zarezerwowany): przykłady SW / zadania puli w ziarnach 1, 2, 3; rozwiązane zadania testu")
for sz in szablony:
    ids = [i for i, (x, _) in zad.items() if x == sz]
    gw = "*" if zad[ids[0]][1] == "nowe" else " "
    prz = " ".join(f"{sw_dane[s].get(sz, 0)}/{pule[s].get(sz, 0)}" for s in ZIARNA)
    kol = [f"M0 {sum(m0[i] for i in ids):2d}/{len(ids)}"]
    kol += [u + " " + ",".join(f"{sum(t[(u, s)][i] for i in ids):2d}" for s in ZIARNA) for u in WARIANTY]
    print(f"  {sz:28s}{gw} {prz:22s} | " + " | ".join(kol))

print("\n2. Względem M0: zadania naprawione / zepsute (szablony znane; zarezerwowane)")
for s in ZIARNA:
    for u in WARIANTY:
        w = []
        for c in ("znane", "nowe"):
            ids = [i for i, (_, cc) in zad.items() if cc == c]
            w.append(f"{sum(t[(u, s)][i] and not m0[i] for i in ids)} / {sum(m0[i] and not t[(u, s)][i] for i in ids)}")
        print(f"  ziarno {s} {u}: {w[0]}; {w[1]}")

print("\n3. Szablony zarezerwowane: średnia różnica po ziarnach w punktach procentowych, po pominięciu jednego szablonu")
nowe = [i for i, (_, c) in zad.items() if c == "nowe"]


def roznica(a, b, ids):
    """a, b: nazwa wariantu albo 'M0'."""
    f = lambda u, s, i: m0[i] if u == "M0" else t[(u, s)][i]
    return sum(100 * sum(f(a, s, i) - f(b, s, i) for i in ids) / len(ids) for s in ZIARNA) / len(ZIARNA)


pary = [("SW", "M0"), ("UG", "M0"), ("SW", "UG"), ("SW", "BW")]
print(f"  {'pominięty szablon':28s} " + " ".join(f"{a + ' − ' + b:>9s}" for a, b in pary))
print(f"  {'(żaden)':28s} " + " ".join(f"{roznica(a, b, nowe):+9.1f}" for a, b in pary))
for sz in sorted({zad[i][0] for i in nowe}):
    ids = [i for i in nowe if zad[i][0] != sz]
    print(f"  {sz:28s} " + " ".join(f"{roznica(a, b, ids):+9.1f}" for a, b in pary))
