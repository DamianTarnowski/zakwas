#!/usr/bin/env python3
"""Zestawienie wyników E00 (uruchamiać na R620 w /mnt/ssd/zakwas).

Dla każdego kandydata i każdego pliku odpowiedzi liczy:
- skuteczność według sędziego z karty (zasada ścisła),
- to samo bez zadań, których wzorzec należy do dziedziny 2–3 wartości (uwaga z recenzji Gemini),
- dodatkowo skuteczność przy łagodnym odczycie: jeśli odpowiedź zawiera blok kodu, liczy się treść
  ostatniego bloku. To NIE jest zasada z karty, tylko pomiar, ile traci model, który dopisuje wstęp.
"""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, "kod")
from sedzia import oczysc, wczytaj  # noqa: E402

MALA_DZIEDZINA = {"True", "False", "yes", "no", "A", "B", "low", "mid", "high"}
BLOKI = re.compile(r"```[a-zA-Z#]*\n(.*?)\n?```", re.S)


def lagodnie(tekst):
    bloki = BLOKI.findall(tekst)
    return bloki[-1].strip() if bloki else oczysc(tekst)


def main():
    wzorce = {z["id"]: z for z in wczytaj("dane/kal-ocena.wzorce.jsonl")}
    male = {i for i, z in wzorce.items() if z["wzorzec"] in MALA_DZIEDZINA}
    print(f"zadań: {len(wzorce)}, w tym z małą dziedziną odpowiedzi: {len(male)}")
    print(f"{'model':34s} {'plik':18s} {'ścisłe':>7s} {'bez małych':>10s} {'łagodne':>8s} {'choć raz':>9s} {'bez małych':>10s}")
    for katalog in sorted(pathlib.Path("wyniki/E00").iterdir()):
        for nazwa in ["wyjsciowy", "wyjsciowy-4proby", "po-wzorcach", "po-wzorcach-4proby"]:
            plik = katalog / f"{nazwa}.jsonl"
            if not plik.exists():
                continue
            proby = collections.defaultdict(list)
            lag = collections.defaultdict(list)
            for o in wczytaj(plik):
                w = wzorce[o["id"]]["wzorzec"]
                proby[o["id"]].append(oczysc(o["tekst"]) == w)
                lag[o["id"]].append(lagodnie(o["tekst"]) == w)
            if len(proby) != len(wzorce):
                print(f"{katalog.name:34s} {nazwa:18s} niepełny plik ({len(proby)} zadań) — pominięty")
                continue
            sr = lambda d, ids: 100 * sum(sum(d[i]) / len(d[i]) for i in ids) / len(ids)
            raz = lambda d, ids: 100 * sum(any(d[i]) for i in ids) / len(ids)
            wszystkie = list(wzorce)
            duze = [i for i in wszystkie if i not in male]
            k = max(len(v) for v in proby.values())
            wiersz = f"{katalog.name:34s} {nazwa:18s} {sr(proby, wszystkie):6.1f}% {sr(proby, duze):9.1f}% {sr(lag, wszystkie):7.1f}%"
            if k > 1:
                wiersz += f" {raz(proby, wszystkie):8.1f}% {raz(proby, duze):9.1f}%"
            print(wiersz)


if __name__ == "__main__":
    main()
