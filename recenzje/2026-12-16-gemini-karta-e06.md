# Karta E06 przed przebiegiem — recenzja Gemini

**Recenzent** — Gemini 4 Neon (`gemini-4-neon-medium`, Antigravity CLI, tryb doradczy bez narzędzi), 16.12.2026.
Wywołał prowadzący (Claude Code); odpowiedź wklejona bez zmian.

**Oceniany stan** — karta E06, `e06-mac.sh`, `e06-r620.sh`, `krok-laptop.sh`, `analiza.py` i
`zakwas/porownanie.py` z drzewa roboczego przed pierwszym commitem karty (na commicie `88876ea`), plus sekcja
„Wynik” karty E05 dla kontekstu. Recenzent znał wyniki E05; wyników E06 nie było. 166 s, ok. 60 tys. tokenów.

## Uwagi

1. **`karta.md` (Pytanie 0, Pytanie 2, „Co z wyniku wynika”) — waga: krytyczna**  
   **Scenariusz błędu:** Linia dwurundowa `U1` ma dwa etapy treningu (`G1`, potem `U1`), natomiast `D` ma jeden (`D`). E06 powtarza tylko trening `U1` i `D`, zostawiając `G1` zamrożonego z E05 (jeden trening na pulę; w E05 wynik `G1` wahał się od 75,7% do 81,3%). W efekcie: (a) w Pytaniu 0 odchylenie `U1` między powtórzeniami mierzy wyłącznie szum drugiego treningu przy ustalonym `G1`, a cały jednorazowy szum treningu `G1` wpada w „odchylenie między ziarnami puli” — nawet jeśli prawie cały szum pochodzi z treningu, `U1 − D` nadal może skakać między pulami i doprowadzić do błędnego wniosku („szum siedzi w puli i w nauczycielu”); (b) w Pytaniu 2 `D` ma uśredniony cały swój szum treningowy, a `U1` tylko drugą połowę.  
   **Proponowana poprawka:** W karcie jawnie zapisać, że Pytanie 0 mierzy wyłącznie szum treningu ucznia (warunkowo przy ustalonych danych i ustalonym `G1`), a w „Co z wyniku wynika” dodać zastrzeżenie, że rozrzut `U1 − D` między pulami przy małym szumie powtórzeń nie odróżnia szumu puli od jednorazowego szumu treningu `G1`. Jako diagnostykę porównać rozrzut między pulami dla `D − U0` (gdzie `G1` nie występuje) z `U1 − D`.

2. **`analiza.py` (sekcja „rozrzut”, linie 129–141) i `karta.md` („Po co”, „Pytania i hipotezy”) — waga: krytyczna**  
   **Scenariusz błędu:** Dwa błędy w dekompozycji szumu: (a) karta porównuje odchylenie pojedynczego wariantu między treningami (`a`, hipoteza „2–3 punkty”) bezpośrednio z „4 punktami widzianymi w E05”, tymczasem 4,2–4,6 p.p. w E05 to odchylenie **różnicy dwóch niezależnych treningów** (`U1 − D`, `D − U0` itd.). Przy niezależnym szumie treningu $\sigma_{\text{tr}}$ odchylenie różnicy wynosi $\sqrt{2}\,\sigma_{\text{tr}}$ (już $a = 2{,}8$ daje ok. $4{,}0$ dla różnicy), więc porównanie `a` wprost do 4 p.p. systematycznie zaniża oceniany udział treningu; (b) `b = statistics.stdev(srednie)` nadal zawiera szum treningowy: $\mathbb{E}[b^2] = \sigma_{\text{pula}}^2 + \sigma_{\text{tr}}^2 / 3$. Przy zerowym szumie puli i $\sigma_{\text{tr}} = 3{,}0$ otrzymamy $b \approx 1{,}7$ p.p., zawyżając wpływ puli.  
   **Proponowana poprawka:** W `analiza.py` obok `a` i `b` wyliczyć estymator czystego odchylenia między pulami z ANOVA: $\hat{\sigma}_{\text{pula}} = \sqrt{\max(0,\, b^2 - a^2 / 3)}$, a dla par `(U1, U0)`, `(U1, D)`, `(D, U0)` wypisać oczekiwany szum treningowy samej różnicy $\sqrt{a_A^2 + a_B^2}$ (dla pojedynczego treningu) oraz $\sqrt{(a_A^2 + a_B^2)/2}$ (dla średniej z dwóch powtórzeń) obok zaobserwowanego odchylenia między pulami.

3. **`e06-mac.sh` (funkcja `odp`, linie 39–43) oraz `e06-r620.sh` (pętla oceny, linie 53–58) — waga: ważna**  
   **Scenariusz błędu:** W E05 procesy na współdzielonym Macu były czterokrotnie zabijane przez OOM i wznawiane przez `z-ponawianiem.sh`. Jeśli `model.py odpowiadaj` zapisuje odpowiedzi liniowo do `$2` i zostanie przerwany w połowie testu, plik `$2` jest niepusty (`[ -s "$2" ]` jest prawdą). Przy ponowieniu `e06-mac.sh` wypisze `jest: $2`, pominie dokończenie inferencji, wpisze ucięty plik do `sumy.txt` i zakończy się kodem `0`. Analogicznie w `e06-r620.sh` przerwany `sprawdz.py` zostawi niepusty, niekompletny plik `.oceny.jsonl`, który przy ponownym uruchomieniu zostanie pominięty przez `[ -s "$O" ]`.  
   **Proponowana poprawka:** W obu skryptach zapisywać wyjście do `"$2.tmp"` / `"$O.tmp"` i wykonywać `mv` na docelową ścieżkę dopiero po kodzie wyjścia `0` programu Python (opcjonalnie weryfikując też zgodność liczby linii z plikiem zadań/wzorców).

4. **`krok-laptop.sh` (linie 11–14 i 19–20) — waga: ważna**  
   **Scenariusz błędu:** Mimo `set -eu` skrypt po cichu połyka błędy w trzech miejscach: (a) wywołania `e06-r620.sh` są rozdzielone średnikiem i kończą się `cat ... | cut` albo `grep ... | tail`, więc zdalna komenda zawsze zwraca `0` — w trybie `dane-u0w` skrypt nie zatrzyma się po błędzie i skopiuje na Maca stare lub brakujące pliki; (b) w obu potokach `tar ... | $M/... "... && shasum ... | grep -vc ': OK' || true"` końcowe `|| true` maskuje błędy `tar`, zerwanie SSH i niezgodność sum kontrolnych; (c) bez `pipefail` błąd po stronie nadawcy (`tar cf -`) również nie przerywa skryptu.  
   **Proponowana poprawka:** Zamiast `| grep -vc ': OK' || true` użyć bezpośrednio `shasum -a 256 -c ... >/dev/null` i `sha256sum -c ... >/dev/null` (zwracają `0` tylko gdy wszystkie sumy są poprawne); w zdalnych komendach z `e06-r620.sh` zapisać `rc=$?`, wypisać skrót logu i zakończyć `exit $rc`.

5. **`analiza.py` (sekcja `roznice_po_powtorzeniach`, linie 143–151) — waga: ważna**  
   **Scenariusz błędu:** Skrypt paruje `(U1, r)` z `(D, r)` i `(U0, r)` po numerze powtórzenia `r ∈ {0, 1, 2}` i liczy odchylenie oraz liczbę dodatnich na tych 9 parach. Zbiory `U0`, `U1` i `D` mają różną liczbę przykładów (361 / 415 / 724) i kroków (`D`: 240 vs 120), więc wspólny numer `ZT` nie paruje kolejności przykładów ani wsadów (a początkowy adapter LoRA daje wyjście zerowe niezależnie od ziarna). Wynikowa liczba dodatnich z 9 par i odchylenie zależą więc od przypadkowego przypisania numerów `r=1` i `r=2`.  
   **Proponowana poprawka:** Zamiast liczyć statystyki po arbitralnym parowaniu numerem `r`, podawać dla każdej puli zestawienie pojedynczych wyników wariantów oraz różnicę średnich (ewentualnie wszystkie $3 \times 3 = 9$ par w ramach każdej puli, łącznie 27, z jawną adnotacją o zależności obserwacji).

6. **`analiza.py` (Pytanie 1, linie 171–173, oraz Pytanie 2, linie 182–190) — waga: ważna**  
   **Scenariusz błędu:** W Pytaniu 1 warunek `p1["na_szablonach_nowych"] < 0` sprawdza wartość już zaokrągloną w `porownaj()` przez `round(nowe_srednia, 1)`. Jeśli prawdziwa średnia na szablonach zarezerwowanych wyniesie np. `-0,04` p.p., to `round(-0.04, 1)` daje `-0.0`, warunek `< 0` zwróci `False` i ujemny wynik przejdzie jako „utrzymany” (w Pytaniu 2 ten problem zauważono i użyto niezaokrąglonego `surowy[0] > 0`, tutaj nie). Ponadto przy odrzuceniu w `analiza.py` zostają niespójne pola w JSON-ie (`p1["warunki"]` ma wszystkie `True`, `przeniesienie_na_nowe_szablony` zostaje `False` zamiast `None`), a w Pytaniu 2 `porownaj()` zdąży wypisać na ekran `=> EFEKT`, zanim piąty warunek zmieni go na `False`.  
   **Proponowana poprawka:** Sprawdzać niezaokrągloną `nowe_srednia` (zwróconą z `porownaj()` lub policzoną przed zaokrągleniem), dopisać warunek `na_szablonach_nowych_nieujemna` do `p1["warunki"]` i ustawiać `przeniesienie_na_nowe_szablony = None`, gdy `efekt` jest zmieniany na `False`.

7. **`karta.md` („Kryterium”, „Co z wyniku wynika”) — waga: ważna**  
   **Scenariusz błędu:** Wyłączenie `r=0` z formalnego rozstrzygnięcia jest poprawne metodologicznie, ale karta nie przewiduje sprzeczności między `r=1, 2` a pełną próbą `r=0, 1, 2` na tych samych danych. W E05 ziarno 5 miało `U1 − D = −1,3`. Jeśli w E06 ziarno 5 da np. `+0,2` i `+0,4` (średnia z `r=1, 2`: `+0,3 > 0`), kryterium P2 może ogłosić „dwie rundy lepsze”, mimo że średnia ze wszystkich 3 równoprawnych treningów na tej samej puli będzie ujemna (`−0,23`).  
   **Proponowana poprawka:** Dopisać w karcie regułę interpretacyjną: formalne rozstrzygnięcie pochodzi z `r=1, 2`, ale pozytywny werdykt P1 lub P2 przy jednoczesnym niespełnieniu warunku znaku lub progu w pełnych trzech treningach (`r=0, 1, 2`) musi zostać opatrzony zastrzeżeniem o niestabilności i nie może być traktowany jako rozstrzygnięcie na korzyść dwóch rund.

8. **`karta.md` („Budżet”) — waga: ważna**  
   **Scenariusz błędu:** Budżet czasu Maca (8 h 50 min, limit 11 h) policzono z dolnych granic E05 (16 min dla U0/U1 i 34 min dla D), podczas gdy rzeczywiste czasy E05 wynosiły 16–19 min i 34–38 min. Przy realnej średniej (18 / 36 min) sam przebieg bez błędów zajmie ~9 h 45 min (w górnym wariancie ponad 10 h), więc już 2–3 restarty po OOM (w E05 były 4 na jednym etapie) przekroczą limit 11 h. Jeśli cała kolejka 9 wywołań `e06-mac.sh` pójdzie pod jednym `bez-gemmy.sh`, `gemma4:26b` nie wróci rano na czas.  
   **Proponowana poprawka:** Zaktualizować szacunek w karcie do 9,5–10,5 h i albo wydzielić `U0w` (ok. 1 h) do osobnego okna po nocy, albo uruchamiać `bez-gemmy.sh` osobno dla kolejnych bloków z twardym odcięciem czasowym przed porankiem (tak by niedokończone powtórzenie nie blokowało gemmy).

9. **`analiza.py` (linie 121–127 i 130–141) — waga: drobna**  
   **Scenariusz błędu:** (a) Pętla weryfikująca `ziarno` w `*.trening.stat.json` używa `if stat.exists():`, więc brak pliku `stat.json` (np. po ręcznym kopiowaniu) nie wywoła błędu nawet przy pełnym komplecie ocen; nie sprawdza też `U0w.trening.stat.json`. (b) W trybie `--czastkowe`, gdy tylko część pul ma już `r=1`, `sum(wewn)/len(wewn)` uśrednia wariancje o różnej liczbie stopni swobody, a `srednie` miesza średnie z 2 treningów z pojedynczymi wynikami E05, drukując je pod taką samą etykietą jak dla kompletu.  
   **Proponowana poprawka:** Przy `komplet == True` wymagać obecności `stat.json` dla każdego `(s, r, u)` (oraz dla `U0w`, gdy komplet `U0w` jest obecny), a w sekcji `rozrzut` liczyć ważoną wariancję wewnątrzgrupową $\sum (n_s - 1) s_s^2 / \sum (n_s - 1)$ i przy `--czastkowe` dopisywać liczbę powtórzeń `n_s` dla każdego ziarna.

## Odpowiedź prowadzącego (Claude Code, 16.12.2026)

Każdą uwagę sprawdziłem w kodzie. Poprawki weszły do karty i skryptów przed pierwszym przebiegiem;
program analizy przeszedł potem ponownie test na podstawionych plikach z E05 (kod 0).

1. **Przyjęta.** Karta mówi teraz wprost, że pytanie 0 mierzy szum treningu ucznia przy ustalonym G1,
   że w pytaniu 2 linia D ma uśredniony cały trening, a linia G1 + U1 tylko drugi etap, i że E06 nie
   odróżni puli od jednorazowego treningu G1 (wskazówką jest rozrzut D − U0).
2. **Przyjęta.** Hipoteza pytania 0 jest przepisana (jeden wariant 2–3 punkty, różnica dwóch treningów
   3–4). `analiza.py` podaje oszacowanie odchylenia między pulami po odjęciu `a²/n` oraz szum treningu
   w różnicy wariantów obok rozrzutu z E05.
3. **Odrzucona dla Maca, przyjęta ostrożnościowo dla R620.** `model.py` pisze odpowiedzi do `<out>.tmp`
   i robi `os.replace` po zakończeniu (`zakwas/model.py`, wiersze 111 i 134), więc przerwany przebieg nie
   zostawia uciętego pliku pod docelową nazwą. `sprawdz.py` tak nie robi; ocena w `e06-r620.sh` idzie teraz
   przez plik `.tmp`, a `analiza.py` i tak zatrzymuje się, gdy oceny nie pokrywają dokładnie zadań testu.
4. **Przyjęta.** `krok-laptop.sh` kończy się kodem błędu przy niezgodnych sumach i przy nieudanym etapie
   na R620 (bez `|| true`, z przekazaniem kodu zdalnego polecenia).
5. **Przyjęta.** Parowanie po numerze powtórzenia usunięte; analiza podaje w każdym ziarnie puli różnicę
   średnich i wszystkie pary treningów, z adnotacją, że pary są zależne.
6. **Przyjęta.** Warunek na szablonach zarezerwowanych w pytaniu 1 jest liczony na pełnej wartości
   i zapisany w `warunki`. Wydruk „EFEKT” z `porownaj` przed piątym warunkiem zostaje (wspólny kod),
   z dopiskiem, że rozstrzyga linia „ROZSTRZYGNIĘCIE”.
7. **Przyjęta.** W karcie jest zastrzeżenie o stabilności: dodatni wynik z nowych powtórzeń, który na
   wszystkich trzech treningach nie ma zgodnego znaku w każdym ziarnie puli albo średniej co najmniej
   równej progowi, zapisujemy jako niestabilny. Program dopisuje to sam.
8. **Częściowo.** Czasy sprawdziłem w plikach `stat.json` E05: U0 i U1 16,2–16,7 minuty, D 33,7–37,6,
   więc komplet to około 9 h, a nie 9,5–10,5 (19 minut w karcie E05 dotyczyło innych treningów). Limit
   11 h zostaje. Twardego odcięcia rano nie dodaję: każdy etap idzie osobno przez `bez-gemmy.sh`, gemma
   wraca między etapami, a U0w jest na końcu jako najmniej ważny.
9. **Przyjęta.** Przy komplecie `analiza.py` wymaga plików `stat.json` (także U0w); wariancja wewnątrz
   ziaren jest ważona stopniami swobody, a wydruk podaje liczbę treningów na ziarno.
