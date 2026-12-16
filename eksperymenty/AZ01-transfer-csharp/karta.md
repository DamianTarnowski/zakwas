# AZ01. Czy przewaga z E05 wychodzi poza generator Zakwasu?

Kartę zapisał Codex (GPT-6) 16.12.2026 przed pierwszym przebiegiem. To automatyzacja badań.
Zgoda Damiana na osobną gałąź i jednorazowe użycie Azure jest w [zleceniu](../../zlecenia/2026-12-16-codex-azure-sprawdzian.md).
Znam wyniki E03–E05, pierwsze powtórzenie E06 dla puli 4 i format publicznych zadań. Nie znam
odpowiedzi badanych modeli na te zadania. Nie stroimy ani nie wybieramy adapterów na tym teście.

## Hipoteza i zmienna

Uczniowie U1 z E05 lepiej niż U0 rozwiązują zewnętrzne zadania C# po jednej próbie. Zmienna to
źródło sprawdzonych przykładów podczas treningu na puli B. E05 szkolił obie grupy od tej samej
bazy (Qwen2.5-Coder-1.5B-Instruct, 4 bity). U1 dostał dane od G1, U0 od modelu wyjściowego.
Badamy przeniesienie wyniku gotowych modeli. Z E05 dziedziczymy różne liczby przykładów i o
4,3–6,9% więcej tokenów odpowiedzi dla U1. Nie rozstrzygamy równości kosztów treningu.

## Test i ocena

- Publiczny [MultiPL-E, HumanEval C#](https://huggingface.co/datasets/nuprl/MultiPL-E/tree/28441b6024e71d4a1c1c0f6bf171c935cd5a43f2/humaneval-cs),
  wszystkie 158 różnych identyfikatorów. SHA-256 pliku parquet
  `cfbfb0bf7d899a3f01f7a130274abf85c46cad678305a98143310abaf2759c54`.
  Zbiór powstał niezależnie od Zakwasu i zastępuje losowanie z nowego ziarna. Zadania mogły być
  znane modelowi przed dostrojeniem. Nie jest to oficjalne odtworzenie tabeli producenta.
- Wspólny format z E05. Z pola prompt bierzemy sygnaturę o oryginalnej nazwie i komentarz zadania
  z publicznymi przykładami, podajemy dostępne przestrzenie nazw. Model ma zwrócić samą metodę
  w bloku C#. Pole tests pozostaje poza wejściem modelu. Każdy dostaje dokładnie jedną odpowiedź
  na zadanie, wybór zachłanny (temperatura 0), limit 320 tokenów, ten sam szablon rozmowy.
- Program bierze pierwszy blok kodu albo cały tekst, usuwa otaczające białe znaki, przenosi
  ewentualne dyrektywy using i wstawia treść do klasy Problem ze zbioru. Kompilacja w .NET 11,
  wszystkie oryginalne sprawdzenia muszą się wykonać i przejść. Zamiast zależnego od kompilacji
  Debug.Assert jawny licznik i błąd po fałszu. Puste, niedozwolone, niekompilujące się odpowiedzi,
  błędne wyniki, wyjątki i przekroczenie limitu programu liczą się jako porażka. Uruchomienie
  wyłącznie w izolacji bez sieci, danych i uprawnień, limit wykonania 10 s na program. Błąd
  infrastruktury wymaga naprawy i ponownej oceny tej samej odpowiedzi. Nie usuwamy trudnych zadań.
- Wtórnie, tylko opisowo, przy błędzie kompilacji można sprawdzić, czy zmiana wyłącznie nazwy
  Solve na wymaganą usuwa porażkę. Nie podmieniamy wyniku głównego.

## Warianty i reguły

1. Obowiązkowy zestaw to M0 bez treningu, U0 i U1 ze wszystkich ziaren 4, 5, 6 oraz UG z E03
   z ziaren 1, 2, 3 na rozwiązaniach wzorcowych (kontrola, nie parujemy jej z U1).
2. Dodatkowo G1 oraz D ze wszystkich trzech ziaren E05, aby porównać pierwszą rundę i jeden
   długi trening. Jeśli pozwoli czas, także niemodyfikowany Qwen2.5-Coder-3B-Instruct 4-bit
   jako odniesienie zewnętrzne. Nie zmieniamy składu pierwszej grupy na podstawie wyników.
3. Miara to procent zadań, dla których odpowiedź zaliczyła wszystkie testy. Główny wynik U1 − U0
   ogłaszamy jako dodatni przy przewadze w każdym z trzech ziaren, średniej co najmniej 3 p.p.,
   średniej większej od odchylenia standardowego próbki trzech różnic i dodatniej dolnej granicy
   95% przedziału z 10 000 sparowanych losowań zadań ze zwracaniem (ziarno 20261216).
   Ujemny wynik według tej samej reguły dla U0 − U1. Inaczej brak rozstrzygającej przewagi.
   Bez pełnego zestawu obowiązkowego tylko podgląd. Przedział dotyczy doboru zadań, nie nowych
   treningów. Podajemy też zyski i straty w parach, rodzaje błędów oraz porównania opisowe
   U1 − M0, U0 − M0, U1 − G1 i U1 − D. Nie wybieramy zwycięzcy z pojedynczego ziarna.
4. Najpierw techniczna próba poza egzaminem. Na CPU Azure można przepakować wagi z MLX do GGUF
   i zastosować LoRA w llama.cpp. Sprawdzamy skróty, reprezentację wag, skalę i działanie adaptera.
   Ten sam silnik i warunki dla wszystkich wariantów. Wyniki na innym sprzęcie mogą się różnić
   od MLX na Macu. Nie porównujemy ich wprost z procentami na teście E05.

## Koszt i przerwanie

Polska Centralna, Linux, CPU do 8 vCPU, bez treningu. Cel ok. 10 zł. Do 20 zł z rezerwą na podatki
i dodatkowe koszty, jeśli to umożliwi pełne porównanie, dodatkowe warianty lub 3B. Płatny czas
obejmuje konfigurację i sprzątanie. Dla D8as_v6 limit roboczy 7 h 15 min, krótszy w razie wyższej
stawki. Przerwanie zależy od czasu, kosztu i stanu technicznego, nie od trafności. Dozwolone
wznawianie od kompletnych odpowiedzi. Surowe dane poza Git, dziennik w zleceniu.

## Wynik

Zakończono pomiar AZ01-T. Wobec wyniku czasu i zgodnie z decyzją Damiana nie rozpoczęto
generowania odpowiedzi egzaminacyjnych na CPU. Brak rozstrzygnięcia hipotezy o transferze.
[Raport](wyniki.md) zawiera pomiar, koszt i opis zweryfikowanego zakresu.
