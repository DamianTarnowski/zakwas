#!/usr/bin/env python3
"""Zestawienie wyników E00b (uruchamiać na R620 w /mnt/ssd/zakwas).

Dla każdego modelu i pliku odpowiedzi z wyniki/E00b liczy skuteczność według sędziego z karty
(ostatnia linia „OUTPUT: <wynik>”), odsetek odpowiedzi bez takiej linii oraz, dla plików z kilkoma
próbami, odsetek zadań rozwiązanych choć raz. Pliki „-nowe” ocenia na szablonach nowych.
Dodatkowo, poza kartą: „łagodnie” = odpowiedź zawiera wzorzec jako ostatnią linię albo treść
ostatniego bloku kodu; pokazuje, ile model umie policzyć, a ile traci na formacie.
"""
import collections
import pathlib
import re
import sys

sys.path.insert(0, "kod")
from sedzia import oczysc, wczytaj, wynik_z_odpowiedzi  # noqa: E402

BLOKI = re.compile(r"```[a-zA-Z#]*\n(.*?)\n?```", re.S)


def lagodnie(tekst):
    w = wynik_z_odpowiedzi(tekst, "rozumowanie")
    if w is not None:
        return w
    bloki = BLOKI.findall(tekst)
    if bloki:
        return bloki[-1].strip()
    linie = [linia for linia in tekst.strip().split("\n") if linia.strip()]
    return oczysc(linie[-1]) if linie else ""


def main():
    wzorce = {}
    for nazwa in ["kal2-ocena", "kal2-nowe"]:
        wzorce[nazwa] = {z["id"]: z for z in wczytaj(f"dane/{nazwa}.wzorce.jsonl")}
    print(f"{'model':34s} {'plik':22s} {'zadań':>5s} {'prób':>4s} {'ściśle':>7s} {'bez OUTPUT':>10s} {'łagodnie':>8s} {'choć raz':>9s}")
    for katalog in sorted(pathlib.Path("wyniki/E00b").iterdir()):
        if not katalog.is_dir():
            continue
        for plik in sorted(katalog.glob("*.jsonl")):
            if plik.name.startswith("pula-") or ".ocenione" in plik.name:
                continue
            wz = wzorce["kal2-nowe" if "-nowe" in plik.name else "kal2-ocena"]
            dobre = collections.defaultdict(list)
            lag = collections.defaultdict(list)
            bez = 0
            n = 0
            for o in wczytaj(plik):
                w = wz[o["id"]]["wzorzec"]
                wynik = wynik_z_odpowiedzi(o["tekst"], "rozumowanie")
                bez += wynik is None
                n += 1
                dobre[o["id"]].append(wynik == w)
                lag[o["id"]].append(lagodnie(o["tekst"]) == w)
            k = max(len(v) for v in dobre.values())
            sr = lambda d: 100 * sum(sum(v) / len(v) for v in d.values()) / len(d)
            wiersz = f"{katalog.name:34s} {plik.stem:22s} {len(dobre):5d} {k:4d} {sr(dobre):6.1f}% {100 * bez / n:9.1f}% {sr(lag):7.1f}%"
            if k > 1:
                wiersz += f" {100 * sum(any(v) for v in dobre.values()) / len(dobre):8.1f}%"
            print(wiersz)


if __name__ == "__main__":
    main()
