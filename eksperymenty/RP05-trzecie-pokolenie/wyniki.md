# RP05. Dodatnia próba trzeciego pokolenia, bez dowodu na przyspieszenie

**Model po dwóch rundach okazał się lepszym nauczycielem od własnego nauczyciela
po jednej rundzie.** Na tej samej puli C i przy takim samym budżecie nauki nowi
uczniowie uzyskali 81,56% wobec 77,94%. Wynik to **+3,62 p.p.**, z przewagą w każdej
z trzech pul. Przeszedł warunki zapisane w [karcie](karta.md).

Najważniejszą granicę tego wyniku wyznacza kontrola z innymi nauczycielami. Gdy
porównamy uczniów dwóch rund z uczniami nauczyciela trenowanego raz, ale dłużej,
zostaje +1,98 p.p., w jednej puli przewaga się odwraca. Wobec nauczyciela uczonego raz
na samej puli B zostaje +0,93 p.p. W obu przypadkach **brak wykazanej przewagi**.
To ogranicza wniosek o korzyści z samej liczby pokoleń.

## Co dokładnie zmierzyliśmy

Wyobraźmy sobie, że każdy nauczyciel dostaje tę samą książkę z ćwiczeniami C. Próbuje
cztery razy na zadanie. Program sprawdza jego odpowiedzi, a do nauki bierze pierwszą
zaliczoną. Nowy uczeń startuje od modelu wyjściowego i widzi wyłącznie powstały w ten
sposób materiał. Każdy dostaje tyle samo kroków, przykładów licząc powtórzenia i tokenów
w obu częściach przykładu. Dopiero wynik nowego ucznia mierzy zdolność nauczyciela.

| Uczeń | Kto dostarczył przykłady na C | Całość | Znane szablony | Nowe szablony |
|---|---|---:|---:|---:|
| M0 | model bez dodatkowej nauki | 58,89% | 61,94% | 52,78% |
| C0 | M0 | 74,36% | 81,23% | 60,62% |
| C1 | G1 po jednym treningu na A | 77,94% | 86,85% | 60,12% |
| C2 | U1, którego na B uczył G1 | 81,56% | 90,80% | 63,09% |
| CD | D po jednym długim treningu na A i B | 79,59% | 88,30% | 62,16% |
| CB | U0 po jednym treningu na B | 80,64% | 89,94% | 62,04% |
| CW | programy wzorcowe z C | 76,42% | 94,72% | 39,81% |

Dla każdego typu nauczyciela poza wzorcem są trzy pule i po trzy powtórzenia treningu
na tych samych danych. Dla wzorców jedno na pulę. Test ma 540 zadań, w tym 180 z nowych
szablonów. Wyniki to średnie po treningach w puli, następnie po pulach. M0 pochodzi
z pierwszego przebiegu RP01-T, ocenionego w RP04. Nie łączymy słupków z Maca z wynikami GPU.

## Wynik w każdej puli

| Uczeń | Pula 4 | Pula 5 | Pula 6 |
|---|---:|---:|---:|
| C0 | 75,43% | 70,86% | 76,79% |
| C1 | 78,95% | 79,01% | 75,86% |
| C2 | 83,89% | 81,85% | 78,95% |
| CD | 78,21% | 80,49% | 80,06% |
| CB | 83,77% | 81,98% | 76,17% |
| CW | 76,11% | 77,41% | 75,74% |

| Porównanie | Pula 4 | Pula 5 | Pula 6 | Średnia | Odch. | Przedział 95% po szablonach |
|---|---:|---:|---:|---:|---:|---:|
| C2 − C1, główne | +4,94 | +2,84 | +3,09 | +3,62 | 1,15 | +1,56 do +5,77 |
| C2 − CD, kontrola drogi | +5,68 | +1,36 | −1,11 | +1,98 | 3,44 | −0,73 do +4,59 |
| C1 − C0, opisowo | +3,52 | +8,15 | −0,93 | +3,58 | 4,54 | +0,28 do +7,04 |
| C2 − CB, opisowo | +0,12 | −0,12 | +2,78 | +0,93 | 1,61 | −1,38 do +3,15 |
| CD − C0, opisowo | +2,78 | +9,63 | +3,27 | +5,23 | 3,82 | +1,96 do +8,95 |

Wszystkie wartości drugiej tabeli w p.p. C2 wygrał z C1 w dziewięciu sparowanych
treningach na dziewięć. Najmniejsza wygrana to jedno zadanie na 540. W sumie C2 trafił
3964 z 4860 razy, C1 trafił 3788 razy. Niezależną jednostką w tym układzie pozostaje
pula nauczyciela. Nie ma dziewięciu niezależnie wytrenowanych nauczycieli ani 4860
unikatowych zadań.

Na szablonach znanych przewaga C2 nad C1 wyniosła +3,95 p.p., a na nowych +2,96.
Na nowych po uśrednieniu powtórzeń było to +5,74, +1,67 i +1,48 p.p. w kolejnych
pulach. Pojedyncze treningi są dużo mniej stabilne. Odchylenie sparowanych różnic
wewnątrz puli wynosi 1,63 p.p. na całym teście i 5,61 na nowych szablonach.

**Nie widać rosnących przyrostów.** C1 − C0 to +3,58, C2 − C1 to +3,62. Ich różnica
wynosi +0,04 p.p. Po pulach to +1,42, −5,31 i +4,01. Dodatkowy przedział opisowy po
szablonach rozciąga się od −4,13 do +4,27 p.p. Pierwszy przyrost sam ma rozrzut większy
od średniej. Przedział po szablonach nie mierzy niepewności co do nowych nauczycieli.

## Ile poprawnych danych produkuje każdy nauczyciel

| Nauczyciel | Udane próby z 4560 | Odsetek prób | Zadania po 1 próbie | Po 2 | Po 3 | Po 4 z 1140 | Tokeny odpowiedzi |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 2412 | 52,89% | 620 | 783 | 862 | 913 | 325 948 |
| G1 | 3852 | 84,47% | 967 | 1047 | 1066 | 1076 | 353 814 |
| U1 | 4089 | 89,67% | 1025 | 1068 | 1083 | 1089 | 357 936 |
| D | 3950 | 86,62% | 999 | 1069 | 1083 | 1092 | 345 336 |
| U0 | 3839 | 84,19% | 970 | 1044 | 1067 | 1081 | 337 643 |

U1 trafił 237 razy więcej niż G1, ale dostarczył jedynie 13 dodatkowych zadań.
Warto rozróżniać łatwość wygenerowania jednej odpowiedzi, pokrycie zadań i jakość
ucznia. Źródłem oceny jest 12 testów na zadanie. Nie wszystkie odpowiedzi, które je
przeszły, muszą działać dla dowolnych danych. Tu nie stosowaliśmy drugiej selekcji
na szerszych wejściach. Przepis różni się pod tym względem od rachunku RP02.

## Warunki i dowody

Z puli B E04 usunięto każdy skrót zadania z 3240 zadań E05. Pozostało 379, 374 i 387
zadań (1140 łącznie). Każda pula zawiera wszystkie 27 znanych szablonów. Są nowe dla
tych nauczycieli z E05, lecz mają ten sam generator. Test E05 był już znany projektantom.
Ta próba nie rozstrzyga przenoszenia na inne języki czy inne generatory.

| Pula | C0 | C1 | C2 | CD | CB | CW | Tokeny wejścia | Tokeny odpowiedzi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 299 | 359 | 366 | 369 | 365 | 379 | 120 985 | 73 321 |
| 5 | 298 | 355 | 354 | 358 | 349 | 374 | 120 894 | 71 544 |
| 6 | 316 | 362 | 369 | 365 | 367 | 387 | 121 020 | 72 901 |

Pierwsze kolumny to liczby różnych przykładów. Ostatnie dwie są identyczne dla pięciu
porównywanych wariantów w danej puli, w każdym powtórzeniu. CW ma osobny rozkład
długości. W każdym treningu 960 prezentacji. Korekta względem równomiernego powtarzania
zmieniła 6–51 prezentacji. Porównanie obejmuje zarówno jakość rozwiązań, jak i pokrycie.
U1 powstał z większego historycznego budżetu niż G1. Zestawienie CD uwzględnia ten sam
nominalny budżet prób i kroków linii E05, nie koryguje ich dawnych różnic w tokenach.

- 22 800 prób nauczycieli w 2960,13 s, 1 720 677 wygenerowanych tokenów. 19 prób
  zakończyło proces sprawdzający. Wszystkie 18 różnych par zadanie–program odtworzono
  w świeżej piaskownicy. Za każdym razem kod 134 i przepełnienie stosu.
- 48 treningów w trzech blokach. Same pętle 674,69 s, mediana 13,98 s. Po zerwaniu
  SSH sprawdzono prawidłowe zakończenie drugiego bloku i wznowiono transfer plików.
  Nie powtarzano treningu. Wszystkie adaptery pobrane i sprawdzone.
- 25 920 odpowiedzi testowych w 1438,26 s generowania, 1 933 852 tokeny, bez osiągnięcia
  limitu 320. Sprawdzono skrót każdego wejścia względem M0. R620 odnotował 13 limitów
  czasu oraz 6 zakończeń procesu, wszystkie potwierdzone przepełnieniem stosu w dodatkowej
  próbie. W obu przypadkach zastosowano oryginalną regułę E05. Wspólne dla kilku poleceń
  wyniki nie są liczone wielokrotnie jako niezależne obserwacje.

[Procedura odtworzenia](../RP03-budzet-nauczyciela/odtworzenie.md). Wejścia i modele
w `runs/rp05`, próby w `runs/rp01/teachers`, odpowiedzi w `runs/rp01/third-all`,
oceny w `runs/rp01/internal-c{1,2,3}.jsonl`. Wskaźniki w `runs/rp05/paired.json`,
`domains.json`, `training-summary.json` oraz `teacher-summary.json`. Dodatkowe kontrole
na publicznych programach są osobnym badaniem RP07.
