#!/usr/bin/env python3
"""Zestawienie E00c (uruchamiać na R620 w /mnt/ssd/zakwas).

Dla każdego punktu treningu (pliki wyniki/E00c/k<krok>-znane.jsonl) liczy skuteczność na 600 zadaniach
kalibracyjnych na szablonach znanych i porównuje zadanie po zadaniu z modelem wyjściowym z E00b:
ile zadań zyskanych, ile utraconych i dwustronny test znaków (dokładny, dwumianowy) dla tej pary liczb.
Punkt 300 kroków to G1 z E00b (trening starym kodem, bez ustawionego ziarna inicjalizacji).
"""
import math
import pathlib
import sys

sys.path.insert(0, "kod")
from sedzia import wczytaj, wynik_z_odpowiedzi  # noqa: E402

PROG = 5.0  # wymagany przyrost w punktach procentowych (karta)


def test_znakow(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def main():
    wz = {z["id"]: z["wzorzec"] for z in wczytaj("dane/kal2-ocena.wzorce.jsonl")}

    def trafienia(plik):
        odp = wczytaj(plik)
        assert {o["id"] for o in odp} == set(wz) and len(odp) == len(wz), plik
        t, bez, tok = {}, 0, 0
        for o in odp:
            w = wynik_z_odpowiedzi(o["tekst"], "rozumowanie")
            bez += w is None
            tok += o.get("tokeny", 0)
            t[o["id"]] = w == wz[o["id"]]
        return t, 100 * bez / len(odp), tok / len(odp)

    b00 = pathlib.Path("wyniki/E00b/Qwen2.5-Coder-1.5B-Instruct-4bit")
    m0, bez0, _ = trafienia(b00 / "wyjsciowy-znane.jsonl")
    sk0 = 100 * sum(m0.values()) / len(m0)
    print(f"{'punkt':>16s}{'skuteczność':>13s}{'zmiana':>8s}{'bez OUTPUT':>12s}{'tok./odp.':>11s}{'zyskane':>9s}{'utracone':>9s}{'p (test znaków)':>17s}")
    print(f"{'M0 (0 kroków)':>16s}{sk0:12.1f}%{'':>8s}{bez0:11.1f}%")
    punkty = [(int(p.name.split("-")[0][1:]), p) for p in pathlib.Path("wyniki/E00c").glob("k*-znane.jsonl")]
    punkty.append((300, b00 / "G1-znane.jsonl"))
    spelnia = []
    for krok, plik in sorted(punkty):
        t, bez, tok = trafienia(plik)
        sk = 100 * sum(t.values()) / len(t)
        zysk = sum(t[i] and not m0[i] for i in wz)
        strata = sum(m0[i] and not t[i] for i in wz)
        p = test_znakow(zysk, strata)
        nazwa = f"{krok} kroków" + (" (E00b)" if krok == 300 else "")
        print(f"{nazwa:>16s}{sk:12.1f}%{sk - sk0:+7.1f}{bez:11.1f}%{tok:11.0f}{zysk:9d}{strata:9d}{p:17.3f}")
        if krok != 300 and sk - sk0 >= PROG and zysk > strata and p < 0.05:
            spelnia.append(krok)
    print()
    if spelnia:
        print(f"kryterium karty spełniają punkty: {spelnia} — przeuczenie tłumaczy brak efektu w E00b (przesłanka do nowej karty E1)")
    else:
        print("żaden punkt nie spełnia kryterium karty — liczba kroków nie tłumaczy braku efektu w E00b")


if __name__ == "__main__":
    main()
