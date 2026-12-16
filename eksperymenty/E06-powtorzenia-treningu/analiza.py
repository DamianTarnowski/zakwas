#!/usr/bin/env python3
"""E06: zestawienie i rozstrzygnięcia (uruchamiać na R620 w /mnt/ssd/zakwas, jako kod/e06-analiza.py).

    python3 kod/e06-analiza.py [--czastkowe] [--json wyniki/E06/zestawienie.json]

Powtórzenie 0 to trening z E05 (wyniki/E05/z<S>/<U>), powtórzenia 1 i 2 to nowe treningi E06
(wyniki/E06/z<S>/r<R>/<U>) na tych samych danych z innym ziarnem treningu. Rozstrzygnięcia liczymy
wyłącznie z nowych powtórzeń: wynik ucznia w ziarnie puli to średnia jego trafień z powtórzeń 1 i 2.
"""
import argparse
import json
import pathlib
import statistics
import sys

sys.path.insert(0, "kod")
from porownanie import porownaj, przedzial_po_szablonach  # noqa: E402

T = pathlib.Path("dane/e05")
W5 = pathlib.Path("wyniki/E05")
W6 = pathlib.Path("wyniki/E06")
ZIARNA = [4, 5, 6]
NOWE = [1, 2]
UCZNIOWIE = ["U0", "U1", "D"]
CZESCI = ["znane", "nowe"]
PROG = 3.0
PARY = (("U1", "U0"), ("U1", "D"), ("D", "U0"))


def wczytaj(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def katalog(s, r, u):
    return W5 / f"z{s}" / u if r == 0 else W6 / f"z{s}" / f"r{r}" / u


def trafienia(s, r, u, zadania):
    """{id: bool} albo None, gdy brakuje ocen."""
    t = {}
    for c in CZESCI:
        plik = katalog(s, r, u) / f"test-{c}.oceny.jsonl"
        if not plik.exists():
            return None
        oceny = wczytaj(plik)
        if {o["id"] for o in oceny} != set(zadania[c]) or len(oceny) != len(zadania[c]):
            sys.exit(f"{plik}: oceny nie pokrywają dokładnie zadań testu")
        for o in oceny:
            t[o["id"]] = bool(o["dobrze"])
    return t


def trafienia_z(kat, zadania):
    t = {}
    for c in CZESCI:
        plik = kat / f"test-{c}.oceny.jsonl"
        if not plik.exists():
            return None
        oceny = wczytaj(plik)
        if {o["id"] for o in oceny} != set(zadania[c]) or len(oceny) != len(zadania[c]):
            sys.exit(f"{plik}: oceny nie pokrywają dokładnie zadań testu")
        for o in oceny:
            t[o["id"]] = bool(o["dobrze"])
    return t


def trafienia_w(s, zadania):
    return trafienia_z(W6 / f"z{s}" / "w" / "U0w", zadania)


def trafienia_e05(s, u, zadania):
    return trafienia_z(W5 / f"z{s}" / u, zadania)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--czastkowe", action="store_true", help="podgląd przy niepełnym komplecie, bez rozstrzygnięć")
    ap.add_argument("--json")
    ap.add_argument("--e06", help="inny katalog wyników E06 (tylko do testu programu na podstawionych plikach)")
    args = ap.parse_args()
    if args.e06:
        global W6
        W6 = pathlib.Path(args.e06)
        print(f"UWAGA: wyniki E06 czytane z {W6} — to test programu, nie wynik")

    zadania = {c: {z["id"]: z for z in wczytaj(T / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    warstwy = [list(zadania[c]) for c in CZESCI]
    ids = warstwy[0] + warstwy[1]
    szablon = {i: z["szablon"] for c in CZESCI for i, z in zadania[c].items()}
    proc = lambda t, czesc: 100 * sum(t[i] for i in czesc) / len(czesc)

    t = {}
    for s in ZIARNA:
        for r in [0] + NOWE:
            for u in UCZNIOWIE:
                x = trafienia(s, r, u, zadania)
                if x is None and r == 0:
                    sys.exit(f"brak ocen E05 dla ziarna {s}, {u}")
                if x is not None:
                    t[(s, r, u)] = x
    komplet = all((s, r, u) in t for s in ZIARNA for r in NOWE for u in UCZNIOWIE)
    if not komplet and not args.czastkowe:
        brak = [(s, r, u) for s in ZIARNA for r in NOWE for u in UCZNIOWIE if (s, r, u) not in t]
        sys.exit(f"brakuje ocen: {brak}; do podglądu użyj --czastkowe")

    wynik = {"skutecznosc": {}, "rozrzut": {}, "roznice_po_powtorzeniach": {}, "werdykt": {}}
    print("skuteczność na teście (cały / znane / zarezerwowane); powtórzenie 0 to trening z E05")
    for s in ZIARNA:
        for u in UCZNIOWIE:
            czesci = []
            for r in [0] + NOWE:
                if (s, r, u) in t:
                    x = t[(s, r, u)]
                    m = [proc(x, ids), proc(x, warstwy[0]), proc(x, warstwy[1])]
                    wynik["skutecznosc"][f"{u} z{s} r{r}"] = [round(v, 1) for v in m]
                    czesci.append(f"r{r}: {m[0]:.1f} / {m[1]:.1f} / {m[2]:.1f}")
                else:
                    czesci.append(f"r{r}: —")
            print(f"  ziarno {s} {u:3s} " + "   ".join(czesci))

    # Przepis treningów E06 (zgodność z kartą sprawdza też e06-r620.sh). Przy komplecie plik jest wymagany.
    for s in ZIARNA:
        for r in NOWE:
            for u in UCZNIOWIE:
                stat = W6 / f"z{s}" / f"r{r}" / f"{u}.trening.stat.json"
                if stat.exists():
                    st = json.load(open(stat, encoding="utf-8"))
                    if st["ziarno"] != 100 * s + r:
                        sys.exit(f"{stat}: ziarno treningu {st['ziarno']}, a miało być {100 * s + r}")
                elif komplet and not args.e06:
                    sys.exit(f"brak {stat}")

    # Rozrzut samego treningu ucznia: te same dane (i ten sam nauczyciel G1), inne ziarno treningu.
    # a: odchylenie między treningami w obrębie ziarna puli (wariancje ważone stopniami swobody).
    # b: odchylenie średnich między ziarnami puli; zawiera jeszcze a^2/n, więc osobno szacujemy
    # odchylenie między pulami: pierwiastek z max(0, b^2 − a^2/n). Dla U1 „między pulami” obejmuje
    # też jednorazowy trening nauczyciela G1, którego E06 nie powtarza.
    print("\nrozrzut wyniku na całym teście (punkty procentowe)")
    odch_tr = {}
    for u in UCZNIOWIE:
        licz, mian, srednie, ile = 0.0, 0, [], []
        for s in ZIARNA:
            w = [proc(t[(s, r, u)], ids) for r in [0] + NOWE if (s, r, u) in t]
            srednie.append(statistics.mean(w))
            ile.append(len(w))
            if len(w) > 1:
                licz += (len(w) - 1) * statistics.variance(w)
                mian += len(w) - 1
        if mian:
            a = (licz / mian) ** 0.5
            b = statistics.stdev(srednie)
            pula = max(0.0, b * b - a * a / statistics.mean(ile)) ** 0.5
            odch_tr[u] = a
            wynik["rozrzut"][u] = {"miedzy_treningami_na_tych_samych_danych": round(a, 1), "miedzy_ziarnami_puli_srednich": round(b, 1),
                                   "miedzy_pulami_po_odjeciu_szumu_treningu": round(pula, 1), "treningow_na_ziarno": ile,
                                   "srednie_po_ziarnach": [round(x, 1) for x in srednie]}
            print(f"  {u:3s} między treningami na tych samych danych {a:.1f}; średnie między ziarnami puli {b:.1f}; "
                  f"między pulami po odjęciu szumu treningu {pula:.1f}; treningów na ziarno {ile}; średnie {[round(x, 1) for x in srednie]}")
    print("  szum treningu ucznia w różnicy dwóch wariantów (pierwiastek z sumy kwadratów) wobec rozrzutu różnic w E05:")
    for a_, b_ in PARY:
        if a_ in odch_tr and b_ in odch_tr:
            poj = (odch_tr[a_] ** 2 + odch_tr[b_] ** 2) ** 0.5
            e05 = statistics.stdev(proc(t[(s, 0, a_)], ids) - proc(t[(s, 0, b_)], ids) for s in ZIARNA)
            wynik["rozrzut"][f"{a_}-{b_}"] = {"z_treningu_pojedyncze": round(poj, 1), "z_treningu_srednie_z_dwoch": round(poj / 2 ** 0.5, 1),
                                              "zaobserwowane_E05_miedzy_ziarnami": round(e05, 1)}
            print(f"    {a_} − {b_}: z samego treningu {poj:.1f} (pojedyncze treningi), {poj / 2 ** 0.5:.1f} (średnie z dwóch); "
                  f"w E05 między ziarnami puli {e05:.1f}")

    # Każdy trening wariantu z każdym treningiem odniesienia w tym samym ziarnie puli. Numer powtórzenia
    # niczego nie paruje (inne dane, inna liczba kroków), więc bierzemy wszystkie pary; nie są niezależne.
    print("\nróżnice na całym teście w obrębie ziarna puli: różnica średnich i wszystkie pary treningów (pary zależne)")
    for a_, b_ in PARY:
        tab, wsz = {}, []
        for s in ZIARNA:
            wa = [proc(t[(s, r, a_)], ids) for r in [0] + NOWE if (s, r, a_) in t]
            wb = [proc(t[(s, r, b_)], ids) for r in [0] + NOWE if (s, r, b_) in t]
            pp = [x - y for x in wa for y in wb]
            wsz += pp
            tab[s] = {"roznica_srednich": round(statistics.mean(wa) - statistics.mean(wb), 1), "par": len(pp),
                      "dodatnich": sum(x > 0 for x in pp), "od": round(min(pp), 1), "do": round(max(pp), 1)}
        wynik["roznice_po_powtorzeniach"][f"{a_}-{b_}"] = tab
        print(f"  {a_} − {b_}: " + "; ".join(f"ziarno {s}: {v['roznica_srednich']:+.1f} (pary od {v['od']:+.1f} do {v['do']:+.1f}, dodatnich {v['dodatnich']} z {v['par']})" for s, v in tab.items()))
        print(f"    razem dodatnich {sum(x > 0 for x in wsz)} z {len(wsz)} par")

    if not komplet:
        print("\nkomplet nowych powtórzeń niepełny — bez rozstrzygnięć")
        zapisz(args.json, wynik)
        return

    def srednie_trafienia(s, u, powt):
        return {i: statistics.mean(t[(s, r, u)][i] for r in powt) for i in ids}

    def para(a, b, powt):
        return [(srednie_trafienia(s, a, powt), srednie_trafienia(s, b, powt)) for s in ZIARNA]

    def szablonowy(a, b, powt):
        pp = para(a, b, powt)
        r = {i: statistics.mean(x[i] - y[i] for x, y in pp) for i in ids}
        lo, hi = przedzial_po_szablonach(r, warstwy, szablon)
        print(f"  95% przedział z losowania całych szablonów (cały test): [{lo:+.1f}; {hi:+.1f}]")
        return [lo, hi]

    # Pytanie 1: U1 − U0 na nowych powtórzeniach, kryterium 1a z kart E04 i E05.
    p1 = porownaj("Pytanie 1: U1 − U0, średnie z nowych powtórzeń (kryterium 1a z E05)", para("U1", "U0", NOWE), warstwy, PROG, True)
    p1["po_szablonach"] = [round(x, 1) for x in szablonowy("U1", "U0", NOWE)]
    nowe_p1 = statistics.mean(100 * sum(x[i] - y[i] for i in warstwy[1]) / len(warstwy[1]) for x, y in para("U1", "U0", NOWE))
    p1["warunki"]["na_szablonach_zarezerwowanych_nieujemna"] = nowe_p1 >= 0  # pełna wartość, bez zaokrąglenia
    print(f"  {'tak' if nowe_p1 >= 0 else 'NIE':3s}  na_szablonach_zarezerwowanych_nieujemna")
    if p1["efekt"] and nowe_p1 < 0:
        p1["efekt"] = False
        p1["przeniesienie_na_nowe_szablony"] = None
        print("  => brak efektu: średnia różnica na szablonach zarezerwowanych jest ujemna")
    r1 = "utrzymany" if p1["efekt"] else "nieutrzymany"
    if not p1["efekt"] and p1["srednia"] < 0:
        o = porownaj("Pytanie 1, sprawdzenie odwrotne (U0 − U1)", para("U0", "U1", NOWE), warstwy, PROG, True)
        wynik["werdykt"]["p1_odwrotnie"] = o
        if o["efekt"]:
            r1 = "wynik odwrotny"
    wynik["werdykt"]["p1_U1_minus_U0"] = p1

    # Pytanie 2: U1 − D, pięć warunków, w obie strony.
    def piec(nazwa, a, b):
        w = porownaj(nazwa, para(a, b, NOWE), warstwy, PROG, True)
        surowy = szablonowy(a, b, NOWE)
        w["po_szablonach"] = [round(x, 1) for x in surowy]
        ok = surowy[0] > 0  # pełna wartość, zaokrąglenie tylko do wydruku
        w["warunki"]["przedzial_po_szablonach_bez_zera"] = ok
        print(f"  {'tak' if ok else 'NIE':3s}  przedzial_po_szablonach_bez_zera (piąty warunek; rozstrzyga linia ROZSTRZYGNIĘCIE niżej)")
        cztery = bool(w["efekt"])
        w["efekt"] = cztery and ok
        return w, cztery

    w, cztery = piec("Pytanie 2: U1 − D, średnie z nowych powtórzeń (pięć warunków)", "U1", "D")
    wynik["werdykt"]["p2_U1_minus_D"] = w
    if w["efekt"]:
        r2 = "dwie rundy lepsze niż jedna z podwojonym budżetem (na tych trzech pulach i nauczycielach)"
    elif cztery:
        r2 = "nie wykazano różnicy (cztery warunki spełnione, przedział z losowania szablonów obejmuje zero)"
    else:
        r2 = "nie wykazano różnicy"
        if w["srednia"] < 0:
            o, cztery_o = piec("Pytanie 2, sprawdzenie odwrotne: D − U1 (pięć warunków)", "D", "U1")
            wynik["werdykt"]["p2_D_minus_U1"] = o
            if o["efekt"]:
                r2 = "jedna runda z podwojonym budżetem lepsza niż dwie (na tych trzech pulach i nauczycielach)"
    # Zastrzeżenie z karty: wynik dodatni z nowych powtórzeń, który na wszystkich trzech treningach
    # (z treningiem E05) nie ma zgodnego znaku w każdym ziarnie puli albo średniej co najmniej równej
    # progowi, zapisujemy jako niestabilny.
    def trzy(a, b):
        d = [100 * sum(x[i] - y[i] for i in ids) / len(ids) for x, y in para(a, b, [0] + NOWE)]
        return all(v > 0 for v in d) and statistics.mean(d) >= PROG, [round(v, 1) for v in d]
    DOPISEK = " — NIESTABILNY: na wszystkich trzech treningach (z treningiem E05) warunek znaku albo progu nie zachodzi"
    if r1 == "utrzymany":
        ok, d = trzy("U1", "U0")
        wynik["werdykt"]["p1_trzy_treningi"] = {"roznice_po_ziarnach": d, "znak_i_prog": ok}
        if not ok:
            r1 += DOPISEK
    if r2.startswith("dwie rundy lepsze") or r2.startswith("jedna runda z podwojonym budżetem lepsza"):
        ok, d = trzy("U1", "D") if r2.startswith("dwie") else trzy("D", "U1")
        wynik["werdykt"]["p2_trzy_treningi"] = {"roznice_po_ziarnach": d, "znak_i_prog": ok}
        if not ok:
            r2 += DOPISEK
    wynik["werdykt"]["rozstrzygniecie_p1"], wynik["werdykt"]["rozstrzygniecie_p2"] = r1, r2
    print(f"\nROZSTRZYGNIĘCIE pytania 1 (U1 wobec U0 na nowych treningach): {r1}")
    print(f"ROZSTRZYGNIĘCIE pytania 2 (U1 wobec D na nowych treningach): {r2}")

    print("\nOpisowo, bez rozstrzygnięć:")
    wynik["opisowo"] = {}
    for nazwa, a, b, powt in (("D − U0, nowe powtórzenia", "D", "U0", NOWE),
                              ("U1 − U0, wszystkie trzy treningi (z E05)", "U1", "U0", [0] + NOWE),
                              ("U1 − D, wszystkie trzy treningi (z E05)", "U1", "D", [0] + NOWE),
                              ("D − U0, wszystkie trzy treningi (z E05)", "D", "U0", [0] + NOWE)):
        x = porownaj(nazwa, para(a, b, powt), warstwy, 0.0, False)
        x["po_szablonach"] = [round(v, 1) for v in szablonowy(a, b, powt)]
        wynik["opisowo"][nazwa] = x

    # U0w: rozwiązania M0 dla dokładnie tych zadań, które ma U1w (trening z ziarnem puli, jak w E05).
    u0w = {s: trafienia_w(s, zadania) for s in ZIARNA}
    if all(v is not None for v in u0w.values()):
        u1w = {s: trafienia_e05(s, "U1w", zadania) for s in ZIARNA}
        for s in ZIARNA:
            stat = W6 / f"z{s}" / "w" / "U0w.trening.stat.json"
            if stat.exists():
                if json.load(open(stat, encoding="utf-8"))["ziarno"] != s:
                    sys.exit(f"{stat}: ziarno treningu U0w ma być równe ziarnu puli")
            elif not args.e06:
                sys.exit(f"brak {stat}")
        print("\nU0w (opisowo; jeden trening na ziarno, ten sam test co E05):")
        for s in ZIARNA:
            x = u0w[s]
            wynik["skutecznosc"][f"U0w z{s}"] = [round(proc(x, ids), 1), round(proc(x, warstwy[0]), 1), round(proc(x, warstwy[1]), 1)]
            print(f"  ziarno {s} U0w: {proc(x, ids):.1f} / {proc(x, warstwy[0]):.1f} / {proc(x, warstwy[1]):.1f}")
        for nazwa, pp in (("U1w − U0w: autor rozwiązań przy dokładnie tych samych zadaniach (trening E05, ziarno puli)", [(u1w[s], u0w[s]) for s in ZIARNA]),
                          ("U0w − U0: co zmienia usunięcie 5–9 zadań rozwiązanych tylko przez M0 (ten sam przepis, inne dane)", [(u0w[s], t[(s, 0, "U0")]) for s in ZIARNA])):
            x = porownaj(nazwa, pp, warstwy, 0.0, False)
            zn = [round(100 * sum(a[i] - b[i] for i in warstwy[0]) / len(warstwy[0]), 1) for a, b in pp]
            print(f"  na szablonach znanych po ziarnach: {zn}")
            x["na_szablonach_znanych_po_ziarnach"] = zn
            wynik["opisowo"][nazwa] = x
    else:
        print("\nU0w: brak kompletu ocen")
    zapisz(args.json, wynik)


def zapisz(sciezka, wynik):
    if sciezka:
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
