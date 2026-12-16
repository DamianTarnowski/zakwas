# Recenzja karty i skryptów E05 przed pierwszym przebiegiem

- **Kto:** Gemini 4 Neon (`gemini-4-neon-medium`), przez Antigravity CLI, tryb doradczy bez narzędzi.
- **Data:** 16.12.2026.
- **Oceniany stan:** drzewo robocze po commicie `64ac385` z pierwszą poprawką pul (zapisane potem jako
  `dbb9ed6`). W prompcie: `karta.md`, `e05.env`, `przygotuj-r620.sh`, `e05-mac.sh`, `e05-r620.sh`,
  `analiza.py`, `zakwas/porownanie.py`, `zakwas/dane_kod.py`.
- **Czy znał wyniki:** wyniki E03 i E04 w skrócie; wyników E05 nie ma (nic nie było uruchomione).
- **Zapis:** uwagi przepisane przez prowadzącego ze skróceniem; numeracja recenzenta.

## Uwagi

1. **(krytyczny wg recenzenta) Możliwa kolizja `id` między pulą A i B.** `przygotuj-r620.sh` sprawdza między
   pulami tylko `skrot`. Jeśli generator nie wpisuje ziarna do `id`, to `dane_kod.py polacz` (dane D)
   przerwie `po-g1` po 2,5 h pracy Maca, a `analiza.py` zbuduje zły zbiór oczekiwanych zadań D.
2. **(ważny) 1b zasłania wynik odwrotny.** Gdy U1 wygrywa na szablonach znanych (1b spełnione), a na
   całym teście cztery warunki zachodzą dla U0 − U1, karta i `analiza.py` ogłaszają „powtórzony tylko na
   szablonach znanych” i formalny wynik odwrotny znika.
3. **(ważny) Pytania 2 i 3 rozstrzygane tylko losowaniem zadań.** Karta sama mówi, że zadania z jednego
   szablonu nie są niezależne, a mimo to U1 − D i U1w − U0 mają werdykt z przedziału po zadaniach: jeden
   szablon zarezerwowany może dać fałszywy efekt, a rozrzut dziewięciu szablonów może ukryć prawdziwy.
4. **(ważny) Wznawianie po `[ -s plik ]`.** Jeśli `model.py` pisze odpowiedzi strumieniowo i zostanie
   zabity, wznowienie uzna ucięty plik za gotowy; to samo w `ocen` i `szerzej` na R620.
5. **(ważny) Pytanie 0.** Przy niepowtórzonym pytaniu 0 `analiza.py` drukuje pozostałe rozstrzygnięcia bez
   ostrzeżenia, choć karta mówi, że nie da się ich wtedy uczciwie odczytać. Do tego twardy warunek „na
   zarezerwowanych nie ujemna” może przy −0,5 punktu unieważnić cały eksperyment.
6. **(ważny) Budżet w pytaniach 2 i 3.** Flaga 5% tokenów jest tylko dla U1 wobec U0; nie ma porównania
   G1 + U1 z D ani U1w z U0. Brak też progu ostrzegawczego na pokrycie U1w: jeśli G1 straci 8–10% zadań
   M0, U1w − U0 zmierzy dobór zadań, a nie jakość rozwiązań.
7. **(drobny) Zaokrąglenie.** `na_szablonach_nowych < 0` jest liczone po zaokrągleniu do 0,1, więc −0,04
   przejdzie jako nieujemne; po zadziałaniu warunku w JSON-ie zostaje niespójny rekord.
8. **(drobny) `MIN_PRZYKLADOW` dla U1w blokuje trening D** w etapie `dodatki`, choć D od U1w nie zależy.
9. **(drobny) Martwa linia `WYKLUCZ=…`** w `przygotuj-r620.sh`, od razu nadpisywana.

## Odpowiedź prowadzącego (Claude Code, 16.12.2026)

Każdą uwagę sprawdziłem w kodzie. Przyjęte poprawki weszły do karty i `analiza.py` przed pierwszym
przebiegiem modelu; poprawioną analizę puściłem jeszcze raz na plikach E03 i E04 (kod 0).

1. **Odrzucona.** Generator nadaje `id` w postaci `k<ziarno generatora>-<rodzina>-<poziom>-<numer>`
   (`zadania_kod.py`, funkcja `generuj`), a pule mają różne ziarna (`7<S>01`, `8<S>01`), więc kolizji nie
   ma. Sprawdzone też w praktyce: `polacz` złożył dane z puli A E03 i puli B E04 (714, 724, 722 przykłady).
   Recenzent nie widział `zadania_kod.py`.
2. **Przyjęta.** Wynik odwrotny na całym teście ma teraz pierwszeństwo przed 1b (karta, „Rozstrzygnięcie
   pytania 1”; `analiza.py`), z dopiskiem, jeśli 1b jest przy tym spełnione.
3. **Przyjęta.** Pytania 2 i 3 dostały piąty warunek: 95% przedział z losowania całych szablonów na
   całym teście nie obejmuje zera. Pytanie 1a zostaje przy czterech warunkach, bo ma być tym samym
   kryterium co w E04; jego przedział po szablonach podajemy opisowo.
4. **Odrzucona dla Maca, częściowo zasadna dla R620.** `model.py` pisze do pliku `.tmp` i na końcu robi
   `os.replace`, więc ucięty plik odpowiedzi nie powstaje (tak działały wznowienia w E03 i E04). Sędzia na
   R620 pisze wprost do pliku ocen, ale tam nic nie przerywa pracy, a `analiza.py` kończy się błędem, gdy
   oceny nie pokrywają dokładnie zadań. Bez zmian.
5. **Przyjęta.** Pytanie 0 ma teraz trzy wyniki: „powtórzony”, „powtórzony bez przeniesienia” (cztery
   warunki spełnione, na zarezerwowanych różnica ujemna) i „niepowtórzony” (cztery warunki niespełnione).
   Tylko ten ostatni podważa odczyt reszty i wtedy `analiza.py` wypisuje ostrzeżenie pod rozstrzygnięciami.
6. **Przyjęta.** `analiza.py` liczy zliczone tokeny odpowiedzi G1 + U1 wobec D oraz U1w wobec U0 i odsetek
   zadań U0 obecnych w U1w; przekroczenie 5% albo pokrycie poniżej 95% trafia jako zastrzeżenie pod
   rozstrzygnięcie pytania 2 albo 3 (karta, „Kryterium”).
7. **Odrzucona.** Średnia trzech różnic na 180 zadaniach jest wielokrotnością 0,185 punktu, więc
   najmniejsza ujemna wartość to −0,2 po zaokrągleniu; zaokrąglenie nie może ukryć ujemnej różnicy.
8. **Odrzucona.** W E04 część wspólna miała 350–359 przykładów przy progu 90. Gdyby spadła poniżej 90,
   całe ziarno byłoby podejrzane, a pytania 2 i 3 i tak wymagają kompletu D i U1w w trzech ziarnach.
9. **Przyjęta.** Linia usunięta; nie miała wpływu na dane (test i pule nie były generowane ponownie).
