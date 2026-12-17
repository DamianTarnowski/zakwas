# RP11. Które poprawne rozwiązanie wybrać do treningu?

17.12.2026. Projekt Claude Code z hipotezy Gemini, szczegółowa karta i wykonanie
Codex (GPT-6). [Zlecenie](../../zlecenia/2026-12-17-codex-wybor-rozwiazan.md)
w wersji `a862eaf`. Automatyzacja badań. Zlecenie powstało przed poznaniem wyników RP10.
Kartę wykonawczą piszę po zapisaniu 59 940 werdyktów RP10 i ich sprawdzeniu.
Znam wyniki wcześniejszych badań, w tym U1 − U0 +2,61 p.p. w RP10. Nie znam wartości
miary na próbach G1 ani wyników uczniów RP11. RP10 i RP11 są ze sobą powiązane.

## Hipoteza i zmienna

Gdy jeden nauczyciel dostarcza różne sprawdzone programy dla tych samych zadań, uczeń
może uczyć się lepiej na kodzie, który jest łatwiejszy do przewidzenia przez model
wyjściowy. Oczekujemy tego zwłaszcza na szablonach zarezerwowanych. Zmienna to reguła
wyboru rozwiązania. Nie zmieniamy nauczyciela, zadań w obrębie linii, weryfikatora
ani liczby prezentacji i tokenów treningowych.

## Dane i wybór

- Używamy wyłącznie powstałych już w RP10 prób G1 na B z linii 11–20. Sprawdzić sumy
  plików i dopasowanie po (identyfikator zadania, numer próby). Każde zadanie ma cztery
  próby. Bierzemy te, które przeszły oryginalne 12 testów w izolacji. Nie generujemy
  nowych prób nauczyciela. Nie przypisujemy weryfikatorowi nieomylności.
- Dla każdej próby wycinamy kod identycznie jak w E05. Wymagamy co najmniej dwóch różnych
  ciągów znaków po wycięciu kodu. Nie normalizujemy wewnętrznych spacji ani nazw. Próg
  co najmniej 90 takich zadań na każdą linię. N, O, L mają po jednym pełnym rozwiązaniu
  na każde z dokładnie tych samych zadań. Nie wolno wybierać według testu końcowego.
- Model oceniający to bazowy M0 z procedury treningowej RP03, z tych samych wag MLX
  4-bit rozpakowanych do BF16 w PyTorch, bez adaptera i bez aktualizacji. Dla każdej
  różnej odpowiedzi liczymy sumę ujemnych logarytmów naturalnych prawdopodobieństw
  kolejnych tokenów przy znanym prawdziwym prefiksie, podzieloną przez ich liczbę.
  Wliczamy blok kodu i token końca, pomijamy polecenie i dopełnienie. Ten sam tokenizer
  i polecenie co w treningu. Logity przy liczeniu straty w FP32. Porównujemy średnie
  NLL bez zaokrąglenia. Perpleksja jest funkcją rosnącą NLL, daje ten sam ranking.
- N bierze minimum miary, O maksimum. Przy remisie wybieramy niższy numer próby.
  L losuje równomiernie spośród przyjętych prób, także jeżeli część z nich dała taki
  sam kod. Generator `random.Random(numer_linii)`, zadania w rosnącej kolejności ID,
  kandydaci w kolejności numerów prób. W obrębie zadania kopie identycznego kodu
  dostają tę samą, raz obliczoną miarę. Zapisać wyniki oraz wybrane numery prób.
  Podać udział tych samych kodów N i L, statystyki NLL i długości oraz korelację
  Pearsona między średnim NLL i liczbą tokenów wśród różnych kandydatów na zadanie,
  dodatkowo na wszystkich przyjętych próbach w tej grupie.

## Trening i sprawdzian

- Świeży start od M0, LoRA jak w RP10 (ranga 8, skala 20, bez dropout, wszystkie siedem
  projekcji w 28 warstwach). Adam 1e-5, wsad 8, 120 kroków, strata na odpowiedzi z końcem.
  W każdej linii trzy treningi na wariant, ziarna 100 × numer linii + 1, + 2, + 3.
  Sprawdzić zgodność początkowych parametrów LoRA w trójce.
- Wspólny cel dla trzech ramion. 960 prezentacji, średnia długości promptu w trzech
  zbiorach razy 960, oddzielnie analogicznie dla odpowiedzi, zaokrąglenie do najbliższego
  całkowitego tokenu. Metoda RP10 przez całkowite krotności pełnych przykładów, każdy
  przynajmniej raz. Dopuszczamy poszerzenie granicy powtórzeń przy zachowaniu dokładnego
  celu. Wspólne dopełnienie paczek w każdym kroku. Raportować krotności i skutek
  wyrównania, bo ta operacja zmienia częstość części przykładów. Każdorazowa kontrola
  skrótów zadań i zarezerwowanych szablonów przed treningiem.
- Ten sam zamrożony test RP10, 360 znanych i 180 zarezerwowanych. Greedy, 320 tokenów,
  llama.cpp b13385 CUDA, 64 sloty jak w RP10. Ocena na R620 tym samym skryptem E05,
  w odizolowanych procesach, do ośmiu wątków z niskim priorytetem. Wszystkie skróty
  promptów mają być zgodne z M0 w RP10. Warianty odniesienia to M0, U1 i W z RP10.
  U1 i W miały inne zestawy danych, więc to tylko punkty odniesienia.

## Rozstrzygnięcie

Jednostka to linia. Najpierw średnia trzech powtórzeń w linii, następnie różnice
sparowanych wariantów. Wynik ogólny to 2/3 skuteczności na znanych i 1/3 na nowych.
Średnia po liniach i odchylenie próbki, dwustronny 95% przedział t Studenta dla
średniej po liniach z n−1 stopniami swobody. Obliczenia bez wcześniejszego zaokrąglania.

1. Główne N − O na całości. Przewaga przy średniej co najmniej 3 p.p., większej
   niż odchylenie i całym przedziale powyżej zera. Symetrycznie dla przewagi O.
   Jeśli nie ma przewagi, a cały przedział mieści się ściśle między −3 a +3,
   „efekt co najmniej 3 punktów wykluczony w tym układzie”. W pozostałych przypadkach
   „nie rozstrzygnięto”. Jeżeli dolny koniec jest dodatni i średnia poniżej 3,
   dopisujemy „mały dodatni efekt, poniżej progu”.
2. Drugorzędne z tym samym kryterium N − O na zarezerwowanych, N − O na znanych,
   N − L na całości. Bez wyboru porównania po wyniku.
3. Opisowo liczebności, długości, NLL, tokeny, ostatnia strata treningowa i zgodność
   kodu. Ostatnią stratę podaję dla kroku 120 i jako średnią ostatnich 12 kroków.
   Różnice między N i O mogą współwystępować z różnicami długości i stylem.
   Porównanie nie izoluje źródła przewagi G1 lub U0 ani przejścia między pokoleniami.

## Czas i wyniki

Cel to dziesięć pełnych linii, po kolei od 11 do 20. Nie więcej niż 90 treningów.
Zgodnie ze zleceniem w razie ograniczeń technicznych lub czasu tylko pełny prefiks,
co najmniej sześć linii. Zamykamy listę przed otwarciem ocen uczniów. Granicą jest
wcześniejszy z warunków czasu i salda. Bez doładowań, jedna ta sama 5090 Community.
Damian wskazał koniec pracy o 09:00 w Polsce. Zostawiamy czas na odebranie archiwów
i zamknięcie poda. Na R620 zostają zbiory i wyniki pod `dane/rp11` i `wyniki/RP11`
z `werdykty.csv`, odpowiedziami, ocenami oraz sumami jak dla RP10. Ukryte testy
pozostają na R620. Raport i dziennik na gałęzi wykonawcy. Bez zmian na main.

## Wynik

10 pełnych linii. N − O +0,55 p.p., przedział 95% od −1,46 do +2,56 p.p.
N − L −0,23 p.p. W obu porównaniach na całości efekt co najmniej 3 punktów
wykluczony w tym układzie. Na obu częściach N − O nierozstrzygnięte.
[Raport](wyniki.md) · [Sumy](sumy.txt).
