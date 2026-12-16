#!/usr/bin/env python3
"""Zestawienie wyników E04 (uruchamiać na R620 w /mnt/ssd/zakwas).

    python3 kod/e04-analiza.py [--czastkowe] [--json wyniki/E04/zestawienie.json]

Czyta oceny sędziego: M0, G1 (uczeń SW z E03) i UG z wyniki/E03 oraz U0 i U1 z wyniki/E04
(z<ziarno>/{U0,U1}/test-znane.oceny.jsonl i test-nowe.oceny.jsonl) i liczy rozstrzygnięcie dokładnie
według sekcji „Kryterium” karty E04. Miara główna: różnica U1 − U0 na całym teście E03.

Rozstrzyga tylko komplet ziaren 1, 2, 3. --czastkowe: podgląd przy niepełnym komplecie, bez rozstrzygnięć.
"""
import argparse
import collections
import json
import pathlib
import statistics
import sys

sys.path.insert(0, "kod")
from porownanie import porownaj  # noqa: E402

W3 = pathlib.Path("wyniki/E03")
W = pathlib.Path("wyniki/E04")
T = pathlib.Path("dane/e03")
ZIARNA = [1, 2, 3]
CZESCI = ["znane", "nowe"]
RODZINY = ["tablice", "liczby", "napisy"]
UCZNIOWIE = {"U0": "M0", "U1": "G1"}   # uczeń -> nauczyciel
PROG = 3.0                             # U1 − U0, punkty procentowe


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
    miary["kategorie"] = dict(kategorie.most_common())
    miary["tokeny_na_odpowiedz"] = tokeny / len(wszystkie)
    miary["uciete"] = uciete
    return miary, trafienia


def nauczyciel(s, nazwa, uczen):
    """Opis prób nauczyciela na puli B: trafność, liczba przykładów, tokeny, błędnie przyjęte na szerszych wejściach."""
    d = json.load(open(W / f"z{s}" / f"{uczen}.decyzja.json", encoding="utf-8"))
    dane = wczytaj(W / f"z{s}" / f"{uczen}.dane.jsonl")
    oceny = wczytaj(W / f"z{s}" / f"pulaB-{nazwa}.proby.oceny.jsonl")
    szerzej = {(x["id"], x["proba"]): x["dobrze_szerzej"] for x in wczytaj(W / f"z{s}" / f"pulaB-{nazwa}.proby.szerzej.jsonl")}
    pierwsze = {}
    for o in sorted(oceny, key=lambda o: o["proba"]):
        if o["dobrze"]:
            pierwsze.setdefault(o["id"], (o["id"], o["proba"]))
    if set(pierwsze) != {x["id"] for x in dane}:
        sys.exit(f"ziarno {s}: dane {uczen} nie odpowiadają pierwszym przyjętym próbom nauczyciela {nazwa}")
    return {
        "pojedyncza_proba_proc": d["trafnosc_pojedynczej_proby_proc"], "choc_raz_proc": d["rozwiazane_choc_raz_proc"],
        "przykladow": len(dane), "zadania": set(pierwsze),
        "blednie_przyjete_proc": round(100 * sum(not szerzej[k] for k in pierwsze.values()) / max(1, len(dane)), 1),
        "po_szablonach": dict(collections.Counter(x["szablon"] for x in dane)),
        "tokeny_prob": sum(o.get("tokeny", 0) for o in oceny), "prob": len(oceny),
        "blednie_przyjete_w_danych": sum(not szerzej[k] for k in pierwsze.values()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--czastkowe", action="store_true", help="podgląd przy niepełnym komplecie ziaren, bez rozstrzygnięć")
    ap.add_argument("--json")
    args = ap.parse_args()

    zadania = {c: {z["id"]: z for z in wczytaj(T / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    wszystkie = {i: z for c in CZESCI for i, z in zadania[c].items()}
    warstwy = [list(zadania[c]) for c in CZESCI]
    obce = [p.name for p in W.glob("z*") if p.is_dir() and p.name not in {f"z{s}" for s in ZIARNA}]
    if obce:
        sys.exit(f"katalogi spoza listy ziaren: {obce}")

    m0 = ocen(W3 / "m0", zadania)
    if m0 is None:
        sys.exit("brak ocen modelu wyjściowego (wyniki/E03/m0)")
    oceny = {"M0": m0}
    gotowe = []
    for s in ZIARNA:
        o = {u: ocen(W / f"z{s}" / u, zadania) for u in UCZNIOWIE}
        if o["U0"] is None and o["U1"] is None:
            continue
        if o["U0"] is None or o["U1"] is None:
            sys.exit(f"ziarno {s}: jest tylko jeden z uczniów U0, U1 — porównanie wymaga obu")
        g1, ug = ocen(W3 / f"z{s}" / "SW", zadania), ocen(W3 / f"z{s}" / "UG", zadania)
        if g1 is None or ug is None:
            sys.exit(f"ziarno {s}: brak ocen G1 (SW) albo UG w wyniki/E03")
        oceny[f"G1 z{s}"], oceny[f"U0 z{s}"], oceny[f"U1 z{s}"], oceny[f"UG z{s}"] = g1, o["U0"], o["U1"], ug
        gotowe.append(s)

    print(f"{'wariant':8s}{'test':>8s}{'znane':>8s}{'nowe':>8s}{'poz.1':>8s}{'poz.2':>8s}{'poz.3':>8s}{'tablice':>9s}{'liczby':>8s}{'napisy':>8s}"
          f"{'tok./odp.':>11s}{'ucięte':>8s}   kategorie odpowiedzi (liczba z {len(wszystkie)})")
    for nazwa, (m, _) in oceny.items():
        print(f"{nazwa:8s}{m['test']:7.1f}%{m['znane']:7.1f}%{m['nowe']:7.1f}%{m['poziom1']:7.1f}%{m['poziom2']:7.1f}%{m['poziom3']:7.1f}%"
              f"{m['tablice']:8.1f}%{m['liczby']:7.1f}%{m['napisy']:7.1f}%{m['tokeny_na_odpowiedz']:11.0f}{m['uciete']:8d}   {m['kategorie']}")
    print("  G1 to uczeń SW z E03 (pula A, dane od M0); UG to uczeń na rozwiązaniach wzorcowych puli A z E03")

    # Nauczyciele na puli B i treningi uczniów.
    print("\nnauczyciele na puli B i treningi:")
    nauczyciele, treningi, rowne = {}, {}, set()
    przepis = lambda t: (t["model"], t["kroki"], t["wsad"], t["lr"], json.dumps(t["lora"], sort_keys=True), t["warstwy"])
    for s in ZIARNA:
        if not (W / f"z{s}" / "U0.decyzja.json").exists() or not (W / f"z{s}" / "U1.decyzja.json").exists():
            continue
        n = {nazwa: nauczyciel(s, nazwa, uczen) for uczen, nazwa in UCZNIOWIE.items()}
        nauczyciele[s] = n
        oba, tylko_m0, tylko_g1 = n["M0"]["zadania"] & n["G1"]["zadania"], n["M0"]["zadania"] - n["G1"]["zadania"], n["G1"]["zadania"] - n["M0"]["zadania"]
        print(f"  ziarno {s}: zadania rozwiązane przez obu {len(oba)}, tylko przez M0 {len(tylko_m0)}, tylko przez G1 {len(tylko_g1)}")
        n["wspolne"] = {"oba": len(oba), "tylko_M0": len(tylko_m0), "tylko_G1": len(tylko_g1)}
        for uczen, nazwa in UCZNIOWIE.items():
            x = n[nazwa]
            linia = (f"    {nazwa}: pojedyncza próba {x['pojedyncza_proba_proc']}%, choć raz w 4 próbach {x['choc_raz_proc']}%, "
                     f"{x['tokeny_prob'] / 1000:.0f} tys. tokenów w {x['prob']} próbach; dane {uczen}: {x['przykladow']} przykładów, "
                     f"w tym błędnie przyjętych na szerszych wejściach {x['blednie_przyjete_w_danych']} ({x['blednie_przyjete_proc']}%)")
            stat = W / f"z{s}" / f"{uczen}.trening.stat.json"
            if s in gotowe and not stat.exists():
                sys.exit(f"ziarno {s}: brak {stat} — bez pomiaru treningu nie da się sprawdzić równych warunków")
            if stat.exists():
                t = json.load(open(stat, encoding="utf-8"))
                rowne.add(przepis(t))
                treningi[f"{uczen} z{s}"] = {k: t[k] for k in ("przykladow", "kroki", "wsad", "lr", "epoki", "tokeny_przetworzone", "tokeny_straty",
                                                               "strata_pierwsza", "strata_ostatnia", "czas_s")}
                linia += (f"; trening: {t['kroki']} kroków, {t['epoki']} przejścia, {t['tokeny_przetworzone'] / 1000:.0f} tys. tokenów "
                          f"(w tym {(t['tokeny_straty'] or 0) / 1000:.0f} tys. odpowiedzi), strata {t['strata_pierwsza']:.2f}→{t['strata_ostatnia']:.2f}, "
                          f"{t['czas_s'] / 60:.0f} min")
            print(linia)
    for s in gotowe:
        rowne.add(przepis(json.load(open(W3 / f"z{s}" / "SW.trening.stat.json", encoding="utf-8"))))
    if len(rowne) > 1:
        sys.exit(f"treningi U0, U1 i G1 nie mają tego samego przepisu (model, kroki, wsad, tempo, LoRA, warstwy): {sorted(rowne)}")
    if rowne:
        r = next(iter(rowne))
        print(f"  wszystkie treningi (także G1 w E03): {r[1]} kroków, wsad {r[2]}, tempo uczenia {r[3]}")

    # Wyniki po szablonach: średnie po ziarnach i średnia liczba przykładów w danych uczniów.
    po_szablonach = collections.defaultdict(list)
    for i, z in wszystkie.items():
        po_szablonach[z["szablon"]].append(i)
    nowe_szablony = {z["szablon"] for z in zadania["nowe"].values()}
    kolumny = ["G1", "U0", "U1", "UG"]
    szablony = {}
    if gotowe:
        print(f"\n{'szablon':30s}{'zadań':>6s}{'M0':>8s}" + "".join(f"{u:>8s}" for u in kolumny) + f"{'prz.U0':>8s}{'prz.U1':>8s}"
              "   (średnie po ziarnach; prz. = przykładów w danych ucznia)")
        for nazwa in sorted(po_szablonach):
            ids = po_szablonach[nazwa]
            wiersz = {"n": len(ids), "nowy": nazwa in nowe_szablony, "M0": 100 * sum(m0[1][i] for i in ids) / len(ids)}
            for u in kolumny:
                wiersz[u] = statistics.mean(100 * sum(oceny[f"{u} z{s}"][1][i] for i in ids) / len(ids) for s in gotowe)
            for uczen, n in UCZNIOWIE.items():
                wiersz[f"przykladow_{uczen}"] = statistics.mean(nauczyciele[s][n]["po_szablonach"].get(nazwa, 0) for s in gotowe)
            szablony[nazwa] = wiersz
            print(f"{nazwa + (' *' if wiersz['nowy'] else ''):30s}{len(ids):6d}{wiersz['M0']:7.1f}%" + "".join(f"{wiersz[u]:7.1f}%" for u in kolumny)
                  + f"{wiersz['przykladow_U0']:8.1f}{wiersz['przykladow_U1']:8.1f}")
        print("  * szablon zarezerwowany dla testu (nie ma go w pulach)")

    werdykt = {"m0_test": round(m0[0]["test"], 1), "gotowe_ziarna": gotowe}
    wynik = {
        "oceny": {k: v[0] for k, v in oceny.items()}, "szablony": szablony, "werdykt": werdykt,
        "nauczyciele": {s: {n: ({k: v for k, v in x.items() if k != "zadania"}) for n, x in d.items()} for s, d in nauczyciele.items()},
        "treningi": treningi,
    }
    if not gotowe:
        print("\nuczniów jeszcze nie oceniono")
        zapisz(args.json, wynik)
        return
    komplet = gotowe == ZIARNA
    if not komplet:
        if not args.czastkowe:
            sys.exit(f"gotowe ziarna: {gotowe} z {ZIARNA}; do podglądu użyj --czastkowe")
        print(f"\ngotowe ziarna: {gotowe} z {ZIARNA} — zestawienie cząstkowe")

    para = lambda a, b: [(oceny[f"{a} z{s}"][1], m0[1] if b == "M0" else oceny[f"{b} z{s}"][1]) for s in gotowe]
    glowne = porownaj("Pytanie główne: czy G1 jest lepszym nauczycielem niż M0 (U1 − U0)", para("U1", "U0"), warstwy, PROG, komplet)
    if glowne["efekt"] and glowne["na_szablonach_nowych"] < 0:
        # Dodatkowy warunek z karty (ten sam co w pytaniu 1 karty E03).
        glowne["efekt"], glowne["powod"] = False, "średnia różnica na szablonach zarezerwowanych jest ujemna"
        rozstrzygniecie = "brak efektu (przyrost na szablonach znanych przy ujemnej różnicy na zarezerwowanych)"
    elif glowne["efekt"]:
        rozstrzygniecie = ("efekt dodatni z przeniesieniem na szablony zarezerwowane" if glowne["przeniesienie_na_nowe_szablony"]
                           else "efekt dodatni bez potwierdzonego przeniesienia na szablony zarezerwowane")
    elif komplet and glowne["srednia"] < 0:
        odwrotnie = porownaj("Sprawdzenie efektu ujemnego (U0 − U1), te same cztery warunki", para("U0", "U1"), warstwy, PROG, True)
        werdykt["odwrotnie_U0_minus_U1"] = odwrotnie
        rozstrzygniecie = "efekt ujemny" if odwrotnie["efekt"] else "brak efektu"
    else:
        rozstrzygniecie = "brak efektu" if komplet else None
    werdykt["glowne_U1_minus_U0"] = glowne
    werdykt["rozstrzygniecie"] = rozstrzygniecie
    print(f"\nROZSTRZYGNIĘCIE: {rozstrzygniecie if komplet else 'brak (niepełny komplet ziaren)'}")

    print("\nOpisowo, bez progów i bez rozstrzygnięć:")
    for nazwa, a, b in [
        ("U0 − M0: uczeń stałego nauczyciela wobec modelu wyjściowego", "U0", "M0"),
        ("U1 − M0: uczeń ulepszonego nauczyciela wobec modelu wyjściowego", "U1", "M0"),
        ("U0 − G1: ten sam przepis na innej puli i z innym losowaniem prób", "U0", "G1"),
        ("U1 − G1: uczeń wobec swojego nauczyciela", "U1", "G1"),
        ("UG − U1: uczeń na rozwiązaniach wzorcowych puli A (E03) wobec U1", "UG", "U1"),
    ]:
        werdykt[f"opisowo_{a}_minus_{b}"] = porownaj(nazwa, para(a, b), warstwy, 0.0, False)
    zapisz(args.json, wynik)


def zapisz(sciezka, wynik):
    if sciezka:
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
