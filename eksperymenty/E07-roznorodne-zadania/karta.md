# E07. Różnorodne zadania zamiast 27 szablonów

17.12.2026. Projekt: Claude Code (prowadzący), za zgodą Damiana. Wykonanie: Codex na wynajętej RTX 5090
(`zlecenia/2026-12-17-codex-roznorodne-zadania.md`). Automatyzacja badań. Znam wszystkie wyniki do RP11 włącznie.
Żaden nasz model nie widział jeszcze zadań E07.

## Po co

Dotąd model uczył się na 27 szablonach i na cudzych egzaminach zyskiwał niewiele (punkt 24 wniosków). Nie wiadomo, czy to
granica samouczenia, czy skutek wąskiego materiału. W rozwiązaniach U0 i U1 z RP10 dla zadań z tablicami (1289 i 1344) nie
ma ani jednego sortowania, a właśnie o sortowaniu ci uczniowie zapominali.

## Pytania i hipotezy

1. **Materiał.** Czy przy tej samej liczbie zadań, prób i kroków różnorodne zadania dają więcej na cudzych egzaminach niż
   szablony? Spodziewam się, że tak, o 3–6 punktów.
2. **Nauczyciel (pytanie projektu).** Czy uczeń ulepszonego nauczyciela G1 jest lepszy od ucznia modelu wyjściowego, gdy
   zadania są różnorodne? Spodziewam się efektu dodatniego, ale mniejszego niż 3 punkty.
3. **Dwie rundy czy jedna długa.** U1 wobec D. Spodziewam się remisu.

W pytaniu 1 zmieniamy źródło zadań, w 2 nauczyciela na puli B, w 3 podział budżetu.

## Zadania

- Źródło: AceCode-87K (TIGER-Lab, licencja MIT, rewizja `13216309`): opisy i asercje napisane przez duży model i odsiane
  przez autorów zbioru. Do C# przenosi je `przygotuj.py` regułami, bez udziału modelu. Kodu z tego zbioru nie uruchamiamy.
- Odpadają zadania zależne od Pythona, z mniej niż 8 testami, nierozwiązane w zbiorze przez nikogo, powtórki oraz zadania
  podobne do HumanEval, MBPP i nowych szablonów RP10: ta sama nazwa, wspólne zdanie, ta sama treść albo co najmniej dwa
  takie same testy jak w oryginalnym egzaminie. Odpadają też zadania o k-tej największej wartości.
- Zostało **4970 kandydatów** (`/mnt/ssd/zakwas/dane/e07/kandydaci.jsonl`, SHA-256 `ba32dc6a…bfa5`, liczby w `raport.json`).
- Próba toru przed kartą, na wersji sprzed ostatniego odsiewu: Gemini 4 Neon rozwiązał 41 z 45 losowych zadań. Cztery
  porażki to niejednoznaczne opisy.
- **Bramka rozwiązywalności:** zostają zadania, które Qwen2.5-Coder-14B-Instruct (Q4_K_M) rozwiąże w C# w jednej z dwóch prób
  (pierwsza zachłanna, druga z temperaturą 0,8; limit 320 tokenów). Jego pierwsze przyjęte rozwiązanie jest wzorcem dla
  wariantu W. To destylacja i tak ją nazywamy.
- **Bramka trudności:** M0, jedna próba zachłanna na 200 losowych zadaniach po pierwszej bramce. Powyżej 80%: odpada 30%
  zadań o najwyższym polu `latwosc` (remisy rozstrzyga `id`) i pomiar powtarzamy raz na nowych 200. Stop i pytanie do
  prowadzącego, gdy wynik jest poniżej 25% albo gdy po bramkach zostaje mniej niż 2100 zadań.
- **Test R:** 500 zadań wylosowanych raz, przed pulami (ziarno 207001), zamrożony z sumą kontrolną.
- **Pule:** linie L = 21…30. Dla każdej z pozostałych zadań losujemy A i B po 450 (ziarno `L`), rozłączne w obrębie linii.
  Linie częściowo się pokrywają (w RP10 średnio 22,6%); podać zmierzone pokrycie. Gdy na A, B i test zostaje mniej niż
  2900 zadań, zmniejszyć pule do 350 we wszystkich liniach i zapisać to przed pierwszą próbą nauczyciela.

## Przebieg

Jak RP10, z tym samym silnikiem, ustawieniami, wyrównaniem tokenów U0 i U1 oraz kontrolą przecieku:

| Wariant | Dane | Kroki | Treningów na linię |
|---|---|---:|---:|
| G1 | próby M0 na A | 120 | 1 |
| U0 | próby M0 na B | 120 | 3 |
| U1 | próby G1 na B | 120 | 3 |
| D | dane G1 i U0 razem | 240 | 3 |
| W | rozwiązania modelu 14B na B | 120 | 1 |

Cztery próby nauczyciela na zadanie, temperatura 0,8; liczy się pierwsza przyjęta. Ocenia `e07_sedzia.py` (na 2340 starych
odpowiedziach RP10 wszystkie werdykty zgodne).

**Uczniowie wąscy** do pytania 1: gotowe adaptery U0 i D z RP10 (linie 11–20), bez nowego treningu.

**Egzaminy**, jedna odpowiedź zachłanna:
- cudzy egzamin: HumanEval C# (158) i MBPP C# (360 sprawdzalnych), razem 518 zadań, każde z równą wagą, od razu z porównaniem
  zawartości kolekcji (RP08). Zdają go M0, wszyscy z tabeli wyżej (także G1 i W) oraz wąscy U0 i D;
- test R (500): ci sami;
- test RP10 (540): M0 z RP10 oraz nowi U0 i U1. Opisowo.

## Rozstrzygnięcie (nie zmieniać po starcie)

Jednostką jest linia: średnia z treningów wariantu, potem różnica. „Przewaga”: średnia co najmniej 3 punkty, większa od
odchylenia między liniami i 95% przedział powyżej zera. „Efekt co najmniej 3 punktów wykluczony”: cały przedział między −3
a +3. Inaczej „nie rozstrzygnięto”; przedział powyżej zera ze średnią poniżej 3 to dodatkowo „mały dodatni efekt”. Wszystko
symetrycznie w drugą stronę. Linie zdają te same zadania, więc liczymy też drugi przedział, z losowania zadań egzaminu
(10 000 losowań, ziarno 20261217, z zachowaniem modeli). „Przewaga” i „wykluczony” wymagają zgody obu przedziałów.

1. **Główne 1:** U0 różnorodny − U0 wąski na cudzym egzaminie. Linie nie są sparowane, więc przedział Welcha, a odchylenie to
   pierwiastek z sumy kwadratów obu. Opisy w E07 są dłuższe, więc uczeń różnorodny widzi więcej tokenów. Dlatego przewagę
   przypisujemy materiałowi tylko wtedy, gdy U0 różnorodny jest też lepszy od wąskiego D, z przedziałem powyżej zera, a D
   dostał co najmniej tyle samo tokenów. W przeciwnym razie piszemy „przewaga, możliwy wpływ liczby tokenów”.
2. **Główne 2:** U1 − U0 na teście R, sparowane po liniach. Drugorzędnie to samo na cudzym egzaminie.
3. **Główne 3:** U1 − D na teście R, sparowane. Drugorzędnie na cudzym egzaminie.
   „Materiał” znaczy tu wszystko naraz: różnorodność, styl opisu i nowe typy danych. Podać pytanie 1 także osobno dla zadań
   egzaminu z samymi typami znanymi z RP10 i dla pozostałych.
4. Opisowo: każdy wariant wobec M0, HumanEval i MBPP osobno, W wobec U0, tokeny, czas, pokrycie puli przez M0 i G1, test RP10.

Liczba linii: 10, a 8, jeśli prognoza po pierwszej linii (sam czas, bez otwierania ocen) nie mieści się w budżecie razem z E09.
Minimum do rozstrzygnięcia to 6 linii. Ocen uczniów nie otwieramy przed ustaleniem liczby linii.

## Ograniczenia znane z góry

- Testy napisał duży model. Średnio jest ich więcej niż 12, ale nie gwarantują pełnej poprawności.
- MBPP i HumanEval to krótkie, typowe zadania. Mimo odsiewu w E07 mogą być ich dalecy krewni, czego szablony nie mają. Po
  wyniku podajemy pytanie 1 także osobno dla połowy egzaminu najmniej podobnej do zadań E07 (wspólne słowa opisu).
- Bramka 14B usuwa zadania trudne dla modelu z tej samej rodziny, więc wyniki dotyczą zadań rozwiązywalnych.
- Wyrównanie tokenów U0 i U1 zmienia krotność przykładów. Podać średnią długość i `latwosc` obu zestawów oraz największą
  krotność. Przy dużej różnicy długości wynik pytania 2 opisujemy z tym zastrzeżeniem.
- M0 mógł znać publiczne egzaminy. W porównaniach uczniów ten wpływ jest wspólny.

## Wynik

17.12.2026, dziesięć linii, wykonał Codex na wynajętej RTX 5090. Prowadzący przeliczył wszystkie poniższe liczby własnym
kodem z surowych ocen. Pełny raport: [wyniki.md](wyniki.md), próby nauczycieli: [proby.md](proby.md).

| Pytanie główne | Średnia | Przedział po liniach | Przedział po zadaniach | Rozstrzygnięcie |
|---|---:|---:|---:|---|
| 1. U0 różnorodny − U0 wąski, cudzy egzamin | +0,46 | −0,41; +1,32 | −0,51; +1,43 | efekt co najmniej 3 punktów wykluczony |
| 2. U1 − U0, test R | +0,46 | −0,62; +1,54 | −0,30; +1,22 | efekt co najmniej 3 punktów wykluczony |
| 3. U1 − D, test R | −0,14 | −1,10; +0,82 | −0,87; +0,59 | efekt co najmniej 3 punktów wykluczony |

Hipoteza, że różnorodne zadania dadzą na cudzym egzaminie 3–6 punktów więcej niż szablony, jest obalona w tym układzie.
Opisowo: uczniowie zyskują na HumanEval (M0 53,2%, U1 62,0%) i tracą na MBPP (M0 58,6%, U1 56,7%). Uczeń na rozwiązaniach
modelu 14B (destylacja) jest lepszy od U0 o 3,05 na teście R i o 1,69 na cudzym egzaminie.
Przedział po zadaniach w pytaniu 3 pochodzi z raportu Codexa, pozostałe z przeliczenia prowadzącego.
