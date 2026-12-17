# RP08. Błąd w automatycznym sprawdzaniu list i słowników C#

**1186 wcześniej odrzuconych odpowiedzi przeszło wszystkie testy** po zmianie sposobu
porównywania kolekcji. Żadna wcześniej przyjęta odpowiedź nie odpadła. To suma dla
oryginalnych nazw, zmienionych nazw i powtórki, obejmująca wiele modeli. Nie oznacza
1186 różnych zadań.

## Co się stało

Zadanie oczekuje listy z liczbami 1 i 2. Program zwraca taką listę. Asercja zbioru tworzy
drugą listę z 1 i 2 i wywołuje na pierwszej metodę Equals. Są to dwa różne obiekty,
więc dla standardowej listy wynik jest fałszywy. Tak samo działa zwykły słownik.
Metodę dziedziczą po Object, co dokumentują [List<T>](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.list-1?view=net-11.0),
[Dictionary<TKey,TValue>](https://learn.microsoft.com/en-us/dotnet/api/system.collections.generic.dictionary-2?view=net-11.0)
i [Object.Equals](https://learn.microsoft.com/en-us/dotnet/api/system.object.equals?view=net-11.0).
Potwierdziliśmy zachowanie na rzeczywistych programach w .NET 11.

W [zapisanym zbiorze HumanEval-CS](https://huggingface.co/datasets/nuprl/MultiPL-E/tree/28441b6024e71d4a1c1c0f6bf171c935cd5a43f2/humaneval-cs)
są 44 takie metody zwracające listy i jedna zwracająca słownik. To 246 z 1102 asercji.
Wszystkie dziesięć modeli grupy podstawowej oblano we wszystkich tych 45 zadaniach przy
pierwotnej ocenie. W pozostałych 113 zadaniach przed poprawką U1 miał 192 zaliczenia
na 339, U0 miał 193. Wada tłumaczenia testów nie wyjaśnia braku przewagi w tej części.

## Co zostało zmienione

Przy każdej dotkniętej asercji `structural.py` wstawia porównanie wyniku i dokładnie
tego samego oczekiwanego wyrażenia przez `CollectionChecks.cs`. Listy są porównywane
w kolejności elementów, słowniki po kluczach i wartościach, krotki składnik po składniku.
Sprawdzenie schodzi do wnętrza kolekcji. Nie ma zmiany typu, tolerancji liczb, sortowania
ani odgadywania intencji. Przy wyniku null zamiast wyjątku można uzyskać fałsz. Obie
sytuacje oznaczają niezaliczenie. Uruchomienie kolejnych testów po naprawie pierwszego
porównania może ujawnić wyjątek w kolejnej asercji.

Kontrola obejmowała 12 dodatnich i ujemnych programowych prób, w tym odwróconą kolejność,
brak wartości, zagnieżdżenie i różną kolejność par słownika. Wszystkie dały oczekiwane
decyzje przed i po zmianie. Kompilację sprawdzono dla obu wariantów nazw metod, po 45
sygnatur. Następnie ponownie oceniono wszystkie 2250 odpowiedzi na te zadania, w tym
1051 różnych zestawów zadanie–nazwa–tekst. Kod wykonano tylko w izolacji na R620.
Pozostałe 5650 werdyktów przeniesiono bez zmian.

| Zestaw | Odpowiedzi | Przed | Po | Odzyskane |
|---|---:|---:|---:|---:|
| RP01-X, 20 modeli | 3160 | 1205 | 1684 | 479 |
| RP01-N, 20 modeli | 3160 | 1197 | 1663 | 466 |
| RP01b, 10 modeli | 1580 | 598 | 839 | 241 |
| Razem | 7900 | 3000 | 4186 | 1186 |

W wariancie X uczeń nauczyciela G1 uzyskał 56,75% wobec 57,38% ucznia M0. Poprawiona
różnica −0,63 p.p. nie spełnia progu. Ocena niezależnych testów wewnętrznych Zakwasu
opiera się na porównaniu wyników programu z wzorcem, więc tego błędu tam nie ma.
[Wyniki wszystkich wariantów](../RP01-5090/wyniki.md).

## Ograniczenia i odtworzenie

To kontrola po ujawnieniu wyników. Oryginał zachowano. Błąd wykryto w asercjach
konkretnej wersji zestawów C# przy naszej metodzie wykonania. Nie rozciągamy tego na
inne języki, wersje ani rankingi. Poprawka nie dowodzi poprawności wszystkich pozostałych
tłumaczeń, kompletności testów czy zgodności każdego zadania z opisem.

Po wykonaniu RP01 umieścić na sędzim pliki z tego katalogu, `extra_data.py` z RP07
i `exam_data.py` z RP01. Rejestrować kody poleceń, jak w [procedurze RP01](../RP01-5090/odtworzenie.md).
Uruchomić `structural_judge.py probes` (sprobe), `structural_judge.py he` (scheck)
i `structural_judge.py rp01`. Sprawdzić sumy przed każdym etapem. Po pobraniu
`evidence/replay-rp01.jsonl` polecenie `recalculate.py rp01` przyjmuje oryginalny katalog
ocen, plik ponownych ocen i nowy katalog docelowy. Powtórzyć `exams.py` z tym katalogiem
i inną ścieżką wyjściową. Dane kontrolne w `runs/rp01/value-scores/replay-summary.json`.

## Uzupełnienie o MBPP

W [RP06](../RP06-mbpp-csharp/wyniki.md) reguła dotyczyła 95 z 386 zadań.
14 z nich nie przechodziło już próby kompilacji oficjalnej sygnatury z asercjami.
Na 81 sprawdzalnych zadaniach zmieniono warunek dla 1620 odpowiedzi,
w tym 713 różnych par zadanie–kod. Przybyło 935 zaliczeń, ubyło 0.
Ponieważ cały zbiór nie był sprawdzalny, wnioski o modelach są opisowe.

## Uzupełnienie o RP07 i sprawdzenie awarii

Dla wszystkich uczniów po wyrównaniu tokenów ponowiono ocenę 1755 odpowiedzi RP03
i 2160 odpowiedzi RP05 na 45 zadaniach z kolekcjami. Odzyskano odpowiednio 1014
i 1251 zaliczeń. Żadna odpowiedź pierwotnie przyjęta nie została odrzucona.
[Wyniki RP07](../RP07-przeniesienie/wyniki.md).

Na koniec `verify_exits.py` powtórzył nietypowe zakończenia programów z publicznych
egzaminów na oryginalnym, osobnym kompilatorze. W RP01, RP06 i grupie RP03 to
65 odrębnych przypadków i 85 odwołań do ocen. W grupie RP05 kolejne 8 i 13.
W każdym przypadku zachowała się kategoria. 71 odwołań dotyczyło przekroczenia
czasu, a 27 przerwania działania programu. Wyniki w `runs/rp01/abnormal-exits.jsonl`
i `runs/rp05/abnormal-exits.jsonl`. Te same odpowiedzi mogą występować w obu
regułach oceny. Liczby odwołań nie są liczbami niezależnych zadań.
