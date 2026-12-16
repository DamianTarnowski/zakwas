# E04 — czy uczeń jest lepszym nauczycielem (pisanie kodu z ukrytymi testami)

Karta z 16.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

Eksperyment zaprojektował Claude (model z chmury), a mały model jest obiektem badania. W nazewnictwie
konstytucji (punkty 2.4 i 9.9) to automatyzacja badań. O samodoskonaleniu wolno mówić tylko
w odniesieniu do samej pętli: G1 powstał z danych M0, a U1 powstaje z danych G1.

To jest E1 z konstytucji (punkt 6.1) w środowisku z E03. Szkic `eksperymenty/E01-uczen-nauczyciel`
dotyczył zadań „co wypisze program” i nigdy nie został uruchomiony; układ wariantów i kryterium
biorę z niego (recenzja: `recenzje/2026-12-15-gemini-karta-e1.md`), a środowisko, liczby i tempo
uczenia z E03 i E03a.

## Warunek startu

Kartę uruchamiamy tylko wtedy, gdy E03 na komplecie trzech ziaren da efekt w pytaniu 1 (runda
samouczenia z weryfikatorem poprawia model). W chwili pisania karty znane jest ziarno 1 (SW 79,3%
wobec M0 63,1%); ziarna 2 i 3 trwają. Jeśli E03 skończy się brakiem efektu, E04 się nie odbywa,
a w wyniku zostaje jedno zdanie o tym.

## Pytanie i hipoteza

Pytanie z konstytucji: czy przy równym budżecie model po jednej rundzie samouczenia jest lepszym
nauczycielem następnej generacji niż model wyjściowy.

Hipoteza: uczeń, któremu sprawdzonych rozwiązań dostarcza G1, ma na zamrożonym teście wyższą
skuteczność niż uczeń, któremu dostarcza ich M0. Zgodnie z punktem 2.1 konstytucji różnica może
wyjść zerowa i to też będzie wynik.

## Środowisko (ustalone w E03)

- Zadania: model pisze metodę `Solve` w C# według opisu, sędzia na R620 kompiluje ją i uruchamia
  na 12 ukrytych wejściach w piaskownicy (`zakwas/sprawdz.py`, opis w karcie E03).
- Model wyjściowy M0: `mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit`.
- Test: zamrożony test E03 (360 zadań na szablonach znanych, 180 na zarezerwowanych). M0 ma na nim 63,1%.
- Nauczyciel: 4 losowane próby na zadanie (temperatura 0,8, limit 320 tokenów). Do danych idzie
  pierwsza próba, która przeszła ukryte testy, jako sam kod w jednym bloku; jedno zadanie to jeden przykład.
- Trening: LoRA rangi 8 na wszystkich warstwach, 120 kroków, wsad 8, tempo uczenia 1e-5 (z kalibracji
  E03a), strata tylko na odpowiedzi.

## Warianty

| Nazwa | Co to jest | Rola według konstytucji (3.4, 6.1) |
|---|---|---|
| M0 | model wyjściowy bez treningu; pomiar z E03 | wyjściowy |
| G1 | uczeń M0 na puli A z danymi od M0; to jest uczeń SW z E03, tego samego ziarna, bez ponownego treningu | po jednej rundzie |
| U0 | uczeń M0 na puli B z danymi od M0 | druga runda, stały nauczyciel |
| U1 | uczeń M0 na puli B z danymi od G1 | druga runda, ulepszony nauczyciel |
| UG | uczeń M0 na rozwiązaniach wzorcowych puli A; pomiar z E03, bez ponownego treningu | górna granica; patrz „Znane słabości” |

U0 i U1 startują od M0. Tak konstytucja definiuje zdolność nauczyciela (sekcja 4).

## Zmieniana rzecz

Jedna: kto losuje próby na puli B, M0 czy G1. U0 i U1 mają tę samą pulę B, tę samą liczbę prób
nauczyciela, tę samą temperaturę i ziarno losowania, ten sam model startowy, te same kroki, wsad,
tempo uczenia i ziarno treningu.

## Przebieg jednego ziarna

1. G1 ziarna S istnieje: adapter `adaptery/e03-z<S>/SW` na Macu (pula A to pula E03 tego ziarna).
   Skrypty sprawdzają, że trenowano go tym samym przepisem co U0 i U1 i że jest tym adapterem,
   którego ocena leży w wynikach E03; sumę kontrolną adaptera zapisujemy przed próbami.
2. Na świeżej puli B po 4 próby losują M0 i G1.
3. Sędzia ocenia próby. Z pierwszych przyjętych prób M0 powstają dane U0, z prób G1 dane U1.
4. U0 i U1 trenują i odpowiadają zachłannie na cały test.

Trzy ziarna: 1, 2, 3. Ziarno wyznacza G1, pulę B, losowanie prób i ziarno treningu. Test jest wspólny.

## Liczby (plik `e04.env`)

- Pula B: 450 zadań na ziarno (po 50 na komórkę), ziarno generatora `6<S>01`, tylko szablony znane.
  Rozłączna z testem, z pulami A i zestawem dymnym E03, z zestawem kalibracyjnym E03a i z pozostałymi
  pulami B (sprawdza `przygotuj-r620.sh`). Kontrola przecieku jeszcze raz na Macu przed każdym treningiem.
- Nauczyciele: 4 próby na zadanie, temperatura 0,8, ziarno losowania `<S>2` dla obu.
- Trening U0 i U1: 120 kroków, wsad 8, tempo uczenia 1e-5, ziarno `<S>`. Tak samo trenowano G1.
- Ucznia trenujemy, gdy ma co najmniej 90 przykładów (jak w E03). Jeśli w którymś ziarnie któryś
  nauczyciel da mniej, tego ziarna nie trenujemy i komplet nie powstaje.
- Ocena: zachłanna, jedna odpowiedź na zadanie, limit 320 tokenów.

## Równy budżet (konstytucja 3.2)

- U0 i U1: tyle samo prób nauczyciela (450 × 4) i tyle samo kroków treningu przy tym samym wsadzie.
- Liczba przykładów i ich długość mogą się różnić, bo wynikają z tego, co nauczyciel rozwiązał i jak
  pisze. To jest mierzony skutek zmiany nauczyciela. W wyniku podajemy liczbę przykładów, liczbę
  przejść przez dane, przetworzone tokeny i czas obu treningów oraz tokeny wygenerowane przez
  obu nauczycieli.
- G1 kosztował pulę A i jeden trening. Porównanie U1 z U0 jest więc równe w budżecie jednej rundy
  nauczania, a nie w budżecie całej linii. Patrz „Czego E04 nie rozstrzyga”.

## Kryterium (konstytucja 3.5)

Miara główna: różnica skuteczności U1 − U0 na całym teście (540 zadań, ocena zachłanna), osobno dla
każdego ziarna. Liczy ją `analiza.py` na R620 tym samym rachunkiem co E03 (`zakwas/porownanie.py`).

- **Efekt dodatni** (G1 jest lepszym nauczycielem) wymaga wszystkich czterech warunków:
  1. U1 > U0 w każdym z trzech ziaren;
  2. średnia różnica co najmniej 3 punkty procentowe;
  3. średnia różnica większa od odchylenia standardowego trzech różnic między ziarnami;
  4. 95% przedział średniej różnicy z losowania zadań testu nie obejmuje zera (10 000 losowań,
     warstwowo po części znanej i nowej, stałe ziarno).
- **Efekt ujemny:** te same cztery warunki dla U0 − U1.
- **Brak efektu:** każdy inny układ. Nie dopowiadamy wtedy trendu.
- **Dodatkowy warunek efektu dodatniego** (ten sam co w pytaniu 1 karty E03): średnia różnica na
  szablonach zarezerwowanych nie może być ujemna. Przyrost na szablonach znanych okupiony pogorszeniem
  na nowych to brak efektu.
- **Przeniesienie:** przy efekcie dodatnim podajemy, czy przenosi się na szablony zarezerwowane, regułą
  z E03: na 180 zadaniach z tych szablonów średnia różnica co najmniej 3 punkty i przedział bez zera.
  Inaczej wynik nazywamy „efektem dodatnim bez potwierdzonego przeniesienia”.
- Rozstrzygnięcie wymaga kompletu: U0 i U1 w każdym z trzech ziaren.

Wynik dodatni z jednego uruchomienia trzech ziaren traktujemy jako przesłankę. Zanim w niego
uwierzymy, powtarzamy go na nowych ziarnach (konstytucja 2.1).

Opisowo, bez rozstrzygania (zapowiedziane tutaj, żeby nie były dopisywane po fakcie):

- skuteczność M0, G1, U0, U1 i UG osobno na szablonach znanych i zarezerwowanych, po poziomach,
  rodzinach i szablonach, z rozkładem kategorii błędów;
- nauczyciele na puli B: trafność pojedynczej próby, odsetek zadań rozwiązanych choć raz, liczba
  przykładów (także po szablonach), część wspólna zadań rozwiązanych przez obu, wygenerowane tokeny;
- odsetek przykładów w danych U0 i U1, które padają na szerszych wejściach (narzędzie z E03b);
- U0 − G1: obaj są uczniami M0 z danymi od M0, tylko na innych pulach i z innym losowaniem prób,
  więc ta różnica pokazuje, ile zmienia sama pula razem z losowaniem;
- U1 − G1 (uczeń wobec swojego nauczyciela), U0 − M0, U1 − M0, UG − U1.

## Co z wyniku wynika

- Efekt dodatni: pierwsza przesłanka, że w tym środowisku uczeń jest lepszym nauczycielem. Następna
  karta powtarza to na nowych ziarnach i dodaje dwa warianty, których tu nie ma: dane G1 przycięte do
  liczby przykładów M0 oraz jedną rundę z podwojonym budżetem (pule A i B razem, 240 kroków).
- Brak efektu: runda samouczenia poprawia model, ale nie poprawia jego zdolności nauczania w tym
  budżecie. To wynik, którego konstytucja się spodziewa (plateau po pierwszej generacji).
- Efekt ujemny: dane od G1 uczą gorzej niż dane od M0, na przykład dlatego, że są mniej różnorodne.
  Opis (liczba przykładów, szablony) mówi wtedy, gdzie szukać.

## Budżet

Tempo zmierzone w E03: 1800 prób na puli to około 10 minut, trening 120 kroków 16 minut, odpowiedzi
na test 3 minuty.

- Próby obu nauczycieli na trzech pulach B: około 60 minut (jeden etap na Macu).
- Trzy ziarna po dwa treningi i dwie oceny: około 115 minut (drugi etap; każde ziarno osobno przez
  `bez-gemmy.sh`, więc między ziarnami gemma wraca).
- **Całość: do 4 godzin Maca ze zdjętą gemmą.** Dysk na Macu: do 0,5 GB. R620: minuty. Chmura: 0 zł.

## Czego E04 nie rozstrzyga

- **Budżetu całej linii.** U1 korzysta pośrednio z puli A i z treningu G1. Pytanie „czy dwie rundy
  są lepsze niż jedna runda z dwa razy większym budżetem” wymaga dodatkowego wariantu i osobnej karty.
- **Skąd bierze się różnica.** Lepszy nauczyciel rozwiązuje więcej zadań, a liczba kroków jest stała,
  więc U1 ma więcej różnych przykładów i widzi każdy rzadziej niż U0. E04 nie rozdziela liczby
  przykładów, ich składu (które szablony) i jakości.
- **Przyspieszenia.** To jedna para generacji.
- **Innych modeli, budżetów i środowisk.**

## Znane słabości

- G1 nie jest trenowany na nowo: to uczeń SW z E03. Jego wynik na teście był znany przed napisaniem
  tej karty (ziarno 1) albo będzie znany przed jej uruchomieniem (ziarna 2 i 3). Na porównanie U1
  z U0 to nie wpływa, bo żaden z nich jeszcze nie istnieje, ale test E03 jest używany drugi raz,
  a każda decyzja podjęta po obejrzeniu jego wyników trochę się do niego dopasowuje. Tempo uczenia
  wybrano na zestawie dymnym, nie na teście. Powtórka na nowych ziarnach powinna dostać nowy test.
- UG pochodzi z E03 (pula A, nie B). W ziarnie 1 E03 miał 98,3% na szablonach znanych i 42,8% na
  zarezerwowanych (M0: 53,9%), więc na całym teście nie jest górną granicą, tylko kontrolą „cudze
  rozwiązania”. Zostaje, bo konstytucja (3.4) wymaga tej grupy; do kryterium nie wchodzi.
- Pule A i B są z tych samych szablonów. G1 widział w treningu rozwiązania zadań o innych
  parametrach z tych samych szablonów, więc jego próby na puli B są po części odtworzeniem wyuczonych
  wzorów. Tak wygląda samouczenie na stałym rozkładzie zadań; przeniesienie mierzą szablony zarezerwowane.
- Dane U1 mogą być mniej różnorodne niż dane U0 (G1 był dostrajany do pierwszych przyjętych prób M0).
  Podajemy liczbę przykładów po szablonach; różnorodności kodu ta karta nie mierzy.
- 12 ukrytych wejść nie dowodzi poprawności. W E03b błędnie przyjętych było około 1% przykładów
  samouczenia od M0; dla G1 mierzymy to tutaj.
- Stała liczba kroków przy różnej liczbie przykładów może faworyzować jedną ze stron. Podajemy liczbę
  przejść przez dane i stratę na początku i na końcu obu treningów.
- Trzy ziarna to minimum. Mała różnica zginie w rozrzucie.
- Model ma wagi w 4 bitach, trening to LoRA przez 120 kroków.

## Wynik

Dopisane 16.12.2026; tego samego dnia poprawione po opinii Codexa
(`recenzje/2026-12-16-codex-wynik-e04.md`): zastrzeżenie o tokenach treningu w ziarnie 3 (punkt 8)
i sprawdzenie szablonu `napisy-1-co-k` (punkt 1). Liczby i rozstrzygnięcie bez zmian. Kod przebiegu:
commit `0aa8775` (tor i analiza) oraz `f962242` (ponawianie etapu na Macu). Surowe odpowiedzi, dane treningowe, oceny i logi: R620 `/mnt/ssd/zakwas/wyniki/E04`, adaptery:
Mac `~/zakwas/adaptery/e04-z{1,2,3}`, sumy kontrolne w `sumy.txt`. Zestawienie liczy `analiza.py`
(`wyniki/E04/zestawienie.json` i `zestawienie.txt`), liczby opisowe `opis.py` (`wyniki/E04/opis.txt`).

### Rozstrzygnięcie

**Efekt dodatni bez potwierdzonego przeniesienia na szablony zarezerwowane.** Uczeń trenowany na
sprawdzonych próbach G1 (ucznia z E03) rozwiązuje średnio 81,9% testu, a uczeń trenowany na sprawdzonych
próbach modelu wyjściowego 77,9%. Różnica U1 − U0 wynosi +0,9, +3,5 i +7,4 punktu w kolejnych ziarnach,
średnio +4,0 przy progu 3; odchylenie między ziarnami 3,3; przedział [+1,9; +6,0]. Wszystkie cztery warunki
z karty są spełnione, dwa z nich o włos (średnia wobec progu i średnia wobec odchylenia). Na szablonach
zarezerwowanych średnio +3,9 punktu, ale przedział [−0,9; +8,7] obejmuje zero.

Zgodnie z kartą to przesłanka, a nie ustalony wynik: jedno uruchomienie trzech ziaren, na teście używanym
drugi raz. Zanim w nią uwierzymy, trzeba ją powtórzyć na nowych ziarnach i nowym teście.

Zastrzeżenie do równego budżetu: w ziarnie 3, które daje największą różnicę, U1 trenował na 8,1% większej
liczbie tokenów odpowiedzi niż U0 (punkt 8 niżej). To więcej niż 5%, które zapowiedziałem jako granicę
w odpowiedzi na opinię Codexa po E03.

| Wariant | Test (540) | Znane (360) | Nowe (180) | Poziom 1 | Poziom 2 | Poziom 3 | Nie kompiluje się |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 63,1% | 67,8% | 53,9% | 68,3% | 67,8% | 53,3% | 21 |
| G1 (SW z E03), ziarno 1 | 79,3% | 87,2% | 63,3% | 78,9% | 86,1% | 72,8% | 1 |
| G1, ziarno 2 | 79,1% | 88,1% | 61,1% | 77,8% | 82,8% | 76,7% | 3 |
| G1, ziarno 3 | 78,7% | 82,5% | 71,1% | 82,8% | 90,6% | 62,8% | 8 |
| U0, ziarno 1 | 78,3% | 86,1% | 62,8% | 73,3% | 86,1% | 75,6% | 16 |
| U0, ziarno 2 | 77,0% | 87,2% | 56,7% | 73,3% | 86,1% | 71,7% | 2 |
| U0, ziarno 3 | 78,3% | 86,1% | 62,8% | 75,6% | 82,8% | 76,7% | 5 |
| U1, ziarno 1 | 79,3% | 90,6% | 56,7% | 78,9% | 83,3% | 75,6% | 0 |
| U1, ziarno 2 | 80,6% | 90,0% | 61,7% | 78,3% | 85,6% | 77,8% | 12 |
| U1, ziarno 3 | 85,7% | 90,8% | 75,6% | 88,3% | 88,9% | 80,0% | 2 |
| UG (z E03), ziarno 1 | 79,8% | 98,3% | 42,8% | 82,8% | 71,1% | 85,6% | 23 |
| UG, ziarno 2 | 81,9% | 97,5% | 50,6% | 86,1% | 81,1% | 78,3% | 7 |
| UG, ziarno 3 | 82,8% | 95,0% | 58,3% | 84,4% | 81,7% | 82,2% | 19 |

| Porównanie | Różnice po ziarnach | Średnia | Próg | Odchylenie między ziarnami | 95% przedział | Nowe szablony |
|---|---|---:|---:|---:|---|---|
| **główne: U1 − U0** | +0,9 / +3,5 / +7,4 | +4,0 | 3 | 3,3 | [+1,9; +6,0] | +3,9, przedział [−0,9; +8,7] |
| opisowo: U0 − M0 | +15,2 / +13,9 / +15,2 | +14,8 | brak | 0,7 | [+11,7; +18,0] | +6,9, przedział [+2,0; +11,9] |
| opisowo: U1 − M0 | +16,1 / +17,4 / +22,6 | +18,7 | brak | 3,4 | [+15,3; +22,2] | +10,7, przedział [+4,6; +16,9] |
| opisowo: U0 − G1 | −0,9 / −2,0 / −0,4 | −1,1 | brak | 0,8 | [−3,1; +0,9] | −4,4, przedział [−8,7; −0,4] |
| opisowo: U1 − G1 | 0,0 / +1,5 / +7,0 | +2,8 | brak | 3,7 | [+0,9; +4,8] | −0,6, przedział [−5,0; +3,9] |
| opisowo: UG − U1 | +0,6 / +1,3 / −3,0 | −0,4 | brak | 2,3 | [−3,3; +2,7] | −14,1, przedział [−21,5; −6,9] |

Nauczyciele na puli B (450 zadań, 4 próby, temperatura 0,8) i treningi uczniów (120 kroków, wsad 8,
tempo uczenia 1e-5):

| Ziarno | Pojedyncza próba M0 / G1 | Rozwiązane choć raz M0 / G1 | Przykłady U0 / U1 | Zadania: obaj / tylko M0 / tylko G1 | Błędnie przyjęte w danych U0 / U1 | Tokeny prób M0 / G1 (tys.) | Tokeny treningu U0 / U1 (tys.) | Przejścia przez dane U0 / U1 |
|---|---|---|---|---|---|---|---|---|
| 1 | 54,2% / 80,2% | 80,0% / 92,2% | 360 / 415 | 350 / 10 / 65 | 9 (2,5%) / 1 (0,2%) | 123 / 121 | 189 / 187 | 2,67 / 2,31 |
| 2 | 55,2% / 83,0% | 80,4% / 93,6% | 362 / 421 | 359 / 3 / 62 | 8 (2,2%) / 4 (1,0%) | 124 / 130 | 188 / 190 | 2,65 / 2,28 |
| 3 | 55,2% / 86,1% | 81,1% / 94,4% | 365 / 425 | 357 / 8 / 68 | 6 (1,6%) / 2 (0,5%) | 126 / 139 | 188 / 197 | 2,63 / 2,26 |

Strata na końcu treningu: U0 0,07, U1 0,04–0,05. Każdy trening trwał 16–17 minut.

### Co z tego widać

1. **Efekt jest mały i kruchy.** Średnia +4,0 jest o punkt nad progiem i tylko trochę większa od
   odchylenia między ziarnami (3,3). Po pominięciu jednego szablonu (`napisy-1-co-k`, zarezerwowany)
   średnia na całym teście spada do +2,6, czyli pod próg; przy pomijaniu pozostałych zostaje między
   +3,4 a +5,2 (`opis.py`). Ziarno 1 daje +0,9, czyli tyle, ile zmienia sama pula (punkt 4).
   Ukryte testy tego szablonu mają lukę (uwaga Codexa): przy dużym kroku napisy są za krótkie, żeby
   odróżnić rozwiązanie ogólne od takiego, które bierze dwa znaki. Przyjęte odpowiedzi U1 w ziarnach
   2 i 3 (11 i 20) obejrzałem: wszystkie są ogólną pętlą, więc luka tego wyniku nie tworzy.
2. **Stała część efektu jest na szablonach znanych.** Tam U1 − U0 wynosi +4,4, +2,8 i +4,7 punktu
   (średnio +4,0, odchylenie 1,1, przedział [+2,1; +6,0]); naprawione i zepsute zadania U1 wobec U0:
   27 / 11, 19 / 9, 18 / 1. Na szablonach zarezerwowanych różnica skacze: −6,1, +5,0, +12,8
   (20 / 31, 30 / 21, 43 / 20). Cały rozrzut między ziarnami pochodzi więc z szablonów zarezerwowanych.
   Tego podziału karta nie miała w kryterium; to opis (`szerzej.py`), nie rozstrzygnięcie.
3. **Skąd przyrost na szablonach znanych.** G1 rozwiązuje 62–68 zadań puli, których M0 nie rozwiązał
   w czterech próbach, a M0 tylko 3–10 takich, których nie rozwiązał G1. Dodatkowe przykłady są
   w szablonach, z którymi M0 ma kłopot (średnio po ziarnach `napisy-2-pary` 6,7 → 15,7,
   `napisy-3-slowo-max` 7,0 → 15,3, `napisy-3-seria` 11,3 → 17,0, `liczby-3-ciag` 11,0 → 16,0), i tam
   U1 wypada lepiej od U0 (`liczby-2-budowa` 57% → 83%, `liczby-3-ciag` 74% → 90%, `napisy-3-seria`
   64% → 87%, `napisy-3-slowo-max` 77% → 92%). Zgodnie z kartą E04 nie rozdziela liczby przykładów,
   ich składu i jakości.
4. **Tło do porównań.** U0 i G1 to ten sam przepis (uczeń M0 na próbach M0), tylko na innej puli
   i z innym losowaniem prób. Różnią się o −0,9, −2,0 i −0,4 punktu. Różnice rzędu 1–2 punktów mieszczą
   się więc w tym, co zmienia sama pula.
5. **Szablony zarezerwowane zachowują się skokowo.** Wynik na jednym szablonie potrafi zmienić się
   o kilkanaście zadań z 20 między ziarnami (`tablice-2-rozstep`: U0 20, 16, 6, U1 6, 8, 20;
   `napisy-1-co-k`: U0 3, 4, 5, U1 5, 11, 20; `tablice-3-drugi`: U0 14, 7, 14, U1 3, 4, 11). Dziewięć
   szablonów po 20 zadań to w praktyce dziewięć obserwacji, a przedział liczony z losowania zadań
   traktuje je jak 180 niezależnych. Niepewność na tej części jest większa, niż pokazuje przedział.
6. **Druga runda niewiele dodaje ponad pierwszą.** U1 − G1 to 0,0, +1,5 i +7,0 punktu (średnio +2,8).
   U1 ma średnio 81,9%, tyle co uczeń na rozwiązaniach wzorcowych z E03 (81,5%), przy czym na szablonach
   zarezerwowanych jest od niego lepszy o 14,1 punktu.
7. **Dane od G1 są czystsze.** Wśród przykładów U0 na szerszych wejściach pada 1,6–2,5%, wśród
   przykładów U1 0,2–1,0%. W E03b dla M0 na pulach A było to 0,8–1,4%; na pulach B M0 wypada gorzej.
8. **Budżet.** Liczba kroków i przykładów na krok jest równa. Tokeny w tabeli wyżej to szacunek
   (średnia długość przykładu razy liczba przykładów w treningu): U1 wobec U0 −1,3%, +1,2%, +4,3%.
   Pętla treningu zlicza naprawdę tylko tokeny odpowiedzi, na których liczona jest strata: U0 70,5 /
   68,0 / 70,4 tys., U1 67,9 / 69,4 / 76,1 tys., czyli −3,8%, +2,0% i +8,1%. W ziarnie 3 to więcej niż
   5%. Próby G1 to −1,9%, +4,6% i +10,6% tokenów wobec prób M0. Największy efekt jest w ziarnie
   z największą różnicą we wszystkich trzech miarach; tych rzeczy E04 nie rozdziela.
9. **Ostrzejszy sędzia nie zmienia wyniku.** Po sprawdzeniu przyjętych odpowiedzi na szerszych wejściach
   (narzędzie z E03b) uczniowie tracą 0,2–1,0 punktu, a U1 − U0 wynosi +1,1, +3,1, +7,6, średnio +4,0,
   przedział [+1,9; +6,0] (`wyniki/E04/szerzej/zestawienie.txt`).

### Czego ten wynik nie mówi

- Nie mówi, że dwie rundy są lepsze niż jedna runda z dwa razy większym budżetem. U1 korzysta pośrednio
  z puli A i z treningu G1; takiego wariantu tu nie było (sekcja „Czego E04 nie rozstrzyga”).
- Nie mówi, że uczeń lepiej uczy rzeczy nowych. Na szablonach zarezerwowanych przeniesienie nie jest
  potwierdzone, a rozrzut jest duży.
- Nie mówi nic o kolejnych generacjach ani o innym modelu.

### Odstępstwa od karty

1. Etap prób na Macu przeszedł za czwartym podejściem (6:16–7:48). Trzy razy żądanie z R620 wczytało
   gemmę w trakcie generowania i przebieg padł na braku pamięci. Skrypt ponawiający czekał na ciszę
   i wznawiał; gotowych plików prób nie liczył drugi raz, przerwany plik powstawał od nowa. Treningi
   trzech ziaren (8:49–10:47) przeszły bez przerw.
2. `opis.py` powstał po próbach nauczycieli, przed treningami uczniów. `szerzej.py` i kontrola odpowiedzi
   uczniów ostrzejszym sędzią powstały po poznaniu wyniku. Oba są poza kartą i niczego nie rozstrzygają.
3. Czas Maca: około 3,5 godziny z budżetu 4 (próby 92 minuty razem z czekaniem, treningi 118 minut).

### Co dalej

Karta przewiduje przy efekcie dodatnim powtórkę na nowych ziarnach z dwoma dodatkowymi wariantami (dane
G1 przycięte do liczby przykładów M0; jedna runda z podwojonym budżetem: pule A i B razem, 240 kroków).
Z tego przebiegu dochodzą trzy wymagania: nowy test, wyrównany budżet tokenów oraz więcej szablonów
zarezerwowanych albo wnioskowanie po szablonach, bo dziewięć szablonów daje za duży rozrzut.
