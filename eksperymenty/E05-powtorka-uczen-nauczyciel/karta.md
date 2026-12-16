# E05 — powtórka E04 na nowych ziarnach i nowym teście, z kontrolą budżetu całej linii

Karta z 16.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

Poprawka z 16.12.2026, także przed pierwszym przebiegiem modelu: w ośmiu szablonach o małej liczbie
różnych zadań pule mogą się pokrywać z pulami E03, E03a i E04 (sekcje „Liczby” i „Znane słabości”).
Pierwsza wersja karty wymagała pełnej rozłączności i generator zadań na niej stanął. Test powstał
za pierwszym razem i się nie zmienił (te same sumy kontrolne).

Druga poprawka z 16.12.2026, po recenzji Gemini (`recenzje/2026-12-16-gemini-karta-e05.md`), także przed
pierwszym przebiegiem modelu: w rozstrzygnięciu pytania 1 wynik odwrotny na całym teście ma pierwszeństwo
przed 1b; pytania 2 i 3 dostały piąty warunek (przedział z losowania całych szablonów); pytanie 0 ma
osobny wynik „powtórzony bez przeniesienia”; doszły zastrzeżenia o tokenach i pokryciu dla pytań 2 i 3.

Eksperyment zaprojektował Claude (model z chmury), a mały model jest obiektem badania. W nazewnictwie
konstytucji (punkty 2.4 i 9.9) to automatyzacja badań. O samodoskonaleniu wolno mówić tylko
w odniesieniu do samej pętli: G1 powstaje z danych M0, a U1 z danych G1.

## Po co

E04 dał małą dodatnią przesłankę: uczeń trenowany na sprawdzonych próbach ucznia z E03 (U1) miał 81,9%,
a uczeń trenowany na sprawdzonych próbach modelu wyjściowego (U0) 77,9%, czyli +4,0 punktu przy progu 3.
Karta E04 i konstytucja (2.1) wymagają powtórki, zanim w to uwierzymy. Wynik był kruchy z trzech powodów,
które ta karta adresuje:

1. Test był używany drugi raz, a nauczyciel G1 pochodził z E03. **Tu wszystko powstaje od nowa:** nowy
   test, nowe pule A i B, nowe ziarna, nowy G1.
2. Stała część efektu była na szablonach znanych (+4,4, +2,8, +4,7), a cały rozrzut pochodził
   z dziewięciu szablonów zarezerwowanych, na których zadania nie są niezależne. **Tu pytanie o szablony
   znane jest zapisane z góry**, a przedział liczymy także z losowania całych szablonów.
3. U1 korzystał pośrednio z puli A i z treningu G1, których U0 nie miał. Konstytucja (3.2) mówi, że
   wariant, który dostał więcej, niczego nie dowodzi. **Tu dochodzi wariant D:** jedna runda ze stałym
   nauczycielem na obu pulach i z dwa razy większą liczbą kroków.

Dochodzi też wariant U1w, który rozdziela dwie możliwe przyczyny przewagi U1: lepsze rozwiązania tych
samych zadań albo więcej rozwiązanych zadań (pytanie z opinii Codexa, `recenzje/2026-12-16-codex-wynik-e04.md`).

## Pytania i hipotezy

- **Pytanie 0 (powtórka E03):** czy runda samouczenia z weryfikatorem poprawia model (G1 wobec M0).
  Hipoteza: tak, o kilkanaście punktów, jak w E03 (+15,9).
- **Pytanie 1 (powtórka E04, pytanie główne projektu):** czy uczeń ulepszonego nauczyciela jest lepszy
  niż uczeń modelu wyjściowego (U1 wobec U0). Hipoteza z E04: tak, o około 4 punkty, przede wszystkim na
  szablonach znanych. Zgodnie z konstytucją (2.1) różnica może wyjść zerowa i to też będzie wynik.
- **Pytanie 2 (równy budżet całej linii):** czy dwie rundy (U1) dają więcej niż jedna runda ze stałym
  nauczycielem przy tej samej liczbie prób i kroków treningu (D). Hipotezy nie stawiam; spodziewam się
  braku różnicy albo przewagi D.
- **Pytanie 3 (skąd przewaga):** czy uczeń na rozwiązaniach G1 jest lepszy niż uczeń na rozwiązaniach M0,
  gdy obaj dostają te same zadania (U1w wobec U0). Hipoteza 5 z `WNIOSKI.md`: nie; przewaga U1 bierze się
  z dodatkowych zadań, które rozwiązał tylko G1.

## Środowisko (ustalone w E03, bez zmian)

- Zadania: model pisze metodę `Solve` w C# według opisu, sędzia na R620 kompiluje ją i uruchamia
  na 12 ukrytych wejściach w piaskownicy (`zakwas/sprawdz.py`, opis w karcie E03).
- Model wyjściowy M0: `mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit`.
- Szablony zadań: te same 36 co w E03 (27 znanych w pulach, 9 zarezerwowanych dla testu), ten sam generator.
  Jedyna zmiana w generatorze: szablon zarezerwowany `napisy-1-co-k` dostaje w ukrytych testach napisy
  do 24 znaków zamiast do 14, bo krótsze nie odróżniały rozwiązania ogólnego od takiego, które bierze dwa
  znaki (luka znaleziona po E04). Zmiana dotyczy tylko nowego testu; pul nie dotyka.
- Nauczyciel: 4 losowane próby na zadanie (temperatura 0,8, limit 320 tokenów). Do danych idzie
  pierwsza próba, która przeszła ukryte testy, jako sam kod w jednym bloku; jedno zadanie to jeden przykład.
- Trening: LoRA rangi 8 na wszystkich warstwach, wsad 8, tempo uczenia 1e-5 (stałe, Adam), strata tylko
  na odpowiedzi; 120 kroków, a w wariancie D 240.

## Warianty

| Nazwa | Dane treningowe (uczeń zawsze startuje od M0) | Kroki | Rola |
|---|---|---:|---|
| M0 | brak treningu | — | model wyjściowy (konstytucja 3.4) |
| G1 | pierwsze przyjęte próby M0 na puli A | 120 | po jednej rundzie; nauczyciel dla U1 |
| U0 | pierwsze przyjęte próby M0 na puli B | 120 | stały nauczyciel (3.4) |
| U1 | pierwsze przyjęte próby G1 na puli B | 120 | ulepszony nauczyciel |
| U1w | pierwsze przyjęte próby G1 na puli B, tylko dla zadań, które rozwiązał też M0 | 120 | te same zadania co U0, inny autor rozwiązań |
| D | pierwsze przyjęte próby M0 na pulach A i B razem (dane G1 i dane U0) | 240 | jedna runda z budżetem całej linii U1 |
| UG | rozwiązania wzorcowe pul A z E03; adaptery z E03 (ziarna 1, 2, 3), bez ponownego treningu | 120 | górna granica (3.4); patrz „Znane słabości” |

Część 1 karty to M0, UG, G1, U0, U1 (pytania 0 i 1). Część 2 to D i U1w (pytania 2 i 3). Część 2 rusza
po części 1 na tych samych ziarnach, bez względu na wynik części 1.

## Zmieniana rzecz

- Pytanie 1: kto losuje próby na puli B, M0 czy G1. Reszta jak w E04: ta sama pula, liczba prób,
  temperatura, ziarno losowania, model startowy, kroki, wsad, tempo uczenia i ziarno treningu.
- Pytanie 2: jak wydać ten sam budżet (3600 prób nauczyciela, 240 kroków treningu, dwie pule). U1: próby
  M0 na puli A, trening G1, próby G1 na puli B, trening U1. D: próby M0 na obu pulach i jeden trening
  240 kroków. D przechodzi przez swoje dane tyle razy, co U0 przez swoje (około 2,7), bo ma dwa razy więcej
  przykładów i dwa razy więcej kroków.
- Pytanie 3: kto napisał rozwiązanie. U1w ma zadania z części wspólnej (rozwiązane i przez M0, i przez
  G1) z rozwiązaniami G1. U0 ma wszystkie zadania rozwiązane przez M0 z rozwiązaniami M0; w E04 część
  wspólna stanowiła 97–99% danych U0 (350 z 360, 359 z 362, 357 z 365), więc osobnego ucznia „M0 na
  części wspólnej” nie trenuję.

## Przebieg

Trzy ziarna: 4, 5, 6 (E03 i E04 miały 1, 2, 3). Ziarno wyznacza pule A i B, losowanie prób i ziarno treningu.
Test jest wspólny. Skrypty: `przygotuj-r620.sh`, `e05-mac.sh`, `e05-r620.sh`, `analiza.py`.

1. R620: nowy test i pule (`przygotuj-r620.sh`).
2. Mac, etap `start`: M0 i trzy adaptery UG z E03 odpowiadają na nowy test; M0 losuje próby na pulach A.
3. R620, `po-starcie`: ocena; z pierwszych przyjętych prób powstają dane G1.
4. Mac, etap `g1 <S>`: trening G1, G1 na teście, próby M0 i G1 na puli B.
5. R620, `po-g1 <S>`: ocena; dane U0, U1, U1w i D.
6. Mac, etap `ucz <S>` (część 1): treningi U0 i U1, odpowiedzi na test. R620: `po-uczeniu <S>`.
7. Mac, etap `dodatki <S>` (część 2): treningi D i U1w, odpowiedzi na test. R620: `po-dodatkach <S>`.

Kolejność na Macu: `start`, potem `g1` dla trzech ziaren, potem `ucz` dla trzech ziaren, potem `dodatki`
dla trzech ziaren. Każdy etap idzie przez `bez-gemmy.sh` i `z-ponawianiem.sh` i pomija zrobioną pracę.

## Liczby (plik `e05.env`)

- Test: 360 zadań na szablonach znanych (ziarno generatora 9501) i 180 na zarezerwowanych (9502),
  po 40 i 20 na komórkę, jak w E03. Rozłączny z każdym zadaniem E03, E03a i E04.
- Pule A i B: po 450 zadań na ziarno (po 50 na komórkę), ziarna generatora `7<S>01` i `8<S>01`, tylko
  szablony znane. Rozłączne z nowym testem, z testem E03 i ze sobą (wszystkie sześć); sprawdza to
  `przygotuj-r620.sh`. W ośmiu szablonach, które mają za mało różnych zadań (lista `MALE` w skrypcie,
  np. `tablice-1-suma` ma ich 192), pule mogą powtarzać zadania z pul E03, E03a i E04; w pozostałych
  19 szablonach są rozłączne także z nimi. Skrypt wypisuje, ile zadań każdej puli już kiedyś było
  w tamtych zestawach. Kontrola przecieku jeszcze raz na Macu przed każdym treningiem.
- Nauczyciele: 4 próby na zadanie, temperatura 0,8; ziarno losowania `<S>1` na puli A i `<S>2` na puli B
  (to samo dla M0 i G1).
- Treningi: wsad 8, tempo uczenia 1e-5, ziarno `<S>`; 120 kroków, D 240.
- Ucznia trenujemy, gdy ma co najmniej 90 przykładów. Jeśli w którymś ziarnie G1, U0 albo U1 miałby
  mniej, tego ziarna nie trenujemy i komplet części 1 nie powstaje.
- Ocena: zachłanna, jedna odpowiedź na zadanie, limit 320 tokenów.

## Równy budżet (konstytucja 3.2)

- U0, U1, U1w: tyle samo prób nauczyciela na puli B (450 × 4) i tyle samo kroków przy tym samym wsadzie.
- U1 i D: tyle samo prób nauczyciela w całej linii (3600) i tyle samo kroków treningu w całej linii (240).
  Linia U1 zużywa te kroki na dwa modele (G1 i U1), D na jeden.
- Tokenów nie wyrównuję: trener liczy kroki, a nie tokeny, a długość przykładów wynika z tego, jak pisze
  nauczyciel. Dla każdego treningu podaję liczbę zliczoną przez pętlę treningu (tokeny odpowiedzi, na
  których liczona jest strata) i szacunek wszystkich przetworzonych tokenów, a dla prób nauczycieli
  liczbę wygenerowanych tokenów. Jeśli w którymś ziarnie zliczone tokeny U1 i U0 różnią się o ponad 5%,
  zapisuję zastrzeżenie przy rozstrzygnięciu pytania 1. W E04 było to −3,8%, +2,0% i +8,1%.

## Kryterium (konstytucja 3.5)

Rachunek: `analiza.py` na R620, wspólny kod `zakwas/porownanie.py`. Różnice liczymy osobno dla każdego
ziarna. „Cztery warunki” to, jak w E03 i E04: (1) różnica dodatnia w każdym z trzech ziaren, (2) średnia
co najmniej równa progowi, (3) średnia większa od odchylenia standardowego trzech różnic, (4) 95%
przedział średniej z losowania zadań testu nie obejmuje zera (10 000 losowań, warstwowo po części
znanej i zarezerwowanej, stałe ziarno).

- **Pytanie 0, G1 − M0 na całym teście, próg 5.** Wynik E03 uznajemy za powtórzony, gdy spełnione są
  cztery warunki. Karta E03 wymagała też, żeby średnia różnica na szablonach zarezerwowanych nie była
  ujemna; tutaj przy czterech warunkach i ujemnej różnicy na zarezerwowanych zapisujemy „powtórzony bez
  przeniesienia”, bo pytanie 0 sprawdza, czy środowisko działa jak w E03, a dziewięć szablonów ma duży
  rozrzut. „Niepowtórzony” znaczy: cztery warunki niespełnione.
- **Pytanie 1a, U1 − U0 na całym teście, próg 3.** Kryterium identyczne z kartą E04: cztery warunki
  i średnia różnica na szablonach zarezerwowanych nie ujemna.
- **Pytanie 1b, U1 − U0 na szablonach znanych (360 zadań), próg 3.** Cztery warunki liczone na tej
  części oraz piąty: 95% przedział z losowania całych szablonów (27 szablonów, 10 000 losowań) nie
  obejmuje zera. To hipoteza wyprowadzona z danych E04 i dlatego sprawdzana dopiero tutaj.
- **Rozstrzygnięcie pytania 1:**
  - 1a spełnione: „wynik E04 powtórzony na całym teście” (z dopiskiem, czy 1b też);
  - 1a niespełnione, a cztery warunki zachodzą dla U0 − U1 na całym teście: „wynik odwrotny na całym
    teście” (z dopiskiem, jeśli 1b jest przy tym spełnione);
  - inaczej, gdy 1b spełnione: „powtórzony tylko na szablonach znanych”;
  - inaczej: „niepowtórzony”. Wtedy piszemy, że nie wykazano, że uczeń jest lepszym nauczycielem w tym
    budżecie, i podajemy sześć różnic z E04 i E05 razem. Przesłanka z E04 przestaje być podstawą dalszych kart.
- **Pytania 2 i 3 mają pięć warunków:** cztery jak wyżej i piąty, że 95% przedział z losowania całych
  szablonów (36 szablonów, warstwowo, 10 000 losowań) nie obejmuje zera. To nowe pytania, więc dostają
  ostrzejsze kryterium od razu; pytanie 1a zostaje przy czterech, żeby było tym samym kryterium co w E04.
- **Pytanie 2, U1 − D na całym teście, próg 3, w obie strony.** Pięć warunków dla U1 − D: „dwie rundy
  lepsze niż jedna z podwojonym budżetem”. Pięć warunków dla D − U1: „jedna runda z podwojonym budżetem
  lepsza”. Inaczej: „nie wykazano różnicy”.
- **Pytanie 3, U1w − U0 na całym teście, próg 3, w obie strony.** Pięć warunków dla U1w − U0:
  „rozwiązania G1 uczą lepiej przy tych samych zadaniach”. Dla U0 − U1w: „uczą gorzej”. Inaczej:
  „nie wykazano różnicy”.
- Zastrzeżenia zapisywane przy rozstrzygnięciu pytań 2 i 3, jeśli zajdą w którymś ziarnie: zliczone
  tokeny odpowiedzi w treningach G1 i U1 razem różnią się od D o ponad 5% (pytanie 2); zliczone tokeny
  U1w różnią się od U0 o ponad 5% albo U1w ma mniej niż 95% zadań U0 (pytanie 3).
- Pytania 0 i 1 wymagają kompletu części 1 (G1, U0, U1 w trzech ziarnach), pytania 2 i 3 kompletu
  części 2 (D i U1w w trzech ziarnach). Bez kompletu pytanie zostaje bez rozstrzygnięcia.

Przeniesienia na szablony zarezerwowane ta karta nie rozstrzyga. Dziewięć szablonów daje za duży rozrzut
(E04: −6,1, +5,0, +12,8 między ziarnami). Podajemy różnicę i oba przedziały, bez werdyktu.

Opisowo, bez rozstrzygania (zapowiedziane tutaj, żeby nie były dopisywane po fakcie):

- skuteczność wszystkich wariantów na szablonach znanych i zarezerwowanych, po poziomach, rodzinach
  i szablonach, z rozkładem kategorii błędów;
- dla każdego porównania: przedział z losowania całych szablonów, średnia po pominięciu kolejno każdego
  szablonu (najmniejsza i największa), liczba zadań naprawionych i zepsutych;
- nauczyciele: trafność pojedynczej próby, zadania rozwiązane choć raz, część wspólna M0 i G1 na puli B,
  wygenerowane tokeny, odsetek przykładów, które padają na szerszych wejściach (narzędzie z E03b);
- U1 − U1w (co dają zadania rozwiązane tylko przez G1), D − U0 i D − G1 (co daje druga pula i dwa razy
  więcej kroków), U0 − G1 (ten sam przepis na innej puli), U1 − G1, U0 − M0, U1 − M0;
- sześć różnic U1 − U0 z E04 i E05 razem, na całym teście i na szablonach znanych (różne testy, więc
  tylko zestawienie, bez przedziału).

## Co z wyniku wynika

- Pytanie 1 powtórzone, pytanie 2 „dwie rundy lepsze”: pierwsza mocna przesłanka, że pokolenie
  pośrednie daje coś, czego nie daje sam większy budżet. Następny krok: trzecia generacja (przyspieszenie
  z sekcji 4 konstytucji).
- Pytanie 1 powtórzone, pytanie 2 „nie wykazano różnicy” albo „jedna runda lepsza”: uczeń jest lepszym
  nauczycielem niż model wyjściowy, ale tyle samo albo więcej daje wydanie tego budżetu na stałego
  nauczyciela. To wynik, którego konstytucja się spodziewa: przyrost bez przyspieszenia.
- Pytanie 1 niepowtórzone: wynik E04 był przypadkiem w granicach rozrzutu ziaren. Zostaje wynik E03
  (jedna runda działa), o ile powtórzy się pytanie 0.
- Pytanie 0 niepowtórzone (cztery warunki niespełnione): środowisko nie odtwarza E03 na nowych
  zadaniach; wtedy żadnego z pozostałych pytań nie da się uczciwie odczytać i w wyniku piszemy to wprost.
- Pytanie 3 mówi, gdzie szukać dalej: w jakości rozwiązań nauczyciela czy w liczbie zadań, które umie
  rozwiązać.

## Budżet

Tempo zmierzone w E03 i E04: 1800 prób na puli około 10 minut, trening 120 kroków 16 minut, odpowiedzi
jednego wariantu na test 4 minuty.

- Etap `start`: M0 i trzy UG na teście (16 min), próby M0 na trzech pulach A (30 min).
- Etap `g1`, na ziarno: trening (16), test (4), próby M0 i G1 na puli B (20): 40 min; razem 120 min.
- Etap `ucz`, na ziarno: dwa treningi (32) i dwa testy (8): 40 min; razem 120 min.
- Etap `dodatki`, na ziarno: trening 240 kroków (32), trening 120 kroków (16), dwa testy (8): 56 min;
  razem 168 min.
- **Część 1: około 4 h 50 min, limit 6,5 h Maca. Część 2: około 2 h 50 min, limit 3,5 h Maca.** Liczy się
  czas od startu do końca etapów razem z czekaniem po przerwaniach. Przekroczenie limitu zapisujemy
  w odstępstwach; nie przerywamy etapu w połowie i nie uzależniamy przerwania od wyników.
- Dysk na Macu: do 1 GB (15 adapterów po 35 MB i pliki odpowiedzi). R620: minuty. Chmura: 0 zł.

Przebieg wypada w dzień. Mac jest współdzielony: cudze żądanie do Ollamy potrafi wczytać gemmę i zabić
trening (zasada 14 w `WNIOSKI.md`), a nasze zdjęcie gemmy przerywa cudze żądania. Etapy idą przez
`z-ponawianiem.sh`; liczbę podejść i przerw zapisujemy w dzienniku.

## Czego E05 nie rozstrzyga

- **Przeniesienia na nowe szablony.** Patrz „Kryterium”.
- **Przyspieszenia.** To nadal jedna para generacji.
- **Skąd dokładnie przewaga, jeśli będzie.** U1w oddziela autora rozwiązań od doboru zadań, ale nie
  oddziela liczby przykładów od ich trudności: zadania rozwiązane tylko przez G1 to zarazem „więcej
  danych” i „trudniejsze dane”.
- **Innych modeli, budżetów i środowisk.** Szablony są te same co w E03 i E04, więc to powtórka na
  nowych zadaniach i ziarnach, a nie na nowym rodzaju zadań.

## Znane słabości

- Te same 36 szablonów i ten sam podział na znane i zarezerwowane co w E03 i E04. Decyzje podjęte po
  obejrzeniu tamtych wyników (pytanie 1b, wariant D, U1w) są dopasowane do tego środowiska.
- Część zadań w nowych pulach była już w pulach E03, E03a albo E04 (osiem szablonów o małej liczbie
  różnych zadań, np. „suma elementów spełniających warunek”; liczby podaje wynik). Przecieku to nie
  tworzy: test jest rozłączny ze wszystkim, a każdy uczeń startuje od M0. Ale E05 nie jest przez to
  w pełni niezależny od E04 na poziomie danych.
- UG to adaptery z E03: inne pule (A z E03), inne ziarna treningu. Służą jako grupa „cudze rozwiązania”
  wymagana przez konstytucję (3.4); do żadnego kryterium nie wchodzą i nie są parowane z ziarnami E05.
  Ich dane treningowe są sprawdzane kontrolą przecieku wobec nowego testu.
- Trzy ziarna to minimum. W E04 odchylenie różnic U1 − U0 między ziarnami wynosiło 3,3 punktu na całym
  teście i 1,1 na szablonach znanych. Prawdziwa różnica około 3–4 punktów ma realną szansę nie przejść
  kryterium 1a z samego rozrzutu; dlatego przy wyniku „niepowtórzony” podajemy też zestawienie z E04.
- Próg 3 punktów w pytaniu 1b jest przeniesiony z całego testu; na 360 zadaniach to 11 zadań.
- Budżet tokenów nie jest wyrównany (patrz „Równy budżet”).
- U1w ma o kilka procent mniej przykładów niż U0 (tylko część wspólna), przy tej samej liczbie kroków.
- D ma dwa razy więcej kroków w jednym modelu; linia U1 ma te same kroki w dwóch modelach, z których
  oceniany jest drugi. „Równy budżet” znaczy tu równe zużycie prób i kroków, a nie równą liczbę kroków
  w ocenianym modelu.
- 12 ukrytych wejść nie dowodzi poprawności (E03b: około 1% błędnie przyjętych przykładów).
- Przebieg w dzień na współdzielonym Macu; przerwany trening zaczyna się od nowa z tym samym ziarnem.
- Model ma wagi w 4 bitach, trening to LoRA.

## Wynik

(dopisujemy po przebiegach)
