#!/usr/bin/env python3
"""Szersze zestawy wejść do zadań „napisz metodę” (od E03b): kontrola, czy odpowiedź, która przeszła
12 ukrytych testów, jest poprawna także poza nimi.

Wejścia powstają z samego zadania (typ parametru, dziedzina podana w opisie, zakres wejść oryginalnych)
i są wyznaczone skrótem zadania, więc każde uruchomienie daje ten sam zestaw. Nie wychodzimy poza zakres
wartości z oryginalnych testów: wypełniamy luki w środku, nie sprawdzamy zachowania na danych, o których
opis nic nie mówi.

- int n: wszystkie liczby od dołu dziedziny do największego wejścia oryginalnego; przy szerokim zakresie
  pierwsze 300 i 300 losowych o różnej liczbie cyfr.
- int[] a: tablica pusta, wszystkie jednoelementowe z zakresu −12..25, 360 losowych (długość 2–15,
  w tym stałe, posortowane i same ujemne).
- string s: litery z wejść oryginalnych; dla zadań o słowach 400 losowych zdań, dla pozostałych napis
  pusty, pojedyncze litery i 400 losowych napisów z seriami powtórzeń.
"""
import random

SLOWA = "s consists of one or more words separated by single spaces"


def szersze_wejscia(zadanie):
    """Lista wejść w tej samej postaci co pole „wejscia” (lista list argumentów), bez powtórzeń; oryginalne są na początku."""
    r = random.Random("szersze:" + zadanie["skrot"])
    typ, opis = zadanie["param"][0], zadanie["opis"]
    oryg = [w[0] for w in zadanie["wejscia"]]
    nowe = []
    if typ == "int":
        if "n is a positive integer" in opis:
            lo = 1
        elif "n is a non-negative integer" in opis:
            lo = 0
        else:
            lo = min(oryg)
        hi = max(oryg)
        assert min(oryg) >= lo, zadanie["id"]
        if hi - lo < 600:
            nowe = list(range(lo, hi + 1))
        else:
            nowe = list(range(lo, lo + 300))
            cyfr = len(str(hi))
            for _ in range(300):
                k = r.randint(3, cyfr)
                nowe.append(min(hi, r.randint(10 ** (k - 1), 10 ** k - 1)))
    elif typ == "int[]":
        nowe = [[]] + [[v] for v in range(-12, 26)]
        for _ in range(360):
            n = r.randint(2, 15)
            rodzaj = r.random()
            if rodzaj < 0.08:
                t = [r.randint(-12, 25)] * n
            elif rodzaj < 0.16:
                t = [r.randint(-12, -1) for _ in range(n)]
            elif rodzaj < 0.28:
                t = sorted((r.randint(-12, 25) for _ in range(n)), reverse=r.random() < 0.5)
            elif rodzaj < 0.45:  # wąski zakres wartości: dużo powtórzeń i remisów
                srodek = r.randint(-10, 22)
                t = [srodek + r.randint(0, 3) for _ in range(n)]
            else:
                t = [r.randint(-12, 25) for _ in range(n)]
            nowe.append(t)
    elif typ == "string":
        alf = sorted(set("".join(oryg)) - {" "})
        assert alf, zadanie["id"]
        if SLOWA in opis:
            def slowo():
                return "".join(r.choice(alf) for _ in range(r.choice([1, 1, 2, 3, 3, 4, 5, 6, 7])))
            for _ in range(400):
                if r.random() < 0.1:
                    s = slowo()
                    nowe.append(" ".join([s] * r.randint(1, 3)))
                else:
                    nowe.append(" ".join(slowo() for _ in range(r.randint(1, 7))))
        else:
            nowe = [""] + list(alf) + [a + b for a in alf for b in alf]
            for _ in range(400):
                n = r.randint(3, 16)
                t = []
                while len(t) < n:
                    t.extend(r.choice(alf) * r.choice([1, 1, 1, 2, 3, 4]))
                nowe.append("".join(t[:n]))
    else:
        raise ValueError(f"nieznany typ parametru: {typ}")
    wynik, widziane = [], set()
    for x in oryg + nowe:
        klucz = repr(x)
        if klucz not in widziane:
            widziane.add(klucz)
            wynik.append([x])
    return wynik
