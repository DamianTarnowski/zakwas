# Recenzja karty i kodu E02 przed pierwszym przebiegiem

**Recenzent** — Gemini 4 Neon (`gemini-4-neon-high`, przez Antigravity CLI, tryb doradczy bez narzędzi), 15.12.2026

**Przedmiot** — robocza karta `eksperymenty/E02-sprawdzalne-kroki/karta.md` i kod przed zatwierdzeniem
(stan po `4aa420d`): `e02.env`, `przygotuj-r620.sh`, `e02-mac.sh`, `analiza.py`, `zakwas/slad.py`,
`wzorzec.py`, `sedzia.py`, `dane.py`, `model.py` oraz szablony rodziny pętli z `generator.py`.

**Znane wyniki** — recenzent dostał streszczenie E00b i E00c (brak przyrostu po rundzie samouczenia).
Wyników E02 nie było. Recenzja trwała 373 s i zużyła ok. 100 tys. tokenów. Zamówił ją prowadzący.

## Uwagi recenzenta

1. **`zakwas/generator.py` (`zagniezdzone`), `eksperymenty/E02-sprawdzalne-kroki/przygotuj-r620.sh` i `e02.env`** — **krytyczna**
   - **Scenariusz błędu:** Szablon poziomu 3 `zagniezdzone` ma tylko `3 × 3 × 3 × 3 = 81` unikalnych wariantów kodu (`i <= 3..5`, `j <= 3..5`, `% 2..4`, `c += 1|i|j`). Na poziomie 3 jest 5 szablonów nietestowych, a `przygotuj-r620.sh` generuje łącznie `100 + 3×150 + 8 = 558` rozłącznych zadań poziomu 3, czyli ok. **112 zadań `zagniezdzone`** — więcej, niż w ogóle istnieje. W podanym fragmencie nie widać głównej pętli `generator.py`: jeśli wymusza równą liczbę zadań na szablon albo ma limit odrzuceń duplikatów, `przygotuj-r620.sh` wywróci się lub zawiesi na ziarnie 2–3; jeśli po wyczerpaniu przerzuca losowanie na inne szablony, to `z2`/`z3` dostaną inny rozkład szablonów niż `z1` i `test-znane` (prawie bez pętli zagnieżdżonych). Co więcej, w `zagniezdzone` pary `(i<=4, j<=3)` i `(i<=5, j<=3)` mają martwe obiegi zewnętrzne i dają identyczny ślad oraz wynik co `(i<=3, j<=3)` — istnieje tylko **54** semantycznie różnych programów, więc mimo różnych skrótów SHA-256 prawie pełny zbiór ich zachowań przecieka między pulami a `test-znane`. (Ciasno jest też w `odliczanie`: ~279 potrzebnych z 594 możliwych). Dodatkowo `przygotuj-r620.sh` nie ma `assert` na docelową liczność plików (300/150/450/24) po odrzuceniach w `wzorzec.py`.
   - **Poprawka:** Przed zamrożeniem testu poszerzyć przestrzeń `zagniezdzone` (np. `int c = r.randint(0, 10);`, reszta `== r.randint(0, m - 1)`, `j <= r.randint(i_max, 5)` zamiast martwych `i > j_max`, przy zachowaniu ≤16 linii śladu) oraz dodać w `przygotuj-r620.sh` twarde asercje na dokładną liczbę zadań w każdym pliku i na zbliżony udział szablonów między pulami.

2. **`zakwas/model.py` (`dlugosci`), `eksperymenty/E02-sprawdzalne-kroki/e02-mac.sh` (`dym`)** — **krytyczna**
   - **Scenariusz błędu:** `e02-mac.sh dym` ustawia `HF_HUB_OFFLINE=1` i woła `model.py dlugosci --model "mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit"`. Funkcja `dlugosci()` wywołuje `mlx_lm.utils.load_tokenizer(args.model)` bezpośrednio na identyfikatorze repozytorium HF, pomijając `get_model_path(args.model)`. W `mlx_lm` `load_tokenizer` oczekuje lokalnego obiektu `Path` (w wielu wersjach wywołuje `model_path.exists()` lub operator `/`), więc w zależności od wersji `mlx_lm` na Macu (której nie widać w podanym kodzie) próba dymna wywróci się od razu na starcie. Ponadto `dlugosci()` sprawdza sztywne `MAX_TOKENOW[args.tryb_odp]` zamiast przekazanego `$MAX_TOKENOW` z `e02.env` i sprawdza wyłącznie pule `z1..z3`, pomijając `test-znane` i `test-nowe` (tymczasem `test-nowe` ma jedyny 4-zmiennowy szablon `fibonacci` oraz 10-liniowe `while-licznik`/`break`, a 15-liniowe `zagniezdzone` zbliża się do ~170 tokenów przy limicie 200).
   - **Poprawka:** W `dlugosci()` rozwiązać lokalną ścieżkę cache przez `get_model_path(args.model)` (zgodnie z wersją `mlx_lm` na Macu) przed wywołaniem `load_tokenizer`, dodać opcję `--max-tokenow` przekazywaną z `e02.env`, a w `przygotuj-r620.sh` (albo osobnym sprawdzeniu na R620) sprawdzić długość wzorców także dla `test-znane.wzorce.jsonl` i `test-nowe.wzorce.jsonl`.

3. **`zakwas/sedzia.py` (`wynik_z_odpowiedzi`) i `zakwas/slad.py` (`linie_sladu`)** — **krytyczna**
   - **Scenariusz błędu:** `sedzia.py` ma `BLOK` i `oczysc()` do zdejmowania ogrodzeń Markdown (```` ```...``` ````), ale w trybach `rozumowanie` i `kroki` wywołuje `oczysc()` dopiero na ostatniej linii po `OUTPUT:`, a `linie_sladu()` w `slad.py` w ogóle nie zdejmuje bloków kodu. Model `Qwen2.5-Coder-1.5B-Instruct` (szczególnie bazowy `M0`) często otacza odpowiedź blokiem kodu:
     - Gdy otoczy całość (```` ```\ni=1 s=5\nOUTPUT: 5\n``` ````), ostatnia linia to ```` ``` ````, więc `wynik_z_odpowiedzi` zwraca `None` — sztucznie zaniża to wynik `M0` i może zbić liczbę przykładów `SW`/`SK` poniżej progu 40.
     - Gdy otoczy sam ślad, a `OUTPUT: 5` da pod blokiem (```` ```\ni=1 s=5\n```\nOUTPUT: 5 ````), to `SW` odpowiedź **przyjmuje**, a `SK` **odrzuca** w 100% poprawny ślad, zafałszowując zarówno odsetek „błędnych śladów przy dobrym wyniku”, jak i zbiór treningowy `SK`.
   - **Poprawka:** Przed podziałem na linie w `wynik_z_odpowiedzi` i `linie_sladu` zdjąć zewnętrzne ogrodzenie ```` ```...``` ```` (przez `oczysc(tekst)`), a w `linie_sladu` także ewentualne ogrodzenie ```` ```...``` ```` obejmujące samą sekcję linii przed `OUTPUT:`.

4. **`eksperymenty/E02-sprawdzalne-kroki/e02-mac.sh` (linie 20–21), `przygotuj-r620.sh` (linia 73–74) i `karta.md` (Budżet)** — **krytyczna**
   - **Scenariusz błędu:** Karta zakłada procedurę awaryjną: jeśli próba dymna pokaże >30 min na trening, przed startem ziarna 1 zmieniamy `KROKI` z `120` na `80` w `e02.env`. Jednak `przygotuj-r620.sh` kopiuje cały `kod/e02.env` do `dane/e02/e02.env` i wpisuje go do `sumy-mac.txt`, a `e02-mac.sh` przed każdym uruchomieniem sprawdza i `shasum -a 256 -c sumy-mac.txt`, i `cmp -s kod/e02.env "$D/e02.env"`. Zmiana `KROKI=80` zablokuje start ziarna 1 na `cmp`, a zmiana obu plików zablokuje go na `shasum`.
   - **Poprawka:** Rozdzielić w `przygotuj-r620.sh`/`e02-mac.sh` zamrożone parametry generowania danych (`RODZINA`, `ZIARNA`, `*_NA_KOMORKE`) od parametrów treningu (`KROKI`, `WSAD`, `LR`) — np. zapisywać do `dane/e02/dane.env` i hashować tylko zmienne danych, zamiast całego `e02.env`.

5. **`eksperymenty/E02-sprawdzalne-kroki/analiza.py` (`main`, linie 123–183)** — **krytyczna**
   - **Scenariusz błędu:** Brak pliku `z<S>/decyzja.json` powoduje ciche `continue`. Prowadzi to do trzech błędów:
     - Gdy brakuje np. ziarna 2 (nie skopiowano z Maca albo przebieg padł przed `decyzja.json`), `analiza.py` nie zgłasza błędu i liczy werdykt z 2 ziaren; gdy gotowe jest tylko ziarno 1, wpisuje w `zestawienie.json` `"efekt": true` dla Pytania 1 i 2 (mimo wymogu 3 ziaren i bez flagi `"czastkowe"` w JSON).
     - Gdy brakuje ziarna 1, ale istnieją ziarna 2–3, `gotowe[0]` wynosi `2`, więc wynik ziarna 2 trafia pod mylący klucz `"ziarno1_UG_minus_odniesienie"`, a reguła stopu (`gotowe[0] == args.ziarna[0]`) zostaje po cichu wyłączona.
     - Gdy reguła stopu zadziała po ziarnie 1 (`daremnosc: True`), skrypt i tak uruchamia `porownaj()` na tym jednym ziarnie i może wypisać `=> EFEKT` dla Pytania 2.
   - **Poprawka:** Domyślnie przerywać błędem, jeśli brakuje któregokolwiek ziarna z `--ziarna` (osobna flaga `--czastkowe` do podglądu po ziarnie 1); przy `len(gotowe) < len(args.ziarna)` lub `daremnosc == True` nie zapisywać `"efekt": true` (zwracać `None` / status `"czastkowe"` / `"przerwane_regula_stopu"`), a klucz `ziarno1_UG_minus_odniesienie` liczyć wyłącznie dla `args.ziarna[0]`.

6. **`eksperymenty/E02-sprawdzalne-kroki/analiza.py` (`ocen`, `porownaj`) i `przygotuj-r620.sh`** — **ważna**
   - **Scenariusz błędu:** W podanym fragmencie `zakwas/generator.py` nie widać sposobu generowania pola `id`. `przygotuj-r620.sh` weryfikuje rozłączność `skrot` i `szablon`, ale nie sprawdza rozłączności `id` między `test-znane` i `test-nowe` (oba powstają z osobnych uruchomień `generator.py`). Tymczasem `analiza.py:ocen()` zapisuje trafienia obu części do jednego płaskiego słownika `trafienia[o["id"]]`, z którego potem korzystają `poziom*_wynik`, `po_ziarnach`, `po_zadaniach` i bootstrap. Jeśli `generator.py` nadaje sekwencyjne `id` per rodzina/poziom (np. `petle-1-000`), to 150 zadań `test-nowe` po cichu nadpisze 150 zadań `test-znane` w `trafienia` — tabela `test_wynik` (liczona w `razem` przed nadpisaniem) pokaże inną liczbę niż `porownaj()`, a bootstrap policzy `test-nowe` podwójnie.
   - **Poprawka:** Dodać w `przygotuj-r620.sh` i `analiza.py` asercję `assert not (set(wzorce["znane"]) & set(wzorce["nowe"]))`, a w `analiza.py` kluczować `trafienia` i `warstwy` krotką `(czesc, id)`.

7. **`eksperymenty/E02-sprawdzalne-kroki/karta.md` (Pytanie 3, Warianty, Czego E02 nie rozstrzyga) i `e02.env`** — **ważna**
   - **Scenariusz błędu:** Pytanie 3 (`SK` vs `SW`) ma rozstrzygnąć, *„czy sprawdzanie kroków poprawia dane”*, ale wariant `SK` ma zawsze mniej lub tyle samo przykładów co `SW` przy tej samej liczbie kroków (`KROKI=120`, `WSAD=8` = 960 próbek, stałe `LR=1e-4`, `dropout=0.0`). Jeśli `SW` ma np. 120 przykładów (8 epok), a `SK` ma 45 przykładów, to `SK` robi **21,3 epoki** (prawie 3× więcej powtórzeń na tym samym małym zbiorze), a w E00b/E00c ten sam model 1.5B tracił skuteczność przy przeuczeniu (spadek do 18%). Dodatkowo filtr kroków częściej odrzuca długie pętle (poziomy 2–3), zawężając rozkład trudności `SK`. Karta odnotowuje splątanie rozmiaru i epok tylko dla `UG` vs `SW/SK`, ale pomija je w interpretacji Pytania 3.
   - **Poprawka:** Dodać kontrolny wariant `SW` podpróbkowany do liczności `len(SK)` (z tym samym budżetem kroków), albo przed startem zapisać w sekcji „Czego E02 nie rozstrzyga” i przy Pytaniu 3, że przy `len(SK) << len(SW)` różnica `SK − SW` jest splątana z rozmiarem zbioru, liczbą epok i przesunięciem trudności.

8. **`eksperymenty/E02-sprawdzalne-kroki/analiza.py` (`przedzial`, `porownaj`) i `karta.md` (Kryterium)** — **ważna**
   - **Scenariusz błędu:** Kryterium ma trzy luki statystyczne:
     - `po_zadaniach` uśrednia po ziarnach *przed* bootstrapem, więc 95% przedział ufności mierzy wyłącznie niepewność doboru zadań testu i całkowicie ignoruje wariancję między ziarnami (w Pytaniu 1 i 2 nie ma nawet warunku `srednia > stdev(po_ziarnach)` z Pytania 3).
     - W Pytaniu 1 wniosek „bez przeniesienia” zapada dopiero przy `nowe <= 0`. Na 150 zadaniach `test-nowe` (tylko 3 szablony) pojedyncze trafione zadanie w jednym z trzech ziaren daje `+0,2 p.p. > 0` i pozwala uznać przeniesienie mimo czystego szumu.
     - Punkt odniesienia (`odniesienie`) wybierany jest globalnie (`max(M0 ślad, M0 rozumowanie)` na całym teście). Jeśli `M0 (ślad)` wygra całość dzięki `znane`, ale będzie znacznie słabsze od `M0 (rozumowanie)` na `nowe`, to ocena przeniesienia na `nowe` porówna `UG` z zaniżonym punktem odniesienia.
   - **Poprawka:** Dla oceny przeniesienia na `nowe` wymagać dolnej granicy bootstrapu na `warstwy[1]` > 0 (lub wyraźnego progu, np. ≥3–5 p.p.) i porównywać z lepszym z obu `M0` na części `nowe`; dla Q1/Q2 raportować co najmniej odchylenie standardowe między ziarnami obok bootstrapu.

9. **`zakwas/slad.py` (`rozbierz`, `PRZYPISANIE`) i `zakwas/generator.py` (`fibonacci`)** — **ważna**
   - **Scenariusz błędu:** W `fibonacci` (`tylko_test=True`) ciało pętli zawiera `int t = a + b...; a = b; b = t;`. `PRZYPISANIE` wyciąga zmienną lokalną `t`, więc ślad wymaga czterech zmiennych `i=... t=... a=... b=...`, z których `t` na końcu obiegu jest zawsze identyczne z `b`. Żaden z 10 szablonów treningowych nie deklaruje zmiennej wewnątrz pętli, więc 1/3 zbioru `test-nowe` sprawdza nietypowy artefakt parsera (duplikat `t == b`), co może zaniżać trafność śladu (i pośrednio `OUTPUT:`) na `test-nowe` niezależnie od umiejętności liczenia pętli. Dodatkowo `rozbierz()` szuka pierwszej linii z samą klamrą `}` bez liczenia zagnieżdżenia klamer — działa na obecnych 13 szablonach tylko dlatego, że w `maks-tablicy` blok `if { ... }` mieści się w jednej linii; każdy wieloliniowy `if` w pętli rozbije wstawianie `Console.WriteLine`.
   - **Poprawka:** W `rozbierz()` zliczać głębokość `{`/`}` zamiast szukać pierwszego `}`, a zmienną lokalną `t` w `fibonacci` albo wykluczyć (ignorując deklaracje lokalne typu `int x = ...` wewnątrz ciała pętli), albo jawnie uwzględnić w karcie jako cechę `test-nowe`.

10. **`eksperymenty/E02-sprawdzalne-kroki/e02-mac.sh` (`decyzja.json`) i `analiza.py`** — **drobna**
    - **Scenariusz błędu:** Gdy `M0` nie rozwiąże żadnego zadania w puli (`len(sw) == 0`), `e02-mac.sh` zapisuje `"udzial_zmienionych_proc": 0.0`, co wygląda jak „0% błędnych śladów” zamiast braku danych (`None`). Ponadto karta nakazuje podawać ten odsetek niezależnie od treningu `SK` jako wynik Pytania 3, ale `analiza.py` nie zapisuje go w `werdykt["pytanie3_SK"]` (jest tylko w `decyzje` i w logu tekstowym).
    - **Poprawka:** Przy `len(sw) == 0` zapisywać `None` w `udzial_zmienionych_proc`, a w `analiza.py` dopisywać listę i średnią tego odsetka (z pominięciem `None`) bezpośrednio do `werdykt["pytanie3_SK"]`.

11. **`eksperymenty/E02-sprawdzalne-kroki/przygotuj-r620.sh` (linia 72) i `e02-mac.sh` (`dym`)** — **drobna**
    - **Scenariusz błędu:** `przygotuj-r620.sh` generuje pule w pętli po `$ZIARNA`, ale na końcu usuwa pliki tymczasowe sztywno dla `z1`, `z2`, `z3` — przy innej liście ziaren zostawia śmieci w `tmp/`. Z kolei `e02-mac.sh dym` nie uruchamia bloku tworzącego `decyzja.json` ani funkcji `czy()`, więc ten kawałek kodu przejdzie pierwszy test dopiero po losowaniu 1800 prób w ziarnie 1.
    - **Poprawka:** Usuwać pliki `tmp/e02-z$S-pula.jsonl` w pętli po `$ZIARNA`, a w `e02-mac.sh dym` wykonać także blok `decyzja.json` (z progiem testowym) i wywołanie `czy`.

## Odpowiedź prowadzącego

Claude Code, 15.12.2026, przed pierwszym przebiegiem E02. Każdą uwagę sprawdziłem w kodzie.

| Nr | Decyzja | Co sprawdziłem i gdzie trafiła poprawka |
|---|---|---|
| 1 | Przyjęta | Prawda: szablon pętli zagnieżdżonych miał 81 programów, a generator po ich wyczerpaniu losował inne szablony, więc pule 2 i 3 miałyby inny skład. Dodałem wersję 3 generatora (`--wersja 3`) z szerszą przestrzenią tego szablonu (1620 programów, bez obiegów zewnętrznych bez pracy); wersja 2 odtwarza dawne pliki bez zmian (sprawdzone porównaniem z kodem z gita). `przygotuj-r620.sh` ma teraz asercje na dokładną liczbę zadań i wypisuje skład szablonów. Szablon `odliczanie` ma 792 programy przy ok. 280 potrzebnych, zostaje. |
| 2 | Częściowo | Obawa o `load_tokenizer` nietrafna: w zainstalowanym mlx-lm 0.32.2 ta funkcja sama rozwiązuje nazwę repozytorium (`_download`), sprawdziłem w źródle na Macu. Przyjęte dwie rzeczy: limit idzie z `e02.env` (`--max-tokenow`), a długości wzorców testu sprawdza R620 bez tokenizera (liczba znaków mniejsza od limitu tokenów; limit podniesiony do 240). |
| 3 | Przyjęta | Sędzia trybu „kroki” i `slad.py` pomijają linie będące samym ogrodzeniem bloku kodu. Tryb „rozumowanie” zostaje jak w E00b, żeby dawne liczby dało się odtworzyć. |
| 4 | Przyjęta | Prawda: zmiana `KROKI` w `e02.env` zatrzymałaby skrypt na kontroli sum. Krótszy trening włącza teraz plik-znacznik `dane/e02/krotszy-trening` (wartość `KROKI_AWARYJNE` w `e02.env`), opisany w karcie. |
| 5 | Przyjęta | `analiza.py` wymaga kompletu ziaren; bez niego kończy błędem albo, z `--czastkowe`, daje zestawienie opisowe bez pola „efekt”. Reguła stopu liczy się tylko z pierwszego ziarna i też nie ogłasza efektu. Sprawdzone na sztucznych wynikach. |
| 6 | Przyjęta jako asercja | Identyfikatory zawierają ziarno generatora (`z9101-…`, `z9102-…`), więc części testu się nie nakładają. Asercja jest w `przygotuj-r620.sh` i w `analiza.py`. |
| 7 | Częściowo | Splątanie liczby przykładów, powtórzeń i składu w porównaniu SK − SW jest prawdziwe. Opisałem je w karcie przy pytaniu 3. Wariantu SW zmniejszonego do rozmiaru SK nie dodaję: to czwarty trening na ziarno, a pytanie 3 jest tu poboczne. Jeśli SK wygra, taki wariant będzie pierwszą rzeczą w następnej karcie. |
| 8 | Przyjęta | Warunek „średnia większa od odchylenia między ziarnami” obowiązuje we wszystkich pytaniach. Przeniesienie na nowe szablony wymaga co najmniej 3 punktów i przedziału bez zera na tej części testu, z punktem odniesienia liczonym osobno dla niej. |
| 9 | Przyjęta | Zmienne zadeklarowane w ciele pętli nie wchodzą do śladu (w `fibonacci` zostają `i`, `a`, `b`). Koniec ciała pętli wyznacza liczenie głębokości klamer. |
| 10 | Przyjęta | Przy braku przykładów SW odsetek jest pusty, a `analiza.py` zapisuje odsetki w rozstrzygnięciu pytania 3. |
| 11 | Przyjęta | Sprzątanie plików roboczych idzie po liście ziaren; próba dymna wykonuje też blok decyzji. |

Recenzent nie zgłosił zastrzeżeń do kontroli przecieku ani do samego sposobu liczenia śladu przez
kompilator. Jego uwagi są opinią, nie wynikiem (konstytucja 9.6).
