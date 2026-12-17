# E09. Czy różnorodna domieszka przywraca sortowanie?

17 grudnia 2026 r. Projekt Claude Code, wykonanie Codex (GPT-6).
[Karta](karta.md) · [Dziennik](../../zlecenia/2026-12-17-codex-roznorodne-zadania.md) · [Odtworzenie](../E07-roznorodne-zadania/odtworzenie.md).

**Hipoteza o ochronie przed zapominaniem nie uzyskała wsparcia.** Uczniowie z różnorodną
domieszką użyli sortowania w 41,17% odpowiedzi wobec 47,83% z wąską domieszką.
Przewaga wystąpiła w 4 z 10 linii, średnia różnica wyniosła −6,67 p.p.
Przed rozpoczęciem wymagaliśmy przynajmniej 8/10 i średniej co najmniej +15 p.p.
Wynik dotyczy tej konkretnej domieszki i tego sposobu wykrywania sortowania.
Nie rozstrzyga, czy do pierwotnego błędu doprowadziło zapominanie.

**Główne porównanie na 180 nowych zadaniach pozostaje nierozstrzygnięte.**
Różnorodna domieszka dała −1,13 p.p. wobec wąskiej. Wygrała w pięciu liniach,
przegrała w pięciu. Przedział po liniach sięga −3,13 p.p., dlatego nie możemy
wykluczyć trzypunktowej straty. Po pominięciu szablonu, od którego wzięła się
hipoteza, różnica wynosi −0,40 p.p. i obydwa przedziały mieszczą się między −3 a +3.

**Koszt na znanych szablonach jest mały według reguły z karty.** Uczniowie
z różnorodną domieszką mieli +0,89 p.p. wobec dawnych uczniów bez domieszki.
Dolne granice przedziałów to −0,001 i +0,389 p.p. Obie przekraczają próg −3.
Nie jest to dowód przewagi przy zwiększonym budżecie tokenów.

## Co porównaliśmy

W każdej z 10 linii RP10 i dla każdego z trzech ziaren treningu zachowaliśmy
identycznych 720 prezentacji sprawdzonych rozwiązań G1. Zmieniało się pozostałych 240.
M korzysta z rozwiązanych przez M0 zadań z E07, K z rozwiązanych przez M0 zadań z RP10.
U1 to gotowy uczeń z RP10, który otrzymał wszystkie 960 prezentacji od G1.
Każdy z nowych modeli zaczynał od M0. W M i K mieszaliśmy po sześć wspólnych
przykładów i dwa przykłady z domieszki w każdym kroku. K kontroluje m.in. samą
zamianę jednej czwartej materiału od G1 na materiał od M0.

| Egzamin | Pytań | M, różnorodna | K, wąska | U1, bez domieszki |
|---|---:|---:|---:|---:|
| Nowe szablony | 180 | 60,63% | 61,76% | 60,39% |
| Nowe bez szablonu drugiej wartości | 160 | 63,06% | 63,46% | 63,38% |
| Tylko druga wartość | 20 | 41,17% | 48,17% | 36,50% |
| Znane szablony | 360 | 90,63% | 91,18% | 89,74% |
| Cały RP10 | 540 | 80,63% | 81,37% | 79,96% |
| HumanEval | 158 | 59,98% | 59,37% | 59,83% |
| MBPP | 360 | 56,88% | 56,76% | 55,86% |
| Razem zewnętrzne | 518 | 57,82% | 57,55% | 57,07% |

### Porównania w punktach procentowych

Różnice liczymy na wartościach przed zaokrągleniem. Z trzech treningów tworzymy jedną
średnią danej linii. Pokazujemy sparowane różnice i odchylenie próbki między liniami.
Przedział po pytaniach pochodzi z 10 000 losowań z zachowaniem wszystkich modeli
i par, ziarno 20261217. Dwa przedziały są osobnymi kontrolami niepewności.

| Część | Para | Średnia | Odch. | 95% po liniach | 95% po pytaniach |
|---|---|---:|---:|---:|---:|
| Nowe | M − K | −1,130 | 2,800 | −3,132 do +0,873 | −2,241 do 0,000 |
| Nowe | M − U1 | +0,241 | 3,610 | −2,342 do +2,823 | −0,944 do +1,444 |
| Nowe | K − U1 | +1,370 | 2,388 | −0,338 do +3,079 | −0,074 do +2,870 |
| Bez drugiej wartości | M − K | −0,396 | 1,373 | −1,378 do +0,586 | −1,563 do +0,771 |
| Bez drugiej wartości | M − U1 | −0,313 | 3,619 | −2,902 do +2,277 | −1,458 do +0,833 |
| Bez drugiej wartości | K − U1 | +0,083 | 2,813 | −1,929 do +2,095 | −1,271 do +1,458 |
| Druga wartość | M − K | −7,000 | 16,269 | −18,638 do +4,638 | −10,500 do −3,667 |
| Druga wartość | M − U1 | +4,667 | 19,290 | −9,132 do +18,466 | −0,667 do +10,167 |
| Druga wartość | K − U1 | +11,667 | 22,208 | −4,220 do +27,554 | +5,667 do +17,833 |
| Znane | M − K | −0,546 | 1,164 | −1,379 do +0,287 | −0,963 do −0,139 |
| Znane | M − U1 | +0,889 | 1,244 | −0,001 do +1,779 | +0,389 do +1,398 |
| Znane | K − U1 | +1,435 | 1,630 | +0,269 do +2,601 | +0,907 do +1,991 |
| Zewnętrzny | M − K | +0,270 | 0,470 | −0,066 do +0,606 | −0,193 do +0,727 |
| Zewnętrzny | M − U1 | +0,753 | 0,930 | +0,088 do +1,418 | +0,219 do +1,326 |
| Zewnętrzny | K − U1 | +0,483 | 0,722 | −0,034 do +0,999 | −0,135 do +1,107 |

W każdej z trzech par na znanych, na zewnętrznym egzaminie i na 160 nowych zadaniach
poza badaną rodziną efekt co najmniej 3 punktów jest wykluczony w tym układzie.
Na nowych w komplecie pozostają nierozstrzygnięte M − K i K − U1, a w M − U1
wykluczony jest efekt co najmniej 3 punktów. W samym szablonie drugiej wartości
żadna para nie ma zgodnego rozstrzygnięcia. Porównanie K − U1 na znanych i M − U1
na zewnętrznym egzaminie daje mały dodatni efekt w obu przedziałach.

## Mechanizm

W każdej linii jest po 60 odpowiedzi danego wariantu w szablonie `tablice-3-drugi`.
Szukamy wywołań Sort, Order, OrderBy i ich wersji malejących w wyodrębnionym kodzie.

| Linia | M, z sortowaniem | K, z sortowaniem | U1, z sortowaniem | M − K w p.p. |
|---|---:|---:|---:|---:|
| 11 | 14 | 15 | 14 | −1,67 |
| 12 | 19 | 16 | 9 | +5,00 |
| 13 | 11 | 34 | 24 | −38,33 |
| 14 | 20 | 37 | 6 | −28,33 |
| 15 | 10 | 23 | 5 | −21,67 |
| 16 | 57 | 55 | 57 | +3,33 |
| 17 | 27 | 29 | 34 | −3,33 |
| 18 | 39 | 32 | 12 | +11,67 |
| 19 | 19 | 15 | 25 | +6,67 |
| 20 | 31 | 31 | 30 | 0,00 |
| Łącznie | 247/600 | 287/600 | 216/600 | −6,67 |

Na odpowiedziach zawierających też Distinct udziały wynoszą 247/598, 287/595
i 216/585. To tłumaczy różnicę między zaokrąglonymi 63% braków w opisie hipotezy
a 64% wśród wszystkich dawnych odpowiedzi U1.

**Dodatkowe zliczenie po wyniku.** Wśród programów z jawnym sortowaniem test
przeszło 749 z 750, wśród pozostałych 6 z 1050. Odtworzyłem tabelę z surowych
tekstów i kluczy werdyktów [oddzielnym programem](sortowanie.py). Obserwacja
dotyczy 20 pytań i powiązanych ze sobą modeli. Rozwiązanie bez sortowania jest
możliwe, a sama obecność wywołania nie gwarantuje sukcesu.

### Ile sortowania rzeczywiście było w materiale

| Domieszka | Prezentacje | Z sortowaniem | Z argumentem tablicowym | Jedno i drugie |
|---|---:|---:|---:|---:|
| M | 7200 | 395 | 4265 | 368 |
| K | 7200 | 126 | 2578 | 0 |

368 prezentacji pochodzi ze 105 różnych identyfikatorów. Ten sam przykład może
występować w kilku liniach i powtórzeniach. Miał więc miejsce kontakt z sortowaniem
tablic, ale nie wystarczył do uzyskania zapisanego efektu na drugiej wartości.
W zbadanej wcześniej nauce U1 z RP10 na 9822 prezentacje z rodziny tablic
nie znaleziono sortowania, a w pozostałych rodzinach wystąpiło 473 razy.
[Zliczenie z planów RP10](tlo.py).

## Przebieg, koszt i dane

Wszystkie 60 nowych treningów ukończone. Zweryfikowałem ponownie 3600 par kroków
z identycznym rdzeniem, rzeczywistą liczbę prezentacji w każdym wariancie, ziarna,
sumy i zakres krotności. Po wylosowaniu przykładów rozwiązywaliśmy kolizje w ramach
kroku wyłącznie zamianą pozycji z innym krokiem.

| Wariant | Tokeny wejścia | Tokeny odpowiedzi | Po dopełnieniu | Pętla treningu |
|---|---:|---:|---:|---:|
| M | 4 111 745 | 2 041 549 | 9 087 360 | 570,86 s |
| K | 3 583 935 | 2 036 104 | 7 609 856 | 518,96 s |
| U1 z RP10 | 3 574 050 | 2 022 933 | 5 992 064 | 402,24 s na wcześniejszej karcie |

Zgodnie z kartą nie wyrównywaliśmy tokenów. M miał o 14,73% więcej tokenów wejścia
i o 0,27% więcej tokenów odpowiedzi niż K, razem o 9,49% więcej przed dopełnieniem.
Dodatkowe próby M0 dla M pochodziły z E07. Ponowne użycie danych i ocen nie oznacza,
że ich początkowe uzyskanie było bezpłatne.

Od 19:45:40 do 21:04:27 czasu polskiego, około 1 godz. 19 min. Przy stawce
0,69 USD/h i z dyskiem szacunkowo **0,92 USD**. Nowe odpowiedzi 63 480, w nich
9 062 400 tokenów poleceń i 4 933 918 wygenerowanych tokenów. Generowanie 2999,48 s
oraz wczytywanie 86,82 s. Weryfikacja 552,20 s równolegle. Na godzinę zajęcia
karty przypadło około 45,7 treningu i 48,3 tys. odpowiedzi. Koszt historycznych U1
pominięty w tym wycinku. Czas dodatkowego egzaminu U1 był w E07.

Nie zmienialiśmy kryteriów ani liczby linii. Pytania RP10 były znane przy projektowaniu
tego sprawdzianu. W dodatkowej kontroli zmiana wyniku dowolnych przekroczeń czasu
i nietypowych zakończeń na zaliczenia nadal pozostawia M − K na nowych z ujemną średnią
(od −1,30 do −0,78 p.p.). Dolna granica jakości M − U1 na znanych nadal przekracza −3.

95 220 wierszy w `/mnt/ssd/zakwas/wyniki/E09/werdykty.csv`, z czego 31 740 pochodzi
z ocen wcześniejszych modeli U1. SHA-256 `879845bf5a706ceef84276177a0eca8168361a15995620d48df0e2fc9729e59c`.
Kopie i metadane w katalogu wykonawcy pod `runs/e07`. [Lista SHA-256](sumy.txt).
