"""RP10: niezależne przeliczenie rozstrzygnięć z werdykty.csv. Napisane przez prowadzącego (Claude Code)
przed powstaniem wyników, według zlecenia `zlecenia/2026-12-17-codex-niezalezne-linie.md`.

    python3 kontrola-prowadzacego.py werdykty.csv
"""
import collections
import csv
import statistics as st
import sys

T = {6: 2.570582, 7: 2.446912, 8: 2.364624, 9: 2.306004, 10: 2.262157}  # t(0,975; n-1)
zal, ile, szablony = collections.Counter(), collections.Counter(), collections.defaultdict(set)
widziane = set()
for w in csv.DictReader(open(sys.argv[1], encoding="utf-8", newline="")):
    k = int(w["linia"]), w["wariant"], int(w["powtorzenie"]), w["czesc"]
    assert (k, w["id"]) not in widziane and w["zaliczone"] in "01", (k, w["id"])
    widziane.add((k, w["id"]))
    ile[k] += 1
    zal[k] += w["zaliczone"] == "1"
    szablony[w["czesc"]].add(w["szablon"])
linie = sorted({k[0] for k in ile} - {0})
assert linie == list(range(11, 11 + len(linie))) and len(linie) in T, f"linie: {linie}"
assert {c: len(s) for c, s in szablony.items()} == {"znane": 27, "nowe": 9}
for c in ("znane", "nowe"):
    assert len({n for k, n in ile.items() if k[3] == c}) == 1, f"nierówna liczba zadań w części {c}"


def wynik(linia, wariant, czesc):
    if czesc == "cały":
        return (2 * wynik(linia, wariant, "znane") + wynik(linia, wariant, "nowe")) / 3
    l = 0 if wariant == "M0" else linia
    k = [x for x in ile if x[0] == l and x[1] == wariant and x[3] == czesc]
    assert len(k) == (3 if wariant in ("U0", "U1", "D") else 1), (linia, wariant, czesc, k)
    return st.mean(100 * zal[x] / ile[x] for x in k)


def slownie(r):
    m, s = st.mean(r), st.stdev(r)
    p = T[len(r)] * s / len(r) ** 0.5
    if abs(m) >= 3 and abs(m) > s and (m - p > 0 or m + p < 0):
        o = "PRZEWAGA " + ("pierwszego" if m > 0 else "drugiego")
    elif -3 < m - p and m + p < 3:
        o = "efekt co najmniej 3 punktów wykluczony"
    else:
        o = "nie rozstrzygnięto"
    if m - p > 0 and m < 3:
        o += "; mały dodatni efekt, poniżej progu"
    return f"{m:+.2f}  odch. {s:.2f}  95% [{m - p:+.2f}, {m + p:+.2f}]  {o}"


for c in ("cały", "znane", "nowe"):
    print(f"\n== {c}")
    for w in ("M0", "G1", "U0", "U1", "D", "W"):
        print(f"  {w:3}", " ".join(f"{wynik(l, w, c):5.1f}" for l in linie), f" średnia {st.mean(wynik(l, w, c) for l in linie):.2f}")
    for a, b in (("U1", "U0"), ("U1", "D"), ("G1", "M0"), ("W", "U1"), ("D", "U0")):
        r = [wynik(l, a, c) - wynik(l, b, c) for l in linie]
        print(f"  {a} − {b}:", " ".join(f"{x:+.1f}" for x in r), "|", slownie(r), "" if a == "U1" else "(opis)")
