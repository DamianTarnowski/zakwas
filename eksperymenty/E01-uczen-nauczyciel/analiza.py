#!/usr/bin/env python3
"""Zestawienie wyników E1 (uruchamiać na R620 w /mnt/ssd/zakwas).

    python3 kod/e1-analiza.py [--ziarna 1 2 3] [--json wyniki/E1/zestawienie.json]

Czyta odpowiedzi z wyniki/E1 (m0/ oraz z<ziarno>/{G1,U0,U1,UW}/test-znane.jsonl i test-nowe.jsonl),
ocenia je sędzią z karty na wzorcach z dane/e1 i liczy miarę główną: różnicę U1 − U0 na całym teście,
osobno dla każdego ziarna. Rozstrzygnięcie liczy dokładnie według sekcji „Kryterium” karty E1.

Do rozstrzygnięcia wchodzą tylko ziarna podane w --ziarna (domyślnie te z karty). Katalog z<coś> spoza
tej listy jest błędem, a nie dodatkowym ziarnem. Diagnostyka nauczycieli i treningów (pliki
*.trafienia.json, *.dane.jsonl i *.stat.json przeniesione z Maca) nie wchodzi do kryterium.
"""
import argparse
import json
import pathlib
import random
import statistics
import sys

sys.path.insert(0, "kod")
from sedzia import wczytaj, wynik_z_odpowiedzi  # noqa: E402

W = pathlib.Path("wyniki/E1")
MODELE = ["G1", "U0", "U1", "UW"]
CZESCI = ["znane", "nowe"]
PROG_PP = 3.0        # próg z karty, w punktach procentowych
LOSOWAN = 10000      # liczba losowań w bootstrapie po zadaniach testu


def ocen(katalog, wzorce):
    """Zwraca (miary, trafienia po zadaniach) albo None, gdy brakuje któregoś pliku odpowiedzi."""
    miary, trafienia = {}, {}
    suma = {"dobre": 0, "bez": 0, "uciete": 0, "n": 0, "tokeny": 0}
    for czesc in CZESCI:
        plik = katalog / f"test-{czesc}.jsonl"
        if not plik.exists():
            return None
        odp = wczytaj(plik)
        wz = wzorce[czesc]
        if {o["id"] for o in odp} != set(wz) or len(odp) != len(wz):
            sys.exit(f"{plik}: odpowiedzi nie pokrywają dokładnie zadań testu")
        dobre = bez = uciete = 0
        suma["tokeny"] += sum(o.get("tokeny", 0) for o in odp)
        for o in odp:
            w = wynik_z_odpowiedzi(o["tekst"], "rozumowanie")
            trafienia[o["id"]] = w == wz[o["id"]]
            bez += w is None
            uciete += bool(o.get("uciete"))
            dobre += trafienia[o["id"]]
        n = len(odp)
        miary[czesc] = 100 * dobre / n
        miary[f"{czesc}_bez_output"] = 100 * bez / n
        miary[f"{czesc}_uciete"] = 100 * uciete / n
        miary[f"{czesc}_dobre_gdy_output"] = 100 * dobre / (n - bez) if n > bez else 0.0
        for k, v in [("dobre", dobre), ("bez", bez), ("uciete", uciete), ("n", n)]:
            suma[k] += v
    miary["test"] = 100 * suma["dobre"] / suma["n"]
    miary["test_bez_output"] = 100 * suma["bez"] / suma["n"]
    miary["test_uciete"] = 100 * suma["uciete"] / suma["n"]
    miary["test_dobre_gdy_output"] = 100 * suma["dobre"] / (suma["n"] - suma["bez"]) if suma["n"] > suma["bez"] else 0.0
    # Koszt: tokeny wygenerowane we wszystkich odpowiedziach na test w przeliczeniu na jedno rozwiązane zadanie.
    miary["tokeny_na_rozwiazane"] = suma["tokeny"] / suma["dobre"] if suma["dobre"] else None
    return miary, trafienia


def nauczyciel(katalog, nazwa):
    traf, dane = katalog / f"{nazwa}.trafienia.json", katalog / f"{nazwa}.dane.jsonl"
    if not traf.exists() or not dane.exists():
        return None
    t = json.load(open(traf, encoding="utf-8"))
    d = wczytaj(dane)
    return {
        "zadan": len(t),
        "rozwiazane_choc_raz": 100 * sum(v > 0 for v in t.values()) / len(t),
        "srednio_trafien": sum(t.values()) / len(t),
        "przykladow": len(d),
        "sr_znakow_odpowiedzi": sum(len(x["odpowiedz"]) for x in d) / max(1, len(d)),
        "ids": {x["id"] for x in d},
    }


def sr_odch(xs):
    return statistics.mean(xs), (statistics.stdev(xs) if len(xs) > 1 else 0.0)


def bootstrap(roznice_po_zadaniach, warstwy):
    """95% przedział średniej różnicy (w p.p.) przy losowaniu zadań testu ze zwracaniem, osobno w każdej części."""
    los = random.Random(0)
    n = sum(len(w) for w in warstwy)
    srednie = []
    for _ in range(LOSOWAN):
        s = 0.0
        for ids in warstwy:
            s += sum(roznice_po_zadaniach[i] for i in los.choices(ids, k=len(ids)))
        srednie.append(100 * s / n)
    srednie.sort()
    return srednie[int(0.025 * LOSOWAN)], srednie[int(0.975 * LOSOWAN) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ziarna", nargs="+", default=["1", "2", "3"])
    ap.add_argument("--json")
    args = ap.parse_args()
    wzorce = {c: {z["id"]: z["wzorzec"] for z in wczytaj(f"dane/e1/test-{c}.wzorce.jsonl")} for c in CZESCI}
    obce = sorted(p.name for p in W.glob("z*") if p.is_dir() and p.name[1:] not in args.ziarna)
    if obce:
        sys.exit(f"w {W} są katalogi spoza listy ziaren: {obce}")

    zest = {"ziarna": {}}
    traf = {}
    print(f"test: {len(wzorce['znane'])} zadań na szablonach znanych, {len(wzorce['nowe'])} na nowych")
    print("kolumny „bez OUTPUT” i „dobre|OUTPUT” dotyczą całego testu; rozbicie na części jest w pliku --json\n")
    print(f"{'ziarno':7s}{'model':6s}{'test':>7s}{'znane':>7s}{'nowe':>7s}{'bez OUTPUT':>12s}{'ucięte':>8s}{'dobre|OUTPUT':>14s}{'tok./rozw.':>12s}")

    def wiersz(z, m, w):
        print(f"{z:7s}{m:6s}{w['test']:6.1f}%{w['znane']:6.1f}%{w['nowe']:6.1f}%{w['test_bez_output']:11.1f}%"
              f"{w['test_uciete']:7.1f}%{w['test_dobre_gdy_output']:13.1f}%"
              + (f"{w['tokeny_na_rozwiazane']:12.0f}" if w["tokeny_na_rozwiazane"] else f"{'brak':>12s}"))

    m0 = ocen(W / "m0", wzorce)
    if m0:
        zest["m0"] = m0[0]
        wiersz("-", "M0", m0[0])
    for s in args.ziarna:
        kat = W / f"z{s}"
        zest["ziarna"][s] = {}
        for m in MODELE:
            w = ocen(kat / m, wzorce)
            if w:
                zest["ziarna"][s][m] = w[0]
                traf[(s, m)] = w[1]
                wiersz(s, m, w[0])
        n = {k: nauczyciel(kat, k) for k in ["A-M0", "B-M0", "B-G1"]}
        if all(n.values()):
            wsp = len(n["B-M0"]["ids"] & n["B-G1"]["ids"])
            for k, v in n.items():
                v.pop("ids")
                print(f"       nauczyciel {k}: rozwiązane choć raz {v['rozwiazane_choc_raz']:.1f}% z {v['zadan']}, "
                      f"średnio trafień {v['srednio_trafien']:.2f}/zadanie, przykładów {v['przykladow']}, "
                      f"średnia długość odpowiedzi {v['sr_znakow_odpowiedzi']:.0f} znaków")
            print(f"       zadania puli B rozwiązane przez obu nauczycieli: {wsp}")
            zest["ziarna"][s]["nauczyciele"] = n
            zest["ziarna"][s]["wspolne_B"] = wsp
        for m in MODELE:
            st = kat / f"{m}.trening.stat.json"
            if st.exists():
                t = json.load(open(st, encoding="utf-8"))
                zest["ziarna"][s].setdefault("treningi", {})[m] = t
                print(f"       trening {m}: {t['przykladow']} przykładów, {t['kroki']} kroków (epok {t.get('epoki')}), "
                      f"tokeny straty {t.get('tokeny_straty')}, czas {t['czas_s']:.0f} s")

    pelne = [s for s in args.ziarna if all(m in zest["ziarna"][s] for m in MODELE)]
    print(f"\nziarna z kompletem wariantów: {', '.join(pelne) or 'brak'} (wymagane: {', '.join(args.ziarna)})")
    if pelne:
        for m in MODELE:
            xs = [zest["ziarna"][s][m]["test"] for s in pelne]
            sr, od = sr_odch(xs)
            print(f"  {m}: średnio {sr:.1f}%, odchylenie między ziarnami {od:.1f} p.p. ({', '.join(f'{x:.1f}' for x in xs)})")
        roznice = [zest["ziarna"][s]["U1"]["test"] - zest["ziarna"][s]["U0"]["test"] for s in pelne]
        sr_r, od_r = sr_odch(roznice)
        szum_puli = [abs(zest["ziarna"][s]["G1"]["test"] - zest["ziarna"][s]["U0"]["test"]) for s in pelne]
        # Bootstrap po zadaniach testu: różnica uśredniona po ziarnach, osobno dla każdego zadania.
        ids = {c: sorted(wzorce[c]) for c in CZESCI}
        po_zadaniach = {i: statistics.mean(traf[(s, "U1")][i] - traf[(s, "U0")][i] for s in pelne)
                        for c in CZESCI for i in ids[c]}
        dol, gora = bootstrap(po_zadaniach, [ids[c] for c in CZESCI])
        r_czesci = {c: statistics.mean(zest["ziarna"][s]["U1"][c] - zest["ziarna"][s]["U0"][c] for s in pelne) for c in CZESCI}

        print(f"\nmiara główna, U1 − U0 na całym teście: {', '.join(f'{r:+.1f}' for r in roznice)} p.p.; średnio {sr_r:+.1f}")
        print(f"rozrzut różnic między ziarnami (odchylenie standardowe): {od_r:.1f} p.p.")
        print(f"95% przedział średniej różnicy przy losowaniu zadań testu: od {dol:+.1f} do {gora:+.1f} p.p.")
        print(f"U1 − U0 średnio na szablonach znanych {r_czesci['znane']:+.1f} p.p., na nowych {r_czesci['nowe']:+.1f} p.p.")
        print(f"|G1 − U0| (dwaj uczniowie M0 na różnych pulach, czyli szum puli): {', '.join(f'{x:.1f}' for x in szum_puli)} p.p.")

        if pelne != args.ziarna or "m0" not in zest:
            werdykt = "brak kompletu ziaren albo wyniku M0 — bez rozstrzygnięcia"
        elif all(r > 0 for r in roznice) and sr_r >= PROG_PP and sr_r > od_r and dol > 0:
            werdykt = "EFEKT DODATNI: G1 jest lepszym nauczycielem niż M0 (wszystkie warunki karty spełnione)"
            if r_czesci["nowe"] <= 0:
                werdykt += "; zastrzeżenie z karty: efekt ograniczony do szablonów znanych"
        elif all(r < 0 for r in roznice) and sr_r <= -PROG_PP and -sr_r > od_r and gora < 0:
            werdykt = "EFEKT UJEMNY: G1 jest gorszym nauczycielem niż M0"
        else:
            werdykt = "BRAK EFEKTU w rozumieniu karty"
        print(f"\nrozstrzygnięcie: {werdykt}")
        zest.update({"roznice": dict(zip(pelne, roznice)), "srednia_roznica": sr_r, "rozrzut_roznic": od_r,
                     "przedzial_95": [dol, gora], "roznica_czesci": r_czesci, "werdykt": werdykt})
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(zest, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
