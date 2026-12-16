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

(dopisujemy po przebiegach)
