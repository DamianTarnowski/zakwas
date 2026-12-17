# E08. Ile różnych zadań potrzebuje uczeń

17.12.2026. Projekt: Claude Code. Wykonanie: Codex, po E07 i E09, jeśli starczy budżetu. Automatyzacja badań.

**Pytanie.** Czy zysk na cudzym egzaminie rośnie, gdy uczeń z modelu wyjściowego dostaje więcej różnych zadań i proporcjonalnie
więcej kroków? Hipoteza: rośnie, ale coraz wolniej. Zmieniamy jedną rzecz, wielkość dawki, przy stałej liczbie powtórzeń przykładu. Budżety są celowo nierówne, więc
to krzywa dawki, a nie porównanie metod.

**Dane.** Próby M0 z E07, bez nowego generowania. Zadanie występujące w kilku pulach wchodzi raz (linia o najniższym numerze).

| Wariant | Zadań przed odsianiem | Kroki | Treningi |
|---|---:|---:|---|
| U0 (z E07) | 450 | 120 | gotowe |
| D (z E07) | 900 | 240 | gotowe |
| X4 | 1800: pule A i B linii L oraz następnej (po ostatniej pierwsza) | do 480 | 1 na linię, ziarno `100·L + 4` |
| X8 | wszystkie zadania z prób M0 w E07 | do 1200 | 3, ziarna 1, 2, 3 |

Linie mają część zadań wspólnych, więc kroki liczymy z prawdziwej liczby różnych przyjętych przykładów: 120 × (przykłady
wariantu / średnia liczba przykładów U0 w E07), zaokrąglone, z górną granicą z tabeli. Każdy przykład powtarza się więc tyle
samo razy co u U0. Kolejność i powtórki jak dla D w RP10, bez wyrównywania tokenów. Reszta ustawień i egzaminy jak w E07 (cudzy
egzamin i test R).

**Rozstrzygnięcie.** Główne: X4 − U0 na cudzym egzaminie, sparowane po liniach. „Zysk rośnie z dawką”: średnia co najmniej 3
punkty i różnica dodatnia w co najmniej 8 na 10 linii (7 na 8). „Efekt co najmniej 3 punktów wykluczony”: przedział z losowania
zadań egzaminu cały między −3 a +3. „Dawka szkodzi”: odbicie pierwszej reguły. Inaczej „nie rozstrzygnięto”. Sąsiednie linie dzielą dane, więc przedział t podajemy z dopiskiem „za wąski”. X8 tylko opisowo.

## Wynik

17.12.2026, wykonał Codex, prowadzący przeliczył z surowych ocen bez różnic. Pełny raport: [wyniki.md](wyniki.md).

**X4 − U0 na cudzym egzaminie: +0,84** (dodatnie w 7 z 10 linii; przedział po zadaniach od +0,03 do +1,62, po liniach od +0,32
do +1,35, za wąski). Według reguły: **efekt co najmniej 3 punktów wykluczony**. Uczeń X4 miał średnio 3,3 raza więcej
przykładów i kroków niż U0. Na teście R +0,99, w 9 z 10 linii. X8 (5,7 raza więcej, trzy treningi, opisowo): 58,4% na cudzym
egzaminie i 79,7% na teście R, wobec 57,8% i 77,2% u U0.
