# RP08. Czy sędzia rozpoznaje prawidłowe kolekcje?

17.12.2026, Codex (GPT-6), automatyzacja badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Kontrola po poznaniu wyniku głównej grupy RP01-X (U1 − U0 −0,21 p.p.), RP01-N (+2,32)
i powtórki (+1,27). Nie znam wyniku po zmianie porównywania kolekcji. Pozostałe oceny
są w toku lub nie powstały. Karty RP01, RP01b, RP06 i RP07 zachowują własne wyniki.

## Odkryty problem

W publicznym C# MultiPL-E instrukcje sprawdzają w szeregu zadań, czy zwrócona lista lub
słownik jest równa osobno utworzonej kolekcji przez wywołanie metody Equals. Dla zwykłych
list i słowników .NET porównuje w tym miejscu tożsamość obiektów. Identyczna zawartość
w dwóch egzemplarzach nie wystarcza. Przed zmianą sędziego stwierdzono, że w HumanEval
dotyczy to 45 z 158 zadań (246 asercji). W MBPP 95 z 386 (290 asercji), w tym krotki
z kolekcjami. Co najmniej jedna wydrukowana sygnatura MBPP nie jest poprawnym C#.

## Hipoteza i jedyna zmiana

Poprawienie porównania pozwoli zaliczyć programy wcześniej niesłusznie odrzucone.
Zmieniam wyłącznie warunek porównania wartości dla metod zwracających listę, słownik
lub krotkę zawierającą kolekcję. Nie zmieniam odpowiedzi, sygnatur, danych wejścia,
wartości oczekiwanych, liczby sprawdzeń ani limitów. Kolejność elementów listy ma
znaczenie, kolejność par klucz–wartość w słowniku nie ma. Zejście rekurencyjne przez
listy, wartości słowników i składniki krotek. Pozostałe elementy porównywane dokładnie,
bez tolerancji, zmiany wielkości liter, sortowania czy niejawnej konwersji liczb.
Dla wszystkich pozostałych zadań zachowuję pierwotne werdykty.

## Walidacja i kryterium

- Osobna próba programowa sędziego w tej samej izolacji. Sprawdzić oryginalną i poprawioną
  regułę na naprawdę zwróconych kolekcjach równych oraz zmienionych, w tym zagnieżdżonych.
  Sprawdzić liczbę zmienionych asercji. Przetestować kompilację poprawionej wersji
  wszystkich zmienionych sygnatur z testami. Zadania niekompilowalne z oficjalną
  sygnaturą i testami wypisać osobno. Bez samodzielnego wymyślania brakujących typów.
- Przeliczyć wszystkie odpowiedzi na dotkniętych zadaniach z RP01-X, RP01-N i RP01b,
  a w granicach czasu także RP06 i RP07. Wolno współdzielić wyniki dla identycznych
  bajtowo tekstów tego samego zadania i nazwy w ramach tej samej reguły. Oddzielny
  zbiór werdyktów, bez nadpisywania pierwotnych. Weryfikacja programowa na R620.
  Bez generowania nowych odpowiedzi i bez uruchamiania GPU do ponownej oceny.
- Błąd praktyczny uznaję za wykazany, jeżeli kontrola techniczna potwierdzi odrzucanie
  równych kolekcji, poprawiona metoda przejdzie wejścia dodatnie i ujemne, a co najmniej
  jedna gotowa odpowiedź zmieni się z niezaliczonej na zaliczoną. Każde przejście
  odwrotne wymaga osobnego sprawdzenia. Oceny z kodami błędów środowiska rozpatrujemy
  oddzielnie. Interpretacja modelowa jest wtórna, już po obejrzeniu pierwotnego wyniku.
- Podaję wyniki obu reguł i różnice U1 − U0, zmiany w wariantach, zyski i straty. Dla
  RP01 używam niezmienionego progu, sparowania i losowania z karty. Dla RP06 w przypadku
  usterek kompilacji raportuję jedynie opis na wszystkich technicznie sprawdzalnych
  zadaniach oraz liczebność wyłączeń, te same zadania dla każdego modelu. Żadna wersja
  nie zastępuje niezależnego eksperymentu na świeżym zbiorze. Limity czasu jak w zleceniu.

## Wynik

Potwierdzono błąd praktyczny. W RP01-X, RP01-N oraz RP01b odzyskano 1186 zaliczeń
bez straty żadnego. [Kontrole i odtworzenie](wyniki.md).
