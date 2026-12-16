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

(dopisujemy po przebiegu)
