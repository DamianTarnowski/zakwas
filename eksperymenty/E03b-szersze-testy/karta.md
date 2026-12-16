# E03b — ile błędnych rozwiązań przepuszcza 12 ukrytych testów

Karta z 16.12.2026, zapisana przed przebiegiem. Po przebiegu dopisujemy tylko sekcję „Wynik”.
Projekt: Claude; pomysł z opinii Codexa z 16.12.2026 (`recenzje/2026-12-16-codex-e03-w-trakcie.md`,
uwaga 1). To pomiar jakości sędziego, bez treningu i bez Maca.

## Po co

W E03 odpowiedź jest „dobra”, gdy na 12 wejściach daje te same wyniki co rozwiązanie wzorcowe.
Dwanaście wejść może nie trafić w wąską gałąź warunku (przykład z opinii: „dla n od 5 do 7 zwróć
n + 1, inaczej n²” i żadne wejście z tego przedziału). Wtedy błędna metoda jest przyjmowana:
do danych samouczenia SW trafia zły przykład, a na teście model dostaje punkt, który mu się nie
należy. Karta E03 ma to w znanych słabościach bez liczby. Tutaj ją mierzymy.

## Co robimy

Każdą odpowiedź przyjętą przez 12 testów uruchamiamy jeszcze raz na szerszym zestawie wejść
(`zakwas/szersze.py`, od kilkudziesięciu do około 600 wejść na zadanie, wyznaczonych skrótem zadania)
i porównujemy z rozwiązaniem wzorcowym na tych samych wejściach (`sprawdz.py szerzej`). Szersze wejścia
nie wychodzą poza zakres wartości oryginalnych testów ani poza dziedzinę podaną w opisie: wypełniają
luki w środku. Odpowiedź jest **błędnie przyjęta**, gdy na którymkolwiek z nich daje inny wynik,
rzuca wyjątek, przekracza czas albo zabija proces.

Dwie części, obie na zapisanych odpowiedziach E03:

1. **Próby M0 na pulach** (trzy ziarna, po 1800 prób): odsetek błędnie przyjętych wśród wszystkich
   przyjętych prób oraz wśród przykładów, które trafiły do danych SW (pierwsza przyjęta próba zadania).
2. **Odpowiedzi na teście** (M0 i uczniowie E03, gdy będą): odsetek błędnie przyjętych w każdym
   wariancie i wynik każdego wariantu przy ostrzejszym sędzim.

## Co uznamy za wynik

To pomiar opisowy; rozstrzygnięć E03 nie zmienia, bo jego karta jest zamrożona. Z góry ustalamy tylko,
jak go odczytamy:

- Poniżej 2% błędnie przyjętych wśród przykładów SW: 12 testów wystarcza na potrzeby projektu.
- Od 2% do 10%: następna karta z samouczeniem dostaje więcej wejść testowych, a wynik E03 podajemy
  dodatkowo przy ostrzejszym sędzim.
- Powyżej 10%: dane SW są wyraźnie zanieczyszczone i wynik E03 o samouczeniu czytamy z tym
  zastrzeżeniem; ostrzejszy sędzia jest warunkiem następnej karty.

Dla testu podajemy obok siebie różnice SW − M0, SW − BW i UG − M0 przy sędzim z karty i przy
ostrzejszym. Jeśli znak albo rozstrzygnięcie któregoś pytania E03 zmienia się przy ostrzejszym sędzim,
piszemy to wprost w wyniku E03 i w `WNIOSKI.md`.

## Budżet

R620, kilka minut. Mac: 0. Chmura: 0 zł.

## Znane słabości

- Szersze wejścia też nie dowodzą poprawności. Wynik to dolne oszacowanie liczby błędnie przyjętych.
- Wejścia napisał ten sam autor co zadania, więc mogą mieć te same ślepe miejsca.
- Na szerszych wejściach limit czasu to 60 sekund na odpowiedź. Rozwiązanie poprawne, ale powolne,
  policzy się jako błędnie przyjęte; liczbę takich przypadków podajemy osobno.
- Mierzymy tylko odpowiedzi przyjęte. Odpowiedzi odrzuconych niesłusznie (wzorzec inny niż rozsądne
  odczytanie opisu) ta karta nie wykrywa.

## Wynik

Dopisane 16.12.2026. Kod: commit `cdafb9d` (`zakwas/szersze.py`, `sprawdz.py szerzej`); zestawienie
liczy `zestawienie.py` z tego katalogu, napisany po części 1 (`wyniki/E03b/zestawienie.json`). Pliki:
R620 `/mnt/ssd/zakwas/wyniki/E03b`, sumy w `sumy.txt`. Czas: R620, kilka minut łącznie.

**Odczyt według progów karty: 12 testów wystarcza na potrzeby projektu.** Wśród przykładów SW błędnie
przyjętych jest 1,4%, 0,8% i 1,1% (próg 2%).

Część 1, próby M0 na pulach (29–600 wejść na zadanie zamiast 12):

| Ziarno | Przyjęte próby | Błędnie przyjęte | Przykłady SW | Błędnie przyjęte wśród przykładów SW |
|---|---:|---:|---:|---:|
| 1 | 982 | 8 (0,8%) | 354 | 5 (1,4%) |
| 2 | 991 | 11 (1,1%) | 362 | 3 (0,8%) |
| 3 | 971 | 6 (0,6%) | 357 | 4 (1,1%) |

Część 2, odpowiedzi na teście (540 zadań):

| Wariant | Wynik według karty | Przy ostrzejszym sędzim | Błędnie przyjęte | Na szablonach znanych | Na zarezerwowanych |
|---|---:|---:|---:|---:|---:|
| M0 | 63,1% | 62,6% | 3 z 341 | 1 z 244 | 2 z 97 |
| SW, ziarno 1 | 79,3% | 78,9% | 2 z 428 | 0 z 314 | 2 z 114 |
| SW, ziarno 2 | 79,1% | 78,1% | 5 z 427 | 1 z 317 | 4 z 110 |
| SW, ziarno 3 | 78,7% | 78,0% | 4 z 425 | 0 z 297 | 4 z 128 |
| BW, ziarno 1 | 65,9% | 65,7% | 1 z 356 | 0 z 254 | 1 z 102 |
| BW, ziarno 2 | 53,1% | 52,8% | 2 z 287 | 1 z 203 | 1 z 84 |
| BW, ziarno 3 | 59,6% | 59,4% | 1 z 322 | 0 z 227 | 1 z 95 |
| UG, ziarno 1 | 79,8% | 77,4% | 13 z 431 | 0 z 354 | 13 z 77 |
| UG, ziarno 2 | 81,9% | 79,4% | 13 z 442 | 0 z 351 | 13 z 91 |
| UG, ziarno 3 | 82,8% | 81,3% | 8 z 447 | 0 z 342 | 8 z 105 |

Różnice z kryterium E03 przy obu sędziach (średnia z trzech ziaren, w nawiasie szablony zarezerwowane):

| Porównanie | Sędzia z karty | Ostrzejszy sędzia | Rozstrzygnięcie |
|---|---|---|---|
| SW − M0 | +15,9 (+11,3) | +15,7 (+10,6) | bez zmian: efekt z przeniesieniem |
| SW − BW | +19,4 (+13,1) | +19,0 (+11,9) | bez zmian: efekt |
| UG − M0 | +18,3 (−3,3) | +16,8 (−8,5) | bez zmian: efekt bez przeniesienia |

Co widać poza progami:

- Wszystkie błędnie przyjęte odpowiedzi dają inny wynik niż wzorzec; żadna nie odpadła na czasie ani
  na wyjątku, więc zastrzeżenie o powolnych, ale poprawnych rozwiązaniach nie miało zastosowania.
- Uczeń na rozwiązaniach wzorcowych ma na szablonach zarezerwowanych 8–17% odpowiedzi przyjętych
  błędnie (13 z 77, 13 z 91, 8 z 105), a na znanych żadnej. Obejrzane przykłady to prawdziwe błędy
  (zero jako wartownik „nie znaleziono”, dzielnik będący pierwiastkiem liczony dwa razy), które
  12 wejść akurat ominęło. Sędzia z karty zawyża więc wynik UG na nowych szablonach o 4–7 punktów,
  a wyniku SW o 1–2 punkty.
- Na szablonach znanych 12 testów myli się w 3 odpowiedziach na 2903 przyjęte.

Odstępstwo: skrypt `zestawienie.py` powstał po części 1 i po ziarnie 2 E03, żeby różnice przy
ostrzejszym sędzim liczył ten sam kod co kryterium E03 (`zakwas/porownanie.py`). Progi odczytu
i sposób liczenia błędnie przyjętych są z karty. Liczby dla przykładów SW (5, 3 i 4) były najpierw
policzone jednorazowo; po uwadze Codexa (`recenzje/2026-12-16-codex-wynik-e03.md`) liczy je ten skrypt
i wychodzą te same.
