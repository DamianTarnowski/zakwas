#!/usr/bin/env python3
"""Ślad pętli: zapis stanu zmiennych po każdym obiegu, który da się sprawdzić programem (od E02).

Dla programu z rodziny „petle” wyznacza:
- zmienne śladu: zmienne sterujące pętli `for` (od zewnętrznej) i zmienne zmieniane w ciele
  najbardziej wewnętrznej pętli, w kolejności pierwszego wystąpienia; zmienne zadeklarowane w samym
  ciele (pomocnicze, żyją jeden obieg) do śladu nie wchodzą;
- program ze śladem: ten sam kod z jedną dodatkową instrukcją na końcu ciała najbardziej wewnętrznej
  pętli, która wypisuje linię `i=1 s=3`.

Ślad wzorcowy to wyjście programu ze śladem bez ostatniej linii (ostatnia to zwykły wynik programu).
Liczy go kompilator (wzorzec.py --slad), a nie ten plik. Obieg przerwany przez `break` nie dochodzi
do końca ciała, więc nie ma swojej linii.
"""
import re

NAGLOWEK = re.compile(r"^\s*(for|while)\b")
ZMIENNA_FOR = re.compile(r"^\s*for \((?:int )?([A-Za-z_]\w*) = ")
# Nazwa, po której stoi przypisanie (=, +=, -=, *=, /=, %=) albo ++ / --; „==” nie jest przypisaniem.
PRZYPISANIE = re.compile(r"\b([A-Za-z_]\w*)\s*(?:[+\-*/%]?=(?!=)|\+\+|--)")
DEKLARACJA = re.compile(r"\b(?:int|long|double|bool|string|var)\s+([A-Za-z_]\w*)\s*=")
# Linia, która jest tylko ogrodzeniem bloku kodu (model czasem owija nim odpowiedź).
OGRODZENIE = re.compile(r"^```[A-Za-z#]*$")


def rozbierz(kod):
    """(zmienne, indeks linii zamykającej ciało najbardziej wewnętrznej pętli, wcięcie ciała)."""
    linie = kod.split("\n")
    naglowki = [i for i, linia in enumerate(linie) if NAGLOWEK.match(linia)]
    if not naglowki:
        raise ValueError("program bez pętli")
    ostatni = naglowki[-1]
    if linie[ostatni + 1].strip() != "{":
        raise ValueError("ciało pętli nie zaczyna się od osobnej linii z klamrą")
    # Koniec ciała to linia, na której zamyka się klamra otwarta po nagłówku (liczymy głębokość).
    koniec, glebokosc = None, 1
    for i in range(ostatni + 2, len(linie)):
        glebokosc += linie[i].count("{") - linie[i].count("}")
        if glebokosc == 0:
            koniec = i
            break
    if koniec is None or linie[koniec].strip() != "}":
        raise ValueError("nie znaleziono końca ciała pętli w osobnej linii")
    cialo = linie[ostatni + 2:koniec]
    if not cialo:
        raise ValueError("puste ciało pętli")
    lokalne = {nazwa for linia in cialo for nazwa in DEKLARACJA.findall(linia)}
    zmienne = []
    for i in naglowki:
        m = ZMIENNA_FOR.match(linie[i])
        if m and m.group(1) not in zmienne:
            zmienne.append(m.group(1))
    for linia in cialo:
        for nazwa in PRZYPISANIE.findall(linia):
            if nazwa not in zmienne and nazwa not in lokalne:
                zmienne.append(nazwa)
    if not zmienne:
        raise ValueError("brak zmiennych śladu")
    wciecie = cialo[0][:len(cialo[0]) - len(cialo[0].lstrip())]
    return zmienne, koniec, wciecie


def zmienne_i_kod(kod):
    """Zmienne śladu i program z dopisaną instrukcją wypisującą ślad."""
    zmienne, koniec, wciecie = rozbierz(kod)
    wzor = " ".join(f"{z}={{{z}}}" for z in zmienne)
    linie = kod.split("\n")
    linie.insert(koniec, f'{wciecie}Console.WriteLine($"{wzor}");')
    return zmienne, "\n".join(linie)


def wzor_linii(zmienne):
    """Postać jednej linii śladu pokazywana modelowi w poleceniu."""
    return " ".join(f"{z}=<value>" for z in zmienne)


def linie_odpowiedzi(tekst):
    """Niepuste linie odpowiedzi z pojedynczymi odstępami, bez linii będących ogrodzeniem bloku kodu."""
    linie = [" ".join(linia.split()) for linia in tekst.strip().split("\n") if linia.strip()]
    return [linia for linia in linie if not OGRODZENIE.match(linia)]


def linie_sladu(tekst):
    """Linie śladu z odpowiedzi modelu: wszystko przed ostatnią linią. None, gdy odpowiedź jest pusta."""
    linie = linie_odpowiedzi(tekst)
    if not linie:
        return None
    return linie[:-1]


def slad_zgodny(tekst, slad):
    """Czy ślad w odpowiedzi jest linia w linię równy wzorcowemu (bez oceny linii OUTPUT)."""
    return linie_sladu(tekst) == list(slad)
