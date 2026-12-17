"""RP10, hipoteza 9 z WNIOSKI.md: czy U1 pisze jak swój nauczyciel G1 bardziej niż jak G1 z innych linii.

Napisane przed otwarciem wyników RP10. Nie czyta ocen, tylko odpowiedzi na test. Miara jak w
RP05-analizy-dodatkowe/dziedziczenie-stylu.py: odsetek zadań testu z identycznym szkieletem kodu.
Przewidywanie: ta sama linia > średnia innych linii w co najmniej 9 z 10 linii (znane) i 8 z 10 (nowe).
Kontrola: to samo dla U0, którego nauczycielem jest M0, a nie G1. Tu spodziewana różnica to około zera.

    cd /mnt/ssd/zakwas && python3 styl-prowadzacego.py
"""
import collections
import json
import pathlib
import re
import statistics as st

W, D = pathlib.Path("wyniki/RP10"), pathlib.Path("dane/rp10")
LINIE = range(11, 21)
KW = set("for foreach while if else return int long string char bool new var in public static void true false "
         "using break continue do switch case".split())


def szkielet(tekst):
    m = re.search(r"```[^\n]*\n(.*?)```", tekst, re.S)
    nazwy, o = {}, []
    for x in re.findall(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]", m.group(1) if m else tekst):
        o.append("0" if x.isdigit() else nazwy.setdefault(x, f"v{len(nazwy)}") if x[0].islower() and x not in KW else x)
    return " ".join(o)


wiersze = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
czesci = {c: [z["id"] for z in wiersze(D / f"test-{c}.zadania.jsonl")] for c in ("znane", "nowe")}
kod = {}
for l in LINIE:
    for w in ["G1"] + [f"{u}r{r}" for u in ("U1", "U0") for r in (1, 2, 3)]:
        kod[w, l] = {r["id"]: szkielet(r["tekst"]) for r in wiersze(W / f"L{l}" / f"{w}-test.answers.jsonl")}
        assert len(kod[w, l]) == sum(map(len, czesci.values())), (w, l)
for u in ("U1", "U0"):
    for c, ids in czesci.items():
        t = collections.defaultdict(dict)
        for a in LINIE:
            for b in LINIE:
                t[a][b] = 100 * st.mean(kod[f"{u}r{r}", a][i] == kod["G1", b][i] for r in (1, 2, 3) for i in ids)
        # Odejmujemy też, jak bardzo dany G1 jest podobny do uczniów w ogóle (niektórzy piszą po prostu typowo).
        swoj = [t[a][a] for a in LINIE]
        inni = [st.mean(t[a][b] for b in LINIE if b != a) for a in LINIE]
        obcy = [st.mean(t[b][a] for b in LINIE if b != a) for a in LINIE]
        r = [x - y for x, y in zip(swoj, inni)]
        q = [x - y for x, y in zip(swoj, obcy)]
        print(f"{u} wobec G1, {c}: swój {st.mean(swoj):.1f}%, inni {st.mean(inni):.1f}%, różnica {st.mean(r):+.1f} (odch. {st.stdev(r):.1f}), "
              f"dodatnich {sum(x > 0 for x in r)}/10; wobec obcych uczniów tego samego G1: {st.mean(q):+.1f}, dodatnich {sum(x > 0 for x in q)}/10")
        print("   linie:", " ".join(f"{x:+.1f}" for x in r))
