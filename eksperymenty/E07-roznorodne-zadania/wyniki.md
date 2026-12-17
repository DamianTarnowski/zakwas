# E07. Różnorodność zadań i jakość nauczyciela

17 grudnia 2026 r. Projekt Claude Code, wykonanie Codex (GPT-6). Automatyzacja badań.
Wariant W jest destylacją z 14B. [Karta](karta.md) · [Dziennik](../../zlecenia/2026-12-17-codex-roznorodne-zadania.md)
· [Jak sprawdzić dane](odtworzenie.md).

**Żadna z trzech zmian nie dała przewagi o co najmniej trzy punkty procentowe.**
Ani zmiana źródła zadań na egzaminie zewnętrznym, ani zmiana nauczyciela na teście R,
ani podział budżetu na dwie rundy. Przy wszystkich trzech porównaniach zarówno przedział
po liniach, jak i przedział po pytaniach mieszczą się między −3 a +3 p.p. Zgodnie z kartą
wykluczamy efekt tej wielkości w badanym układzie. Mniejsze różnice pozostają możliwe.

## Rozstrzygnięcia

Wszystkie liczby w tabeli to punkty procentowe. Kolumna ze średnią jest liczona przed
zaokrągleniem wyników obu modeli. Pierwsze trzy wiersze odpowiadają pytaniom głównym.

| Porównanie | Średnia | Odchylenie | 95% po liniach | 95% po pytaniach | Werdykt dla efektu ≥ 3 p.p. |
|---|---:|---:|---:|---:|---|
| U0 różnorodny − U0 wąski, egzamin zewnętrzny | +0,46 | 1,30 | −0,41 do +1,32 | −0,50 do +1,44 | Wykluczony |
| U1 − U0, test R | +0,46 | 1,52 | −0,62 do +1,54 | −0,31 do +1,23 | Wykluczony |
| U1 − D, test R | −0,14 | 1,34 | −1,10 do +0,82 | −0,87 do +0,59 | Wykluczony |
| U1 − U0, egzamin zewnętrzny | +0,50 | 1,45 | −0,54 do +1,53 | −0,26 do +1,27 | Wykluczony |
| U1 − D, egzamin zewnętrzny | +0,33 | 1,06 | −0,43 do +1,09 | −0,42 do +1,07 | Wykluczony |
| U0 różnorodny − D wąski, egzamin zewnętrzny | +0,33 | 1,25 | −0,50 do +1,16 | −0,60 do +1,28 | Wykluczony |

Na R ulepszony nauczyciel dał lepszych uczniów w 7 z 10 linii. Dwie rundy pokonały
jedną długą w 6 z 10, ale trzy ostatnie linie obniżyły średnią. Po pierwszych siedmiu
liniach obie różnice wynosiły +1,15 i +0,60 p.p. To pokazuje, ile zmienia dokończenie
wcześniej ustalonego zestawu. W każdej linii uśredniamy po trzy treningi U0, U1 i D.

### Co oznaczają nazwy

Każdy uczeń startował od tego samego modelu M0, Qwen2.5-Coder-1.5B-Instruct.
G1 uczył się na sprawdzonych próbach M0 na puli A. Na puli B porównujemy uczniów
na próbach M0 (U0) i G1 (U1). D uczył się na A i B od M0 w jednym dwukrotnie
dłuższym treningu. W uczył się na pierwszych zaakceptowanych rozwiązaniach
Qwen2.5-Coder-14B-Instruct z bramki rozwiązywalności. Warianty wąskie mają wagi
wytrenowane w RP10. Wszystkie podejścia do egzaminów zewnętrznych w tej tabeli
wygenerowano od nowa na tych samych warunkach.

| Model | HumanEval (158) | MBPP (360) | Razem (518) | Wobec M0, p.p. | Test R (500) | Wobec M0, p.p. |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 53,16% | 58,61% | 56,95% | — | 74,60% | — |
| U0 wąski | 58,71% | 56,76% | 57,36% | +0,41 | 75,43% | +0,83 |
| D wąski | 59,41% | 56,64% | 57,48% | +0,53 | 75,69% | +1,09 |
| G1 | 59,24% | 56,83% | 57,57% | +0,62 | 77,10% | +2,50 |
| U0 | 59,62% | 57,02% | 57,81% | +0,86 | 77,17% | +2,57 |
| U1 | 61,98% | 56,69% | 58,31% | +1,36 | 77,63% | +3,03 |
| D | 60,76% | 56,76% | 57,98% | +1,03 | 77,77% | +3,17 |
| W | 65,25% | 56,97% | 59,50% | +2,55 | 80,22% | +5,62 |

**Każdy uczeń zyskał względem M0 na HumanEval i stracił na MBPP.** U1 ma odpowiednio
+8,82 i −1,92 p.p. Każde zadanie liczy się raz, więc większy MBPP waży więcej.
Wyniki odnoszą się do jednego pomiaru M0 i konkretnych publicznych egzaminów.
Nie wiemy, które pytania baza mogła widzieć przed tym badaniem.

**Wariant 14B.** Wobec U0 zysk W na R wynosi +3,05 p.p., kierunek dodatni w 10/10
linii. Przedział po liniach wynosi +2,42 do +3,68, po pytaniach +1,62 do +4,50.
Na egzaminie zewnętrznym zostaje +1,69 p.p. (+0,53 do +2,84 i +0,17 do +3,24).
To porównania opisowe. W widział wszystkie 450 zadań B, a U0 średnio 389,2.
Do tego sam 14B przesądził o dopuszczeniu zadania, dostarczając rozwiązanie,
które przeszło sprawdzian. Nie izolujemy tutaj wpływu rozmiaru nauczyciela.

## Zmiana materiału pod lupą

W każdym wierszu od U0 uczonego na zróżnicowanym materiale odejmuję wynik wąskiego
U0. Dwie grupy po dziesięć linii są niesparowane. Użyłem przedziału Welcha dla
różnicy średnich i pierwiastka z sumy wariancji jako miary rozrzutu.
W porównaniach sparowanych użyłem przedziału t dla dziesięciu różnic. Drugi
przedział w obu przypadkach pochodzi z 10 000 losowań pytań ze zwracaniem
z zachowaniem wszystkich odpowiedzi na pytanie. Ziarno 20261217.

| Zbiór | Pytań | Zmiana, p.p. | 95% po liniach | 95% po pytaniach |
|---|---:|---:|---:|---:|
| HumanEval | 158 | +0,91 | −0,55 do +2,36 | −1,24 do +3,08 |
| MBPP | 360 | +0,26 | −0,63 do +1,15 | −0,77 do +1,28 |
| Tylko typy znane z RP10 | 42 | +2,22 | −0,33 do +4,77 | −0,56 do +5,71 |
| Pozostałe typy | 476 | +0,30 | −0,67 do +1,27 | −0,70 do +1,34 |
| Połowa najmniej podobna opisem do pul A i B | 259 | +0,98 | −0,10 do +2,05 | −0,42 do +2,46 |
| Test R | 500 | +1,75 | +1,01 do +2,48 | +0,66 do +2,89 |

Wśród 42 pytań mieszczą się tylko sygnatury z typami `int`, `int[]` i `string`.
Podobieństwo zmierzyłem przez największy współczynnik Jaccarda zbiorów słów
wobec materiału z dziesięciu linii. Najmniej podobna połowa nie daje zysku
trzech punktów. Mała przewaga na R może być związana ze wspólnym pochodzeniem
pytań i materiału treningowego. Razem ze źródłem zmieniają się styl, domena
i typy danych.

**Test RP10.** Porównanie opisowe. Na 360 zadaniach znanych typów M0 miał
64,17%, U0 67,16%, U1 70,18%. Na 180 zadaniach nowych typów było to 52,78%,
57,33% i 59,09%. Na całości 60,37%, 63,88% i 66,48%. Dla U1 − U0 na całości
przedział po liniach wynosi od −0,85 do +6,05, a po pytaniach od +1,61 do +3,60.
Nie ma zgodnego rozstrzygnięcia.

## Wszystkie nowe linie

Wyniki w procentach. Kolumny końcowe pokazują różnice na R w punktach procentowych.

| L | U0 zewn. | U1 zewn. | D zewn. | G1 R | U0 R | U1 R | D R | W R | U1 − U0 | U1 − D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 21 | 57,59 | 59,59 | 59,33 | 78,60 | 76,87 | 78,27 | 77,80 | 79,60 | 1,40 | 0,47 |
| 22 | 57,08 | 59,07 | 57,40 | 77,60 | 76,13 | 78,53 | 78,40 | 80,00 | 2,40 | 0,13 |
| 23 | 57,34 | 58,94 | 58,17 | 77,00 | 76,87 | 78,27 | 77,33 | 80,80 | 1,40 | 0,93 |
| 24 | 59,33 | 57,40 | 58,04 | 77,80 | 78,07 | 77,87 | 78,00 | 80,20 | −0,20 | −0,13 |
| 25 | 58,69 | 59,01 | 58,30 | 77,40 | 77,67 | 78,33 | 77,47 | 80,20 | 0,67 | 0,87 |
| 26 | 56,56 | 58,49 | 57,46 | 77,00 | 76,60 | 78,07 | 76,80 | 79,40 | 1,47 | 1,27 |
| 27 | 58,17 | 58,82 | 58,43 | 75,60 | 76,27 | 77,20 | 76,53 | 80,20 | 0,93 | 0,67 |
| 28 | 58,62 | 57,40 | 59,27 | 74,40 | 78,07 | 75,07 | 77,93 | 79,60 | −3,00 | −2,87 |
| 29 | 57,27 | 56,31 | 56,76 | 77,80 | 77,47 | 77,73 | 78,67 | 81,60 | 0,27 | −0,93 |
| 30 | 57,46 | 58,04 | 56,63 | 77,80 | 77,73 | 77,00 | 78,80 | 80,60 | −0,73 | −1,80 |

## Materiał i budżet

Z 4970 kandydatów 14B rozwiązał 4354 w pierwszej próbie oraz kolejne 89 po
zwiększeniu temperatury. Jakość oznacza tu zaliczenie wszystkich dostarczonych testów.
Pierwsza próba trudności M0 dała 163/200. Odrzuciliśmy 1333 najłatwiejsze zadania
zgodnie z kartą. Druga, na innych 200, dała 155/200. Z pozostałych 3110 zadań
wylosowaliśmy 500 do R, a z 2610 pozostałych po 450 do A i B dla każdej linii.

W każdej linii A, B i R są parami rozłączne. Wśród 45 par linii A+B mają
wspólne od 285 do 336 zadań na 900, średnio 311,82 (34,65%). Łącznie użyto
2568 różnych zadań w pulach. Wspólny test i częściowo te same dane ograniczają
wnioskowanie o innych zbiorach. Drugi przedział pokazuje niepewność z doboru pytań.
Żaden z dwóch przedziałów nie obejmuje wszystkich źródeł zmienności naraz.

| Wariant | Przyjęte przykłady razem | Prób zaliczonych / wszystkich | Długość opisu | Długość odpowiedzi | Średnie pole łatwości |
|---|---:|---:|---:|---:|---:|
| G1 | 3920 | 12 353 / 18 000 | 503,7 | 277,7 | 0,725 |
| U0 | 3892 | 12 278 / 18 000 | 499,3 | 278,3 | 0,723 |
| U1 | 3962 | 13 492 / 18 000 | 500,5 | 277,7 | 0,720 |
| D | 7812 | Połączone G1 i U0 | 501,5 | 278,0 | 0,724 |
| W | 4500 | Z bramki 14B | 504,6 | 266,5 | 0,700 |

Długości w znakach przed doborem krotności. Liczymy raz na zadanie w linii,
nawet jeśli zaliczono kilka prób. Kod treningowy zawiera także znaczniki bloku.
Na B pokrycie po czterech próbach wzrosło z 86,49% do 88,04%. W 9 z 10 linii G1
dał więcej przykładów niż M0. Po pierwszej próbie było to 68,04% i 74,98%,
w każdej linii na korzyść G1. [Co daje wcześniejsze zatrzymanie i zamiana nauczyciela](proby.md).

Średnie długości i poziom łatwości w U0 i U1 są zbliżone. Mimo podobieństwa średnich dobór krotności zmienia udział konkretnych
zadań. W 30/30 parach udało się dokładnie dopasować budżet wejścia, odpowiedzi
i dopełnienia. W D uzyskano dokładnie podwójny budżet wejścia i odpowiedzi, bez
awaryjnego przejścia na plan niewyrównany.

| Wariant | Treningi | Kroki na trening | Średnio tokenów wejścia | Średnio tokenów odpowiedzi | Maks. krotność | Średnio zamienionych prezentacji |
|---|---:|---:|---:|---:|---:|---:|
| G1 | 10 | 120 | 188 959 | 66 820 | 3 | 0 |
| U0 | 30 | 120 | 188 278 | 67 096 | 4 | 9,97 |
| U1 | 30 | 120 | 188 278 | 67 096 | 4 | 9,37 |
| D | 30 | 240 | 376 556 | 134 193 | 4 | 24,70 |
| W | 10 | 120 | 189 385 | 66 906 | 3 | 0 |

Rzeczywista droga G1 i U1 ma średnio 511 154 tokeny obu rodzajów łącznie wobec
510 748 w D. Koszt G1 przypisuję do każdego ucznia tej linii osobno. Na potrzeby
kontroli materiału wąski D z RP10 miał średnio 373 132 tokeny wobec 255 374
dla nowego U0, w tym 238 270 wejścia i 134 862 odpowiedzi. Spełnił warunek
liczby tokenów. U0 nie wykazał przewagi z przedziałami powyżej zera ani nad
wąskim D, ani nad wąskim U0.

## Koszt, czas i kontrola wykonania

Od przydzielenia działającej karty do ostatniego egzaminu starej grupy upłynęło
6 godz. 25 min. Przy stawce 0,69 USD/h daje to około 4,43 USD za GPU, razem z dyskiem
60 GB i czterema nieudanymi uruchomieniami około **4,53 USD**. Do E07 przypisuję
również egzamin publiczny 30 starych U1 wykorzystany dopiero w E09. Jest to podział
według czasu zajęcia jednego poda. Nie doliczamy tego kosztu po raz drugi.
Średnio powstało 17,1 nowych treningów i około 44 tys. odpowiedzi na godzinę
aktywnej karty, łącznie z etapami przygotowawczymi.

| Etap | Odpowiedzi | Tokeny wejścia | Tokeny wygenerowane | Generowanie w sekundach | Ocena R620 w sekundach |
|---|---:|---:|---:|---:|---:|
| 14B, obie próby | 5586 | 1 089 626 | 386 262 | 606 | 155 |
| M0, próby trudności | 400 | 77 962 | 26 673 | 16 | 13 |
| M0 na A i B | 36 000 | 7 106 276 | 2 677 334 | 4352 | 784 |
| G1 na B | 18 000 | 3 548 984 | 1 304 718 | 2231 | 340 |
| M0 na egzaminach | 1018 | 182 498 | 78 200 | 45 | 40 |
| Nowe modele na egzaminach | 144 380 | 24 168 760 | 11 063 311 | 7023 | 3168 |
| Stare modele, egzamin zewnętrzny | 46 620 | 7 452 630 | 3 636 117 | 2342 | 1142 |
| Stare modele, R | 30 000 | 5 981 460 | 2 052 563 | 1423 | 124 |

Łącznie 282 004 odpowiedzi, 49 608 196 tokenów wejściowych i 21 225 178 wygenerowanych.
Generowanie zajęło 18 038 s i przygotowanie modeli do generowania 468 s.
110 treningów, 16 800 kroków, 26 376 793 tokeny wejścia i 9 388 816 odpowiedzi.
Pętle treningowe zajęły 2553 s, przygotowanie i eksport w ich obrębie 96 s.
Weryfikacja przebiegała równolegle. Jej czasu nie dodajemy do czasu GPU.

- Do limitu 320 tokenów doszło 1330 odpowiedzi. Awarie wewnętrznych procesów
  weryfikujących potwierdzano w świeżej piaskownicy. W [kontroli po wyniku](bounds_day.py)
  pozwoliłem dowolnie zmienić przekroczenia czasu i nietypowe zakończenia
  na zaliczenia. Dla trzech głównych pytań nawet konserwatywne granice obu
  przedziałów pozostały między −1,18 a +1,87 p.p. Zapisane werdykty bez zmian.
- Próbki trudności i wylosowany później R miały 19 i 31 wspólnych pytań.
  Odpowiedzi z prób trudności nie służyły jako dane do nauki ani jako wynik egzaminu.
  Po odjęciu tych 50 pytań U1 uzyskał 78,17%, U0 77,59%, D 78,13%.
  To dodatkowa kontrola na 450 pytaniach.
- Pierwsze cztery przydziały nie przyjęły danych. Przy pierwszej partii Q14
  wykryto podwójną kompresję po stronie odbioru. Odtworzono niezmienione bajty
  z kopii źródłowej przed oceną. Żadnej odpowiedzi nie losowano od nowa.
  Po ustaleniu dziesięciu linii w `6e32039` przedstawiono podgląd po 4 i 7.
  Nie zmienił on żadnego kryterium ani decyzji o liczbie linii.
- Zestawienie ma 207 018 werdyktów, w tym 540 dawnych wyników M0 na RP10.
  Nie zawiera 15 540 odpowiedzi wąskiego U1 na egzaminie zewnętrznym,
  które występują w tabeli E09. Źródła i dowody leżą na R620 w
  `/mnt/ssd/zakwas/dane/e07` i `/mnt/ssd/zakwas/wyniki/E07` oraz poza Git
  w `runs/e07` wykonawcy. SHA-256 pliku `werdykty.csv`
  `486792e123dffc686051590a115d3b5f9428ff9b7d46664581d6d2f1b5b2a2ba`.
