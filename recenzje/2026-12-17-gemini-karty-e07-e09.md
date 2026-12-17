# Recenzja kart E07, E08, E09 przed pierwszym przebiegiem

- **Kto:** Gemini 4 Neon (`gemini-4-neon-high`) przez `agy`, bez narzędzi, na prośbę prowadzącego.
- **Kiedy:** 17.12.2026, przed wynajęciem karty i przed pierwszą próbą modelu na zadaniach E07.
- **Co oceniał:** robocze wersje trzech kart, zlecenia i `przygotuj.py` (jeszcze niezatwierdzone) oraz kartę RP10.
- **Czy znał wyniki:** tylko to, co jest w kartach.

Poniżej 10 najpoważniejszych, realnych błędów w projekcie eksperymentu, ułożonych od największego ryzyka unieważnienia wniosku lub zmarnowania budżetu.

---

### 1. Dziurawy i miejscami odwrócony filtr przecieku z HumanEval/MBPP oraz powtórek wewnętrznych
- **Miejsce:** `eksperymenty/E07-roznorodne-zadania/przygotuj.py` (`main()`, czyszczenie egzaminów i deduplikacja) oraz już wygenerowany `kandydaci.jsonl`.
- **Scenariusz szkody:**
  1. **Odwrócony efekt limitu częstości (`czestosc[f] <= 20` dla egzaminów i `<= 40` dla powtórek):** `czestosc` jest liczona na *niezdeduplikowanych* kandydatach. Popularne w AceCode-87K warianty zadań z HumanEval/MBPP (np. >20 kopii) przekraczają próg 20, więc ich 8-gramy **wypadają z czarnej listy `frazy`**, po czym jeden z wariantów przechodzi do `kandydaci.jsonl`. Analogicznie `<= 40` w deduplikacji przepuszcza częste szablony z AceCode równocześnie do testu R i pul treningowych A/B.
  2. **Niezgodna normalizacja i nieucinane przykłady w HumanEval:** `z["opis"]` jest już po `opis_csharp()` (`nazwa` → `Solve`, `List[int]` → `int[]`, `Python function` → `function`), natomiast `tekst` z `--egzaminy` nie. Co więcej, `q["text"].split(">>>")[0]` nie obcina przykładów po `Example:` / `For example:` / `Input:` (częstych w HumanEval), przez co zbiór `e = znaczace(tekst)` puchnie i warunek `len(e & t) >= 0.8 * len(e)` przepuszcza niemal dosłowne duplikaty.
  3. **Brak dopasowania par `(wejscie, wynik)` wobec egzaminów** (mimo że skrypt robi to dla powtórek wewnętrznych) — LLM-owe parafrazy zadań MBPP/HumanEval zachowujące oryginalne testy przechodzą bez blokady.
  Skutek: ukryty przeciek egzaminów zawyży wynik Pytania 1, a duplikaty między testem R i A/B zawyżą oceny E07/E08.
- **Poprawka:** Zastosować tę samą normalizację tekstu do egzaminów i kandydatów; ciąć opisy egzaminów także przed `Example:`/`For example:`/`Note:`; usunąć filtr `czestosc <= 20` z czarnej listy fraz egzaminacyjnych (zamiast tego użyć krótkiej listy stop-fraz instrukcyjnych) i dla deduplikacji wewnętrznej dołożyć porównanie po `znaczace()`; dodać filtrację kandydatów po wspólnych parach `(wejscie, wynik)` względem HumanEval/MBPP. Przebudować `kandydaci.jsonl` na R620 przed wynajęciem GPU.

---

### 2. Wymuszenie równej sumy tokenów z RP10 U1 w E09 zniszczy rozkład treningowy wariantu M
- **Miejsce:** `eksperymenty/E09-domieszka/karta.md` (Projekt).
- **Scenariusz szkody:** Wariant M zastępuje 240 z 960 prezentacji (25%) znacznie dłuższymi zadaniami z E07 (opisy 80–900 znaków vs krótkie szablony RP10), a jednocześnie wymaga „tych samych łącznych tokenów wejścia i odpowiedzi co U1 tej linii” (lub „najbliższego osiągalnego”). Ponieważ 240 prezentacji z E07 pochłonie nieproporcjonalnie dużą część budżetu tokenów U1, algorytm wyrównywania z RP03/RP10 (manipulujący krotnością przykładów przy stałym 960 prezentacjach) zostanie zmuszony do **masowego powtarzania najkrótszych, trywialnych jednolinijkowców i wypychania długich zadań** (w tym zadań tablicowych i z sortowaniem) z obu części zbioru. Dodatkowo karta nie definiuje sposobu doboru 720 prezentacji z U1 (czy zachowują balans 9 komórek RP10) ani 240 z E07. Wynik M − U1 będzie wówczas artefaktem okaleczonego rozkładu długości, a nie działania domieszki.
- **Poprawka:** Zrezygnować z wyrównywania sumy tokenów M do U1 — utrzymać równe 120 kroków (960 prezentacji) z jawnym, stratyfikowanym po komórkach RP10 próbkowaniem 720 prezentacji U1 i równomiernym losowaniem 240 prezentacji z U0-E07, a różnicę tokenów raportować. Jeśli budżet tokenów ma być równy, redukować liczbę kroków/prezentacji zamiast deformować rozkład długości przykładów.

---

### 3. Hipoteza zapominania w E09 jest splątana z trzema konfounderami i brakiem odsiewu 8 nowych szablonów RP10
- **Miejsce:** `eksperymenty/E09-domieszka/karta.md` (Projekt, Rozstrzygnięcie) i `eksperymenty/E07-roznorodne-zadania/przygotuj.py` (`DRUGI`, `--egzaminy`).
- **Scenariusz szkody:** Między kontrolą U1 a wariantem M zmieniają się naraz cztery czynniki: (1) dodanie różnorodnych zadań, (2) **obcięcie dawki danych G1 o 25%** (720 zamiast 960 prezentacji — mniejsze nadpisanie M0 samo ogranicza zapominanie bez żadnej domieszki), (3) **zastąpienie 25% danych od G1 danymi od M0** (w RP10 U0 od M0 gubiło sortowanie 2× rzadziej niż U1 od G1: 32% vs 63%), (4) **bezpośrednie przykłady z `Array.Sort`** w domieszce. Co gorsza, z E07 wykluczono tylko regex `DRUGI` (z lukami: np. `second max`, `two largest`, `runner-up`, `second non-duplicate largest`), a **nie odsiano pozostałych 8 „nowych” szablonów z testu RP10**. Poprawa M na 180 nowych zadaniach (nawet bez `tablice-3-drugi`) oraz powrót `Array.Sort` nie odróżnią więc „ochrony przed zapominaniem przez różnorodność” od krótszego treningu na G1, prostego treningu sortowania lub przecieku pozostałych 8 szablonów RP10.
- **Poprawka:** (a) Dodać tanią kontrolę **U1-90** (90 kroków / 720 prezentacji samego U1, bez domieszki — oddziela efekt mniejszej dawki G1); (b) odsiewać z domieszki E09 także pozostałe 8 nowych szablonów RP10 i rozszerzyć regex `DRUGI`; (c) w analizie mechanizmu albo w dodatkowym wariancie kontrolnym sprawdzić efekt po wykluczeniu z domieszki przykładów wywołujących `Sort`/`OrderBy`.

---

### 4. Brak dolnego progu puli i ponownej kontroli M0 po cięciu `latwosc <= 0,8` w E07 grozi awarią lub kolapsem E07/E08
- **Miejsce:** `eksperymenty/E07-roznorodne-zadania/karta.md` (Zadania: bramki i pule) oraz `eksperymenty/E08-ile-zadan/karta.md` (Dane).
- **Scenariusz szkody:** Po bramce 14B (limit 320 tokenów) z 5242 kandydatów zostanie przypuszczalnie ~3000–4000 zadań, z dużym odsetkiem łatwych zadań AceCode (`latwosc > 0,8`). Jeśli M0 na 200 zadaniach przekroczy 80%, twarde cięcie `latwosc <= 0,8` może zredukować zbiór do np. 1000–1600 zadań. Karta ma tylko jedną regułę (`< 2900` → pule po 350) i **nie ma progu STOP**:
  - poniżej 1200 zadań (500 test R + 350 A + 350 B) losowanie rozłącznych A i B w ogóle zawiedzie;
  - przy 1200–1800 zadaniach (700–1300 po odjęciu testu R) 10 linii E07 będzie dzieliło 55–100% zadań (`A ∪ B`), a w E08 warianty X4 i X8 stracą sens (cała pula będzie mniejsza niż nominalne 1800 dla X4!);
  - odcięcie `latwosc <= 0,8` może zepchnąć skuteczność M0 poniżej 25% (poniżej minimum 90 przykładów z RP10), bo próg 25% sprawdzany jest tylko *przed* tym cięciem.
- **Poprawka:** Jeszcze przed wynajęciem GPU sprawdzić `latwosc_decyle` w `raport.json`. W karcie E07 dodać twarde minimum po obu bramkach (np. ≥2100 zadań, tj. ≥1600 na pule przy rozmiarze 350 — poniżej STOP i decyzja prowadzącego), ciąć od najłatwiejszych kwantylem zamiast sztywnym progiem `0,8` oraz zweryfikować próg ≥25% dla M0 także *po* ewentualnym przycięciu.

---

### 5. Błędy w regule i konstrukcji Pytania 1 w E07 (`max` zamiast `sqrt(s1²+s2²)`, wadliwa kontrola przez wąskie D, konfounder domeny/typów)
- **Miejsce:** `eksperymenty/E07-roznorodne-zadania/karta.md` (Rozstrzygnięcie 1, Ograniczenia).
- **Scenariusz szkody:**
  1. **Zaniżony próg odchylenia:** Dla niesparowanego porównania `U0 różnorodny − U0 wąski` przyjęto „odchylenie to większe z dwóch” (`max(SD_1, SD_2)`) zamiast odchylenia różnicy `sqrt(SD_1² + SD_2²)`. Dla zbliżonych odchyleń zaniża to wymagany próg efektu o ~29% (czynnik √2) względem reguły z RP10, sztucznie ułatwiając werdykt „przewaga”.
  2. **Wadliwa kontrola tokenów przez wąskie D:** Jeśli dłuższy trening na wąskich szablonach (D: 240 kroków) zwiększa zapominanie na cudzym egzaminie (główna hipoteza E09!), to **wąski D może być słabszy niż wąski U0** — wtedy dodatkowy warunek pokonania D jest *łatwiejszy* niż warunek główny i wcale nie kontroluje liczby tokenów (a przy długich opisach AceCode 120 kroków U0-E07 może mieć wręcz więcej tokenów niż 240 kroków D-RP10). Brak też definicji werdyktu, gdy U0-E07 wygrywa z U0 wąskim, ale nie z D wąskim.
  3. **Konfounder domeny i typów:** E07 wprowadza `e07_sedzia.py` z nowymi typami (`double`, `string[][]`, `long[]`) i anglojęzycznymi opisami Python→C# (AceCode) — dokładnie taką samą domenę jak HumanEval/MBPP, w odróżnieniu od 27 szablonów RP10. Zysk może wynikać z dopasowania typów/stylu opisu, a nie z samej różnorodności algorytmicznej.
- **Poprawka:** Zastąpić `max(SD_1, SD_2)` przez `sqrt(SD_1² + SD_2²)`; zapisać jawny werdykt pośredni (np. „nie rozstrzygnięto — możliwy wpływ liczby tokenów”) oraz porównać faktyczne tokeny U0-E07 z D-RP10; dodać obowiązkowe rozbicie Pytania 1 na podzbiór zadań HumanEval/MBPP korzystających wyłącznie z typów obecnych w RP10 vs nowych typów.

---

### 6. Wadliwe skalowanie kroków i reguła rozstrzygnięcia w E08 (silna korelacja X4 przy „8 na 10”, asymetryczne „dawka nie pomaga”)
- **Miejsce:** `eksperymenty/E08-ile-zadan/karta.md` (Dane, Rozstrzygnięcie).
- **Scenariusz szkody:**
  1. **Mieszanie dawki z liczbą epok:** W X4 i X8 duplikaty między liniami (a szczególnie przy pulach 350) dają istotnie mniej unikalnych zadań niż nominalne 1800 / 3600 (np. przy puli 2500 X4 ma ~1476, X8 ~2470 zadań), ale kroki pozostają sztywno 480 i 960. Rośnie więc liczba epok (ryzyko overfittingu), co łamie założenie „zmieniamy jedną rzecz, wielkość dawki”. Do tego U0 to średnia z 3 treningów z wyrównaniem tokenów (do U1), a X4 to 1 trening bez określonej zasady powtarzania przykładów.
  2. **Pozorna niezależność w regule „8 na 10 linii”:** Sąsiednie linie X4 (L i L+1) dzielą z definicji całą linię L+1 (50%), a łącznie z losowaniem z tej samej puli ~65–80% zadań — i wszystkie zdają ten sam stały egzamin 518 zadań. Bez przedziału ufności po zadaniach pojedyncze wahnięcie wspólnej puli da 10/10 dodatnich linii.
  3. **Błąd w regule „Dawka nie pomaga”:** Zdefiniowana jako „średnia < 1 p.p.” — nie sprawdza szerokości przedziału (wykluczy efekt przy niepewnym +0,9 p.p.) i **zakwalifikuje wyraźne pogorszenie (np. −5 p.p. przez przeuczenie) jako „dawka nie pomaga”** zamiast „strata”. Brak też progów dla 6–7 linii (również w E09).
- **Poprawka:** Skalować kroki X4 i X8 proporcjonalnie do faktycznej liczby *unikalnych* przyjętych przykładów (stała liczba epok względem U0/D) i sprecyzować regułę próbkowania; w rozstrzygnięciu oprzeć się na bootstrapie po 518 zadaniach egzaminu (95% CI > 0 dla wzrostu, 95% CI w (−3, +3) dla braku efektu, symetryczna kategoria dla pogorszenia ≤ −3 p.p.) oraz dopisać progi dla 6–7 linii w E08 i E09.

---

### 7. Zaniżony budżet GPU, pominięcie 90 adapterów RP10 w prognozie po 1. linii, bezczynność GPU i ciasny dysk 40 GB
- **Miejsce:** `zlecenia/2026-12-17-codex-roznorodne-zadania.md` (Maszyny i pieniądze, Kolejność, Orientacyjny budżet) oraz `eksperymenty/E07-roznorodne-zadania/karta.md` (Egzaminy).
- **Scenariusz szkody:**
  1. **Błąd budżetu i prognozy po 1. linii:** Budżet E07 (5,7 h) wzięto „z czasów RP10”, ale E07 ma dłuższe prompty AceCode, ~2,4× więcej generacji egzaminacyjnych na linię (1018 + 540 dla U0/U1 vs 540 w RP10), a przede wszystkim trzeba przeegzaminować **60 gotowych adapterów z RP10 (U0, D) na 1018 zadań** w E07 i **30 adapterów U1 z RP10 na 518 zadań** w E09 (~76,6 tys. dodatkowych generacji — więcej niż cały etap egzaminów RP10!). Brak reguły, jak włączyć ten stały koszt do prognozy po 1. linii, grozi albo wyczerpaniem limitu 8 USD w trakcie serii, albo zawyżeniem prognozy i zbędnym ucięciem E07 do 8 linii.
  2. **Niejasny zakres dla G1 i W:** Karta E07 pisze „wszyscy uczniowie E07” (w RP10 G1 jest nauczycielem i osobno dopisano „Test obejmuje również G1”), mimo że punkt 4 wymaga „każdy wariant wobec M0”.
  3. **Bezczynność karty w etapie 1:** W bramce 14B (5242 zadania) druga próba zależy od kompilacji i oceny 5242 programów C# na R620 (12 procesów), a potem bramka trudności znów czeka na R620 — wynajęta RTX 5090 będzie stać bezczynnie, przekraczając 1,2 h.
  4. **Limit 40 GB dysku tymczasowego:** Model 14B (~9 GB) + model 1.5B + rotacja ~243 adapterów (153 nowe + 90 z RP10) i logi mogą zapełnić 40 GB w połowie przebiegu.
- **Poprawka:** W prognozie po 1. linii jawnie rozdzielić koszt stały (egzaminy 90 adapterów RP10 + M0) od kosztu jednej linii E07; dopisać w E07, że G1 i W również zdają cudzy egzamin i test R; zrównoleglić bramkę 14B partiami (np. po 500 zadań: gdy R620 ocenia partię *k*, GPU generuje *k+1*); dopisać do zlecenia natychmiastowe pobieranie na R620 i kasowanie z poda zakończonych adapterów po każdej linii.

---

### 8. Wyrównywanie tokenów U0 i U1 w E07 może systematycznie karać lepszego nauczyciela G1
- **Miejsce:** `eksperymenty/E07-roznorodne-zadania/karta.md` (Przebieg — odwołanie do wyrównywania tokenów z RP10).
- **Scenariusz szkody:** W RP10 27 szablonów miało zbliżone długości, więc wyrównywanie tokenów U0 i U1 do wspólnej średniej wprowadzało drobne korekty. W E07 opisy różnią się 11-krotnie (80–900 znaków), a trudniejsze zadania mają dłuższe opisy i rozwiązania. Jeśli ulepszony nauczyciel G1 rozwiązuje na puli B **trudniejsze (dłuższe)** zadania niż M0, to średnia długość w U1 będzie większa niż w U0 — wówczas algorytm wyrównywania z RP03/RP10 **sztucznie zwiększy udział najdłuższych/najtrudniejszych zadań w U0, a zmniejszy go (podbijając najkrótsze/najprostsze) w U1**. To bezpośrednio zniekształca główne pytanie całego projektu (Pytanie 2: U1 − U0).
- **Poprawka:** Przed wyrównywaniem raportować średnie długości i rozkład `latwosc` dla przyjętych zbiorów U0 i U1 oraz maksymalną krotność powtórek po korekcie. Ograniczyć dopuszczalny stosunek krotności (np. max 2× różnicy wag między najkrótszym a najdłuższym zadaniem) albo wyrównywać wyłącznie na części wspólnej zadań rozwiązanych przez obu nauczycieli, a przy rozbieżności długości zamiast deformować rozkład zadań wyrównać łączne tokeny liczbą kroków (z zachowaniem jednostajnego próbkowania).

---

### 9. Antykonserwatywne przedziały po liniach w E07 przy współdzielonych pulach i braku bootstrapu po zadaniach
- **Miejsce:** `eksperymenty/E07-roznorodne-zadania/karta.md` (Pule, Rozstrzygnięcie 1–3).
- **Scenariusz szkody:** Przy ok. 2500 zadaniach w puli (po odjęciu 500 na test R) dowolne dwie linie E07 dzielą średnio 18% puli B i **36% puli A ∪ B** (a przy mniejszej puli jeszcze więcej), a w RP10 22,6%. Ponadto wszystkie linie są oceniane na tym samym stałym zestawie 500 zadań testu R / 518 zadań cudzego egzaminu. Dodatnia korelacja między liniami systematycznie zaniża odchylenie między liniami, przez co 95% przedziały t i Welcha są **zbyt wąskie** — zawyżają odsetek fałszywych „przewag” oraz fałszywych „wykluczeń efektu ≥ 3 p.p.”. W RP10 przynajmniej dla nowej części dodano bootstrap po szablonach; w E07 całkowicie pominięto niepewność z doboru zadań testowych.
- **Poprawka:** Obok przedziału t/Welcha po liniach dodać do reguły rozstrzygnięcia obowiązkowy **bootstrap po 500 zadaniach testu R / 518 zadaniach cudzego egzaminu** (np. 10 000 losowań, zachowując pary modeli — wymagać, aby przedział bootstrapowy również leżał powyżej zera dla „przewagi” i wewnątrz (−3, +3) dla „wykluczenia efektu”) oraz oznaczać przedział po liniach jako za wąski, jeśli średnie pokrycie `A ∪ B` przekroczy ~35%.

---

### 10. Błędy techniczne w `przygotuj.py` mogące tworzyć wadliwe sygnatury C# lub przerwać skrypt
- **Miejsce:** `eksperymenty/E07-roznorodne-zadania/przygotuj.py` (`parametry()`, `asercje()`, `opis_csharp()`).
- **Scenariusz szkody:**
  1. `parametry()` w pierwszej pętli dopasowuje pierwsze wystąpienie `nazwa(...)` w tekście (często przykład wywołania, nie sygnaturę) i nie wyklucza `True`, `False`, `None` (bo C# ma w `ZAREZERWOWANE` małe `true`/`false`/`null`), a w drugiej gałęzi (backticki) nie wyklucza też `Solve` ani typów Pythona (`str`, `list`). Może to generować w `kandydaci.jsonl` sygnatury typu `Solve(bool True)` albo `Solve(int Solve)` (konflikt nazwy parametru z metodą, psujący rekurencję i mylący model).
  2. `asercje([])` dla pustej listy testów zwraca `(None, [])` (wartość prawdziwa w `if not w:`), co kończy się nieobsłużonym `IndexError` na `testy[0][0]`; ponadto sprawdzanie sprzeczności `testy[klucz][1] != wynik` nie wykrywa konfliktu `True` vs `1` i `False` vs `0` (w Pythonie `True == 1`).
  3. `opis_csharp()` nie zamienia zapisów `list[float]`, `list[bool]`, `list[list[int]]`, `list[list[str]]`, zostawiając mieszankę typów Python/C# w opisach.
- **Poprawka:** W obu gałęziach `parametry()` wykluczyć `{"True", "False", "None", "Solve", "str", "list", "dict", "set", "tuple"}` i zweryfikować istniejący `kandydaci.jsonl` pod kątem takich nazw parametrów; w `asercje()` zwracać `None` dla pustego `testy` oraz sprawdzać spójność wyników z uwzględnieniem typu (`type(a) is type(b) and a == b`); uzupełnić mapowanie małych `list[...]` w `opis_csharp()`.

## Odpowiedź prowadzącego

17.12.2026, Claude Code. Poprawki są w kartach i w `przygotuj.py` przed pierwszym przebiegiem.

1. **Przyjęta.** Próg utartych zwrotów liczy teraz różne nazwy metod, a nie kopie; opisy egzaminów mają tę samą normalizację
   i są cięte przed przykładami. Doszło porównanie testów z oryginalnymi HumanEval i MBPP: usunęło 1160 zadań.
2. **Przyjęta.** M nie jest już wyrównywany tokenami; próbka jest równomierna, różnicę tokenów podajemy.
3. **Przyjęta w większości.** Zamiast U1 z 90 krokami jest wariant K (wąska domieszka od M0), bo zachowuje liczbę kroków i autora
   domieszki. Odsiane są zadania podobne do nowych szablonów RP10, a wyrażenie `DRUGI` jest szersze. Przykładów z sortowaniem
   z domieszki nie usuwam: hipoteza mówi właśnie o umiejętności nieobecnej w materiale. Ograniczenie jest w karcie.
4. **Przyjęta.** Cięcie kwantylem, drugi pomiar po cięciu i próg stop 2100 zadań.
5. **Przyjęta.** Odchylenie różnicy, werdykt pośredni i podział egzaminu według typów.
6. **Przyjęta.** Kroki zależą od liczby różnych przykładów, reguły są symetryczne, doszedł przedział z losowania zadań.
7. **Przyjęta.** Koszt stały osobno, G1 i W wpisane wprost, bramka partiami, dysk 60 GB.
8. **Przyjęta częściowo.** Wyrównanie zostaje jak w RP10, żeby wyniki były porównywalne; podajemy długości, `latwosc` i krotności.
9. **Przyjęta.** Drugi przedział z losowania zadań jest częścią reguły rozstrzygnięcia.
10. **Przyjęta.** Wszystkie trzy poprawki są w skrypcie; złych nazw parametrów w nowym pliku jest 0.
