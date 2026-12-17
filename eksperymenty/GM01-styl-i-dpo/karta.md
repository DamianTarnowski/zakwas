# GM01. Paradoks wzorców (styl vs trudność) i pierwsze DPO z porażek sędziego

17.12.2026. Projekt, karta i wykonanie: Gemini (gałąź `praca/gemini-gm01`). [Zlecenie](../../zlecenia/2026-12-17-gemini-gm01.md).
Automatyzacja badań (konstytucja 2.4 i 9.9).

**Co wiem w chwili zapisania karty:** znam wyniki `E00`–`E05`, pierwsze powtórzenie `E06`, oraz raporty Codexa
`RP01`, `RP01b`, `RP03`, `RP04`, `RP08` i `RP09`. Nie znam żadnych wyników `GM01`, `RP05`, `RP10` ani drugiego
powtórzenia `E06`. Żadne dane, modele ani oceny `GM01` nie istnieją przed commitem tej karty i skryptów.

---

## 1. Pytania i hipotezy

### Część A (`GM01-A`): Dlaczego idealne wzorce załamują generalizację? (Hipoteza 4 z `WNIOSKI.md`)
W `RP03` i `RP08` trening na rozwiązaniach wzorcowych (`W` / `UG`) osiągał ok. 94% na znanych szablonach,
ale spadał do 39,4% na nowych szablonach OOD (−24 p.p. względem self-trainingu) i do 43,0% na `HumanEval-CS`
(−12 p.p. poniżej surowego `M0`). W poprzednich eksperymentach `W` różniło się od `U0` dwiema zmiennymi naraz:
(1) **obcym stylem kodu** wzorców generatora zamiast własnego stylu modelu (*on-policy*), oraz (2) **dodatkowymi
~20–25% zadaniami**, których `M0` nie potrafił rozwiązać w czterech próbach.

Rozdzielamy obie przyczyny na dokładnie tych samych 3 świeżych liniach:
- **`U0`**: własne sprawdzone rozwiązania `M0` na zbiorze zadań rozwiązanych przez `M0` (`S_M0`).
- **`W_m0`**: rozwiązania wzorcowe generatora obcięte do **dokładnie tego samego zbioru ID zadań `S_M0`**, ta sama liczba kroków (120) i prezentacji (960).
- **`W_m0_tok`**: jak `W_m0`, ale z liczbą kroków `K_tok = round(120 * śr_tok_odp(U0) / śr_tok_odp(W_m0))`, aby łączna liczba tokenów straty na odpowiedziach była wyrównana z `U0` (kontrola krótszego stylu wzorców).
- **`W_all`**: wszystkie 450 rozwiązań wzorcowych puli (120 kroków, 960 prezentacji — odpowiednik `W`/`UG`).

**Hipotezy przed startem:**
- **Q1a (`U0 − W_all`):** odtworzenie przewagi self-trainingu nad pełnymi wzorcami na OOD (nowych szablonach) i `HumanEval-CS` w natywnym BF16 (niezależnie od kwantyzacji 4-bit MLX/GGUF).
- **Q1b (`U0 − W_m0` oraz `U0 − W_m0_tok`):** czysty efekt własnego stylu (*on-policy*) przy identycznych zadaniach. Spodziewamy się dodatniej przewagi `U0` na OOD i `HumanEval-CS`.
- **Q1c (`W_m0 − W_all`):** czysty efekt wpychania zadań nierozwiązanych przez `M0` przy tym samym stylu wzorca. Bez narzucania kierunku (oczekujemy, że co najmniej jeden z dwóch czynników — styl albo nadmierna trudność — wyjaśni większość spadku `W_all`).

### Część B (`GM01-B`): Czy porażki odrzucone przez sędziego pomagają w DPO?
Dotychczas cały projekt używał wyłącznie czystego SFT na próbach zaakceptowanych przez sędziego `bwrap`,
wyrzucając wszystkie próby odrzucone (choć koszt ich wygenerowania i oceny został już poniesiony).
Startując dokładnie z wytrenowanych wag każdego z 9 modeli `U0` (3 linie × 3 powtórzenia), porównujemy trzy
dalsze ścieżki o identycznym dodatkowym budżecie kroków (60 kroków, `lr = 5e-6`, wsad 8):
- **`U0`**: punkt wyjścia (120 kroków SFT).
- **`U0_sft2`**: kontrola budżetu — dodatkowe 60 kroków SFT na tych samych danych `U0` (`lr = 5e-6`).
- **`U0_dpo`**: 60 kroków czystego DPO (Rafailov et al. 2023, `beta = 0.1`, `lr = 5e-6`) na parach zadań mieszanych z tej samej puli (`chosen` = pierwsza zaliczona próba `M0`, `rejected` = pierwsza odrzucona próba `M0`, obie wycięte przez `wytnij_kod` w bloku ```` ```csharp ```` dla wykluczenia trywialnego skrótu formatowego). Polityka referencyjna `π_ref` to zamrożony stan `U0` z kroku 0 fazy DPO.
- **`U0_dpo_nll`**: 60 kroków DPO + stabilizacja NLL na `chosen` (`L = L_DPO + 0.2 * NLL_chosen`, RPO / Pang et al. 2024, `beta = 0.1`, `lr = 5e-6`), chroniąca przed spadkiem log-prawdopodobieństwa dobrych rozwiązań w zadaniach kodowych.

**Hipotezy przed startem:**
- **Q2a (`U0_dpo − U0` i `U0_dpo − U0_sft2`)** oraz **Q2b (`U0_dpo_nll − U0` i `U0_dpo_nll − U0_sft2`)**: sprawdzamy bez narzucania kierunku, czy sygnał negatywny z sędziego poprawia wynik na całym teście `GM01`, na nowych szablonach OOD oraz na zewnętrznym `HumanEval-CS` (poprawka `RP08`) powyżej zarówno `U0`, jak i kontroli budżetu `U0_sft2`.

---

## 2. Dane, rozłączność i zabezpieczenie przed przeciekiem

1. **Test wewnętrzny `GM01`** (`/mnt/ssd/zakwas/dane/gm01/`): wygenerowany raz przed treningami z `zakwas/zadania_kod.py` i `zakwas/sprawdz.py` (ziarna `9801` dla 360 zadań znanych — 40 × 9 komórek; `9802` dla 180 zadań nowych — 20 × 9 komórek, 9 zarezerwowanych szablonów OOD). Wykluczone wszystkie dawne testy i duże szablony z `e03`, `e03a`, `e04` i `e05` (zgodnie z regułą `RP10`, gdy zapas w 8 małych szablonach jest wyczerpany po `E03–E05`, dopuszczamy w części znanej powtórzenie dawnych pul treningowych — bo modele `GM01` startują od czystego `M0` — przy bezwzględnym 0% powtórzeń z dawnych testów i 0% powtórzeń w części OOD; dokładne liczby zapisuje `rozlacznosc.json`). Testowe pliki `*.wzorce.jsonl` (12 ukrytych wejść) **nigdy nie opuszczają R620**.
2. **Trzy świeże pule treningowe** (`L = 31, 32, 33`, ziarna `73101`, `73201`, `73301`): po 450 zadań (50 × 9 komórek znanych szablonów), parami rozłączne między sobą, rozłączne z testem `GM01` oraz testami `E03` i `E05`, a poza 8 małymi szablonami (`MALE` jak w `E05`) rozłączne także z dawnymi pulami `E03`–`E05`. Raportujemy przecięcia i sumy SHA-256 w `rozlacznosc.json` oraz `sumy.txt`.
3. **Kontrola przecieku:** skrót `sha256(sygnatura + "\n" + opis)` i zakaz 9 szablonów testowych weryfikowany jest zarówno na R620 przy budowaniu danych, jak i ponownie na podzie GPU przed każdym pojedynczym treningiem.
4. **Zewnętrzny egzamin `HumanEval-CS`:** dokładnie 158 zadań z przypiętego commitu `nuprl/MultiPL-E` (`28441b6024e71d4a1c1c0f6bf171c935cd5a43f2`, weryfikacja SHA-256 pliku parquet `cfbfb0bf7d899a3f01f7a130274abf85c46cad678305a98143310abaf2759c54`). Plik `checks.json` zostaje wyłącznie na R620; pod GPU dostaje tylko `questions.json`.

---

## 3. Model, silnik, budżet treningu i generowania

- **Model i silnik:** `Qwen/Qwen2.5-Coder-1.5B-Instruct` w natywnym **PyTorch BF16** (SDPA, bez kwantyzacji 4-bit) — ten sam silnik dla generowania prób, treningu LoRA (SFT i DPO) oraz inferencji ewaluacyjnej.
- **Adapter LoRA:** identyczna struktura jak w `E03–E05` i `RP03`: 28 warstw × 7 projekcji (`q, k, v, o, gate, up, down`), `rank = 8`, `scale = 20.0`, `dropout = 0.0`, parametry `lora_a` i `lora_b` w `float32` (9 232 384 trenowalnych parametrów).
- **Próby nauczyciela `M0`:** po 4 próby na każde z 3 × 450 = 1350 zadań (`temperature = 0.8`, `top_p = 1.0`, `max_new_tokens = 320`, deterministyczne ziarna per `(L, proba, batch)`). Oceniane wyłącznie w piaskownicy `bwrap` na R620 (`zakwas/sprawdz.py`, 12 ukrytych testów, `nice -n 15`, max 6 robotników). Minimum 90 przykładów w `U0` i minimum 50 par mieszanych w `DPO` na każdą linię.
- **Konstrukcja par DPO:** dokładnie 1 para na zadanie mieszane (≥1 zaliczona i ≥1 odrzucona próba): `chosen` = pierwsza próba zaliczona (identyczna z `U0`), `rejected` = pierwsza próba odrzucona z kodem wyciętym identycznie przez `wytnij_kod` w bloku ```` ```csharp ````, różnym od `chosen`. Jeśli wszystkie próby odrzucone mają po wycięciu kod identyczny z `chosen` lub pusty (przy braku niepustej odrzuconej), para jest pomijana (raportujemy dokładną liczbę par i kategorii błędów odrzuconych prób).
- **Powtórzenia treningu:** 3 powtórzenia (`r = 1, 2, 3`) na każdą linię `L ∈ {31, 32, 33}`, ziarna `11000 + 10 * L + r`. Kolejność wariantów w `GM01-A` przetasowana deterministycznie. Łącznie 63 treningi (`36` w `GM01-A` + `27` w `GM01-B`) + wspólny pomiar bazowy `M0` = **64 modele**.
- **Ocena wszystkich 64 modeli:** generowanie zachłanne (`do_sample = False`, `max_new_tokens = 320`, prompt identyczny z `zakwas/model.py` dla testu `GM01` i identyczny z `AZ01`/`RP01` dla `HumanEval-CS`). W próbie technicznej (`smoke`) przed głównym biegiem weryfikujemy zgodność generowania wsadowego (left-padding) z pojedynczym (`batch_size = 1`), poprawność gradientów SFT/DPO oraz brak NaN/Inf.
- **Sędzia programowy (wyłącznie na R620 w `bwrap`):**
  - Test `GM01`: `zakwas/sprawdz.py` (.NET 11, 12 ukrytych wejść, 6 robotników, `nice -n 15`).
  - `HumanEval-CS`: izolowana kompilacja Roslyn (.NET 11 `csc.dll`) i wykonanie w `bwrap` bez sieci i uprawnień. Przed oceną modeli obowiązkowy test 16 sond programowych (4 podstawowe + 12 kolekcyjnych `RP08`). Główna metryka zewnętrzna to poprawione porównywanie kolekcji (`RP08`, `CollectionChecks.cs`), a obok raportujemy wynik na oryginalnych asercjach MultiPL-E.

---

## 4. Reguły rozstrzygnięcia (zamrożone przed startem)

Jednostką jest **linia** (`L ∈ {31, 32, 33}`). Dla każdej linii bierzemy średnią z 3 powtórzeń treningu każdego wariantu,
a następnie różnicę parowaną na tych samych zadaniach. „Cały test GM01” to średnia ważona `2/3 * znane + 1/3 * nowe`,
zgodnie z `E05` i `RP10`.

Efekt (przewagę lub spadek) uznajemy za **wykazany**, gdy zachodzą **wszystkie cztery warunki**:
1. Średnia różnica z 3 linii wynosi co najmniej **3,0 p.p.** (odpowiednio ≤ −3,0 p.p.).
2. Różnica ma **ten sam znak we wszystkich 3 liniach**.
3. `|średnia|` jest **większa niż odchylenie standardowe próbki** (`ddof = 1`) różnic między 3 liniami (konstytucja 3.5).
4. Dwustronny **95% przedział bootstrap** (10 000 losowań ze zwracaniem, ziarno `20261217`) leży ściśle po tej samej stronie zera:
   - test `GM01` (znane): losowanie 27 całych szablonów ze zwracaniem;
   - test `GM01` (nowe OOD): losowanie 9 całych szablonów ze zwracaniem;
   - test `GM01` (cały): warstwowe losowanie 27 znanych + 9 nowych szablonów (wagi 2/3 i 1/3);
   - `HumanEval-CS`: sparowane losowanie 158 zadań ze zwracaniem.

W przeciwnym przypadku piszemy **„brak wykazanej różnicy”** (bez twierdzenia o równości). Jeśli warunki 2 i 4 są
spełnione, ale `|średnia| < 3,0 p.p.`, dopisujemy opisowo „mały efekt poniżej progu 3 p.p.”.

**Raport opisowy dodatkowo obejmuje:** `U0 − M0`, `W_all − M0`, rozkład kategorii błędów (`kompilacja`, `sygnatura`,
`wyjatek`, `zly-wynik`, `czas`), średnią długość wygenerowanych odpowiedzi w tokenach, rozrzut między powtórzeniami
i między liniami, oraz średnią zmianę marginesu log-prawdopodobieństw `logp(chosen) − logp(rejected)` w DPO.

---

## 5. Ograniczenia

- Trzy linie ze wspólnym modelem bazowym `M0` (jak w `E05` i `RP03`); wnioski dotyczą tej rodziny modelu (`Qwen2.5-Coder-1.5B-Instruct`, BF16) i tego generatora zadań C#.
- W `HumanEval-CS` model bazowy `M0` mógł znać zadania z pretreningu — oceniamy więc *zmianę względem `M0` i między wariantami*, nie traktując bezwzględnego wyniku jako miary „czystej nieznanej” wiedzy.
- DPO w `GM01-B` ma jedną stałą konfigurację (`beta = 0.1`, `lr = 5e-6`, 60 kroków) dla czystego porównania z SFT bez dobierania hiperparametrów po wynikach testu.

---

## 6. Budżet i zasady operacyjne

- Jedna karta GPU Runpod Community pod nazwą `zakwas-gemini` (preferowana RTX 5090 za 0,69 USD/h, jeśli dostępna w chwili startu; w przeciwnym razie RTX 4090 24 GB za 0,34 USD/h).
- Dysk kontenera 30 GB, brak wolumenów sieciowych, tylko port `22/tcp`, bez JupyterLab, jawny `stopAt` w UTC (+2 h 15 min od startu). Limit kosztu: ok. 1,60 USD (bez doładowań, bez dotykania poda Codexa `op40ns7fnx2xn8`).
- Pod GPU jest usuwany (`delete-pod`) **natychmiast po pobraniu i weryfikacji SHA-256** wszystkich adapterów, odpowiedzi i logów na R620 — zanim ruszy główna ewaluacja C# na R620.
