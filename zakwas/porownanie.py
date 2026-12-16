#!/usr/bin/env python3
"""Porównanie dwóch wariantów na zamrożonym teście: różnice po ziarnach, rozrzut i przedział z bootstrapu.

Ten sam rachunek co w analizie E02 (eksperymenty/E02-sprawdzalne-kroki/analiza.py), wydzielony od E03,
żeby kolejne karty liczyły rozstrzygnięcia jednym kodem. Plik E02 zostaje bez zmian.

Warunki efektu: różnica dodatnia w każdym ziarnie, średnia co najmniej równa progowi, średnia większa
od odchylenia standardowego różnic między ziarnami i 95% przedział, który nie obejmuje zera. Przedział
mierzy tylko niepewność doboru zadań (bootstrap po zadaniach testu, warstwowo), dlatego rozrzut ziaren
jest osobnym warunkiem.
"""
import random
import statistics

LOSOWAN = 10000
ZIARNO_LOSOWANIA = 20261216


def przedzial(roznice_po_zadaniach, warstwy):
    """95% przedział dla średniej różnicy trafień w punktach procentowych."""
    los = random.Random(ZIARNO_LOSOWANIA)
    n = sum(len(w) for w in warstwy)
    srednie = []
    for _ in range(LOSOWAN):
        suma = 0.0
        for warstwa in warstwy:
            suma += sum(roznice_po_zadaniach[i] for i in los.choices(warstwa, k=len(warstwa)))
        srednie.append(100 * suma / n)
    srednie.sort()
    return srednie[int(0.025 * LOSOWAN)], srednie[int(0.975 * LOSOWAN) - 1]


def przedzial_po_szablonach(roznice_po_zadaniach, warstwy, szablon_zadania):
    """95% przedział jak wyżej, ale losowane są całe szablony (od E05). Zadania z jednego szablonu nie są
    niezależne (E04: wynik na szablonie zmieniał się między ziarnami o kilkanaście zadań z 20), więc
    przedział z losowania zadań zaniża niepewność. W każdej warstwie losujemy ze zwracaniem tyle szablonów,
    ile w niej jest, i bierzemy wszystkie ich zadania; średnią warstwy ważymy jej udziałem w teście."""
    los = random.Random(ZIARNO_LOSOWANIA)
    n = sum(len(w) for w in warstwy)
    grupy = []
    for warstwa in warstwy:
        po = {}
        for i in warstwa:
            po.setdefault(szablon_zadania[i], []).append(roznice_po_zadaniach[i])
        grupy.append([(sum(v), len(v)) for _, v in sorted(po.items())])
    srednie = []
    for _ in range(LOSOWAN):
        wynik = 0.0
        for warstwa, g in zip(warstwy, grupy):
            wyb = los.choices(g, k=len(g))
            wynik += len(warstwa) * sum(s for s, _ in wyb) / sum(k for _, k in wyb)
        srednie.append(100 * wynik / n)
    srednie.sort()
    return srednie[int(0.025 * LOSOWAN)], srednie[int(0.975 * LOSOWAN) - 1]


def porownaj(nazwa, pary, warstwy, prog, rozstrzygaj, prog_nowe=3.0):
    """pary: lista (trafienia wariantu, trafienia odniesienia) po ziarnach; trafienia to {id zadania: bool}.
    warstwy: [id zadań z szablonów znanych, id zadań z szablonów nowych]. Przy rozstrzygaj=False
    (niepełny komplet ziaren albo porównanie tylko opisowe) pole „efekt” zostaje puste."""
    ids = [i for w in warstwy for i in w]
    nowe = warstwy[1]
    po_ziarnach = [100 * sum(a[i] - b[i] for i in ids) / len(ids) for a, b in pary]
    srednia = statistics.mean(po_ziarnach)
    odch = statistics.stdev(po_ziarnach) if len(po_ziarnach) > 1 else None
    lo, hi = przedzial({i: statistics.mean(a[i] - b[i] for a, b in pary) for i in ids}, warstwy)
    nowe_srednia = statistics.mean(100 * sum(a[i] - b[i] for i in nowe) / len(nowe) for a, b in pary)
    nlo, nhi = przedzial({i: statistics.mean(a[i] - b[i] for a, b in pary) for i in nowe}, [nowe])
    warunki = {
        "dodatnia_w_kazdym_ziarnie": all(r > 0 for r in po_ziarnach),
        "srednia_co_najmniej_prog": srednia >= prog,
        "srednia_ponad_rozrzut_ziaren": odch is not None and srednia > odch,
        "przedzial_bez_zera": lo > 0,
    }
    efekt = all(warunki.values()) if rozstrzygaj else None
    przeniesienie = nowe_srednia >= prog_nowe and nlo > 0
    wynik = {
        "roznice_po_ziarnach": [round(r, 1) for r in po_ziarnach], "srednia": round(srednia, 1),
        "odchylenie_ziaren": None if odch is None else round(odch, 1),
        "przedzial95": [round(lo, 1), round(hi, 1)],
        "na_szablonach_nowych": round(nowe_srednia, 1), "przedzial95_nowe": [round(nlo, 1), round(nhi, 1)],
        "prog": prog, "warunki": warunki, "efekt": efekt,
        "przeniesienie_na_nowe_szablony": przeniesienie if efekt else None,
    }
    print(f"\n{nazwa}")
    print(f"  różnice po ziarnach: {wynik['roznice_po_ziarnach']} p.p., średnia {srednia:+.1f} (próg {prog:.0f}), "
          f"odchylenie między ziarnami {'—' if odch is None else f'{odch:.1f}'}, 95% przedział [{lo:+.1f}; {hi:+.1f}]")
    print(f"  na szablonach nowych: {nowe_srednia:+.1f} p.p., 95% przedział [{nlo:+.1f}; {nhi:+.1f}]")
    for k, v in warunki.items():
        print(f"  {'tak' if v else 'NIE':3s}  {k}")
    if efekt is None:
        print("  => opisowo, bez rozstrzygnięcia")
    elif efekt:
        print("  => EFEKT" + ("" if przeniesienie else " (bez potwierdzonego przeniesienia na szablony nowe)"))
    else:
        print("  => brak efektu")
    return wynik
