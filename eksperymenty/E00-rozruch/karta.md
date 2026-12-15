# E00 — rozruch i kalibracja

Karta z 15.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

## Po co

E00 nie odpowiada na pytanie badawcze. Ma dać liczby, bez których karta E1 byłaby zgadywaniem, i sprawdzić
cały tor na prawdziwym modelu (konstytucja 3.7): zadania → odpowiedzi modelu → sędzia → trening → ocena.

## Środowisko zadań: „co wypisze program”

- Zadanie to krótki program w C#, który kończy się jednym `Console.WriteLine`. Model ma podać dokładnie
  to, co program wypisze, bez wyjaśnień.
- Programy składa generator z szablonów i ziarna losowego. Rodziny: arytmetyka całkowita, pętle, napisy,
  kolekcje i LINQ, warunki i `switch`. Każda rodzina ma trzy poziomy trudności (liczba kroków).
- Odpowiedź wzorcową daje prawdziwy kompilator: programy są kompilowane i uruchamiane na R620
  (.NET 11). To nasz własny, wygenerowany kod, więc piaskownica nie jest potrzebna. Zadanie, które rzuca
  wyjątek albo wypisuje coś niejednoznacznego (pusty napis, więcej niż jedna linia), odpada.
- Sędzia to program: porównuje odpowiedź modelu ze wzorcem po obcięciu białych znaków i ewentualnego
  bloku kodu. Żadnego modelu w roli sędziego.
- Polecenie dla modelu jest po angielsku (małe modele są w nim pewniejsze). Porównanie z polskim jest
  w konstytucji odłożone.

Zadania kalibracyjne powstają z ziaren 1000–1999. Ziarna zbioru treningowego i testowego E1 będą inne
i w E00 nie powstaje ani jedno zadanie testowe E1.

## Co mierzymy

1. **Czy tor działa** od początku do końca na prawdziwym modelu, z przesyłaniem plików Mac ↔ R620.
2. **Tempo** dla każdego kandydata: odpowiedzi na sekundę (zachłannie i z losowaniem), tokeny treningowe
   na sekundę, szczyt pamięci, czas wczytania.
3. **Trudność:** skuteczność modelu wyjściowego w podziale na rodzinę i poziom, zachłannie, na 600
   zadaniach kalibracyjnych. Dodatkowo odsetek zadań rozwiązanych choć raz w 4 losowanych próbach.
4. **Czy jest czego się uczyć:** krótki trening na odpowiedziach wzorcowych (osobne 1000 zadań
   kalibracyjnych) i ponowna ocena na tych samych 600 zadaniach.
5. **Zgodność formatu:** czy tekst, na którym model się uczy, jest znak w znak taki sam jak ten, który
   dostaje przy odpowiadaniu.

## Zmieniana rzecz

Model. Kandydaci (4 bity, MLX): `mlx-community/Qwen3.5-0.8B-4bit`,
`mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit`, `mlx-community/Qwen3.5-2B-4bit`.
Zadania, polecenie, ustawienia treningu i losowania są dla wszystkich takie same.

Jeśli żaden kandydat nie spełni kryterium, wolno w ramach E00 zmienić mieszankę poziomów trudności
i powtórzyć pomiar. Każde takie powtórzenie dostaje linię w dzienniku.

## Budżet

- Mac mini: łącznie do 3 godzin ze zdjętą `gemma4:26b`. Na ten czas wyłączamy agenta `com.ollama.warm-26b`
  (inaczej po 5 minutach wczyta gemmę z powrotem) i po przebiegu go włączamy; skrypt robi to także wtedy,
  gdy przebieg się wywróci.
- Dysk na Macu: do 8 GB w `~/zakwas` (środowisko, modele, adaptery).
- R620: `/mnt/ssd/zakwas`, kilka minut kompilacji.
- Chmura: 0 zł.
- Trening próbny: 300 kroków, 8 przykładów na krok, LoRA na wszystkich warstwach, strata liczona tylko
  na odpowiedzi.

## Kryterium wyboru do E1

Do E1 idzie kandydat, który spełnia wszystkie trzy warunki, a przy remisie mniejszy:

1. skuteczność wyjściowa na wybranej mieszance zadań między 15% a 50% (jest miejsce w obie strony);
2. po treningu próbnym na wzorcach przyrost co najmniej 15 punktów procentowych na 600 zadaniach
   kalibracyjnych (środowisko da się wyuczyć w tym budżecie);
3. pełny cykl jednego wariantu E1 (losowanie prób, trening, ocena) mieści się w 30 minutach.

Jeśli żaden kandydat ani żadna mieszanka tego nie spełni, E1 w tym kształcie nie rusza i wracamy do
projektu środowiska. To też jest wynik.

## Czego E00 nie rozstrzyga

Nie ma tu grup kontrolnych ani trzech ziaren, więc liczby z E00 nie są dowodem na nic poza wykonalnością.
Nie wolno ich cytować jako wyniku o samouczeniu.

## Wynik

(dopisujemy po przebiegach)
