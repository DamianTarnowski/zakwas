#!/usr/bin/env python3
"""Liczby opisowe do sekcji „Wynik” karty E04 (uruchamiać na R620 w /mnt/ssd/zakwas, jako kod/e04-opis.py).

    python3 kod/e04-opis.py

Napisany 16.12.2026 po próbach nauczycieli, przed treningami uczniów. Niczego nie rozstrzyga; rozstrzyga
analiza.py według karty. Wypisuje to, co zapowiedziała odpowiedź na opinię Codexa z 16.12.2026:
1. budżet tokenów: próby obu nauczycieli i treningi obu uczniów, z różnicą w procentach,
2. po szablonach: przykłady w danych U0 i U1 oraz rozwiązane zadania testu w każdym ziarnie,
3. zadania testu naprawione i zepsute w parach U1/U0, U0/M0, U1/M0, U1/G1,
4. różnicę U1 − U0 po pominięciu kolejno każdego szablonu (cały test i same szablony zarezerwowane).
"""
import collections
import json

ZIARNA = [1, 2, 3]
W3, W = "wyniki/E03", "wyniki/E04"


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
m0 = trafienia(f"{W3}/m0")
t = {}
for s in ZIARNA:
    t[("M0", s)] = m0
    t[("G1", s)] = trafienia(f"{W3}/z{s}/SW")
    t[("U0", s)] = trafienia(f"{W}/z{s}/U0")
    t[("U1", s)] = trafienia(f"{W}/z{s}/U1")
szablony = sorted({s for s, _ in zad.values()})

print("1. Budżet tokenów (tysiące)")
for s in ZIARNA:
    proby = {n: sum(o.get("tokeny", 0) for o in wczytaj(f"{W}/z{s}/pulaB-{n}.proby.oceny.jsonl")) for n in ("M0", "G1")}
    tr = {u: json.load(open(f"{W}/z{s}/{u}.trening.stat.json", encoding="utf-8")) for u in ("U0", "U1")}
    a, b = tr["U0"]["tokeny_przetworzone"], tr["U1"]["tokeny_przetworzone"]
    print(f"  ziarno {s}: próby M0 {proby['M0'] / 1000:.0f}, próby G1 {proby['G1'] / 1000:.0f} ({100 * (proby['G1'] - proby['M0']) / proby['M0']:+.1f}%); "
          f"trening U0 {a / 1000:.0f}, trening U1 {b / 1000:.0f} ({100 * (b - a) / a:+.1f}%); "
          f"przykładów {tr['U0']['przykladow']} i {tr['U1']['przykladow']}, przejść {tr['U0']['epoki']} i {tr['U1']['epoki']}")

dane = {(u, s): collections.Counter(d["szablon"] for d in wczytaj(f"{W}/z{s}/{u}.dane.jsonl")) for u in ("U0", "U1") for s in ZIARNA}
print("\n2. Po szablonach (* zarezerwowany): przykłady U0 / U1 w ziarnach 1, 2, 3; rozwiązane zadania testu")
for sz in szablony:
    ids = [i for i, (x, _) in zad.items() if x == sz]
    gw = "*" if zad[ids[0]][1] == "nowe" else " "
    prz = " ".join(f"{dane[('U0', s)].get(sz, 0)}/{dane[('U1', s)].get(sz, 0)}" for s in ZIARNA)
    kol = [f"M0 {sum(m0[i] for i in ids):2d}/{len(ids)}"]
    kol += [u + " " + ",".join(f"{sum(t[(u, s)][i] for i in ids):2d}" for s in ZIARNA) for u in ("G1", "U0", "U1")]
    print(f"  {sz:28s}{gw} {prz:22s} | " + " | ".join(kol))

print("\n3. Zadania naprawione / zepsute przez pierwszy model względem drugiego (szablony znane; zarezerwowane)")
for a, b in [("U1", "U0"), ("U0", "M0"), ("U1", "M0"), ("U1", "G1")]:
    for s in ZIARNA:
        w = []
        for c in ("znane", "nowe"):
            ids = [i for i, (_, cc) in zad.items() if cc == c]
            w.append(f"{sum(t[(a, s)][i] and not t[(b, s)][i] for i in ids)} / {sum(t[(b, s)][i] and not t[(a, s)][i] for i in ids)}")
        print(f"  {a} wobec {b}, ziarno {s}: {w[0]}; {w[1]}")


def roznica(a, b, ids):
    return sum(100 * sum(t[(a, s)][i] - t[(b, s)][i] for i in ids) / len(ids) for s in ZIARNA) / len(ZIARNA)


print("\n4. U1 − U0, średnia po ziarnach w punktach procentowych, po pominięciu jednego szablonu")
wszystkie = list(zad)
nowe = [i for i in wszystkie if zad[i][1] == "nowe"]
print(f"  {'pominięty szablon':28s} {'cały test':>10s} {'zarezerw.':>10s}")
print(f"  {'(żaden)':28s} {roznica('U1', 'U0', wszystkie):+10.1f} {roznica('U1', 'U0', nowe):+10.1f}")
for sz in szablony:
    ids = [i for i in wszystkie if zad[i][0] != sz]
    idn = [i for i in nowe if zad[i][0] != sz]
    druga = f"{roznica('U1', 'U0', idn):+10.1f}" if len(idn) < len(nowe) else f"{'':>10s}"
    print(f"  {sz:28s} {roznica('U1', 'U0', ids):+10.1f} {druga}")
