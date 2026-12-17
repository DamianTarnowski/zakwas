# E08. Więcej sprawdzonych zadań i więcej kroków

17 grudnia 2026 r. Projekt Claude Code, wykonanie Codex (GPT-6).
[Karta](karta.md) · [Dziennik](../../zlecenia/2026-12-17-codex-roznorodne-zadania.md) · [Odtworzenie](../E07-roznorodne-zadania/odtworzenie.md).

**Na egzaminie zewnętrznym X4 zyskał 0,84 p.p. wobec U0.**
Średnia wzrosła z 57,81% do 58,65%. To około czterech dodatkowych zaliczeń na
518 pytań. Różnica była dodatnia w siedmiu z dziesięciu linii. Żaden z dwóch
warunków stwierdzenia wzrostu według karty nie został spełniony. Potrzebowaliśmy
co najmniej 3 p.p. i co najmniej ośmiu dodatnich linii. Przedział po pytaniach
mieści się między −3 a +3 p.p., więc werdykt brzmi **„efekt co najmniej 3 punktów
wykluczony”** w tym układzie. Mały dodatni wynik nie spełnia progu przyjętego
dla decyzji projektowej.

## Wynik

Wszyscy uczniowie startowali z tego samego M0. U0 i D korzystają z wcześniejszych
treningów E07. X4 oraz X8 to nowe treningi z już zebranych prób M0. Zwiększamy razem
ilość materiału i długość treningu. Nie da się z tego przypisać wyniku wyłącznie
wzrostowi liczby zadań.

| Wariant | Przyjęte przykłady na trening | Kroki | HumanEval (158) | MBPP (360) | Razem (518) | Test R (500) |
|---|---:|---:|---:|---:|---:|---:|
| M0 | — | — | 53,16% | 58,61% | 56,95% | 74,60% |
| U0 | 389,2 | 120 | 59,62% | 57,02% | 57,81% | 77,17% |
| D | 781,2 | 240 | 60,76% | 56,76% | 57,98% | 77,77% |
| X4 | 1289,9 | 397,6 | 61,90% | 57,22% | 58,65% | 78,16% |
| X8 | 2231 | 688 | 61,39% | 57,04% | 58,37% | 79,67% |

**Na teście R widać wzrost wraz z dawką.** R zawiera inne zadania z tego samego
źródła co zbiór treningowy. Na zewnętrznym egzaminie w grupie X8 średnia spadła
wobec X4 o 0,28 p.p. Nie wynika z tego, że większa dawka szkodzi. Dla X8 mamy
trzy treningi na jednym zestawie danych i tylko wynik opisowy.

| X4 − U0 w p.p. | Zmiana | Odchylenie | Dodatnie linie | 95% po pytaniach | 95% t po liniach, za wąski |
|---|---:|---:|---:|---:|---:|
| Zewnętrzny, główne | +0,837 | 0,718 | 7/10 | +0,045 do +1,634 | +0,323 do +1,351 |
| R, opisowo | +0,987 | 0,966 | 9/10 | +0,133 do +1,873 | +0,296 do +1,678 |

Przedział po pytaniach powstał w 10 000 losowań ze zwracaniem, z zachowaniem
wszystkich odpowiedzi na pytanie. Ziarno 20261217. Najpierw porównuję jeden X4
ze średnią trzech U0 z danej linii. W liniowym zestawieniu połączono L30 z L21.
Sąsiednie zestawy X4 dzielą od 70,90% do 74,43% przyjętych identyfikatorów,
średnio 72,28%, licząc przecięcie względem średniej wielkości obu zestawów.
Przedział t traktujący linie jako niezależne jest za wąski. Losowanie pytań
nie usuwa zależności między liniami i dotyczy obserwowanych modeli.

## Rzeczywista dawka

Nazwy X4 i X8 pochodzą z planu. Po usunięciu powtórek i wyborze zaakceptowanych
przykładów X4 ma średnio **3,31 razy**, a X8 **5,73 razy** tyle przykładów co U0.
Dla każdego zadania bierzemy najniższy numer linii w rozpatrywanym zestawie
przed sprawdzeniem wyniku. Nie wolno zastąpić nieudanej próby powodzeniem z innej linii.
W X8 przyjęcie sukcesu z dowolnej późniejszej linii dałoby 2393 przykłady. Odłożono
162 takie przypadki. X4 przed deduplikacją ma 1800 wystąpień, po niej średnio 1483,1
zadań. W X8 z 9000 wystąpień pozostaje 2568 odrębnych zadań.

Liczba kroków to zaokrąglone 120 razy liczba przyjętych przykładów podzielona
przez 389,2. Limit kroków nie zadziałał w żadnym wariancie. Na przykład w L21
otrzymano 398 kroków z 1292 przykładów. Rzeczywista średnia liczba prezentacji
jednego przykładu w X4 waha się od 2,464 do 2,469. W X8 wynosi 2,467.
W U0 i D wcześniejsze dopasowanie tokenów zmienia krotności konkretnych przykładów.
X4 i X8 zachowują tasowane przejścia bez dopasowania tokenów.
Spośród danych treningowych nie odrzucono żadnego przykładu ze względu na oceny egzaminu.

### Poszczególne linie X4

W kolumnach „zadania”, „przyjęte” i „kroki” pokazano liczebności X4 po odjęciu
duplikatów. Wyniki w procentach. Obie kolumny Δ to różnice X4 − U0 w p.p.

| L | Zadania | Przyjęte | Kroki | U0 zewn. | D zewn. | X4 zewn. | Δ zewn. | U0 R | D R | X4 R | Δ R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 21 | 1488 | 1292 | 398 | 57,59 | 59,33 | 58,11 | 0,51 | 76,87 | 77,80 | 79,00 | 2,13 |
| 22 | 1467 | 1262 | 389 | 57,08 | 57,40 | 56,95 | −0,13 | 76,13 | 78,40 | 76,20 | 0,07 |
| 23 | 1476 | 1284 | 396 | 57,34 | 58,17 | 58,69 | 1,35 | 76,87 | 77,33 | 78,80 | 1,93 |
| 24 | 1482 | 1301 | 401 | 59,33 | 58,04 | 59,27 | −0,06 | 78,07 | 78,00 | 78,00 | −0,07 |
| 25 | 1501 | 1308 | 403 | 58,69 | 58,30 | 60,23 | 1,54 | 77,67 | 77,47 | 78,20 | 0,53 |
| 26 | 1478 | 1282 | 395 | 56,56 | 57,46 | 58,11 | 1,54 | 76,60 | 76,80 | 78,20 | 1,60 |
| 27 | 1495 | 1285 | 396 | 58,17 | 58,43 | 59,65 | 1,48 | 76,27 | 76,53 | 76,40 | 0,13 |
| 28 | 1474 | 1284 | 396 | 58,62 | 59,27 | 58,49 | −0,13 | 78,07 | 77,93 | 78,40 | 0,33 |
| 29 | 1495 | 1308 | 403 | 57,27 | 56,76 | 58,30 | 1,03 | 77,47 | 78,67 | 80,00 | 2,53 |
| 30 | 1475 | 1293 | 399 | 57,46 | 56,63 | 58,69 | 1,22 | 77,73 | 78,80 | 78,40 | 0,67 |

### Trzy powtórzenia X8

| Ziarno | HumanEval | MBPP | Razem | R |
|---|---:|---:|---:|---:|
| 1 | 60,76% | 58,61% | 59,27% | 80,00% |
| 2 | 61,39% | 56,94% | 58,30% | 79,00% |
| 3 | 62,03% | 55,56% | 57,53% | 80,00% |
| Odchylenie w p.p. | 0,63 | 1,53 | 0,87 | 0,58 |

## Czas, tokeny i odbiór

| Wariant | Nowe treningi w E08 | Średnio tokenów wejścia | Średnio tokenów odpowiedzi | Średnio sekund pętli na trening |
|---|---:|---:|---:|---:|
| U0, z E07 | 0 | 188 278 | 67 096 | 18,25 |
| D, z E07 | 0 | 376 556 | 134 193 | 36,05 |
| X4 | 10 | 624 276 | 221 803 | 60,06 |
| X8 | 3 | 1 080 614 | 387 080 | 103,33 |

- Nowe treningi obejmowały 6040 kroków, 9 484 604 tokeny wejścia i 3 379 266
  odpowiedzi. Pętle trwały razem 910,58 s, przygotowanie i zapis w ich obrębie 18,39 s.
- Wygenerowano 13 234 odpowiedzi egzaminacyjne. Tokeny poleceń 2 372 474,
  wygenerowane 1 016 306. Generowanie trwało 660,77 s, wczytywanie 19,45 s.
  Do limitu odpowiedzi doszły 82 przypadki. R620 oceniał równolegle przez 358,15 s.
- Obliczenia GPU trwały od 21:04:28 do 21:39:15 w Polsce. W tym przedziale wychodzi
  około 22,4 treningu i 22,8 tys. odpowiedzi na godzinę. Koszt tego fragmentu
  przy stawce 0,69 USD/h z dodanym dyskiem wyniósł około 0,40 USD.
  Ostatni odbiór oraz zwolnienie całego poda trwały jeszcze około 4 min 23 s.
- W [kontroli po wyniku](../E07-roznorodne-zadania/bounds_day.py) dopuściłem
  zaliczenie dowolnej części niejednoznacznych zakończeń i przekroczeń czasu.
  Skrajne granice przedziału po pytaniach dla głównego porównania wyniosły
  −0,32 i +2,05 p.p. Wniosek o progu trzech punktów pozostaje. Ostrożniej
  należy interpretować sam znak, bo dolna granica może przekroczyć zero w dół.
- Wykonano wszystkie zaplanowane treningi, bez skrócenia oraz bez dodatkowych
  prób nauczyciela. Zgodność wyboru według numeru linii, liczbę kroków,
  identyfikatory i decyzje zweryfikowano [osobnym rachunkiem](../E07-roznorodne-zadania/control_day.py).
  W tabeli `/mnt/ssd/zakwas/wyniki/E08/werdykty.csv` jest 75 332 wierszy,
  wliczając wcześniejsze wyniki M0, U0 i D. SHA-256
  `2a3f911e15d5a7da97c4db5f0da7e482d02599ac6086349c75f209de554f03d3`.
  [Lista sum](sumy.txt).
