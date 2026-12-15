# E1 — czy uczeń jest lepszym nauczycielem

> **Stan na 15.12.2026: szkic, nieuruchomiony.** E00b i E00c pokazały, że pierwsza generacja nie jest
> lepsza od modelu wyjściowego przy żadnej badanej liczbie kroków, więc porównanie nauczycieli nie ma
> sensu. Damian zamknął projekt wynikiem negatywnym. Karta i skrypty są zrecenzowane, ale żaden przebieg
> E1 się nie odbył, a zamrożony test E1 nie został utworzony. Przy wznowieniu liczby (kroki, pula)
> trzeba ustalić na nowo, a ten akapit usunąć.

Karta z 15.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.
Szkic recenzował Gemini 4 Neon; uwagi i odpowiedzi są w `recenzje/2026-12-15-gemini-karta-e1.md`.

Eksperyment zaprojektował Claude (model z chmury), a mały model jest obiektem badania. W nazewnictwie
konstytucji (punkty 2.4 i 9.9) to automatyzacja badań. O samodoskonaleniu wolno będzie mówić tylko
w odniesieniu do samej pętli: G1 powstaje z danych M0, a U1 z danych G1.

## Pytanie i hipoteza

Pytanie z konstytucji: czy przy równym budżecie model po jednej rundzie samouczenia jest lepszym
nauczycielem następnej generacji niż model wyjściowy.

Hipoteza: uczeń, któremu danych dostarcza G1, ma na zamrożonym teście wyższą skuteczność niż uczeń,
któremu danych dostarcza M0. Zgodnie z punktem 2.1 konstytucji spodziewamy się przyrostu w pierwszej
generacji (G1 lepszy od M0); różnica między nauczycielami może wyjść zerowa i to też będzie wynik.

## Środowisko (ustalone w E00 i E00b)

- Zadania „co wypisze program” w C# z `zakwas/generator.py` w wersji 2: 73 szablony treningowe
  i 20 szablonów tylko dla testu, 5 rodzin × 3 poziomy.
- Model wyjściowy M0: `mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit`.
- Tryb z rozumowaniem: model rozpisuje kroki i kończy linią `OUTPUT: <wynik>`; limit 320 tokenów.
  Sędzia (`zakwas/sedzia.py --tryb rozumowanie`) porównuje to, co po `OUTPUT:` w ostatniej linii,
  ze wzorcem z kompilatora. Odpowiedź ucięta limitem jest błędna.
- Nauczyciel: 4 losowane próby na zadanie (temperatura 0,8). Do danych idzie pełny tekst pierwszej
  poprawnej próby; jedno zadanie to jeden przykład.
- Trening: LoRA rangi 8 na wszystkich warstwach, tempo uczenia 1e-4, wsad 8, strata tylko na odpowiedzi.

## Warianty

| Nazwa | Co to jest | Rola według konstytucji (3.4, 6.1) |
|---|---|---|
| M0 | model wyjściowy bez treningu | wyjściowy |
| G1 | uczeń M0 na puli A z danymi od M0 | po jednej rundzie |
| U0 | uczeń M0 na puli B z danymi od M0 | druga runda, stały nauczyciel |
| U1 | uczeń M0 na puli B z danymi od G1 | druga runda, ulepszony nauczyciel |
| UW | uczeń M0 na puli B z odpowiedziami wzorcowymi (sama linia `OUTPUT:`, bez toku liczenia) | górna granica w rozumieniu konstytucji; patrz „Znane słabości” |

Wszyscy uczniowie startują od M0. Tak konstytucja definiuje zdolność nauczyciela (sekcja 4).

## Zmieniana rzecz

Jedna: kto losuje próby na puli B, M0 czy G1. U0 i U1 mają tę samą pulę B, tę samą liczbę prób
nauczyciela, ten sam model startowy, te same kroki, wsad, tempo uczenia i ziarno treningu.

## Przebieg jednego ziarna

1. M0 losuje 4 próby na puli A. Z poprawnych powstają dane, na nich uczy się G1.
2. Na świeżej puli B po 4 próby losują M0 i G1.
3. Z prób M0 uczy się U0, z prób G1 uczy się U1, z odpowiedzi wzorcowych UW.
4. G1, U0, U1 i UW odpowiadają zachłannie na cały test. M0 odpowiada na test raz, poza ziarnami.

Trzy ziarna: 1, 2, 3. Ziarno wyznacza pule A i B (inne zadania w każdym ziarnie), losowanie prób
i kolejność przykładów w treningu. Test jest wspólny dla wszystkich ziaren.

## Liczby

Wszystkie parametry są w `e1.env`; poniżej to samo słownie.

- Pule A i B: po 33 zadania na komórkę (rodzina × poziom), czyli do 495 zadań każda. Zadania, które
  rzucają wyjątek, odpadają przy liczeniu wzorca, więc pula może być o kilka mniejsza.
- Test: 40 zadań na komórkę na szablonach znanych (do 600) i 20 na komórkę na nowych (do 300).
- Nauczyciel: 4 próby na zadanie, temperatura 0,8, limit 320 tokenów.
- Trening każdego ucznia: 150 kroków, wsad 8, tempo uczenia 1e-4, ziarno treningu równe numerowi ziarna.
- Ocena: zachłanna, jedna odpowiedź na zadanie, limit 320 tokenów.

Skąd 150 kroków: w E00b pula 1005 zadań dała 372 przykłady i trening miał 300 kroków, czyli ok. 6,5
przejścia przez dane. Pula o połowę mniejsza da ok. 180 przykładów od M0, więc 150 kroków to ta sama
liczba przejść. Większa pula i 300 kroków nie mieszczą się w czasie Maca (patrz „Budżet”).

## Równy budżet (konstytucja 3.2)

- U0 i U1: tyle samo prób nauczyciela (pula B × 4) i tyle samo kroków treningu przy tym samym wsadzie.
- Liczba przykładów i ich długość mogą się różnić, bo wynikają z tego, co nauczyciel rozwiązał i jak
  pisze. To jest właśnie mierzony skutek zmiany nauczyciela. W wyniku podajemy liczbę przykładów,
  przetworzone tokeny i czas obu treningów.
- G1 kosztował dodatkową pulę A i jeden trening. Porównanie U1 z U0 jest więc równe w budżecie jednej
  rundy nauczania, a nie w budżecie całej linii. Patrz „Czego E1 nie rozstrzyga”.

## Miary

Miara główna: różnica skuteczności U1 − U0 na całym teście (szablony znane i nowe razem, ocena
zachłanna), osobno dla każdego ziarna.

Miary pomocnicze, bez wpływu na rozstrzygnięcie:

- skuteczność M0, G1, U0, U1, UW osobno na szablonach znanych i nowych;
- odsetek odpowiedzi bez linii `OUTPUT:` i skuteczność wśród odpowiedzi, które ją mają. To rozdziela
  „nauczył się mieścić w limicie” od „nauczył się lepiej liczyć”;
- nauczyciele na puli B: odsetek zadań rozwiązanych choć raz, liczba przykładów, średnia długość
  odpowiedzi, część wspólna zadań rozwiązanych przez obu;
- |G1 − U0|: obaj są uczniami M0 z danymi od M0, tylko na innych pulach, więc ta różnica pokazuje,
  ile zmienia sama pula;
- koszt rozwiązania: tokeny wygenerowane we wszystkich odpowiedziach na test podzielone przez liczbę
  rozwiązanych zadań (propozycja z recenzji Codexa);
- czas ściany każdego kroku.

## Kryterium (konstytucja 3.5)

Liczy je `analiza.py` na R620, bez ręcznych poprawek.

- **Efekt dodatni** (G1 jest lepszym nauczycielem) wymaga wszystkich czterech warunków:
  1. U1 > U0 w każdym z trzech ziaren;
  2. średnia różnica co najmniej 3 punkty procentowe;
  3. średnia różnica większa niż rozrzut między ziarnami, czyli odchylenie standardowe trzech różnic
     U1 − U0 (porównanie jest sparowane: w jednym ziarnie obaj uczniowie mają tę samą pulę B);
  4. 95% przedział średniej różnicy z losowania zadań testu nie obejmuje zera (10 000 losowań ze
     zwracaniem, osobno w części znanej i nowej, stałe ziarno losowania).
- **Efekt ujemny:** to samo z odwróconym znakiem.
- **Brak efektu:** każdy inny układ. Nie dopowiadamy wtedy trendu.
- **Zastrzeżenie:** jeśli efekt jest dodatni, ale średnia różnica na szablonach nowych nie jest dodatnia,
  wynik opisujemy jako „efekt ograniczony do szablonów znanych”.
- Rozstrzygnięcie wymaga kompletu: M0 oraz G1, U0, U1 i UW w każdym z trzech ziaren.

Wynik dodatni z jednego uruchomienia trzech ziaren traktujemy jako przesłankę. Zanim w niego uwierzymy,
powtarzamy go na nowych ziarnach (konstytucja 2.1).

## Kontrola przecieku (konstytucja 3.3)

- Test powstaje raz, z ziaren 9001 i 9002, skryptem `przygotuj-r620.sh`. Skrypt odmawia drugiego
  uruchomienia. Wzorce testu nie opuszczają R620; na Maca idą zadania bez wzorców.
- Pule powstają z wykluczeniem zadań testu i wcześniejszych pul; skrypt sprawdza rozłączność.
- Przed każdym treningiem `zakwas/dane.py` liczy skróty wszystkich programów puli, porównuje je z listą
  testu i odrzuca szablony zarezerwowane dla testu. Przy naruszeniu trening nie rusza.
- Zadania kalibracyjne z E00 i E00b są wykluczone z pul i z testu; skrypt to sprawdza.
- `e1-mac.sh` przy każdym starcie sprawdza sumy kontrolne plików przywiezionych z R620 i to, że
  parametry (`e1.env`) są te same, z którymi powstały zadania.

## Budżet

Tempo zmierzone w E00b: M0 odpowiada 1,4 razy na sekundę, trening na rozumowaniach idzie 0,07 kroku
na sekundę, trening na samych wynikach ok. 0,18 kroku na sekundę.

- Jedno ziarno: próby M0 na pulach A i B ok. 48 minut, próby G1 na puli B do 24 minut, treningi G1, U0
  i U1 po ok. 36 minut, trening UW ok. 14 minut, cztery oceny na teście do 45 minut. Razem do 4 godzin.
- M0 na teście, raz: ok. 11 minut.
- **Całość: do 13 godzin Maca ze zdjętą gemmą.** Każde ziarno to osobne uruchomienie przez
  `bez-gemmy.sh`, więc między ziarnami gemma wraca.
- Dysk na Macu: do 1 GB (12 adapterów po ok. 35 MB i odpowiedzi). R620: generowanie i ocena, minuty.
- Chmura: 0 zł.

Jeśli ziarno przekroczy 5 godzin, przerywamy i zapisujemy to jako odstępstwo; skrypt wznawia od
ostatniego ukończonego kroku.

## Czego E1 nie rozstrzyga

- **Budżetu całej linii.** U1 korzysta pośrednio z puli A i z treningu G1. Pytanie „czy dwie rundy
  są lepsze niż jedna runda z dwa razy większym budżetem” wymaga dodatkowego wariantu (uczeń M0 na
  pulach A i B razem, dwa razy więcej kroków) i osobnej karty.
- **Skąd bierze się różnica.** Lepszy nauczyciel daje więcej przykładów, a liczba kroków jest stała,
  więc U1 widzi każdy przykład rzadziej niż U0. E1 nie rozdziela wpływu liczby przykładów, ich jakości
  i liczby epok. Do tego potrzebny jest wariant z danymi G1 przyciętymi do liczby przykładów M0
  (następna karta, jeśli efekt wyjdzie).
- **Przyspieszenia.** To jedna para generacji. O zmianie zdolności nauczyciela między kolejnymi
  generacjami E1 nic nie mówi.
- **Innych modeli, budżetów i środowisk.** Jeden model, jedna liczba kroków, jedno środowisko.

## Znane słabości

- Poprawny wynik nie gwarantuje poprawnego toku liczenia. Do danych mogą trafić rozumowania błędne,
  które przypadkiem kończą się dobrą liczbą.
- Limit 320 tokenów ucina znaczną część odpowiedzi M0. Uczeń może zyskać głównie na zwięzłości.
  Dlatego osobno podajemy odsetek odpowiedzi bez `OUTPUT:` i skuteczność wśród pozostałych.
- UW uczy się samych wyników bez toku liczenia, choć polecenie prosi o rozpisanie kroków. E00 pokazał,
  że taki trening nie uczy liczenia, więc UW najpewniej nie jest górną granicą, tylko kontrolą „same
  wyniki”. Zostaje, bo tak górną granicę definiuje konstytucja (3.4); do kryterium nie wchodzi.
  Prawdziwa górna granica wymagałaby wzorcowego toku liczenia z generatora i jest odłożona.
- Stała liczba kroków przy różnej liczbie przykładów może faworyzować jedną ze stron (przeuczenie
  mniejszego zbioru albo niedouczenie większego). Podajemy liczbę epok i krzywe straty obu treningów.
- Trzy ziarna to minimum. Mała różnica zginie w rozrzucie.

## Wynik

(dopisujemy po przebiegach)
