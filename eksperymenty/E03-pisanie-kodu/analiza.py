#!/usr/bin/env python3
"""Zestawienie wyników E03 (uruchamiać na R620 w /mnt/ssd/zakwas).

    python3 kod/e03-analiza.py [--czastkowe] [--json wyniki/E03/zestawienie.json]

Czyta oceny sędziego z wyniki/E03 (m0/ oraz z<ziarno>/{SW,BW,UG}/test-znane.oceny.jsonl
i test-nowe.oceny.jsonl) i liczy rozstrzygnięcia dokładnie według sekcji „Kryterium” karty E03.
Miara główna: odsetek zadań testu, w których odpowiedź przeszła wszystkie ukryte testy.

Rozstrzyga tylko komplet ziaren 1, 2, 3 i tylko wtedy, gdy model wyjściowy mieści się w pasmie
z karty. Po regule stopu (w ziarnie 1 SW nie jest lepszy od M0 albo nie było go z czego trenować)
ziarna 2 i 3 mają samego UG: pytanie 1 ma odpowiedź „brak efektu”, pytanie 3 jest rozstrzygane
na trzech ziarnach, reszta jest opisowa. --czastkowe: podgląd przy niepełnym komplecie, bez rozstrzygnięć.
"""
import argparse
import collections
import json
import pathlib
import statistics
import sys

sys.path.insert(0, "kod")
from porownanie import porownaj  # noqa: E402

W = pathlib.Path("wyniki/E03")
D = pathlib.Path("dane/e03")
WARIANTY = ["SW", "BW", "UG"]
ZIARNA = [1, 2, 3]
CZESCI = ["znane", "nowe"]
RODZINY = ["tablice", "liczby", "napisy"]
PASMO = (15.0, 80.0)   # M0 na całym teście musi się mieścić w tym pasmie, inaczej środowisko nie nadaje się do pomiaru
PROG_SW = 5.0          # pytanie 1: SW − M0
PROG_WERYFIKATOR = 3.0  # pytanie 2: SW − BW
PROG_UG = 5.0          # pytanie 3: UG − M0


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def ocen(katalog, zadania):
    """(miary, trafienia po zadaniach) albo None, gdy brakuje pliku ocen."""
    trafienia, kategorie, tokeny, uciete = {}, collections.Counter(), 0, 0
    for czesc in CZESCI:
        plik = katalog / f"test-{czesc}.oceny.jsonl"
        if not plik.exists():
            return None
        oceny = wczytaj(plik)
        if {o["id"] for o in oceny} != set(zadania[czesc]) or len(oceny) != len(zadania[czesc]):
            sys.exit(f"{plik}: oceny nie pokrywają dokładnie zadań testu")
        for o in oceny:
            trafienia[o["id"]] = bool(o["dobrze"])
            kategorie[o["kategoria"]] += 1
            tokeny += o.get("tokeny", 0)
            uciete += bool(o.get("uciete"))
    wszystkie = {i: z for c in CZESCI for i, z in zadania[c].items()}
    proc = lambda ids: 100 * sum(trafienia[i] for i in ids) / len(ids)
    miary = {"test": proc(list(wszystkie))}
    for czesc in CZESCI:
        miary[czesc] = proc(list(zadania[czesc]))
    for poziom in (1, 2, 3):
        miary[f"poziom{poziom}"] = proc([i for i, z in wszystkie.items() if z["poziom"] == poziom])
    for rodzina in RODZINY:
        miary[rodzina] = proc([i for i, z in wszystkie.items() if z["rodzina"] == rodzina])
    n = len(wszystkie)
    miary["kategorie"] = dict(kategorie.most_common())
    miary["tokeny_na_odpowiedz"] = tokeny / n
    miary["uciete"] = uciete
    return miary, trafienia


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--czastkowe", action="store_true", help="podgląd przy niepełnym komplecie ziaren, bez rozstrzygnięć")
    ap.add_argument("--json")
    args = ap.parse_args()

    zadania = {c: {z["id"]: z for z in wczytaj(D / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    if set(zadania["znane"]) & set(zadania["nowe"]):
        sys.exit("to samo id zadania w obu częściach testu")
    wszystkie = {i: z for c in CZESCI for i, z in zadania[c].items()}
    warstwy = [list(zadania[c]) for c in CZESCI]
    obce = [p.name for p in W.glob("z*") if p.is_dir() and p.name not in {f"z{s}" for s in ZIARNA}]
    if obce:
        sys.exit(f"katalogi spoza listy ziaren: {obce}")

    m0 = ocen(W / "m0", zadania)
    if m0 is None:
        sys.exit("brak ocen modelu wyjściowego (m0)")
    oceny = {"M0": m0}
    wynik_m0 = m0[0]["test"]
    w_pasmie = PASMO[0] <= wynik_m0 <= PASMO[1]

    # Co jest policzone w każdym ziarnie.
    decyzje, obecne = {}, {}
    for s in ZIARNA:
        plik = W / f"z{s}" / "decyzja.json"
        if not plik.exists():
            continue
        o = {u: ocen(W / f"z{s}" / u, zadania) for u in WARIANTY}
        if o["UG"] is None:
            if o["SW"] or o["BW"]:
                sys.exit(f"ziarno {s}: są oceny SW albo BW, a brakuje UG")
            continue  # dane są, uczniów tego ziarna jeszcze nie oceniono
        decyzje[s] = json.load(open(plik, encoding="utf-8"))
        obecne[s] = o
    gotowe = [s for s in ZIARNA if s in obecne]
    if gotowe and gotowe != ZIARNA[:len(gotowe)]:
        sys.exit(f"ziarna policzone nie po kolei: {gotowe}")

    # Reguła stopu z karty: po ziarnie 1 bez SW albo z SW nie lepszym od M0 dalsze ziarna mają samego UG.
    stop, nadwyzka1 = False, None
    if gotowe and w_pasmie:
        if obecne[1]["SW"] is None:
            stop = True
        else:
            nadwyzka1 = obecne[1]["SW"][0]["test"] - wynik_m0
            stop = nadwyzka1 <= 0
    for s in gotowe:
        ma_byc = decyzje[s]["trenuj_SW"] and (s == 1 or not stop)
        for u in ("SW", "BW"):
            if ma_byc and obecne[s][u] is None:
                sys.exit(f"ziarno {s}: brak ocen wariantu {u}, choć miał być trenowany")
            if not ma_byc and obecne[s][u] is not None:
                sys.exit(f"ziarno {s}: są oceny wariantu {u}, choć nie miał być trenowany")
        for u in WARIANTY:
            if obecne[s][u]:
                oceny[f"{u} z{s}"] = obecne[s][u]

    print(f"{'wariant':8s}{'test':>8s}{'znane':>8s}{'nowe':>8s}{'poz.1':>8s}{'poz.2':>8s}{'poz.3':>8s}{'tablice':>9s}{'liczby':>8s}{'napisy':>8s}"
          f"{'tok./odp.':>11s}{'ucięte':>8s}   kategorie odpowiedzi (liczba z {len(wszystkie)})")
    for nazwa, (m, _) in oceny.items():
        print(f"{nazwa:8s}{m['test']:7.1f}%{m['znane']:7.1f}%{m['nowe']:7.1f}%{m['poziom1']:7.1f}%{m['poziom2']:7.1f}%{m['poziom3']:7.1f}%"
              f"{m['tablice']:8.1f}%{m['liczby']:7.1f}%{m['napisy']:7.1f}%{m['tokeny_na_odpowiedz']:11.0f}{m['uciete']:8d}   {m['kategorie']}")

    # Wyniki po szablonach: M0 i średnia uczniów po ziarnach.
    po_szablonach = collections.defaultdict(list)
    for i, z in wszystkie.items():
        po_szablonach[z["szablon"]].append(i)
    nowe_szablony = {z["szablon"] for z in zadania["nowe"].values()}
    print(f"\n{'szablon':30s}{'zadań':>6s}{'M0':>8s}" + "".join(f"{u:>8s}" for u in WARIANTY) + "   (uczniowie: średnia po ziarnach)")
    szablony = {}
    for nazwa in sorted(po_szablonach):
        ids = po_szablonach[nazwa]
        wiersz = {"n": len(ids), "nowy": nazwa in nowe_szablony, "M0": 100 * sum(m0[1][i] for i in ids) / len(ids)}
        for u in WARIANTY:
            w = [100 * sum(oceny[f"{u} z{s}"][1][i] for i in ids) / len(ids) for s in gotowe if f"{u} z{s}" in oceny]
            wiersz[u] = statistics.mean(w) if w else None
        szablony[nazwa] = wiersz
        print(f"{nazwa + (' *' if wiersz['nowy'] else ''):30s}{len(ids):6d}{wiersz['M0']:7.1f}%"
              + "".join("       —" if wiersz[u] is None else f"{wiersz[u]:7.1f}%" for u in WARIANTY))
    print("  * szablon zarezerwowany dla testu")

    print("\ndane i treningi:")
    kroki, tempa = set(), set()
    for s in ZIARNA:
        plik = W / f"z{s}" / "decyzja.json"
        if not plik.exists():
            continue
        d = json.load(open(plik, encoding="utf-8"))
        linia = (f"  ziarno {s}: pojedyncza próba M0 na puli {d['trafnosc_pojedynczej_proby_proc']}%, choć raz w {d['prob_na_zadanie']} próbach "
                 f"{d['rozwiazane_choc_raz_proc']}%; SW {d['sw_przykladow']} przykładów, BW {d['bw_przykladow']} (w tym poprawnych {d['bw_przykladow_poprawnych']})")
        for u in WARIANTY:
            stat = W / f"z{s}" / f"{u}.trening.stat.json"
            if stat.exists():
                t = json.load(open(stat, encoding="utf-8"))
                kroki.add(t["kroki"])
                tempa.add(t["lr"])
                linia += (f"; {u}: {t['przykladow']} prz., {t['kroki']} kroków, {t['epoki']} przejścia, "
                          f"{t['tokeny_przetworzone'] / 1000:.0f} tys. tokenów (w tym {(t['tokeny_straty'] or 0) / 1000:.0f} tys. odpowiedzi), "
                          f"strata {t['strata_pierwsza']:.2f}→{t['strata_ostatnia']:.2f}, {t['czas_s'] / 60:.0f} min")
        print(linia)
    if len(kroki) > 1 or len(tempa) > 1:
        sys.exit(f"treningi mają różne liczby kroków ({sorted(kroki)}) albo tempa uczenia ({sorted(tempa)}) — warunki nie są równe")
    if tempa:
        print(f"  wszystkie treningi: {kroki.pop()} kroków, tempo uczenia {tempa.pop()}")

    werdykt = {"m0_test": round(wynik_m0, 1), "m0_w_pasmie": w_pasmie}
    wynik = {"oceny": {k: v[0] for k, v in oceny.items()}, "szablony": szablony, "decyzje": decyzje, "werdykt": werdykt}
    print(f"\nmodel wyjściowy: {wynik_m0:.1f}% na całym teście; pasmo z karty {PASMO[0]:.0f}–{PASMO[1]:.0f}%: {'tak' if w_pasmie else 'NIE'}")
    if not w_pasmie:
        print("ŚRODOWISKO POZA PASMEM: w tej postaci zadania nie nadają się do pomiaru; uczniów nie trenujemy (karta, reguła 3). "
              "Jeśli niżej są jakieś liczby uczniów, są tylko opisowe.")
    if not gotowe:
        print("\nuczniów jeszcze nie oceniono")
        zapisz(args.json, wynik)
        return

    komplet = gotowe == ZIARNA
    werdykt["komplet_ziaren"], werdykt["regula_stopu"] = komplet, stop
    if nadwyzka1 is not None:
        werdykt["ziarno1_SW_minus_M0"] = round(nadwyzka1, 1)
    if stop:
        powod = "SW nie był trenowany (za mało poprawnych prób M0)" if nadwyzka1 is None else f"SW ma {nadwyzka1:+.1f} p.p. wobec M0"
        print(f"\nREGUŁA STOPU: w ziarnie 1 {powod}. Warunek „różnica dodatnia w każdym ziarnie” jest niespełnialny, więc odpowiedź "
              "na pytanie 1 brzmi „brak efektu”. W ziarnach 2 i 3 trenujemy samego UG (pytanie 3).")
    if not komplet:
        if not args.czastkowe:
            sys.exit(f"gotowe ziarna: {gotowe} z {ZIARNA}; do podglądu użyj --czastkowe")
        print(f"\ngotowe ziarna: {gotowe} z {ZIARNA} — zestawienie cząstkowe")
    rozstrzygaj = komplet and w_pasmie

    sw = [s for s in gotowe if f"SW z{s}" in oceny]
    if sw:
        wszedzie = len(sw) == len(gotowe)
        p1 = porownaj("Pytanie 1: czy runda samouczenia z weryfikatorem poprawia model (SW − M0)",
                      [(oceny[f"SW z{s}"][1], m0[1]) for s in sw], warstwy, PROG_SW, rozstrzygaj and wszedzie and not stop)
        if p1["efekt"] and p1["na_szablonach_nowych"] < 0:
            p1["efekt"], p1["powod"] = False, "średnia różnica na szablonach zarezerwowanych jest ujemna"
            print("  => brak efektu: na szablonach zarezerwowanych średnia różnica jest ujemna (dodatkowy warunek pytania 1)")
        if w_pasmie and (stop or (komplet and not wszedzie)):
            p1["efekt"] = False
            p1["powod"] = "reguła stopu po ziarnie 1" if stop else "SW nie był trenowany we wszystkich ziarnach"
            print(f"  => brak efektu ({p1['powod']})")
        werdykt["pytanie1_SW"] = p1
        werdykt["pytanie2_weryfikator"] = porownaj(
            "Pytanie 2: czy przyrost bierze się z weryfikatora (SW − BW)" + ("" if p1["efekt"] else "; opisowo, bo rozstrzygamy tylko przy efekcie w pytaniu 1"),
            [(oceny[f"SW z{s}"][1], oceny[f"BW z{s}"][1]) for s in sw], warstwy, PROG_WERYFIKATOR, rozstrzygaj and bool(p1["efekt"]))
        werdykt["opisowo_UG_minus_SW"] = porownaj(
            "Opisowo: ile zostaje do górnej granicy (UG − SW); bez progu i bez rozstrzygnięcia",
            [(oceny[f"UG z{s}"][1], oceny[f"SW z{s}"][1]) for s in sw], warstwy, 0.0, False)
    else:
        werdykt["pytanie1_SW"] = {"efekt": False if w_pasmie else None, "powod": "SW nie był trenowany: za mało poprawnych prób M0"}
        print("\nPytanie 1 i 2: SW nie był trenowany (za mało poprawnych prób M0)")
    werdykt["pytanie3_UG"] = porownaj(
        "Pytanie 3: czy model uczy się z rozwiązań wzorcowych (UG − M0)",
        [(oceny[f"UG z{s}"][1], m0[1]) for s in gotowe], warstwy, PROG_UG, rozstrzygaj)
    zapisz(args.json, wynik)


def zapisz(sciezka, wynik):
    if sciezka:
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
