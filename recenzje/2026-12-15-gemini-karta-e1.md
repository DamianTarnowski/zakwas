# Recenzja: szkic karty E1 i skrypty przebiegu (Gemini 4 Neon)

- **Kto:** Gemini 4 Neon (`gemini-4-neon-high`, Antigravity CLI), tryb doradczy bez narzędzi.
- **Data:** 15.12.2026.
- **Co oceniał:** stan roboczy po commicie `e03502f`, jeszcze niezapisany w repozytorium: szkic
  `eksperymenty/E01-uczen-nauczyciel/karta.md` (bez liczb w sekcjach „Liczby” i „Budżet”),
  `e1-mac.sh`, `przygotuj-r620.sh`, `analiza.py` z tego samego katalogu oraz `zakwas/dane.py`,
  `zakwas/sedzia.py`, `zakwas/model.py`. Pliki dostał wklejone do promptu, repozytorium nie widział.
- **Czy znał wyniki:** znał wynik E00 i etapu A E00b (kalibracja). Wyników E1 nie było, a wynik
  rundy samouczenia z E00b nie był jeszcze znany.
- **Zapis:** recenzent nie ma dostępu do plików, więc jego odpowiedź zapisał prowadzący, bez zmian
  w treści uwag.

## Uwagi recenzenta

1. **Wadliwe kryterium rozstrzygnięcia: niesparowany rozrzut, niestabilność `stdev` dla `n = 3` i ważenie 2:1 na korzyść szablonów znanych**
   - **(a)** `eksperymenty/E01-uczen-nauczyciel/karta.md` (sekcje „Miary”, „Kryterium”), `eksperymenty/E01-uczen-nauczyciel/analiza.py` (obliczanie `wynik["test"]`, `rozrzut` i `werdykt`).
   - **(b)** Kryterium psuje wniosek na trzy sposoby:
     1. *Fałszywie ujemny wynik*: eksperyment jest sparowany (w każdym ziarnie `U0` i `U1` mają tę samą pulę B i ziarno treningu), ale kryterium używa niesparowanego `max(sd(U0), sd(U1))` zamiast rozrzutu różnic `U1 − U0` (który `analiza.py` liczy jako `od_r`, ale ignoruje). Jeśli pule B różnią się trudnością między ziarnami, np. `U0 = [30, 35, 40]%` i `U1 = [34, 39, 44]%`, to efekt wynosi idealnie `+4,0 p.p.` w każdym ziarnie (`od_r = 0`), a kryterium ogłosi `BRAK EFEKTU`, bo `4,0 <= 5,0`.
     2. *Fałszywie dodatni wynik*: przy `n = 3` (2 stopnie swobody) odchylenie próbki ma dużą masę prawdopodobieństwa blisko zera, a warunek `sr_r > 1 * rozrzut` nie uwzględnia ani czynnika dla małej próby, ani błędu standardowego samego wspólnego testu (900 zadań; 3 p.p. to 27 zadań). Jeśli `U1` i `U0` będą się różnić stabilnym drobiazgiem pasującym do konkretnych zadań tego jednego zamrożonego testu, wszystkie 3 ziarna mogą dać np. `+3,2 p.p.` przy małym `sd` między ziarnami.
     3. *Maskowanie braku generalizacji*: test ma 600 zadań na szablonach znanych i 300 na nowych, więc miara główna waży je 2:1. Poprawa o `+5,0 p.p.` na znanych (zapamiętywanie 73 szablonów) i spadek o `−1,0 p.p.` na nowych daje `+3,0 p.p.` łącznie i werdykt `EFEKT DODATNI`, mimo pogorszenia generalizacji.
   - **(c)** W kryterium porównywać średnią różnicę z rozrzutem **sparowanych różnic** `U1 − U0` (nie `max(sd_U0, sd_U1)`), dołożyć kontrolę niepewności po zadaniach testu (np. test McNemara lub bootstrap po zadaniach testowych w każdym ziarnie) oraz wymagać albo równorzędnego ważenia 50/50 (`znane`/`nowe`), albo dodatkowego warunku braku regresji na `test-nowe`.

2. **Stała liczba kroków przy zmiennej liczbie przykładów i długości odpowiedzi: konfunder przeuczenia (liczby epok) i nierówny budżet tokenów**
   - **(a)** `eksperymenty/E01-uczen-nauczyciel/karta.md` (sekcje „Liczby”, „Równy budżet”), `eksperymenty/E01-uczen-nauczyciel/e1-mac.sh` (`trenuj`), `zakwas/model.py` (`LORA`, `trenuj`).
   - **(b)** Przy puli B ~500 zadań `M0` (38% w 4 próbach) wygeneruje ~190 przykładów, a lepszy `G1` np. 280–340 przykładów. Przy stałych `KROKI = 150`, `WSAD = 8` (1200 prezentacji), `dropout = 0.0`, `scale = 20.0`, stałym `Adam(lr=1e-4)` bez harmonogramu LR i bez walidacji (`steps_per_save = 10**9`), `U0` przejdzie ~6,3 epoki, a `U1` ~3,5–4,3 epoki. Jeśli `U0` przeuczy się po 4 epokach (szczególnie na `test-nowe`), `U1` wygra nie przez lepszego nauczyciela, lecz przez to, że sztywne `150` kroków przeucza mniejszy zbiór `U0`. Odwrotnie: jeśli `KROKI` dobrano w kalibracji pod rozmiar zbioru z `M0`, większy zbiór `U1` może być niedouczony. Jednocześnie przy różnej długości odpowiedzi `U0` i `U1` dostają różną liczbę tokenów straty i różny czas treningu, co rozmija się z zasadą (2) o równym budżecie tokenów i czasu.
   - **(c)** Zapisywać punkty kontrolne co 25–50 kroków (zamiast `10**9`) i oceniać krzywą skuteczności na osobnej małej puli walidacyjnej (nie na teście), żeby przed interpretacją E1 wykluczyć przeuczenie `U0` lub niedouczenie `U1`. Jeśli chcesz rozdzielić wpływ liczby przykładów od ich jakości, dopisz (choćby jako pomiar diagnostyczny) wariant z podpróbkowaniem danych `G1` do liczności danych `M0` albo z wyrównanym budżetem tokenów odpowiedzi. (Uwaga: nie widzę krzywych straty ani wyników kalibracji `E00b`, więc nie mogę ocenić, przy ilu krokach model zaczyna się przeuczać).

3. **Inicjalizacja wag LoRA odbywa się przed ustawieniem ziarna losowego (i brak `random.seed`)**
   - **(a)** `zakwas/model.py`, funkcja `trenuj()` — `linear_to_lora_layers(model, warstwy, LORA)` jest wywoływane przed `np.random.seed(args.ziarno)` i `mx.random.seed(args.ziarno)`.
   - **(b)** `linear_to_lora_layers` losuje początkowe wagi macierzy LoRA za pomocą `mx.random` z domyślnego (nieustawionego) stanu PRNG MLX. Ponieważ każdy trening uruchamiany jest w osobnym procesie Pythona, wszystkie trzy ziarna (`1, 2, 3`) startują z identycznej inicjalizacji LoRA, zamiast z niezależnej. Sztucznie zmniejsza to rozrzut między ziarnami i może ułatwić przejście kryterium `sr_r > rozrzut`. Dodatkowo brakuje `random.seed(args.ziarno)` dla biblioteki standardowej Pythona (nie widzę wersji `mlx_lm`, więc nie mogę potwierdzić, czy tasowanie wsadów korzysta wyłącznie z `np.random`).
   - **(c)** Przenieść `random.seed(args.ziarno)`, `np.random.seed(args.ziarno)` i `mx.random.seed(args.ziarno)` przed `linear_to_lora_layers(...)`.

4. **Wariant `UW` nie realizuje górnej granicy z zasady (4), bo jest zepsuty z konstrukcji**
   - **(a)** `eksperymenty/E01-uczen-nauczyciel/karta.md` (sekcje „Warianty”, „Znane słabości”), `eksperymenty/E01-uczen-nauczyciel/e1-mac.sh` (`dane.py z-wzorcow`), `zakwas/dane.py` (gałąź `z-wzorcow`).
   - **(b)** W `UW` prompt (`POLECENIA["rozumowanie"]`) wymaga rozumowania krok po kroku, a cel treningowy (`OUTPUT: <wynik>`) nie ma żadnego rozumowania. Z kalibracji E00 już wiadomo, że trening bez rozumowania pogarsza wynik (18,5% → 15,0%), a tutaj dochodzi sprzeczność instrukcji z etykietą. Taki wariant jest kontrolą negatywną, nie górną granicą — po zakończeniu E1 nie będzie punktu odniesienia pokazującego, jaki sufit jest osiągalny dla 1.5B na tej puli i w tym budżecie.
   - **(c)** Skoro zadania pochodzą z własnych szablonów C#, wygenerować deterministyczny ślad liczenia (z generatora lub prostej instrumentacji kompilatora) jako faktyczną górną granicę dla trybu `rozumowanie`, a obecne `UW` jawnie oznaczyć jako kontrolę negatywną „sam wynik bez rozumowania” (nie jako górną granicę).

5. **Luki w kontroli przecieku: brak wykluczenia zadań z E00/E00b, brak sprawdzenia pustego `test_szablony` i niepewne wielokrotne `--wyklucz`**
   - **(a)** `eksperymenty/E01-uczen-nauczyciel/przygotuj-r620.sh` (pętla generowania i blok Pythona), `zakwas/dane.py` (`kontrola_przecieku`, `main`), `eksperymenty/E01-uczen-nauczyciel/karta.md` (sekcja „Kontrola przecieku”).
   - **(b)** Cztery konkretne dziury:
     1. Karta deklaruje, że zadania kalibracyjne z E00 i E00b nie wchodzą ani do pul, ani do testu, ale `przygotuj-r620.sh` w ogóle ich nie wyklucza ani nie sprawdza ich skrótów. Losowy generator na 73 szablonach może wygenerować ten sam program, wprowadzając zadania z kalibracji do testu E1.
     2. W `dane.py` `kontrola_przecieku` przerywa, gdy `test_skroty` jest pusty, ale **nie przerywa**, gdy pusty jest `test_szablony`. Ponadto sprawdza tylko `wybrane` (rozwiązane zadania), a nie całą `pula`, oraz ufa polom `z["skrot"]` i `z.get("szablon")` z JSONL (brak klucza `"szablon"` daje `None` i przechodzi cicho).
     3. `przygotuj-r620.sh` nie dodaje `tmp/test-nowe.jsonl` do `WYKLUCZ` (polega dopiero na asercji na końcu) i przekazuje `--wyklucz` wielokrotnie w jednym wywołaniu. Nie widzę `generator.py` — jeśli `--wyklucz` nie ma `action="append"`, wcześniejsze pliki (w tym `test-znane.jsonl`) są nadpisywane.
   - **(c)** Przekazać pliki z E00 i E00b (oraz `tmp/test-nowe.jsonl`) do `--wyklucz` i do końcowej asercji w `przygotuj-r620.sh`; w `dane.py` dodać `if not szablony: sys.exit(...)`, sprawdzać całą `pula` (nie tylko `wybrane`), używać `z["szablon"]` zamiast `z.get("szablon")` i weryfikować hash z `z["kod"]`; potwierdzić w `generator.py` obsługę wielokrotnego `--wyklucz`.

6. **Błąd raportowania w `analiza.py` (ukrycie `nowe` w kolumnach `OUTPUT`) oraz nierozróżnianie ucięć limitem 320 tokenów od błędów formatowania**
   - **(a)** `eksperymenty/E01-uczen-nauczyciel/analiza.py` (funkcje `ocen`, `wiersz`), `zakwas/sedzia.py` (`wynik_z_odpowiedzi`), `zakwas/model.py` (`odpowiadaj`).
   - **(b)** W `analiza.py` funkcja `wiersz` wypisuje `w['znane_bez_output']` i `w['znane_dobre_gdy_output']` pod nagłówkami `bez OUTPUT` i `dobre|OUTPUT`, całkowicie ukrywając statystyki dla `test-nowe` oraz dla całego testu (w JSON również brakuje łącznego `test_bez_output` i `test_dobre_gdy_output`). Jednocześnie `bez += w is None` wrzuca do jednego worka ucięcie przez `max_tokens = 320` i drobny błąd formatu ostatniej linii (np. `**OUTPUT:** 42` lub kończące ```` ``` ```` po `OUTPUT:`, które `sedzia.py` odrzuca przez `linie[-1].strip().startswith("OUTPUT:")`). Ponieważ `model.py` nie zapisuje liczby tokenów ani przyczyny zakończenia per odpowiedź, po przebiegu nie rozdzielisz, czy `U1` poprawił liczenie, czy tylko przestał być ucinany albo przestał otaczać `OUTPUT:` znacznikami Markdown.
   - **(c)** W `analiza.py` wyświetlać `bez OUTPUT` i `dobre|OUTPUT` osobno dla `znane`, `nowe` i całego `test`. W `model.py` zapisywać w każdym wierszu pliku odpowiedzi liczbę wygenerowanych tokenów i flagę `uciete` (osiągnięcie `max_tokenow` bez EOS), aby w analizie rozdzielić ucięcia od błędów formatu.

7. **Brak sprawdzenia oczekiwanej liczby prób w `dane.py` oraz ciche ignorowanie parametrów z `e1.env` i ryzyko mieszania artefaktów przy wznawianiu w `e1-mac.sh`**
   - **(a)** `zakwas/dane.py` (`main`, warunek `len(set(proby.values())) != 1`), `eksperymenty/E01-uczen-nauczyciel/e1-mac.sh` (`odp`, `trenuj`, brak `set -u`).
   - **(b)**
     1. `dane.py` sprawdza tylko, czy wszystkie zadania w danym pliku mają równą liczbę prób, ale nie sprawdza, czy jest ona równa budżetowi (`$PROBY`, np. 4) ani czy `(id, proba)` nie zawiera duplikatów. Gdyby jeden z nauczycieli miał plik z 1 próbą na zadanie (np. z testu dymnego), a drugi z 4, skrypt przepuści to bez błędu i porówna nierówne budżety.
     2. `e1-mac.sh` nie przekazuje `--lr` ani `--max-tokenow` do `model.py` (polega na wartościach domyślnych w `model.py`). Jeśli w `e1.env` po kalibracji zostaną zmienione te parametry, zostaną po cichu zignorowane. Brak `set -u` pozwala na ciche przekazanie pustej zmiennej (a w `przygotuj-r620.sh` puste `$ZIARNA` po prostu pominie generowanie pul).
     3. Wznawianie w `e1-mac.sh` sprawdza jedynie `if [ -s "$2" ]` oraz `if [ -f "$2/gotowe" ]` — bez weryfikacji `sumy.txt`, liczby wierszy ani zgodności parametrów z `e1.env`. Pliki pozostałe po przebiegu próbnym lub korekcie `KROKI` zostaną bez ostrzeżenia użyte jako oficjalne wyniki.
   - **(c)** Dodać w `dane.py` parametr `--oczekiwane-proby` oraz sprawdzenie unikalności par `(id, proba)`. W `e1-mac.sh` i `przygotuj-r620.sh` dodać `set -eu`, przekazywać jawnie `--lr "$LR"` i `--max-tokenow "$MAX_TOKENOW"`, sprawdzać `sumy.txt` przed startem i zapisywać przy plikach wyjściowych/adapterach metadane parametrów z `e1.env` (albo wymagać pustego katalogu przy zmianie konfiguracji).

8. **Luźne wczytywanie katalogów `W.glob("z*")` i brak weryfikacji kompletności wariantów w `analiza.py`**
   - **(a)** `eksperymenty/E01-uczen-nauczyciel/analiza.py` (`main`: `W.glob("z*")`, filtr `pelne`, warunek `len(pelne) < 3`).
   - **(b)** Jeśli w `wyniki/E1/` znajdzie się dowolny dodatkowy katalog zaczynający się od `z` (np. `z0` z próby, `z1_old`, albo ziarna `z4..z6` z późniejszej replikacji), `analiza.py` automatycznie włączy go do średniej, rozrzutu i rozstrzygnięcia, zmieniając werdykt wbrew karcie. Dodatkowo `pelne` nie sprawdza obecności `UW` ani `M0` i dopuszcza rozstrzygnięcie przy brakujących grupach kontrolnych.
   - **(c)** Przekazywać oczekiwaną listę ziaren jawnie (np. `--ziarna 1 2 3` lub z `e1.env`), raportować błąd przy brakujących lub nadmiarowych katalogach i weryfikować obecność wszystkich wariantów z karty (`M0`, `G1`, `U0`, `U1`, `UW`).

9. **Brak trwałego zapisu metryk budżetu (`STAT`) i przybliżony rachunek `tokeny_przetworzone`**
   - **(a)** `zakwas/model.py` (`odpowiadaj`, `trenuj`), `eksperymenty/E01-uczen-nauczyciel/e1-mac.sh`, `eksperymenty/E01-uczen-nauczyciel/analiza.py`, `eksperymenty/E01-uczen-nauczyciel/karta.md` (sekcje „Równy budżet”, „Miary”).
   - **(b)** Karta wymaga podania w wyniku liczby przetworzonych tokenów i czasu obu treningów oraz czasu ściany każdego kroku, ale `model.py` wypisuje `STAT` wyłącznie na `stdout`, wznawiane etapy w `e1-mac.sh` nie wypisują tych danych ponownie, a `analiza.py` w ogóle ich nie czyta (czyli kluczowy audyt budżetu trzeba potem ręcznie wyłuskiwać z logów). Ponadto `"tokeny_przetworzone"` w `model.py` to przybliżenie `średnia * kroki * wsad` dla całych przykładów z promptem — bez uwzględnienia paddingu w batchach i bez osobnej sumy tokenów odpowiedzi (na których faktycznie liczony jest gradient).
   - **(c)** Zapisywać `STAT` do plików JSON obok każdego wyniku (np. `adapter/stat.json`, `<out>.stat.json`) i wczytywać je w `analiza.py`; w `model.py` raportować osobno `tokeny_odpowiedzi_przetworzone` (szacunek lub zliczenie w callbacku) i `czas_s`.

10. **Niezamrożone kluczowe parametry w karcie oraz ryzyko osieroconych plików po przerwaniu `przygotuj-r620.sh`**
    - **(a)** `eksperymenty/E01-uczen-nauczyciel/karta.md` (sekcje „Liczby”, „Budżet”, nagłówek), `eksperymenty/E01-uczen-nauczyciel/przygotuj-r620.sh` (warunek `if [ -e "$D/sumy.txt" ]`, końcowe `glob` i `sha256sum *.jsonl *.txt`).
    - **(b)** Karta deklaruje, że powstaje przed pierwszym przebiegiem i potem dopisuje się tylko „Wynik”, ale ma puste sekcje „Liczby” i „Budżet” oraz nie zawiera wartości z `e1.env` (`ZIARNA`, `KROKI`, `WSAD`, `LR`, `PROBY`, `TEMP`, `PULA_NA_KOMORKE`, `TEST_*_NA_KOMORKE`). W `przygotuj-r620.sh`, jeśli pierwszy przebieg przerwie się przed utworzeniem `sumy.txt`, ponowne uruchomienie po ewentualnej zmianie `ZIARNA` zastanie stare pliki `z*-pula?.wzorce.jsonl` w `dane/e1/` i włączy je do asercji oraz `sumy.txt`.
    - **(c)** Przed uruchomieniem E1 uzupełnić w `karta.md` wszystkie konkretne wartości (wraz z sumą kontrolną `e1.env` i `sumy.txt` po wygenerowaniu danych), a w `przygotuj-r620.sh` generować dane do tymczasowego katalogu `dane/e1.tmp` i dopiero po wszystkich asercjach atomowo przenosić go na `dane/e1` (oraz odmawiać startu, jeśli `dane/e1` w ogóle istnieje).

---

**Czego nie mogłem ocenić, bo nie widzę kodu:**
- `zakwas/generator.py` — czy wielokrotne `--wyklucz` sumuje wykluczenia (`action="append"`), jak obliczany jest `skrot` (czy wykrywa duplikaty równoważne białymi znakami) oraz czy długość generowanych programów plus 320 tokenów odpowiedzi nie przekracza `max_seq_length = 1024`.
- `zakwas/wzorzec.py` — jak normalizowane są białe znaki w polu `wzorzec` (kluczowe dla zgodności z `oczysc()` w `sedzia.py`, np. gdy program wypisuje puste linie lub spacje na brzegach).
- `kod/e1.env` — faktyczne wartości wszystkich parametrów eksperymentu oraz czy zawiera zmienne, których `e1-mac.sh` nie przekazuje (`LR`, `MAX_TOKENOW`).
- `bez-gemmy.sh` oraz skrypt synchronizacji między R620 a Makiem — archiwizacja logów `STAT`, mapowanie nazw plików (`eksperymenty/E01-uczen-nauczyciel/*.sh` vs `kod/e1-*.sh`) i katalogów (`dane/e1/` na Macu vs `wyniki/E1/` na R620) oraz gwarancja, że `test-*.wzorce.jsonl` nigdy nie trafiają na Maca.
- Wersja `mlx-lm` na Macu — czy `batch_generate(..., sampler=None)` na pewno wykonuje dekodowanie zachłanne (`temp=0.0`) i z jakiego generatora losowego korzysta tasowanie w `train()`.

## Odpowiedź prowadzącego

Claude Code, 15.12.2026. Każdą uwagę sprawdziłem w kodzie przed decyzją. Poprawki weszły przed
pierwszym przebiegiem E1, więc karta została zapisana już z nimi.

1. **Przyjęta w większości.**
   - Rozrzut liczony z par: przyjęte. Kryterium porównuje średnią różnicę z odchyleniem standardowym
     różnic U1 − U0 między ziarnami, a nie z większym z odchyleń U0 i U1.
   - Niepewność po zadaniach testu: przyjęte. Doszedł warunek, że 95% przedział średniej różnicy
     z losowania zadań testu (10 000 losowań, osobno w części znanej i nowej, stałe ziarno) nie
     obejmuje zera. Liczy to `analiza.py`.
   - Ważenie 2:1: częściowo. Miarą główną zostaje cały test, bo tak było zapisane z góry. Twardy
     warunek „brak spadku na szablonach nowych” odrzucam: przy 300 zadaniach szum tej różnicy to
     ok. 2 punkty, więc warunek dawałby przypadkowe „brak efektu”. Zamiast tego karta wymaga
     zastrzeżenia „efekt ograniczony do szablonów znanych”, gdy średnia różnica na nowych nie jest
     dodatnia, i `analiza.py` dopisuje je sama.
2. **Częściowo przyjęta.** Konfunder jest prawdziwy i wynika wprost z równego budżetu kroków: lepszy
   nauczyciel daje więcej przykładów, więc uczeń widzi każdy rzadziej. Karta mówi to w „Czego E1 nie
   rozstrzyga”. W wyniku będą liczba przykładów, liczba epok, tokeny, na których liczono stratę,
   i krzywa straty każdego treningu (`stat.json`). Wariant z podpróbkowaniem danych G1 i krzywa na
   puli walidacyjnej są odłożone do następnej karty, bo każdy z nich to kolejny trening na ziarno,
   a budżet Maca jest już napięty.
3. **Przyjęta, z poprawką co do skutku.** Warstwy LoRA faktycznie powstawały przed ustawieniem ziarna
   (`mlx_lm/tuner/lora.py:88` losuje `lora_a` przez `mx.random`). Sprawdziłem na Macu, że MLX bez
   ustawionego ziarna startuje za każdym razem z innego stanu, więc inicjalizacja nie była „identyczna
   we wszystkich ziarnach”, tylko niepowtarzalna i różna dla U0 i U1 w tym samym ziarnie. To gorzej
   dla porównania sparowanego. Ziarno (`random`, `numpy`, `mx.random`) jest teraz ustawiane przed
   utworzeniem warstw. Tasowanie wsadów w mlx-lm 0.32.2 korzysta z `np.random` (`trainer.py:143`).
   Przebiegi E00 i E00b szły jeszcze starym kodem.
4. **Częściowo przyjęta.** UW zostaje w tej postaci, bo konstytucja (3.4) definiuje górną granicę
   jako trening na odpowiedziach wzorcowych, a zmienia ją tylko Damian. Karta nazywa go wprost
   kontrolą „same wyniki bez toku liczenia” i zastrzega, że może nie być górną granicą. Deterministyczny
   ślad liczenia z generatora jako prawdziwa górna granica: odłożone. Wymaga napisania śladu dla
   93 szablonów i decyzji Damiana.
5. **Przyjęta.** Zadania kalibracyjne są wykluczane przy generowaniu testu i pul, a końcowe sprawdzenie
   to potwierdza. `dane.py` staje przy pustej liście szablonów, sprawdza całą pulę (nie tylko zadania
   rozwiązane), wymaga pola `szablon` i liczy skrót z kodu. `test-nowe` doszedł do wykluczeń.
   Obawa o wielokrotne `--wyklucz` nietrafna: generator ma `action="append"` (`generator.py:773`).
6. **Przyjęta.** `analiza.py` pokazuje odsetek odpowiedzi bez `OUTPUT:` dla całego testu, a rozbicie
   na części zapisuje do JSON. `model.py` zapisuje przy każdej odpowiedzi liczbę tokenów i flagę
   ucięcia limitem (lista tokenów z `batch_generate` nie zawiera znacznika końca, więc pełna długość
   oznacza ucięcie).
7. **Przyjęta.** `dane.py` ma `--oczekiwane-proby` i odrzuca powtórzone pary (zadanie, próba).
   Skrypty mają `set -eu`, tempo uczenia i limit tokenów idą jawnie z `e1.env`. Zamiast metadanych
   przy każdym pliku: `e1-mac.sh` przy starcie sprawdza sumy kontrolne plików z R620 i zgodność
   `e1.env` z kopią, z którą powstały zadania.
8. **Przyjęta.** `analiza.py` bierze listę ziaren jawnie, katalog spoza listy jest błędem,
   a rozstrzygnięcie wymaga kompletu wariantów we wszystkich ziarnach i wyniku M0.
9. **Przyjęta.** Pomiary trafiają do plików `*.stat.json` obok wyników i adapterów. Trening zapisuje
   tokeny straty zliczone przez pętlę mlx-lm oraz krzywą straty.
10. **Przyjęta.** Puste miejsca w szkicu były zamierzone (czekały na kalibrację); karta w repozytorium
    ma wszystkie liczby. `przygotuj-r620.sh` pisze do katalogu tymczasowego, przenosi go po przejściu
    sprawdzeń i odmawia startu, gdy `dane/e1` istnieje.

Rzeczy, których recenzent nie mógł ocenić, sprawdziłem sam:

- skrót zadania to SHA-256 kodu bez normalizacji; generator jest deterministyczny, więc ten sam program
  ma zawsze ten sam tekst;
- `wzorzec.py` odrzuca zadania, których wyjście ma białe znaki na brzegach albo więcej niż jedną linię;
- `batch_generate` bez próbnika wybiera token zachłannie (`generate.py:1126`, `greedy_sampler`);
- limit długości przykładu: doszło sprawdzenie w `model.py`, które zatrzymuje trening, gdy przykład
  przekracza 1024 tokeny, bo pętla mlx-lm ucina dłuższe po cichu;
- wzorce testu zostają na R620: `sumy-mac.txt` nie zawiera plików `test-*.wzorce.jsonl`, a skrypt
  przygotowania sprawdza, że pliki dla Maca nie mają pola `wzorzec`.
