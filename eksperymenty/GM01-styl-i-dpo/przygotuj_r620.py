#!/usr/bin/env python3
"""GM01: Przygotowanie zamrożonego testu i 3 rozłącznych pul na R620 (oraz weryfikacja HumanEval-CS).

Uruchamiać wyłącznie na R620 z niskim priorytetem (nice -n 15):
    python3 przygotuj_r620.py --root /mnt/ssd/zakwas --out-dir /mnt/ssd/zakwas/dane/gm01 --tmp-dir /mnt/ssd/zakwas/tmp/gemini-gm01
"""
import argparse
import collections
import glob
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

# Ziarna i rozmiary zamrożone w karcie GM01
TEST_ZNANE_ZIARNO = 9801
TEST_NOWE_ZIARNO = 9802
TEST_ZNANE_NA_KOM = 40   # 360 zadań
TEST_NOWE_NA_KOM = 20    # 180 zadań
PULA_NA_KOM = 50         # 450 zadań na linię
LINIE = [31, 32, 33]
NADMIAR_PROC = 120
ROBOTNIKOW = 6

MALE_SZABLONY = {
    "liczby-1-cyfry", "liczby-2-budowa", "liczby-3-pary-cyfr",
    "napisy-2-slowa-licz", "tablice-1-suma", "tablice-1-licz",
    "tablice-2-pary", "tablice-3-rekordy",
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wczytaj_jsonl(path: pathlib.Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def uruchom_cmd(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, cwd=cwd, check=True)
    return r


def weryfikuj_sumy_historyczne(root: pathlib.Path):
    for k in ("e03", "e03a", "e04", "e05"):
        d = root / "dane" / k
        if not (d / "sumy.txt").is_file():
            sys.exit(f"brak sumy.txt w {d}")
        uruchom_cmd(["sha256sum", "-c", "sumy.txt"], cwd=d)


def zbierz_wzorce_wzorcowe(root: pathlib.Path):
    pliki = []
    for k in ("e03", "e03a", "e04", "e05"):
        pliki.extend(sorted((root / "dane" / k).glob("*.wzorce.jsonl")))
    return pliki


def gen_zadania(kod_dir: pathlib.Path, ziarno: int, na_kom: int, podzial: str, out_path: pathlib.Path, wyklucz_pliki, nadmiar_proc: int = 60):
    nadmiar = (na_kom * (100 + nadmiar_proc) + 99) // 100
    cmd = [
        sys.executable, str(kod_dir / "zadania_kod.py"),
        "--ziarno", str(ziarno),
        "--na-komorke", str(nadmiar),
        "--podzial", podzial,
        "--out", str(out_path),
    ]
    for w in wyklucz_pliki:
        cmd.extend(["--wyklucz", str(w)])
    uruchom_cmd(cmd)


def policz_wzorce(kod_dir: pathlib.Path, surowe: pathlib.Path, na_kom: int, out_wzorce: pathlib.Path, out_zadania: pathlib.Path):
    # Używamy zakwas/sprawdz.py z ograniczoną liczbą robotników (6), aby nie obciążać R620.
    kod = (
        f"import sys; sys.path.insert(0, {str(kod_dir)!r}); "
        f"import sprawdz; sprawdz.ROBOTNIKOW = {ROBOTNIKOW}; "
        f"sys.argv = ['sprawdz.py', 'wzorce', '--zadania', {str(surowe)!r}, '--na-komorke', {str(na_kom)!r}, "
        f"'--out', {str(out_wzorce)!r}, '--dla-maca', {str(out_zadania)!r}]; "
        f"sprawdz.main()"
    )
    uruchom_cmd(["nice", "-n", "15", sys.executable, "-c", kod])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas"))
    ap.add_argument("--out-dir", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas/dane/gm01"))
    ap.add_argument("--tmp-dir", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas/tmp/gemini-gm01/prep"))
    args = ap.parse_args()

    root = args.root
    kod_dir = root / "kod"
    out_dir = args.out_dir
    tmp_dir = args.tmp_dir

    if out_dir.exists() and (out_dir / "sumy.txt").exists():
        sys.exit(f"{out_dir} już istnieje i jest zamrożone (sumy.txt obecne) — nie nadpisuję!")
    if not (kod_dir / "sprawdzacz-bin" / "Sprawdzacz.dll").is_file():
        sys.exit("brak zbudowanego sprawdzacza w kod/sprawdzacz-bin/Sprawdzacz.dll")

    weryfikuj_sumy_historyczne(root)
    sys.path.insert(0, str(kod_dir))
    import dane_kod
    import zadania_kod

    work_out = out_dir.parent / (out_dir.name + ".tmp")
    if work_out.exists():
        shutil.rmtree(work_out)
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    work_out.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    hist_pliki = zbierz_wzorce_wzorcowe(root)
    print(f"Plików historycznych do wykluczenia przy teście: {len(hist_pliki)}", flush=True)

    # 1. Lista historycznych zadań spoza małych szablonów + wszystkie dawne testy (jak w E05 i RP10)
    dawne_duze = tmp_dir / "dawne-duze.jsonl"
    n_duze = 0
    with open(dawne_duze, "w", encoding="utf-8", newline="\n") as f:
        for p in hist_pliki:
            for z in wczytaj_jsonl(p):
                if z["szablon"] not in MALE_SZABLONY:
                    f.write(json.dumps({"id": z["id"], "szablon": z["szablon"], "skrot": z["skrot"]}) + "\n")
                    n_duze += 1
    print(f"Wykluczonych dawnych zadań spoza małych szablonów: {n_duze}", flush=True)

    hist_testy_pliki = [p for p in hist_pliki if "test-" in p.name]

    # 2. Nowy test wewnętrzny GM01:
    #    - najpierw próbujemy wykluczyć WSZYSTKIE historyczne zadania (włącznie z pulami w małych szablonach);
    #    - jeśli któryś z 8 małych szablonów jest wyczerpany po E03-E05 (jak w RP10), dopuszczamy powtórzenie
    #      dawnych pul treningowych wyłącznie w 8 małych szablonach, ZAWSZE wykluczając wszystkie dawne testy!
    t_znane_raw = tmp_dir / "test-znane.raw.jsonl"
    t_nowe_raw = tmp_dir / "test-nowe.raw.jsonl"
    gen_zadania(kod_dir, TEST_NOWE_ZIARNO, TEST_NOWE_NA_KOM, "test-nowe", t_nowe_raw, hist_pliki, nadmiar_proc=50)
    policz_wzorce(kod_dir, t_nowe_raw, TEST_NOWE_NA_KOM, work_out / "test-nowe.wzorce.jsonl", work_out / "test-nowe.zadania.jsonl")

    test_uzywa_malych_z_pul = False
    try:
        gen_zadania(kod_dir, TEST_ZNANE_ZIARNO, TEST_ZNANE_NA_KOM, "test-znane", t_znane_raw, hist_pliki, nadmiar_proc=100)
        policz_wzorce(kod_dir, t_znane_raw, TEST_ZNANE_NA_KOM, work_out / "test-znane.wzorce.jsonl", work_out / "test-znane.zadania.jsonl")
    except subprocess.CalledProcessError:
        print("UWAGA: pełne wykluczenie małych szablonów wyczerpało zapas dla test-znane; używam reguły RP10 (wykluczone wszystkie dawne testy + wszystkie duże szablony).", flush=True)
        test_uzywa_malych_z_pul = True
        gen_zadania(kod_dir, TEST_ZNANE_ZIARNO, TEST_ZNANE_NA_KOM, "test-znane", t_znane_raw, [dawne_duze] + hist_testy_pliki, nadmiar_proc=100)
        policz_wzorce(kod_dir, t_znane_raw, TEST_ZNANE_NA_KOM, work_out / "test-znane.wzorce.jsonl", work_out / "test-znane.zadania.jsonl")

    wyklucz_pule = [
        dawne_duze,
        *hist_testy_pliki,
        t_znane_raw,
        t_nowe_raw,
    ]

    for L in LINIE:
        ziarno = int(f"7{L}01")
        raw_p = tmp_dir / f"L{L}-pula.raw.jsonl"
        gen_zadania(kod_dir, ziarno, PULA_NA_KOM, "trening", raw_p, wyklucz_pule, nadmiar_proc=70)
        w_path = work_out / f"L{L}-pula.wzorce.jsonl"
        z_path = work_out / f"L{L}-pula.zadania.jsonl"
        policz_wzorce(kod_dir, raw_p, PULA_NA_KOM, w_path, z_path)
        wyklucz_pule.append(w_path)

    # 3. Twarda weryfikacja rozłączności, skrótów, szablonów i kompletności
    znane = wczytaj_jsonl(work_out / "test-znane.wzorce.jsonl")
    nowe = wczytaj_jsonl(work_out / "test-nowe.wzorce.jsonl")
    assert len(znane) == 9 * TEST_ZNANE_NA_KOM == 360, len(znane)
    assert len(nowe) == 9 * TEST_NOWE_NA_KOM == 180, len(nowe)

    zarezerwowane = {n for lista in zadania_kod.SZABLONY.values() for n, tylko_test, _ in lista if tylko_test}
    szablony_nowe = {z["szablon"] for z in nowe}
    szablony_znane = {z["szablon"] for z in znane}
    assert szablony_nowe == zarezerwowane, (szablony_nowe, zarezerwowane)
    assert not (szablony_nowe & szablony_znane)

    skroty_test = {z["skrot"] for z in znane + nowe}
    assert len(skroty_test) == 540
    for z in znane + nowe:
        assert dane_kod.skrot_zadania(z["sygnatura"], z["opis"]) == z["skrot"]
        assert len(z["wejscia"]) == len(z["oczekiwane"]) == zadania_kod.TESTOW

    # Zapis list kontroli przecieku
    (work_out / "test.skroty.txt").write_text("\n".join(sorted(skroty_test)) + "\n", encoding="utf-8", newline="\n")
    (work_out / "test.szablony-nowe.txt").write_text("\n".join(sorted(szablony_nowe)) + "\n", encoding="utf-8", newline="\n")

    # Zestawienie skrótów historycznych
    hist_wszystkie = set()
    hist_testy = set()
    for p in hist_pliki:
        for z in wczytaj_jsonl(p):
            hist_wszystkie.add(z["skrot"])
            if "test-" in p.name:
                hist_testy.add(z["skrot"])

    assert not (skroty_test & hist_testy), "TEST GM01 pokrywa się z dawnym testem!"
    for z in znane + nowe:
        if z["szablon"] not in MALE_SZABLONY:
            assert z["skrot"] not in hist_wszystkie, f"TEST GM01 powtarza duże zadanie historyczne: {z['id']}"
    assert not ({z["skrot"] for z in nowe} & hist_wszystkie), "TEST-NOWE GM01 pokrywa się z zadaniem historycznym!"

    pule_skroty = {}
    raport = {
        "test_znane": len(znane),
        "test_nowe": len(nowe),
        "test_vs_dawne_testy": len(skroty_test & hist_testy),
        "test_nowe_vs_historia": len({z["skrot"] for z in nowe} & hist_wszystkie),
        "test_znane_vs_dawne_pule_w_malych": len({z["skrot"] for z in znane} & hist_wszystkie),
        "test_regula_rp10_male": test_uzywa_malych_z_pul,
        "linie": {},
        "przeciecia_par_linii": {},
    }
    for L in LINIE:
        pula = wczytaj_jsonl(work_out / f"L{L}-pula.wzorce.jsonl")
        assert len(pula) == 9 * PULA_NA_KOM == 450
        dane_kod.kontrola_przecieku(pula, str(work_out / "test.skroty.txt"), str(work_out / "test.szablony-nowe.txt"))
        s = {z["skrot"] for z in pula}
        assert len(s) == 450
        assert not (s & skroty_test)
        assert not (s & hist_testy), f"Pula L{L} zawiera zadanie z dawnego testu!"
        for z in pula:
            assert dane_kod.skrot_zadania(z["sygnatura"], z["opis"]) == z["skrot"]
            assert len(z["wejscia"]) == len(z["oczekiwane"]) == zadania_kod.TESTOW
            if z["szablon"] not in MALE_SZABLONY:
                assert z["skrot"] not in hist_wszystkie, f"Pula L{L} powtarza duże zadanie historyczne"
        pule_skroty[L] = s
        raport["linie"][str(L)] = {
            "n": len(pula),
            "szablony": len({z["szablon"] for z in pula}),
            "wspolne_z_dawnymi_pulami_w_malych": len(s & hist_wszystkie),
        }

    for i, a in enumerate(LINIE):
        for b in LINIE[i + 1:]:
            inter = len(pule_skroty[a] & pule_skroty[b])
            assert inter == 0, f"Pule L{a} i L{b} mają {inter} wspólnych zadań!"
            raport["przeciecia_par_linii"][f"L{a}_L{b}"] = inter

    (work_out / "rozlacznosc.json").write_text(json.dumps(raport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Zapis sum SHA-256 (wszystkie oraz osobno bez wzorców/testów dla GPU)
    wszystkie_pliki = sorted(p.name for p in work_out.iterdir() if p.is_file())
    sumy_all = [f"{sha256_file(work_out / name)}  {name}" for name in wszystkie_pliki]
    (work_out / "sumy.txt").write_text("\n".join(sumy_all) + "\n", encoding="utf-8", newline="\n")

    dla_gpu = [n for n in wszystkie_pliki if n.endswith(".zadania.jsonl") or n in ("test.skroty.txt", "test.szablony-nowe.txt")]
    sumy_gpu = [f"{sha256_file(work_out / name)}  {name}" for name in dla_gpu]
    (work_out / "sumy-gpu.txt").write_text("\n".join(sumy_gpu) + "\n", encoding="utf-8", newline="\n")

    if out_dir.exists():
        # Zachowaj ewentualny podkatalog humaneval jeśli był wcześniej dodany
        for item in work_out.iterdir():
            shutil.move(str(item), str(out_dir / item.name))
        work_out.rmdir()
    else:
        work_out.rename(out_dir)

    shutil.rmtree(tmp_dir, ignore_errors=True)
    print("ZAMROŻONO dane GM01 w", out_dir, flush=True)
    print(json.dumps(raport, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
