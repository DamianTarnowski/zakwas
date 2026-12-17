# Kontrola wyników E07, E09 i E08

Karty i [zlecenie prowadzącego](../../zlecenia/2026-12-17-codex-roznorodne-zadania.md)
określają kolejność, budżet i rozstrzygnięcia. Do ponownego zliczenia ocen nie trzeba
uruchamiać modeli. Poniżej opisano format plików. Faktycznie ukończone etapy i odstępstwa
podaje dziennik w zleceniu.

## Jak odtworzyć wynik bez GPU

Katalogiem głównym na R620 jest `/mnt/ssd/zakwas`. Po wystawieniu wyników w każdym
z katalogów `wyniki/E07`, `wyniki/E09`, `wyniki/E08` oraz `dane/e07` znajduje się
`sumy.txt` ze ścieżkami względem danego katalogu. Zacznij od `sha256sum --quiet -c sumy.txt`
w danym katalogu. W katalogu danych nie przenoś ukrytych wejść ani testów na inne maszyny.

1. W `werdykty.csv` jeden wiersz odpowiada jednej odpowiedzi egzaminacyjnej.
   Klucz tworzą `linia, wariant, powtorzenie, egzamin, id`. Zaliczenia to 0 i 1.
   Kategoria zaliczona to `pass` w HE i MBPP lub `dobrze` w pozostałych.
   Plik nie zawiera prób nauczycieli ani wzorców.
2. `HE` oznacza 158 zadań HumanEval C#, `MBPP` to 360 zadań po wykluczeniach
   z RP06. Na cudzym egzaminie mianownik to 518. Wyniki obu części należy zsumować
   przed dzieleniem. `R` zawiera 500 nowych zadań. `known` i `new` to 360 oraz 180
   zadań RP10. Nazwy szablonów są w `templates.json`. Grupy i podobieństwa w E07
   zawiera `groups.json`.
3. Wspólny M0 ma linię 0 i powtórzenie 0. G1 i W mają powtórzenie 0. U0, U1 i D
   mają powtórzenia od 1 do 3. Zestawy wąskie `U0-w` i `D-w` z RP10 mają linie
   11–20. Linie ze zbioru różnorodnego zaczynają się od 21. Te dwie serie nie są
   sparowane. W E09 numer linii jest numerem z RP10, warianty M, K i U1 są sparowane.
   W E08 X4 ma numer powtórzenia 4 zgodnie z końcówką ziarna, X8 ma linię 0
   i trzy ziarna od 1 do 3.
4. Najpierw uśrednij powtórzenia w każdej linii. W porównaniu sparowanym odejmij
   wyniki w ramach linii, potem policz średnią i odchylenie próbki różnic. W E07
   przy porównaniu źródeł materiału użyj przedziału Welcha dla dwóch zbiorów średnich
   po liniach. Przedział po pytaniach losuje 10 000 razy cały egzamin z powtórzeniami
   i zachowuje wszystkie modele dla wylosowanych pytań. Porządek id jest leksykograficzny.
5. Pliki `stages.json` zawierają czas, liczbę odpowiedzi, tokeny i sumy kontrolne.
   W `material.json` są opisy materiału E07 lub rzeczywiście wylosowane krotności
   i sortowania E09. Do sprawdzenia hipotezy o sortowaniu służy `sorting.json`,
   z kluczem jak CSV i flagą użycia sortowania w ostatniej kolumnie.

## Odtworzenie tabeli z surowych danych

W podkatalogu danej partii `answers.json.gz` zawiera `job`, `answers` i `stats`.
Dla każdego rekordu w `answers` weryfikujemy złączenie po `arm, rep, part, id, proba`.
Oceny są w `ext.jsonl` i `int.jsonl` odpowiednio dla publicznych i pozostałych
pytań. Werdykty oblicza wyłącznie izolowany sędzia. Pytania zewnętrzne z odpowiedzią
będącą kolekcją korzystają z poprawki w RP08. Nie ma podmiany nazwy metody
ani usuwania klasy z odpowiedzi. Odpowiedzi o identycznym tekście na to samo pytanie
mogą współdzielić ocenę w ramach jednego typu weryfikacji.

| Katalog na R620 pod `wyniki` | Zawartość |
|---|---|
| `E07/gateN`, `E07/redoN` | Pierwsze i wymagane drugie próby 14B, N od 1 do 10 |
| `E07/levelN` | Pomiar trudności na 200 zadaniach |
| `E07/baseL`, `E07/mentorL` | M0 na A i B, następnie G1 na B |
| `E07/LL` (np. `E07/L21`) | Pliki wybranych przykładów G1, U0, U1, D i W |
| `E07/zero0`, `E07/testL` | Nowy pomiar bazowy i egzaminy nowych uczniów |
| `E07/oldL`, `E07/wideL` | Publiczny egzamin RP10 U0, D i U1 oraz test R dla U0 i D |
| `E09/mixL` | Uczniowie z dwiema domieszkami, pliki do nauki w `E09/L11` itd. |
| `E08/fourL`, `E08/eight0` | Nowi uczniowie większych dawek, liczby zadań i kroków w `dose.json` |

Litera L w nazwach partii oznacza numer linii. W E07 M0 na zadaniach RP10 pochodzi
z `wyniki/RP10/L11`, podobnie w E09 U1 na zadaniach RP10 pochodzi z właściwej linii
w `wyniki/RP10`. Wyniki U1 na egzaminie zewnętrznym w E09 pochodzą z `E07/oldL`.
E08 używa tych samych ocen M0, U0 i D co E07. Uwzględnij to przy liczeniu liczby
wygenerowanych odpowiedzi lub czasu obliczeń.

Każda nowa partia treningowa ma archiwum `adapters.tar` i `training.json`.
Harmonogram w archiwum zawiera numery przykładów w każdym kroku. W E09 numery
rdzenia wskazują zadania U1 z RP10. Kolejne numery indeksują podzbiór domieszki
w kolejności z listy `selected`. Odtworzenie liczby prezentacji po dopasowaniu
budżetu RP10 opisuje [skrypt kontrolny](../E09-domieszka/tlo.py).

## Praca sterownika

Pliki sterujące wykonawcy leżą w jego własnym drzewie pod `runs/e07`, poza Git.
`package_day.py` buduje osobne paczki programu sędziego i programu GPU. Pliki
do treningu zawierają id, opis, sygnaturę, skrót i wybraną odpowiedź. Przed
każdym treningiem sprawdzany jest skrót z treści względem listy zablokowanych
zadań. Stare adaptery weryfikujemy z manifestem RP10. Pętla uczenia, obliczanie
straty tylko dla odpowiedzi oraz aktualizacja LoRA pochodzą z RP03. Dobór
krotności i wspólne wypełnienie dla U0 i U1 pochodzą z RP10.

Sterownik nie wynajmuje sprzętu i nie ma dostępu do konta Runpod. Zleca wyłącznie
ograniczone przebiegi przez SSH na zweryfikowanym podzie i na R620. Kod `driver_day.py`
definiuje etapy. Po pierwszej linii `forecast_day.py` czyta wyłącznie zegary. Wybór
liczby linii zapisujemy w zleceniu i w `wyniki/E07/target.txt`.
`archive_day.py` sprawdza każdą macierz, ziarna, plany treningu oraz sumy przy
odbiorze. Na R620 `deliver_day.py` składa wyniki z surowych ocen po ukończeniu prac.
Do przeliczenia po stronie wykonawcy służy `analysis_day.py`. Dane testów, plany,
działające kopie robocze i archiwa modeli pozostają poza repozytorium.
