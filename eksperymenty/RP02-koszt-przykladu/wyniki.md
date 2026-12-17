# Ile dobrych przykładów daje jedna seria prób?

**W każdej z sześciu pul dwie próby G1 dały więcej sprawdzonych przykładów niż cztery próby M0.**
W E05 to 1198 z 1350 zadań wobec 1070. Odpowiedzi G1 kosztowały przy tym o 45,5% mniej
wygenerowanych tokenów. Obliczenie zaczyna się w momencie, gdy G1 już istnieje.

M0 to model wyjściowy. G1 to ten sam model po pierwszym treningu na własnych sprawdzonych
rozwiązaniach. Przykład liczę tylko raz na zadanie, jeśli pierwsza odpowiedź przyjęta przez
12 testów przeszła też szersze testy. „Przeszła” nadal nie znaczy „poprawna na każdym wejściu”.

## Wynik według [karty](karta.md)

| Pula | M0, 4 próby | G1, 2 próby | Tylko G1 | Tylko M0 | Różnica w p.p. |
|---|---:|---:|---:|---:|---:|
| E05/4 | 355 | 395 | 54 | 14 | +8,89 |
| E05/5 | 356 | 405 | 62 | 13 | +10,89 |
| E05/6 | 359 | 398 | 53 | 14 | +8,67 |
| E04/1 | 351 | 395 | 62 | 18 | +9,78 |
| E04/2 | 354 | 404 | 57 | 7 | +11,11 |
| E04/3 | 359 | 409 | 65 | 15 | +11,11 |

Każdy wiersz to 450 tych samych zadań dla obu nauczycieli. W E05 średnia wyniosła **+9,48 p.p.**
przy odchyleniu 1,22. W E04 odpowiednio **+10,67** oraz 0,77. Po uśrednieniu po 24 możliwych
kolejnościach wynik to +9,69 i +10,85. Usuwanie po jednym szablonie dało zakres od +7,85
do +10,22 w E05 i od +9,24 do +11,32 w E04. Oba zestawy spełniły kryteria. Część zadań
powtarza się między E04 i E05 (116 tych samych skrótów), więc traktujemy wyniki oddzielnie.

W E05 z 1212 przyjętych przykładów G1 wypadło na szerszym sprawdzianie 14 (1,16%), z 1086
M0 wypadło 16 (1,47%). W E04 wypadły 4 z 1212 oraz 23 z 1087. Po takim błędzie nie dobieramy
kolejnej próby. To oddaje faktyczną regułę tworzenia pliku treningowego.

## Co kupuje kolejna próba

W kolumnach są liczby zadań z potwierdzonym przykładem na 1350. Tokeny to suma długości
wygenerowanych odpowiedzi dla **wszystkich** prób do danego limitu, bez promptów i bez
końcowego znacznika.

| Nauczyciel | Limit | E05 | Tokeny E05 | E04 | Tokeny E04 |
|---|---:|---:|---:|---:|---:|
| M0 | 1 | 725 | 95 434 | 744 | 92 816 |
| M0 | 2 | 923 | 188 733 | 921 | 185 558 |
| M0 | 3 | 1017 | 281 366 | 1022 | 279 210 |
| M0 | 4 | 1070 | 374 861 | 1064 | 373 077 |
| G1 | 1 | 1118 | 101 629 | 1121 | 96 983 |
| G1 | 2 | 1198 | 204 154 | 1208 | 194 637 |
| G1 | 3 | 1225 | 306 323 | 1235 | 292 614 |
| G1 | 4 | 1240 | 407 850 | 1254 | 389 802 |

Nawet pierwsze podejście G1 przewyższyło cztery M0 w każdej z sześciu pul. To obserwacja
dodatkowa. Na tej samej liczbie czterech podejść odpowiedzi G1 były łącznie dłuższe. Trzecie
i czwarte podejście G1 w E05 dodały 42 zadania do 1198. Te zadania mogą być wyjątkowo cenne
dla przyszłego ucznia. Same liczebności tego nie rozstrzygają.

## Praktyczna oszczędność bez zmiany limitu

Zamiast rezygnować z trudnych zadań, można zatrzymać generowanie po pierwszej akceptacji.
Oto rachunek dla tych samych zapisanych odpowiedzi. Każdy wiersz zachowuje wszystkie
pierwsze zaakceptowane przykłady z wariantu w tabeli wyżej.

| Wariant | Próby E05 | Tokeny E05 | Próby E04 | Tokeny E04 |
|---|---:|---:|---:|---:|
| M0 do 4 | 2699 | 202 456 | 2684 | 198 306 |
| G1 do 2 | 1573 | 121 324 | 1576 | 115 755 |
| G1 do 4 | 1821 | 141 299 | 1825 | 135 644 |

Dla G1 w E05 cztery pełne serie to 5400 odpowiedzi. Po zatrzymaniu na pierwszej akceptacji
wystarczyłoby 1821, czyli o 66,3% mniej prób i 65,4% mniej tokenów odpowiedzi, z zachowaniem
tego samego zestawu treningowego w archiwalnym przebiegu. Warto sprawdzić w realnym pomiarze
czas kolejnych serii razem z weryfikacją. Zmiana grupowania i losowania może zmienić teksty,
a wielokrotne czekanie na sędziego może kosztować więcej niż oszczędzone generowanie.

## Granice wniosku i kontrola

To analiza wtórna. Nie dolicza utworzenia G1, czasu kompilacji, treningu uczniów ani kosztów
transferu. Nie dowodzi, że kolejna generacja przyspiesza. Wymaga jedynie istniejących danych
E04 i E05. Odczytano 21 600 prób nauczycieli. Zgodność potwierdzono sumami 42 plików z R620
w katalogach `dane/e04`, `dane/e05`, `wyniki/E04` i `wyniki/E05` pod `/mnt/ssd/zakwas`.
Sumy trzech zestawów pytań E04 są w `dane/e04/sumy.txt` na R620. Pozostałe sumy
pochodzą z plików eksperymentów w repozytorium.

Odtworzenie po skopiowaniu plików w tym samym układzie do katalogu roboczego poza Git
(polecenia z katalogu RP02).

```text
python coverage.py ../../runs/rp02
python verify.py ../../runs/rp02
```

Drugi program wyznacza pierwszą akceptację w SQL i niezależnie liczy średnią po kolejnościach
z rozkładu hipergeometrycznego. Potwierdził 48 wierszy (6 pul × 2 nauczycieli × 4 limity).
Szczegóły w `runs/rp02/summary.json` poza Git.
