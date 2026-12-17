#!/usr/bin/env python3
"""GM01: Ocena 5400 prób nauczyciela M0 na R620 (bwrap) i budowa zamrożonych zbiorów SFT i DPO.

Dla każdej linii L in {31, 32, 33} tworzy w /mnt/ssd/zakwas/dane/gm01/zbiory/:
  - L{L}-U0.dane.jsonl      (pierwsza zaliczona próba M0 dla zadań z S_M0)
  - L{L}-W_m0.dane.jsonl    (wzorzec generatora dla dokładnie tych samych zadań S_M0)
  - L{L}-W_all.dane.jsonl   (wzorce generatora dla wszystkich 450 zadań puli L)
  - L{L}-DPO.pary.jsonl     (1 para na zadanie mieszane: chosen = U0, rejected = 1. odrzucona próba != chosen)
"""
import argparse
import collections
import hashlib
import json
import pathlib
import sys

LINIE = [31, 32, 33]
OCZEKIWANE_PROBY = 4
MIN_U0 = 90
MIN_DPO = 50
ROBOTNIKOW = 6


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wczytaj_jsonl(path: pathlib.Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def zapisz_jsonl(rekordy, path: pathlib.Path):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for r in rekordy:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(path)


def ocen_proby(sprawdz_mod, wzorce_path: pathlib.Path, odp_path: pathlib.Path, oceny_path: pathlib.Path):
    if oceny_path.exists():
        oceny = wczytaj_jsonl(oceny_path)
        odp = wczytaj_jsonl(odp_path)
        if len(oceny) == len(odp):
            print(f"używam istniejących ocen: {oceny_path} ({len(oceny)})", flush=True)
            return oceny

    wzorce = {z["id"]: z for z in wczytaj_jsonl(wzorce_path)}
    odp = wczytaj_jsonl(odp_path)
    assert len(odp) == len(wzorce) * OCZEKIWANE_PROBY, (len(odp), len(wzorce))

    # Deduplikacja identycznych (id, wyciety_kod) dla szybkości bez zmiany werdyktu
    unikalne = {}
    klucze = []
    for o in odp:
        kod = sprawdz_mod.wytnij_kod(o["tekst"])
        k = hashlib.sha256(f"{o['id']}\0{kod}".encode("utf-8")).hexdigest()
        klucze.append(k)
        if k not in unikalne:
            z = wzorce[o["id"]]
            unikalne[k] = {
                "klucz": k,
                "kod": kod,
                "param": z["param"],
                "zwraca": z["zwraca"],
                "wejscia": z["wejscia"],
                "oczekiwane": z["oczekiwane"],
            }

    print(f"oceniam {len(odp)} prób ({len(unikalne)} unikalnych) z {odp_path.name} na {ROBOTNIKOW} robotnikach...", flush=True)
    prace = [
        {k: v[k] for k in ("klucz", "kod", "param", "zwraca", "wejscia")}
        for v in unikalne.values()
    ]
    surowe = sprawdz_mod.uruchom(prace, robotnikow=ROBOTNIKOW)

    wyniki = []
    for o, k in zip(odp, klucze):
        w = surowe[k]
        oczek = unikalne[k]["oczekiwane"]
        werdykt = w["werdykt"]
        if werdykt == "ok":
            dobrze = (w["wyniki"] == oczek)
            kat = "ok" if dobrze else "zly-wynik"
        else:
            dobrze = False
            kat = werdykt
        wyniki.append({
            "id": o["id"],
            "proba": o["proba"],
            "dobrze": dobrze,
            "werdykt": kat,
            "szczegol": (w.get("szczegol") or "")[:200],
        })

    zapisz_jsonl(wyniki, oceny_path)
    return wyniki


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas"))
    ap.add_argument("--dane-dir", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas/dane/gm01"))
    ap.add_argument("--proby-dir", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas/wyniki/GM01/proby_m0"))
    args = ap.parse_args()

    kod_dir = args.root / "kod"
    sys.path.insert(0, str(kod_dir))
    import dane_kod
    import sprawdz

    test_skroty = str(args.dane_dir / "test.skroty.txt")
    test_szablony = str(args.dane_dir / "test.szablony-nowe.txt")

    zbiory_dir = args.dane_dir / "zbiory"
    zbiory_dir.mkdir(parents=True, exist_ok=True)
    statystyki = {}

    for L in LINIE:
        wzorce_path = args.dane_dir / f"L{L}-pula.wzorce.jsonl"
        odp_path = args.proby_dir / f"L{L}-M0-proby.jsonl"
        oceny_path = args.proby_dir / f"L{L}-M0-oceny.jsonl"

        pula = wczytaj_jsonl(wzorce_path)
        dane_kod.kontrola_przecieku(pula, test_skroty, test_szablony)
        po_id = {z["id"]: z for z in pula}

        odp = wczytaj_jsonl(odp_path)
        oceny = ocen_proby(sprawdz, wzorce_path, odp_path, oceny_path)

        teksty_raw = {(o["id"], o["proba"]): o["tekst"] for o in odp}
        kody = {(o["id"], o["proba"]): sprawdz.wytnij_kod(o["tekst"]) for o in odp}
        werdykty = {(c["id"], c["proba"]): (c["dobrze"], c["werdykt"]) for c in oceny}
        assert set(kody) == set(werdykty)

        proby_cnt = collections.Counter(i for i, _ in kody)
        assert set(proby_cnt) == set(po_id) and set(proby_cnt.values()) == {OCZEKIWANE_PROBY}

        u0_rek = []
        w_m0_rek = []
        w_all_rek = []
        dpo_rek = []
        kat_proby = collections.Counter()
        kat_rej = collections.Counter()
        pominiete_identyczne = 0
        pominiete_puste = 0

        for z in pula:
            zid = z["id"]
            w_all_rek.append({
                "id": zid, "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"],
                "odpowiedz": "```csharp\n" + z["wzorzec_kod"] + "\n```",
            })

            dobre = []
            zle = []
            for p in range(OCZEKIWANE_PROBY):
                ok, kat = werdykty[(zid, p)]
                kat_proby[kat] += 1
                if ok:
                    dobre.append((p, kody[(zid, p)]))
                else:
                    zle.append((p, kody[(zid, p)], kat))

            if dobre:
                p_ok, kod_ok = dobre[0]
                u0_rek.append({
                    "id": zid, "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"],
                    "odpowiedz": "```csharp\n" + kod_ok + "\n```",
                })
                w_m0_rek.append({
                    "id": zid, "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"],
                    "odpowiedz": "```csharp\n" + z["wzorzec_kod"] + "\n```",
                })

                if zle:
                    wybrana_zla = None
                    for p_bad, kod_bad, kat_bad in zle:
                        if not kod_bad.strip():
                            continue
                        if kod_bad.strip() == kod_ok.strip():
                            continue
                        wybrana_zla = (p_bad, kod_bad, kat_bad)
                        break
                    if wybrana_zla is not None:
                        p_bad, kod_bad, kat_bad = wybrana_zla
                        kat_rej[kat_bad] += 1
                        dpo_rek.append({
                            "id": zid, "szablon": z["szablon"], "opis": z["opis"], "sygnatura": z["sygnatura"],
                            "chosen": "```csharp\n" + kod_ok + "\n```",
                            "rejected": "```csharp\n" + kod_bad + "\n```",
                            "chosen_proba": p_ok,
                            "rejected_proba": p_bad,
                            "rejected_werdykt": kat_bad,
                        })
                    else:
                        if all(not kb.strip() for _, kb, _ in zle):
                            pominiete_puste += 1
                        else:
                            pominiete_identyczne += 1

        assert len(u0_rek) == len(w_m0_rek)
        assert [r["id"] for r in u0_rek] == [r["id"] for r in w_m0_rek]
        assert len(u0_rek) >= MIN_U0, f"L{L}: za mało przykładów U0 ({len(u0_rek)})"
        assert len(dpo_rek) >= MIN_DPO, f"L{L}: za mało par DPO ({len(dpo_rek)})"

        for nazwa, rek in [
            (f"L{L}-U0.dane.jsonl", u0_rek),
            (f"L{L}-W_m0.dane.jsonl", w_m0_rek),
            (f"L{L}-W_all.dane.jsonl", w_all_rek),
            (f"L{L}-DPO.pary.jsonl", dpo_rek),
        ]:
            dane_kod.kontrola_przecieku(rek, test_skroty, test_szablony)
            zapisz_jsonl(rek, zbiory_dir / nazwa)

        traf = kat_proby["ok"]
        statystyki[f"L{L}"] = {
            "pula": len(pula),
            "proby_razem": len(odp),
            "trafnosc_proby_proc": round(100 * traf / len(odp), 2),
            "rozwiazane_choc_raz_n": len(u0_rek),
            "rozwiazane_choc_raz_proc": round(100 * len(u0_rek) / len(pula), 2),
            "dpo_par_n": len(dpo_rek),
            "dpo_pominiete_puste": pominiete_puste,
            "dpo_pominiete_identyczne": pominiete_identyczne,
            "kategorie_wszystkich_prob": dict(sorted(kat_proby.items())),
            "kategorie_rejected_w_dpo": dict(sorted(kat_rej.items())),
        }

    (zbiory_dir / "statystyki_zbiorow.json").write_text(
        json.dumps(statystyki, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    pliki = sorted(p.name for p in zbiory_dir.iterdir() if p.is_file() and p.name != "sumy.txt")
    (zbiory_dir / "sumy.txt").write_text(
        "\n".join(f"{sha256_file(zbiory_dir / n)}  {n}" for n in pliki) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(statystyki, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
