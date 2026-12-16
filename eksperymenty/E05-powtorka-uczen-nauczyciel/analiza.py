#!/usr/bin/env python3
"""Zestawienie wyników E05 (uruchamiać na R620 w /mnt/ssd/zakwas, jako kod/e05-analiza.py).

    python3 kod/e05-analiza.py [--czastkowe] [--json wyniki/E05/zestawienie.json]

Czyta oceny sędziego z wyniki/E05 (m0, ug<S>, z<ziarno>/{G1,U0,U1,D,U1w}) i liczy rozstrzygnięcia
dokładnie według sekcji „Kryterium” karty E05:

  pytanie 0   G1 − M0 na całym teście (powtórka E03, próg 5)
  pytanie 1a  U1 − U0 na całym teście (powtórka E04, próg 3, te same warunki co w karcie E04)
  pytanie 1b  U1 − U0 na szablonach znanych (próg 3, dodatkowo przedział z losowania całych szablonów)
  pytanie 2   U1 − D na całym teście (dwie rundy wobec jednej z podwojonym budżetem, próg 3, w obie strony)
  pytanie 3   U1w − U0 na całym teście (te same zadania, inny autor rozwiązań, próg 3, w obie strony)

Pytania 0 i 1 rozstrzyga komplet części 1 (G1, U0, U1 w ziarnach 4, 5, 6), pytania 2 i 3 komplet części 2
(D i U1w w tych samych ziarnach). --czastkowe: podgląd przy niepełnym komplecie, bez rozstrzygnięć.
"""
import argparse
import collections
import json
import pathlib
import statistics
import sys

sys.path.insert(0, "kod")
from porownanie import porownaj, przedzial, przedzial_po_szablonach  # noqa: E402

W = pathlib.Path("wyniki/E05")
T = pathlib.Path("dane/e05")
ZIARNA = [4, 5, 6]
ZIARNA_UG = [1, 2, 3]
CZESCI = ["znane", "nowe"]
RODZINY = ["tablice", "liczby", "napisy"]
CZESC1 = ["G1", "U0", "U1"]
CZESC2 = ["D", "U1w"]
# uczeń -> (pula, nauczyciel, liczba kroków: 1 = KROKI, 2 = KROKI_D)
UCZNIOWIE = {"G1": ("A", "M0", 1), "U0": ("B", "M0", 1), "U1": ("B", "G1", 1), "U1w": ("B", "G1", 1), "D": (None, "M0", 2)}
PROG, PROG_E03 = 3.0, 5.0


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


def proby(s, pula, nauczyciel):
    """Opis prób nauczyciela na puli: trafność, zadania rozwiązane choć raz, tokeny, błędnie przyjęte na szerszych wejściach."""
    p = W / f"z{s}" / f"pula{pula}-{nauczyciel}.proby"
    if not pathlib.Path(f"{p}.oceny.jsonl").exists():
        return None
    oceny = wczytaj(f"{p}.oceny.jsonl")
    pierwsze = {}
    for o in sorted(oceny, key=lambda o: o["proba"]):
        if o["dobrze"]:
            pierwsze.setdefault(o["id"], (o["id"], o["proba"]))
    wynik = {"pojedyncza_proba_proc": round(100 * sum(bool(o["dobrze"]) for o in oceny) / len(oceny), 1),
             "choc_raz": len(pierwsze), "zadania": set(pierwsze), "pierwsze": pierwsze,
             "tokeny_prob": sum(o.get("tokeny", 0) for o in oceny), "prob": len(oceny)}
    if pathlib.Path(f"{p}.szerzej.jsonl").exists():
        szerzej = {(x["id"], x["proba"]): x["dobrze_szerzej"] for x in wczytaj(f"{p}.szerzej.jsonl")}
        wynik["szerzej"] = szerzej
    return wynik


def porownaj_czesc(nazwa, pary, ids, szablon_zadania, prog, rozstrzygaj):
    """Różnica na części testu (tu: szablony znane). Warunki jak w porownaj() plus przedział z losowania szablonów."""
    po_ziarnach = [100 * sum(a[i] - b[i] for i in ids) / len(ids) for a, b in pary]
    srednia = statistics.mean(po_ziarnach)
    odch = statistics.stdev(po_ziarnach) if len(po_ziarnach) > 1 else None
    r = {i: statistics.mean(a[i] - b[i] for a, b in pary) for i in ids}
    lo, hi = przedzial(r, [ids])
    slo, shi = przedzial_po_szablonach(r, [ids], szablon_zadania)
    warunki = {
        "dodatnia_w_kazdym_ziarnie": all(x > 0 for x in po_ziarnach),
        "srednia_co_najmniej_prog": srednia >= prog,
        "srednia_ponad_rozrzut_ziaren": odch is not None and srednia > odch,
        "przedzial_po_zadaniach_bez_zera": lo > 0,
        "przedzial_po_szablonach_bez_zera": slo > 0,
    }
    efekt = all(warunki.values()) if rozstrzygaj else None
    print(f"\n{nazwa}")
    print(f"  różnice po ziarnach: {[round(x, 1) for x in po_ziarnach]} p.p., średnia {srednia:+.1f} (próg {prog:.0f}), "
          f"odchylenie między ziarnami {'—' if odch is None else f'{odch:.1f}'}")
    print(f"  95% przedział z losowania zadań [{lo:+.1f}; {hi:+.1f}], z losowania szablonów [{slo:+.1f}; {shi:+.1f}]")
    for k, v in warunki.items():
        print(f"  {'tak' if v else 'NIE':3s}  {k}")
    print("  => " + ("opisowo, bez rozstrzygnięcia" if efekt is None else "EFEKT" if efekt else "brak efektu"))
    return {"roznice_po_ziarnach": [round(x, 1) for x in po_ziarnach], "srednia": round(srednia, 1),
            "odchylenie_ziaren": None if odch is None else round(odch, 1), "przedzial95": [round(lo, 1), round(hi, 1)],
            "przedzial95_po_szablonach": [round(slo, 1), round(shi, 1)], "prog": prog, "warunki": warunki, "efekt": efekt}


def w_obie_strony(nazwa, a, b, para, warstwy, komplet, po_szablonach):
    """Pytanie symetryczne: efekt dla a − b, dla b − a albo brak różnicy do wykazania.
    Piąty warunek: 95% przedział z losowania całych szablonów (cały test) nie obejmuje zera."""
    def piaty(x):
        ok = x["po_szablonach"]["caly_test"][0] > 0
        x["warunki"]["przedzial_po_szablonach_bez_zera"] = ok
        print(f"  {'tak' if ok else 'NIE':3s}  przedzial_po_szablonach_bez_zera")
        if not ok:
            x["efekt"] = False
            print("  => brak efektu: przedział z losowania całych szablonów obejmuje zero")
        return ok

    w = porownaj(f"{nazwa} ({a} − {b})", para(a, b), warstwy, PROG, komplet)
    w["po_szablonach"] = po_szablonach(a, b)
    wynik = {f"{a}_minus_{b}": w}
    if not komplet:
        return wynik, None
    if w["efekt"]:
        return wynik, f"{a} lepszy niż {b}" if piaty(w) else "nie wykazano różnicy (cztery warunki spełnione, przedział z losowania szablonów obejmuje zero)"
    if w["srednia"] < 0:
        o = porownaj(f"{nazwa}, sprawdzenie odwrotne ({b} − {a})", para(b, a), warstwy, PROG, True)
        o["po_szablonach"] = po_szablonach(b, a)
        wynik[f"{b}_minus_{a}"] = o
        if o["efekt"]:
            return wynik, f"{b} lepszy niż {a}" if piaty(o) else "nie wykazano różnicy (cztery warunki spełnione w stronę odwrotną, przedział z losowania szablonów obejmuje zero)"
    return wynik, "nie wykazano różnicy"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--czastkowe", action="store_true", help="podgląd przy niepełnym komplecie ziaren, bez rozstrzygnięć")
    ap.add_argument("--json")
    ap.add_argument("--wyniki", help="inny katalog wyników (tylko do testu programu na plikach E03 i E04)")
    ap.add_argument("--test", help="inny katalog z testem (tylko do testu programu)")
    args = ap.parse_args()
    global W, T
    if args.wyniki or args.test:
        W, T = pathlib.Path(args.wyniki or W), pathlib.Path(args.test or T)
        print(f"UWAGA: test programu na podstawionych plikach ({W}, {T}) — to nie jest wynik E05\n")

    zadania = {c: {z["id"]: z for z in wczytaj(T / f"test-{c}.wzorce.jsonl")} for c in CZESCI}
    wszystkie = {i: z for c in CZESCI for i, z in zadania[c].items()}
    szablon_zadania = {i: z["szablon"] for i, z in wszystkie.items()}
    warstwy = [list(zadania[c]) for c in CZESCI]
    znane = warstwy[0]
    obce = [p.name for p in W.glob("z*") if p.is_dir() and p.name not in {f"z{s}" for s in ZIARNA}]
    if obce:
        sys.exit(f"katalogi spoza listy ziaren: {obce}")

    m0 = ocen(W / "m0", zadania)
    if m0 is None:
        sys.exit("brak ocen modelu wyjściowego (wyniki/E05/m0)")
    oceny = {"M0": m0}
    for s in ZIARNA_UG:
        ug = ocen(W / f"ug{s}", zadania)
        if ug is not None:
            oceny[f"UG e03-z{s}"] = ug
    gotowe1, gotowe2 = [], []
    for s in ZIARNA:
        o = {u: ocen(W / f"z{s}" / u, zadania) for u in CZESC1 + CZESC2}
        for u, x in o.items():
            if x is not None:
                oceny[f"{u} z{s}"] = x
        if all(o[u] is not None for u in CZESC1):
            gotowe1.append(s)
            if all(o[u] is not None for u in CZESC2):
                gotowe2.append(s)
        elif any(o[u] is not None for u in ("U0", "U1")) and not all(o[u] is not None for u in ("U0", "U1")):
            sys.exit(f"ziarno {s}: jest tylko jeden z uczniów U0, U1 — porównanie wymaga obu")

    print(f"{'wariant':11s}{'test':>8s}{'znane':>8s}{'nowe':>8s}{'poz.1':>8s}{'poz.2':>8s}{'poz.3':>8s}{'tablice':>9s}{'liczby':>8s}{'napisy':>8s}"
          f"{'tok./odp.':>11s}{'ucięte':>8s}   kategorie odpowiedzi (liczba z {len(wszystkie)})")
    for nazwa, (m, _) in oceny.items():
        print(f"{nazwa:11s}{m['test']:7.1f}%{m['znane']:7.1f}%{m['nowe']:7.1f}%{m['poziom1']:7.1f}%{m['poziom2']:7.1f}%{m['poziom3']:7.1f}%"
              f"{m['tablice']:8.1f}%{m['liczby']:7.1f}%{m['napisy']:7.1f}%{m['tokeny_na_odpowiedz']:11.0f}{m['uciete']:8d}   {m['kategorie']}")
    print("  UG e03-z<S>: adaptery górnej granicy z E03 (rozwiązania wzorcowe pul A z E03), ocenione na nowym teście")

    # Nauczyciele na pulach i treningi uczniów.
    print("\nnauczyciele na pulach i treningi:")
    nauczyciele, treningi, przepisy = {}, {}, set()
    przepis = lambda t: (t["model"], t["wsad"], t["lr"], json.dumps(t["lora"], sort_keys=True), t["warstwy"])
    kroki_bazowe = set()
    for s in ZIARNA:
        pr = {"A-M0": proby(s, "A", "M0"), "B-M0": proby(s, "B", "M0"), "B-G1": proby(s, "B", "G1")}
        if pr["A-M0"] is None:
            continue
        opis = {}
        for k, x in pr.items():
            if x is None:
                continue
            opis[k] = {kk: v for kk, v in x.items() if kk not in ("zadania", "pierwsze", "szerzej")}
            print(f"  ziarno {s}, pula {k[0]}, nauczyciel {k[2:]}: pojedyncza próba {x['pojedyncza_proba_proc']}%, zadania rozwiązane choć raz "
                  f"{x['choc_raz']}, {x['tokeny_prob'] / 1000:.0f} tys. tokenów w {x['prob']} próbach")
        if pr["B-M0"] is not None and pr["B-G1"] is not None:
            a, b = pr["B-M0"]["zadania"], pr["B-G1"]["zadania"]
            opis["wspolne_B"] = {"oba": len(a & b), "tylko_M0": len(a - b), "tylko_G1": len(b - a)}
            print(f"    pula B: zadania rozwiązane przez obu {len(a & b)}, tylko przez M0 {len(a - b)}, tylko przez G1 {len(b - a)}")
        for u, (pula, nauczyciel, mnoznik) in UCZNIOWIE.items():
            pd = W / f"z{s}" / f"{u}.dane.jsonl"
            if not pd.exists():
                continue
            dane = wczytaj(pd)
            ids = {x["id"] for x in dane}
            # Dane muszą być dokładnie tym, co zapowiada karta.
            if u == "G1" and ids != pr["A-M0"]["zadania"]:
                sys.exit(f"ziarno {s}: dane G1 nie odpowiadają zadaniom rozwiązanym przez M0 na puli A")
            if pr["B-M0"] is not None and pr["B-G1"] is not None:
                wzor = {"U0": pr["B-M0"]["zadania"], "U1": pr["B-G1"]["zadania"], "U1w": pr["B-M0"]["zadania"] & pr["B-G1"]["zadania"],
                        "D": pr["A-M0"]["zadania"] | pr["B-M0"]["zadania"]}
                if u in wzor and ids != wzor[u]:
                    sys.exit(f"ziarno {s}: dane {u} nie odpowiadają temu, co zapowiada karta")
            x = {"przykladow": len(dane), "po_szablonach": dict(collections.Counter(d["szablon"] for d in dane))}
            if pula and "szerzej" in pr.get(f"{pula}-{nauczyciel}", {}) :
                src = pr[f"{pula}-{nauczyciel}"]
                x["blednie_przyjete"] = sum(not src["szerzej"][src["pierwsze"][i]] for i in ids)
            linia = f"    {u}: {len(dane)} przykładów" + (f", w tym błędnie przyjętych na szerszych wejściach {x['blednie_przyjete']}" if "blednie_przyjete" in x else "")
            stat = W / f"z{s}" / f"{u}.trening.stat.json"
            if stat.exists():
                t = json.load(open(stat, encoding="utf-8"))
                if t["przykladow"] != len(dane):
                    sys.exit(f"ziarno {s}: {u} trenowany na {t['przykladow']} przykładach, a dane mają {len(dane)}")
                przepisy.add(przepis(t))
                if mnoznik == 1:
                    kroki_bazowe.add(t["kroki"])
                elif len(kroki_bazowe) == 1 and t["kroki"] != 2 * next(iter(kroki_bazowe)):
                    sys.exit(f"ziarno {s}: D ma {t['kroki']} kroków, a miał mieć dwa razy więcej niż pozostali")
                x["trening"] = {k: t[k] for k in ("przykladow", "kroki", "wsad", "lr", "epoki", "tokeny_przetworzone", "tokeny_straty",
                                                  "strata_pierwsza", "strata_ostatnia", "czas_s")}
                linia += (f"; trening: {t['kroki']} kroków, {t['epoki']} przejścia, tokeny odpowiedzi zliczone przez pętlę {(t['tokeny_straty'] or 0) / 1000:.1f} tys., "
                          f"szacunek wszystkich {t['tokeny_przetworzone'] / 1000:.0f} tys., strata {t['strata_pierwsza']:.2f}→{t['strata_ostatnia']:.2f}, {t['czas_s'] / 60:.0f} min")
            opis[u] = x
            print(linia)
        t0, t1 = opis.get("U0", {}).get("trening"), opis.get("U1", {}).get("trening")
        if t0 and t1 and t0["tokeny_straty"] and t1["tokeny_straty"]:
            r = 100 * (t1["tokeny_straty"] - t0["tokeny_straty"]) / t0["tokeny_straty"]
            opis["tokeny_U1_wobec_U0_proc"] = round(r, 1)
            print(f"    tokeny odpowiedzi w treningu U1 wobec U0: {r:+.1f}%" + ("  (ponad 5%: zastrzeżenie do równego budżetu)" if abs(r) > 5 else ""))
        ts = lambda u: (opis.get(u, {}).get("trening") or {}).get("tokeny_straty")
        if ts("U1w") and ts("U0"):
            r = 100 * (ts("U1w") - ts("U0")) / ts("U0")
            opis["tokeny_U1w_wobec_U0_proc"] = round(r, 1)
            print(f"    tokeny odpowiedzi w treningu U1w wobec U0: {r:+.1f}%" + ("  (ponad 5%: zastrzeżenie do pytania 3)" if abs(r) > 5 else ""))
        if ts("G1") and ts("U1") and ts("D"):
            r = 100 * (ts("G1") + ts("U1") - ts("D")) / ts("D")
            opis["tokeny_U1_i_G1_wobec_D_proc"] = round(r, 1)
            print(f"    tokeny odpowiedzi w treningach G1 i U1 razem wobec D: {r:+.1f}%" + ("  (ponad 5%: zastrzeżenie do pytania 2)" if abs(r) > 5 else ""))
        if "U1w" in opis and "U0" in opis and opis["U0"]["przykladow"]:
            pok = 100 * opis["U1w"]["przykladow"] / opis["U0"]["przykladow"]
            opis["U1w_pokrycie_U0_proc"] = round(pok, 1)
            print(f"    U1w ma {pok:.1f}% zadań U0" + ("  (poniżej 95%: zastrzeżenie do pytania 3)" if pok < 95 else ""))
        nauczyciele[s] = opis
    if len(przepisy) > 1 or len(kroki_bazowe) > 1:
        sys.exit(f"treningi nie mają tego samego przepisu (model, wsad, tempo, LoRA, warstwy) albo liczby kroków: {sorted(przepisy)}, {sorted(kroki_bazowe)}")
    if przepisy:
        r = next(iter(przepisy))
        print(f"  wszystkie treningi: wsad {r[1]}, tempo uczenia {r[2]}, kroki {sorted(kroki_bazowe)} (D dwa razy więcej)")

    # Wyniki po szablonach: średnie po gotowych ziarnach.
    po_szablonach = collections.defaultdict(list)
    for i, z in wszystkie.items():
        po_szablonach[z["szablon"]].append(i)
    nowe_szablony = {z["szablon"] for z in zadania["nowe"].values()}
    szablony = {}
    if gotowe1:
        kolumny = CZESC1 + (CZESC2 if gotowe2 == gotowe1 else [])
        print(f"\n{'szablon':30s}{'zadań':>6s}{'M0':>8s}" + "".join(f"{u:>8s}" for u in kolumny) + f"{'prz.U0':>8s}{'prz.U1':>8s}"
              "   (średnie po ziarnach; prz. = przykładów w danych ucznia)")
        for nazwa in sorted(po_szablonach):
            ids = po_szablonach[nazwa]
            wiersz = {"n": len(ids), "nowy": nazwa in nowe_szablony, "M0": 100 * sum(m0[1][i] for i in ids) / len(ids)}
            for u in kolumny:
                wiersz[u] = statistics.mean(100 * sum(oceny[f"{u} z{s}"][1][i] for i in ids) / len(ids) for s in gotowe1)
                wiersz[f"{u}_po_ziarnach"] = [sum(oceny[f"{u} z{s}"][1][i] for i in ids) for s in gotowe1]
            for u in ("U0", "U1"):
                wiersz[f"przykladow_{u}"] = statistics.mean(nauczyciele[s][u]["po_szablonach"].get(nazwa, 0) for s in gotowe1)
            szablony[nazwa] = wiersz
            print(f"{nazwa + (' *' if wiersz['nowy'] else ''):30s}{len(ids):6d}{wiersz['M0']:7.1f}%" + "".join(f"{wiersz[u]:7.1f}%" for u in kolumny)
                  + f"{wiersz['przykladow_U0']:8.1f}{wiersz['przykladow_U1']:8.1f}")
        print("  * szablon zarezerwowany dla testu (nie ma go w pulach)")

    werdykt = {"m0_test": round(m0[0]["test"], 1), "gotowe_czesc1": gotowe1, "gotowe_czesc2": gotowe2}
    wynik = {"oceny": {k: v[0] for k, v in oceny.items()}, "szablony": szablony, "werdykt": werdykt, "nauczyciele": nauczyciele}
    if not gotowe1:
        print("\nczęść 1 (G1, U0, U1) nie ma jeszcze żadnego pełnego ziarna")
        zapisz(args.json, wynik)
        return
    komplet1, komplet2 = gotowe1 == ZIARNA, gotowe2 == ZIARNA
    if not komplet1 and not args.czastkowe:
        sys.exit(f"część 1: gotowe ziarna {gotowe1} z {ZIARNA}; do podglądu użyj --czastkowe")
    if not komplet1:
        print(f"\nczęść 1: gotowe ziarna {gotowe1} z {ZIARNA} — zestawienie cząstkowe")

    def para_dla(ziarna):
        return lambda a, b: [(oceny[f"{a} z{s}"][1], m0[1] if b == "M0" else oceny[f"{b} z{s}"][1]) for s in ziarna]
    para = para_dla(gotowe1)

    def po_szablonach_przedzial(a, b, ziarna):
        r = {i: statistics.mean(x[i] - y[i] for x, y in para_dla(ziarna)(a, b)) for i in wszystkie}
        lo, hi = przedzial_po_szablonach(r, warstwy, szablon_zadania)
        nlo, nhi = przedzial_po_szablonach(r, [warstwy[1]], szablon_zadania)
        print(f"  95% przedział z losowania całych szablonów (opisowo): cały test [{lo:+.1f}; {hi:+.1f}], zarezerwowane [{nlo:+.1f}; {nhi:+.1f}]")
        return {"caly_test": [round(lo, 1), round(hi, 1)], "zarezerwowane": [round(nlo, 1), round(nhi, 1)]}

    def bez_jednego(a, b, ziarna, ids):
        """Średnia różnica po pominięciu kolejno każdego szablonu: (najmniejsza, szablon), (największa, szablon)."""
        pary = para_dla(ziarna)(a, b)
        w = []
        for sz in sorted({szablon_zadania[i] for i in ids}):
            zost = [i for i in ids if szablon_zadania[i] != sz]
            w.append((statistics.mean(100 * sum(x[i] - y[i] for i in zost) / len(zost) for x, y in pary), sz))
        return min(w), max(w)

    def wrazliwosc(a, b, ziarna, ids, etykieta):
        (lo, slo), (hi, shi) = bez_jednego(a, b, ziarna, ids)
        print(f"  po pominięciu jednego szablonu ({etykieta}): od {lo:+.1f} (bez {slo}) do {hi:+.1f} (bez {shi})")
        return {"min": [round(lo, 1), slo], "max": [round(hi, 1), shi]}

    def naprawione(a, b, ziarna):
        w = []
        for x, y in para_dla(ziarna)(a, b):
            w.append([[sum(x[i] and not y[i] for i in ids), sum(y[i] and not x[i] for i in ids)] for ids in warstwy])
        print("  naprawione / zepsute (znane; zarezerwowane) po ziarnach: " + ", ".join(f"{z[0]}/{z[1]}; {n[0]}/{n[1]}" for z, n in w))
        return w

    # Pytanie 0: powtórka E03.
    p0 = porownaj("Pytanie 0: G1 − M0 (powtórka E03: runda samouczenia z weryfikatorem)", para("G1", "M0"), warstwy, PROG_E03, komplet1)
    p0_bez_przeniesienia = bool(p0["efekt"]) and p0["na_szablonach_nowych"] < 0
    if p0_bez_przeniesienia:
        print("  uwaga: średnia różnica na szablonach zarezerwowanych jest ujemna (w E03 było to warunkiem efektu)")
    p0["po_szablonach"] = po_szablonach_przedzial("G1", "M0", gotowe1)
    werdykt["p0_G1_minus_M0"] = p0

    # Pytanie 1a: powtórka E04 tym samym kryterium.
    p1a = porownaj("Pytanie 1a: U1 − U0 na całym teście (powtórka E04)", para("U1", "U0"), warstwy, PROG, komplet1)
    if p1a["efekt"] and p1a["na_szablonach_nowych"] < 0:
        p1a["efekt"], p1a["powod"] = False, "średnia różnica na szablonach zarezerwowanych jest ujemna"
        print("  => brak efektu: średnia różnica na szablonach zarezerwowanych jest ujemna (dodatkowy warunek z karty)")
    odwrotny = False
    if komplet1 and not p1a["efekt"] and p1a["srednia"] < 0:
        o = porownaj("Pytanie 1a, sprawdzenie odwrotne (U0 − U1), te same cztery warunki", para("U0", "U1"), warstwy, PROG, True)
        werdykt["p1a_odwrotnie_U0_minus_U1"] = o
        odwrotny = bool(o["efekt"])
    p1a["po_szablonach"] = po_szablonach_przedzial("U1", "U0", gotowe1)
    p1a["bez_jednego_szablonu"] = wrazliwosc("U1", "U0", gotowe1, list(wszystkie), "cały test")
    p1a["naprawione_zepsute"] = naprawione("U1", "U0", gotowe1)
    werdykt["p1a_U1_minus_U0"] = p1a

    # Pytanie 1b: szablony znane.
    p1b = porownaj_czesc("Pytanie 1b: U1 − U0 na szablonach znanych", para("U1", "U0"), znane, szablon_zadania, PROG, komplet1)
    p1b["bez_jednego_szablonu"] = wrazliwosc("U1", "U0", gotowe1, znane, "szablony znane")
    werdykt["p1b_U1_minus_U0_znane"] = p1b

    if komplet1:
        if p1a["efekt"]:
            r1 = "powtórzony na całym teście" + (" i na szablonach znanych" if p1b["efekt"] else "; na samych szablonach znanych kryterium niespełnione")
        elif odwrotny:
            r1 = "wynik odwrotny na całym teście: uczeń stałego nauczyciela lepszy" + ("; na samych szablonach znanych kryterium 1b spełnione" if p1b["efekt"] else "")
        elif p1b["efekt"]:
            r1 = "powtórzony tylko na szablonach znanych"
        else:
            r1 = "niepowtórzony"
        werdykt["rozstrzygniecie_p0"] = ("powtórzony bez przeniesienia (na szablonach zarezerwowanych różnica ujemna)" if p0_bez_przeniesienia
                                         else "powtórzony" if p0["efekt"] else "niepowtórzony")
        werdykt["rozstrzygniecie_p1"] = r1
        print(f"\nROZSTRZYGNIĘCIE pytania 0 (wynik E03): {werdykt['rozstrzygniecie_p0']}")
        print(f"ROZSTRZYGNIĘCIE pytania 1 (wynik E04): {r1}")
        if not p0["efekt"]:
            print("  UWAGA: pytanie 0 niepowtórzone — środowisko nie odtwarza E03, więc pozostałych rozstrzygnięć nie da się uczciwie odczytać (karta, „Co z wyniku wynika”)")

    # Część 2.
    if gotowe2:
        if not komplet2:
            print(f"\nczęść 2: gotowe ziarna {gotowe2} z {ZIARNA} — zestawienie cząstkowe")
        para2 = para_dla(gotowe2)
        szabl2 = lambda a, b: po_szablonach_przedzial(a, b, gotowe2)
        w2, r2 = w_obie_strony("Pytanie 2: dwie rundy wobec jednej rundy z podwojonym budżetem", "U1", "D", para2, warstwy, komplet2, szabl2)
        w2["bez_jednego_szablonu"] = wrazliwosc("U1", "D", gotowe2, list(wszystkie), "cały test")
        w2["naprawione_zepsute"] = naprawione("U1", "D", gotowe2)
        w3, r3 = w_obie_strony("Pytanie 3: te same zadania, rozwiązania G1 zamiast M0", "U1w", "U0", para2, warstwy, komplet2, szabl2)
        w3["bez_jednego_szablonu"] = wrazliwosc("U1w", "U0", gotowe2, list(wszystkie), "cały test")
        w3["naprawione_zepsute"] = naprawione("U1w", "U0", gotowe2)
        werdykt["p2_U1_D"], werdykt["p3_U1w_U0"] = w2, w3
        if komplet2:
            werdykt["rozstrzygniecie_p2"], werdykt["rozstrzygniecie_p3"] = r2, r3
            print(f"\nROZSTRZYGNIĘCIE pytania 2 (równy budżet całej linii): {r2}")
            print(f"ROZSTRZYGNIĘCIE pytania 3 (jakość rozwiązań przy tych samych zadaniach): {r3}")
            zastrz = {"p2": [], "p3": []}
            for s in gotowe2:
                n = nauczyciele[s]
                if abs(n.get("tokeny_U1_i_G1_wobec_D_proc", 0)) > 5:
                    zastrz["p2"].append(f"ziarno {s}: tokeny odpowiedzi w treningach G1 i U1 razem wobec D {n['tokeny_U1_i_G1_wobec_D_proc']:+.1f}%")
                if abs(n.get("tokeny_U1w_wobec_U0_proc", 0)) > 5:
                    zastrz["p3"].append(f"ziarno {s}: tokeny odpowiedzi w treningu U1w wobec U0 {n['tokeny_U1w_wobec_U0_proc']:+.1f}%")
                if n.get("U1w_pokrycie_U0_proc", 100) < 95:
                    zastrz["p3"].append(f"ziarno {s}: U1w ma tylko {n['U1w_pokrycie_U0_proc']:.1f}% zadań U0 (poniżej 95%: różnica w doborze zadań)")
            werdykt["zastrzezenia_p2"], werdykt["zastrzezenia_p3"] = zastrz["p2"], zastrz["p3"]
            for k in ("p2", "p3"):
                for z in zastrz[k]:
                    print(f"  zastrzeżenie do pytania {k[1]}: {z}")
    else:
        print("\nczęść 2 (D, U1w) nie ma jeszcze żadnego pełnego ziarna")

    print("\nOpisowo, bez progów i bez rozstrzygnięć:")
    lista = [("U0 − M0: uczeń stałego nauczyciela wobec modelu wyjściowego", "U0", "M0", gotowe1),
             ("U1 − M0: uczeń ulepszonego nauczyciela wobec modelu wyjściowego", "U1", "M0", gotowe1),
             ("U0 − G1: ten sam przepis na innej puli i z innym losowaniem prób", "U0", "G1", gotowe1),
             ("U1 − G1: uczeń wobec swojego nauczyciela", "U1", "G1", gotowe1)]
    if gotowe2:
        lista += [("U1 − U1w: co dają zadania, które rozwiązał tylko G1", "U1", "U1w", gotowe2),
                  ("D − U0: co daje druga pula i dwa razy więcej kroków przy tym samym nauczycielu", "D", "U0", gotowe2),
                  ("D − G1: jak wyżej, wobec ucznia jednej puli A", "D", "G1", gotowe2)]
    for nazwa, a, b, ziarna in lista:
        werdykt[f"opisowo_{a}_minus_{b}"] = porownaj(nazwa, para_dla(ziarna)(a, b), warstwy, 0.0, False)

    # Razem z E04 (inny test, te same warunki treningu): sześć różnic U1 − U0. Opisowo.
    try:
        z4 = {c: {z["id"]: z for z in wczytaj(f"dane/e03/test-{c}.wzorce.jsonl")} for c in CZESCI}
        r4, r4z = [], []
        for s in (1, 2, 3):
            a, b = ocen(pathlib.Path(f"wyniki/E04/z{s}/U1"), z4), ocen(pathlib.Path(f"wyniki/E04/z{s}/U0"), z4)
            r4.append(a[0]["test"] - b[0]["test"])
            r4z.append(a[0]["znane"] - b[0]["znane"])
        r5 = [oceny[f"U1 z{s}"][0]["test"] - oceny[f"U0 z{s}"][0]["test"] for s in gotowe1]
        r5z = [oceny[f"U1 z{s}"][0]["znane"] - oceny[f"U0 z{s}"][0]["znane"] for s in gotowe1]
        razem, razem_z = r4 + r5, r4z + r5z
        print(f"\nU1 − U0 razem z E04 (opisowo; E04 na teście E03, E05 na nowym teście):")
        print(f"  cały test: {[round(x, 1) for x in razem]}, średnia {statistics.mean(razem):+.1f}, odchylenie {statistics.stdev(razem):.1f}")
        print(f"  szablony znane: {[round(x, 1) for x in razem_z]}, średnia {statistics.mean(razem_z):+.1f}, odchylenie {statistics.stdev(razem_z):.1f}")
        werdykt["razem_z_E04"] = {"caly_test": [round(x, 1) for x in razem], "znane": [round(x, 1) for x in razem_z]}
    except (FileNotFoundError, TypeError):
        print("\n(brak plików E04 do zestawienia łącznego)")
    zapisz(args.json, wynik)


def zapisz(sciezka, wynik):
    if sciezka:
        def bez_zbiorow(x):
            if isinstance(x, dict):
                return {str(k): bez_zbiorow(v) for k, v in x.items()}
            if isinstance(x, (list, tuple)):
                return [bez_zbiorow(v) for v in x]
            if isinstance(x, set):
                return sorted(x)
            return x
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(bez_zbiorow(wynik), f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
