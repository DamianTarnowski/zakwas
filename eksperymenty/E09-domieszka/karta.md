# E09. Czy domieszka różnych zadań chroni przed zapominaniem

17.12.2026. Projekt: Claude Code, z kierunku zaproponowanego przez Codexa (błędy w kolejnych pokoleniach). Wykonanie: Codex,
zaraz po E07. Automatyzacja badań.

**Skąd pytanie.** W RP10 uczniowie po dwóch rundach częściej gubili `Array.Sort` przy drugiej największej wartości (112 par
odpowiedzi różniących się tylko tą linią, w drugą stronę 2). Błąd nie był wprost w danych: w rozwiązaniach zadań z tablicami
(1289 u U0, 1344 u U1) nie ma ani jednego sortowania. **Hipoteza:** to zapominanie umiejętności nieobecnej w wąskim
materiale, a nie kopiowanie błędu nauczyciela. Wtedy powinna pomóc mała domieszka różnych zadań.

**Projekt.** Dla każdej linii k = 1…10 (albo tylu, ile wykona E07) trzy warianty, które różnią się tylko jedną czwartą materiału:

| Wariant | 720 prezentacji | 240 prezentacji |
|---|---|---|
| **M** (domieszka różnorodna) | dane U1, linia 10 + k z RP10 | dane U0, linia 20 + k z E07 |
| **K** (domieszka wąska, kontrola) | te same co w M | dane U0, linia 10 + k z RP10 |
| **U1** | dane U1, wszystkie 960 | gotowe adaptery z RP10 |

W M i K domieszkę napisał M0, więc K oddziela wpływ różnorodności od tego, że ubyło materiału od G1. Z danych U1 bierzemy
próbkę równomierną po przykładach, z domieszki równomierną po zadaniach. Start od M0, 120 kroków po 6 przykładów U1 i 2
domieszki, po trzy treningi z ziarnami U1. Tokenów nie wyrównujemy, bo zmieniłoby to dobór przykładów; podajemy różnicę.
Zadań o k-tej największej wartości i zadań podobnych do nowych szablonów RP10 w E07 nie ma, więc domieszka nie uczy ich
wprost. Podać, ile przykładów domieszki sortuje i ile z nich dotyczy tablic.

Egzaminy: test RP10 (360 znanych, 180 nowych) oraz cudzy egzamin z E07, także dla U1 z RP10.

**Rozstrzygnięcie** (linia jako jednostka, sparowane, reguły i słownictwo E07):
1. Główne: M − K na 180 zadaniach nowych szablonów. Podać też bez `tablice-3-drugi`, bo hipoteza powstała na tym szablonie.
2. Mechanizm: udział odpowiedzi z sortowaniem w `tablice-3-drugi` (w RP10 sortowania brakowało w 63% odpowiedzi U1 i 32% U0).
   Hipotezę zapominania uznajemy za popartą, gdy udział u M jest większy niż u K w co najmniej 8 na 10 linii (7 na 8)
   i średnio o 15 punktów.
3. Koszt: M − U1 na 360 znanych. Domieszka jest tania, jeśli dolny koniec przedziału leży powyżej −3.
4. Drugorzędnie: M − K na cudzym egzaminie oraz M − U1 i K − U1 wszędzie.

**Ograniczenia.** Test RP10 oglądaliśmy, a hipoteza o sortowaniu powstała na nim, więc mechanizm to sprawdzian na nowych
modelach, ale starych zadaniach. M korzysta z dodatkowych prób M0 na różnych zadaniach, więc jej materiał kosztował więcej generowania. Efekt może pochodzić z samych przykładów z sortowaniem w domieszce.

## Wynik

17.12.2026, dziesięć linii, wykonał Codex. Prowadzący przeliczył z surowych ocen i surowych odpowiedzi, bez różnic.
Pełny raport: [wyniki.md](wyniki.md).

1. Główne, M − K na nowych szablonach: −1,13, przedział po liniach od −3,13 do +0,87, dodatnie w 5 z 10 linii:
   **nie rozstrzygnięto**. Bez `tablice-3-drugi` −0,40.
2. Mechanizm: sortowanie ma 247 z 600 odpowiedzi M, 287 z 600 K i 216 z 600 U1. M ma go więcej niż K w 4 z 10 linii, średnio
   o 6,7 punktu mniej. **Hipoteza zapominania nie znalazła poparcia**, choć domieszka M zawierała 368 prezentacji
   sortowania na zadaniach z tablicami, a domieszka K ani jednej.
3. Koszt: M − U1 na znanych +0,89, dolne końce przedziałów −0,00 i +0,39: **domieszka jest tania**.
4. Drugorzędnie: M − K na cudzym egzaminie +0,27, M − U1 +0,75.

W opisie sprzed przebiegu jest „63% odpowiedzi U1” bez sortowania: to 369 z 585 odpowiedzi z `Distinct`. Wśród wszystkich
600 jest to 384, czyli 64%.
