#!/usr/bin/env python3
"""Zestawienie wyników E02 (uruchamiać na R620 w /mnt/ssd/zakwas).

    python3 kod/e02-analiza.py [--ziarna 1 2 3] [--json wyniki/E02/zestawienie.json]

Czyta odpowiedzi z wyniki/E02 (m0/, m0r/ oraz z<ziarno>/{UG,SW,SK}/test-znane.jsonl i test-nowe.jsonl),
ocenia je sędzią na wzorcach i śladach z dane/e02 i liczy rozstrzygnięcia dokładnie według sekcji
„Kryterium” karty E02. Miara główna to trafność wyniku (linia OUTPUT równa wyjściu programu) na całym
teście. Trafność śladu (wynik i wszystkie linie śladu równe wzorcowym) podajemy obok.

Do rozstrzygnięć wchodzą tylko ziarna podane w --ziarna i wszystkie muszą być obecne. Katalog z<coś>
spoza tej listy jest błędem. Wyjątki: po zadziałaniu reguły stopu (jest tylko pierwsze ziarno i UG nie
przekracza progu) oraz z --czastkowe (podgląd w trakcie przebiegu) zestawienie jest opisowe i nie
ogłasza efektu. Wariantu, którego w danym ziarnie nie trenowano (decyzja.json z Maca), nie traktujemy
jako braku danych.
"""
import argparse
import json
import pathlib
import random
import statistics
import sys

sys.path.insert(0, "kod")
from sedzia import kroki_dobre, wczytaj, wynik_z_odpowiedzi  # noqa: E402

W = pathlib.Path("wyniki/E02")
D = pathlib.Path("dane/e02")
WARIANTY = ["UG", "SW", "SK"]
CZESCI = ["znane", "nowe"]
LOSOWAN = 10000
PROG_DAREMNOSCI = 5.0   # ziarno 1: UG musi mieć tyle punktów ponad punkt odniesienia, żeby liczyć dalej
PROG_UG = 10.0          # pytanie 1
PROG_SW = 5.0           # pytanie 2
PROG_SK = 3.0           # pytanie 3
PROG_NOWE = 3.0         # od tylu punktów na szablonach nowych mówimy o przeniesieniu


def ocen(katalog, wzorce, tryb):
    """(miary, trafienia wyniku po zadaniach) albo None, gdy brakuje pliku odpowiedzi."""
    miary, trafienia = {}, {}
    razem = {"n": 0, "wynik": 0, "slad": 0, "bez": 0, "uciete": 0, "tokeny": 0}
    for czesc in CZESCI:
        plik = katalog / f"test-{czesc}.jsonl"
        if not plik.exists():
            return None
        odp = wczytaj(plik)
        wz = wzorce[czesc]
        if {o["id"] for o in odp} != set(wz) or len(odp) != len(wz):
            sys.exit(f"{plik}: odpowiedzi nie pokrywają dokładnie zadań testu")
        licz = {"n": len(odp), "wynik": 0, "slad": 0, "bez": 0, "uciete": 0, "tokeny": 0}
        for o in odp:
            z = wz[o["id"]]
            w = wynik_z_odpowiedzi(o["tekst"], tryb)
            trafienia[o["id"]] = w == z["wzorzec"]
            licz["wynik"] += trafienia[o["id"]]
            licz["slad"] += tryb == "kroki" and kroki_dobre(o["tekst"], z)
            licz["bez"] += w is None
            licz["uciete"] += bool(o.get("uciete"))
            licz["tokeny"] += o.get("tokeny", 0)
        for k in ("wynik", "slad", "bez", "uciete"):
            miary[f"{czesc}_{k}"] = 100 * licz[k] / licz["n"]
        for k, v in licz.items():
            razem[k] += v
    for k in ("wynik", "slad", "bez", "uciete"):
        miary[f"test_{k}"] = 100 * razem[k] / razem["n"]
    miary["tokeny_na_odpowiedz"] = razem["tokeny"] / razem["n"]
    for poziom in (1, 2, 3):
        ids = [i for c in CZESCI for i, z in wzorce[c].items() if z["poziom"] == poziom]
        miary[f"poziom{poziom}_wynik"] = 100 * sum(trafienia[i] for i in ids) / len(ids)
    return miary, trafienia


def przedzial(roznice_po_zadaniach, warstwy):
    """95% przedział dla średniej różnicy trafień (w punktach procentowych), bootstrap po zadaniach
    testu, warstwowo, ze stałym ziarnem. Mierzy niepewność doboru zadań, nie rozrzut między ziarnami."""
    los = random.Random(20261215)
    n = sum(len(w) for w in warstwy)
    srednie = []
    for _ in range(LOSOWAN):
        suma = 0.0
        for warstwa in warstwy:
            suma += sum(roznice_po_zadaniach[i] for i in los.choices(warstwa, k=len(warstwa)))
        srednie.append(100 * suma / n)
    srednie.sort()
    return srednie[int(0.025 * LOSOWAN)], srednie[int(0.975 * LOSOWAN) - 1]


def porownaj(nazwa, pary, pary_nowe, warstwy, prog, rozstrzygaj):
    """pary: lista (trafienia wariantu, trafienia odniesienia) po ziarnach, dla całego testu;
    pary_nowe: to samo z odniesieniem właściwym dla szablonów nowych. Przy rozstrzygaj=False (niepełny
    komplet ziaren) zestawienie jest opisowe i pole „efekt” zostaje puste."""
    ids = [i for w in warstwy for i in w]
    nowe = warstwy[1]
    po_ziarnach = [100 * sum(a[i] - b[i] for i in ids) / len(ids) for a, b in pary]
    srednia = statistics.mean(po_ziarnach)
    odch = statistics.stdev(po_ziarnach) if len(po_ziarnach) > 1 else None
    lo, hi = przedzial({i: statistics.mean(a[i] - b[i] for a, b in pary) for i in ids}, warstwy)
    nowe_srednia = statistics.mean(100 * sum(a[i] - b[i] for i in nowe) / len(nowe) for a, b in pary_nowe)
    nlo, nhi = przedzial({i: statistics.mean(a[i] - b[i] for a, b in pary_nowe) for i in nowe}, [nowe])
    warunki = {
        "dodatnia_w_kazdym_ziarnie": all(r > 0 for r in po_ziarnach),
        "srednia_co_najmniej_prog": srednia >= prog,
        "srednia_ponad_rozrzut_ziaren": odch is not None and srednia > odch,
        "przedzial_bez_zera": lo > 0,
    }
    efekt = all(warunki.values()) if rozstrzygaj else None
    przeniesienie = nowe_srednia >= PROG_NOWE and nlo > 0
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
        print("  => zestawienie cząstkowe, bez rozstrzygnięcia")
    elif efekt:
        print("  => EFEKT" + ("" if przeniesienie else " (bez potwierdzonego przeniesienia na szablony nowe)"))
    else:
        print("  => brak efektu")
    return wynik


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ziarna", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--czastkowe", action="store_true", help="podgląd przy niepełnym komplecie ziaren, bez rozstrzygnięć")
    ap.add_argument("--json")
    args = ap.parse_args()

    wzorce = {c: {z["id"]: z for z in wczytaj(D / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    if set(wzorce["znane"]) & set(wzorce["nowe"]):
        sys.exit("to samo id zadania w obu częściach testu")
    warstwy = [list(wzorce[c]) for c in CZESCI]
    obce = [p.name for p in W.glob("z*") if p.is_dir() and p.name not in {f"z{s}" for s in args.ziarna}]
    if obce:
        sys.exit(f"katalogi spoza listy ziaren: {obce}")

    oceny = {}
    m0 = ocen(W / "m0", wzorce, "kroki")
    m0r = ocen(W / "m0r", wzorce, "rozumowanie")
    if m0 is None or m0r is None:
        sys.exit("brak odpowiedzi modelu wyjściowego (m0 albo m0r)")
    oceny["M0 (ślad)"], oceny["M0 (rozumowanie)"] = m0, m0r
    decyzje = {}
    for s in args.ziarna:
        plik = W / f"z{s}" / "decyzja.json"
        if not plik.exists():
            continue
        decyzje[s] = json.load(open(plik, encoding="utf-8"))
        for u in WARIANTY:
            o = ocen(W / f"z{s}" / u, wzorce, "kroki")
            trenowany = u == "UG" or decyzje[s][f"trenuj_{u}"]
            if trenowany and o is None:
                sys.exit(f"ziarno {s}: brak odpowiedzi wariantu {u}, choć miał być trenowany")
            if not trenowany and o is not None:
                sys.exit(f"ziarno {s}: są odpowiedzi wariantu {u}, choć nie miał być trenowany")
            if o:
                oceny[f"{u} z{s}"] = o

    print(f"{'wariant':18s}{'wynik':>8s}{'znane':>8s}{'nowe':>8s}{'ślad':>8s}{'bez OUT':>9s}{'ucięte':>8s}{'tok./odp.':>11s}{'poz.1':>8s}{'poz.2':>8s}{'poz.3':>8s}")
    for nazwa, (m, _) in oceny.items():
        print(f"{nazwa:18s}{m['test_wynik']:7.1f}%{m['znane_wynik']:7.1f}%{m['nowe_wynik']:7.1f}%{m['test_slad']:7.1f}%"
              f"{m['test_bez']:8.1f}%{m['test_uciete']:7.1f}%{m['tokeny_na_odpowiedz']:11.0f}"
              f"{m['poziom1_wynik']:7.1f}%{m['poziom2_wynik']:7.1f}%{m['poziom3_wynik']:7.1f}%")

    print("\ndane i treningi:")
    for s, d in decyzje.items():
        linia = (f"  ziarno {s}: SW {d['sw_przykladow']} przykładów, SK {d['sk_przykladow']}, "
                 f"filtr kroków zmienia {d['udzial_zmienionych_proc']}% przykładów SW")
        for u in WARIANTY:
            plik = W / f"z{s}" / f"{u}.trening.stat.json"
            if plik.exists():
                t = json.load(open(plik, encoding="utf-8"))
                linia += (f"; {u}: {t['przykladow']} prz., {t['kroki']} kroków, {t['epoki']} przejścia, "
                          f"strata {t['strata_pierwsza']:.2f}→{t['strata_ostatnia']:.2f}, {t['czas_s'] / 60:.0f} min")
        print(linia)

    # Punkt odniesienia: lepszy z dwóch wyników modelu wyjściowego, osobno dla całego testu i dla szablonów nowych.
    odn = m0 if m0[0]["test_wynik"] >= m0r[0]["test_wynik"] else m0r
    odn_nowe = m0 if m0[0]["nowe_wynik"] >= m0r[0]["nowe_wynik"] else m0r
    nazwij = lambda o: "M0 (ślad)" if o is m0 else "M0 (rozumowanie)"
    print(f"\npunkt odniesienia: {nazwij(odn)}, {odn[0]['test_wynik']:.1f}% na całym teście; "
          f"na szablonach nowych {nazwij(odn_nowe)}, {odn_nowe[0]['nowe_wynik']:.1f}%")
    werdykt = {"punkt_odniesienia": nazwij(odn), "punkt_odniesienia_nowe": nazwij(odn_nowe)}

    gotowe = [s for s in args.ziarna if s in decyzje]
    pierwsze = args.ziarna[0]
    if pierwsze not in gotowe:
        sys.exit(f"brak wyników ziarna {pierwsze}, od którego zależy reguła stopu")
    nadwyzka = oceny[f"UG z{pierwsze}"][0]["test_wynik"] - odn[0]["test_wynik"]
    werdykt["pierwsze_ziarno_UG_minus_odniesienie"] = round(nadwyzka, 1)
    stop = gotowe == [pierwsze] and nadwyzka < PROG_DAREMNOSCI
    werdykt["regula_stopu"] = stop
    komplet = gotowe == list(args.ziarna)
    if stop:
        print(f"\nREGUŁA STOPU: w ziarnie {pierwsze} UG ma {nadwyzka:+.1f} p.p. wobec punktu odniesienia (próg {PROG_DAREMNOSCI:.0f}). "
              "Model nie uczy się z wzorcowego śladu w tym budżecie; kolejnych ziaren nie liczymy. Liczby niżej są opisowe.")
    elif not komplet:
        if not args.czastkowe:
            sys.exit(f"gotowe ziarna: {gotowe} z {list(args.ziarna)}; do podglądu użyj --czastkowe")
        print(f"\ngotowe ziarna: {gotowe} z {list(args.ziarna)} — zestawienie cząstkowe")
    werdykt["komplet_ziaren"] = komplet

    werdykt["pytanie1_UG"] = porownaj(
        "Pytanie 1: czy model uczy się ze śladów wzorcowych (UG − punkt odniesienia)",
        [(oceny[f"UG z{s}"][1], odn[1]) for s in gotowe], [(oceny[f"UG z{s}"][1], odn_nowe[1]) for s in gotowe],
        warstwy, PROG_UG, komplet)
    if stop:
        werdykt["pytanie1_UG"]["efekt"] = False
    sw = [s for s in gotowe if f"SW z{s}" in oceny]
    if sw and len(sw) == len(gotowe):
        werdykt["pytanie2_SW"] = porownaj(
            "Pytanie 2: czy runda samouczenia w zapisie śladu poprawia model (SW − punkt odniesienia)",
            [(oceny[f"SW z{s}"][1], odn[1]) for s in sw], [(oceny[f"SW z{s}"][1], odn_nowe[1]) for s in sw],
            warstwy, PROG_SW, komplet)
    else:
        werdykt["pytanie2_SW"] = {"efekt": False if (komplet or stop) else None,
                                  "powod": "SW nie był trenowany we wszystkich ziarnach: M0 za rzadko trafia w tym zapisie"}
        print("\nPytanie 2: SW nie był trenowany we wszystkich ziarnach (za mało poprawnych prób M0)")
    udzialy = [decyzje[s]["udzial_zmienionych_proc"] for s in gotowe if decyzje[s]["udzial_zmienionych_proc"] is not None]
    sk = [s for s in gotowe if f"SK z{s}" in oceny]
    if sk and len(sk) == len(gotowe):
        werdykt["pytanie3_SK"] = porownaj(
            "Pytanie 3: czy sprawdzanie kroków poprawia dane (SK − SW)",
            [(oceny[f"SK z{s}"][1], oceny[f"SW z{s}"][1]) for s in sk], [(oceny[f"SK z{s}"][1], oceny[f"SW z{s}"][1]) for s in sk],
            warstwy, PROG_SK, komplet)
    else:
        werdykt["pytanie3_SK"] = {"efekt": None, "powod": "SK nie był trenowany we wszystkich ziarnach (reguły z karty)"}
        print("\nPytanie 3: bez porównania — SK nie był trenowany we wszystkich ziarnach (reguły z karty)")
    werdykt["pytanie3_SK"]["udzial_przykladow_SW_zmienionych_przez_filtr_krokow_proc"] = udzialy
    print(f"  odsetek przykładów SW, które filtr kroków usuwa albo zamienia, po ziarnach: {udzialy}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"oceny": {k: v[0] for k, v in oceny.items()}, "decyzje": decyzje, "werdykt": werdykt}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
