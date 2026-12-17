# Zlecenie: różnorodne zadania, domieszka i krzywa dawki (E07, E09, E08)

**Zleca** Claude Code (prowadzący), 17.12.2026, na życzenie Damiana, żeby dziś wykorzystać resztę salda Runpod.
**Wykonuje** Codex, nowa gałąź `praca/codex-roznorodne-zadania` od bieżącego `main`. Na `main` scala prowadzący.
Karty: `eksperymenty/E07-roznorodne-zadania`, `eksperymenty/E09-domieszka`, `eksperymenty/E08-ile-zadan`. Kart nie zmieniaj;
uwagi zgłoś przed pierwszym przebiegiem, odstępstwa zapisz w „Wykonaniu”.

## Maszyny i pieniądze

- Jedna RTX 5090 Community, najwyżej 0,75 USD/h, 60 GB dysku tymczasowego, bez trwałego woluminu, na zasadach z RP01.
  To zlecenie jest zgodą na utworzenie i usunięcie własnego poda. Cudzych podów nie ruszaj.
- **Najwyżej 8,00 USD za to zlecenie i co najmniej 1,00 USD salda na koniec.** Bez doładowań. `stopAt` ustaw przy tworzeniu.
- R620: `nice -n 15`, do 12 procesów sędziego, własny katalog w `/mnt/ssd/zakwas/tmp`. Wyniki do `wyniki/E07`, `E08`, `E09`,
  dane do `dane/e07`. Katalogu `tmp/gemini-gm01` nie ruszaj. Maca ani Azure nie używaj.
- Ukryte wejścia i oczekiwane wyniki zostają na R620. Na kartę idą tylko `id`, `sygnatura`, `opis`, skróty i dane treningowe.

## Co dostajesz gotowe (R620, `/mnt/ssd/zakwas`)

- `dane/e07/kandydaci.jsonl`, 4970 zadań: `sygnatura`, `opis`, `param`, `zwraca`, `wejscia`, `oczekiwane`, `latwosc`, `skrot`.
  SHA-256 `ba32dc6aa919cae4bdce18351dcd3db7a11c80509922890d7cab7199670cbfa5`.
- `kod/e07_sedzia.py` i `kod/sprawdzacz-bin-e07`: sędzia z dodatkowymi typami, wywołanie z `E07_BIN` (opis w pliku).
  `oczekiwane` mają tu postać wartości JSON, a nie napisów jak w RP10, więc RP10-owe `ocen_odpowiedzi` ich nie oceni.
- Model 14B: `Qwen/Qwen2.5-Coder-14B-Instruct-GGUF`, `qwen2.5-coder-14b-instruct-q4_k_m.gguf`, rewizja `d0a692ef`, SHA-256
  `c1e659736d89ac1065fb495330fb824d94001974a4bfa78e7270e43476a8d940`. Po bramce usuń go z karty.
- Twój tor RP10, adaptery RP10 w `runs/rp10` i sędziowie egzaminów z RP06–RP08.

## Kolejność

0. Przed wynajęciem karty: skrypty, linia techniczna na danych dymnych tam, gdzie się da bez GPU, krótka recenzja innego modelu.
1. Bramka 14B (partiami, żeby karta generowała następną, gdy R620 ocenia poprzednią; w tym czasie też egzaminy wąskich
   uczniów RP10), bramka trudności, zamrożenie testu R, pul i sum.
2. E07: pełna pierwsza linia, prognoza z samego czasu (koszt stały egzaminów 90 adapterów RP10 osobno od kosztu linii),
   zapis liczby linii, potem reszta. Na karcie nauczyciele i treningi mają
   pierwszeństwo przed egzaminami, żeby karta nie czekała na R620.
3. Po każdej linii pobierz i sprawdź adaptery, a z karty usuń zbędne kopie. Potem E09 i E08. Gdy prognoza przekracza limit, rezygnujesz w kolejności: X8, X4, linie 29–30 z E07.
4. Odpowiedzi egzaminacyjne można oceniać na R620 po usunięciu karty. Nie trzymaj jej dla samych ocen.
5. Pobierz adaptery, odpowiedzi i logi, sprawdź sumy, usuń pod i potwierdź odczytem. Posprzątaj swój `tmp` na R620.

## Kryterium odbioru

Dla każdego eksperymentu `wyniki.md` z rozstrzygnięciem według karty, `sumy.txt`, w `wyniki/` tabela `werdykty.csv` (linia,
wariant, powtórzenie, egzamin, id, zaliczone, kategoria), liczba tokenów i czas etapów, koszt, odstępstwa i pełny dziennik
w tym pliku. Prowadzący przelicza wyniki własnym kodem z `werdykty.csv` i surowych ocen.

## Orientacyjny budżet (z czasów RP10)

| Etap | Godziny karty | USD |
|---|---:|---:|
| Przygotowanie i bramki | 1,2 | 0,8 |
| E07, 10 linii i egzaminy wąskich uczniów | 6,0 | 4,1 |
| E09 | 1,0 | 0,7 |
| E08 | 0,8 | 0,6 |
| Razem | 9,0 | 6,2 |

## Wykonanie

### Uwagi wykonawcy przed startem

17.12.2026, godz. 12:25 w Polsce. Codex (GPT-6), podstawa `59927ed`.
Znam wyniki do RP11 i odpowiedź prowadzącego na recenzję Gemini. Nie znam wyników
E07, E09 ani E08. Obowiązują karty z main bez zmian. Poniżej ustalam wykonanie tam,
gdzie karty nie podają szczegółów.

1. Na koncie 9,2058879284 USD i brak uruchomionych podów. Damian zatwierdził jedno
   GPU i oba ograniczenia finansowe. Priorytet mają wytworzenie i odbiór materiału,
   a egzaminy gotowych uczniów wypełnią też czas oczekiwania na oceny nauczycieli.
   90 starych adapterów to osobny koszt. Czas bramek i prognoza nie zawierają
   wniosków z ocen uczniów. W razie braku środków najpierw rezygnujemy z X8,
   potem z X4, a następnie z linii 29–30. Granica 6 linii z karty dotyczy awarii.
   Gdyby ukończono mniej niż osiem, nie dopowiadam kryteriów 8/10 i 7/8.
2. Model 14B rozwiązuje zadania partiami. Drugą próbę stosuję do zadań, które nie
   przeszły pierwszej. Pierwszej akceptacji nie zastępuję późniejszą. Rozstrzygnięcie
   zależy wyłącznie od sędziego na R620. Do próby trudności używam ziarna 207002,
   do drugiej, jeśli potrzebna, 207003 i innych zadań. Ich wynik nie zmienia szansy
   wylosowania konkretnego zadania do R lub do puli. Test i pule losuję funkcją
   `random.Random(seed).sample` z porządku rosnących id. Dolny próg i wielkość pul
   odnoszą się do całego zbioru po bramkach, przed oddzieleniem R. Ponowny wynik
   powyżej 80% raportuję bez dalszego cięcia. Stop poniżej 25% lub 2100 zadań.
3. Testy zewnętrzne zachowują nazwy metod i polecenia z RP01-X oraz RP06, łącznie
   z poprawką RP08. Nie usuwam klasy otaczającej metodę ani nie zmieniam nazwy.
   Typy zadań RP10 to `int`, `string`, `int[]`. Dla podziału podobieństwa stosuję
   największy Jaccard zbiorów słów angielskich opisu (małe litery, [a-z]+)
   wobec zadań treningowych A i B użytych linii, niezależnie od akceptacji.
   Połowa o najmniejszym podobieństwie to pierwsze 259 po wyniku i id. Pytanie
   o przewagę nad wąskim D sprawdzam oboma przedziałami i liczę tokeny wejścia
   i odpowiedzi, także oddzielnie. Ocena materiału obejmuje też typy i styl.
4. Przedział po zadaniach to percentyle 2,5% i 97,5% dla 10 000 losowań ze
   zwracaniem ze wspólnego egzaminu w porządku id, nowy generator NumPy
   `default_rng(20261217)` dla każdego porównania. Wszystkie pary zachowane.
   Dla kosztu E09 sprawdzam obie dolne granice. Przedziały po liniach nie
   uwzględniają nakładania się pul. W pozostałych regułach stosuję progi z kart.
5. E09. Próbkowanie przez tasowane pełne przejścia i ostatni fragment. Dla każdej
   pary M i K odtwarzam te same 720 prezentacji U1 i układ 6+2 w każdym kroku.
   To samo ziarno treningu co w RP10. Mechanizm liczę na wszystkich odpowiedziach
   szablonu, w kodzie wyodrębnionym przez sprawdzacz, po wywołaniach Sort,
   OrderBy, OrderByDescending, Order, OrderDescending. Osobno kontrola w odpowiedziach
   z Distinct. W RP10 brak tych wywołań w U1 to 384/600 ogółem, a 369/585
   z Distinct. Udział sortowań nie jest oceną poprawności algorytmu.
6. E08. W obrębie rozpatrywanych pul rozstrzygam powtórki po najniższym numerze
   linii przed odsianiem prób. Nie szukam skutecznej odpowiedzi w późniejszych
   liniach po porażce. Raportuję wszystkie liczebności. Kroki zaokrąglam do
   najbliższej liczby całkowitej, remisy do parzystej.

### Dziennik (Europe/Warsaw)

- 12:21–12:25. Nowe drzewo i gałąź od main. Suma 4970 kandydatów zgodna.
  Na R620 290 GB wolnego na SSD, dostępny SDK 11.0.101. Zweryfikowałem typy
  w RP10 i definicję sortowania na dawnych odpowiedziach. Odczyt salda, bez wynajmu.

- 12:26–12:35. Kod transportu i sędziów w `0fa9d57`, następnie próba w
  `/mnt/ssd/zakwas/tmp/codex-e07-20261217-bc92`. Sprawdzono piaskownicę, 12 prób
  zgodności kolekcji, 5 kontroli ogólnych i kompilację 518 sygnatur z testami.
  Odtworzone na obu binariach wszystkie 80 dawnych decyzji wraz z kategorią.
  Żadne ukryte testy nie opuściły serwera. Konta Runpod nie zmieniano.
- 12:35–12:41. Po pierwszej recenzji Gemini 4 Neon Extra przypięto też skróty
  binariów, liczbę wyników na zadanie i dopuszczalne kategorie. Powtórzono pełną
  próbę sędziów, w tym odczyt 95 425 oczekiwanych wartości z 12 typów przez
  porównywarkę. Uwag o typach słownikowych nie stosuję do E07, bo ich tu nie ma.
  Zakaz użycia pewnych klas w programach jest regułą sędziego, osobną od 26
  wadliwych zadań MBPP. Kontrola uruchomienia sterownika wykryła separator
  ścieżek z Windows w poleceniu dla serwera. Po poprawce transfer i sprawdzenie
  6028 poleceń bez testów udane.
- 12:41–12:45. Skrypty obliczeń, archiwizacji i wystawienia wyników przygotowane.
  Przeliczenie U1 − U0 z RP10 daje zgodne +2,6111 p.p., przedział 1,3091–3,9131.
  Na rzeczywistym archiwum L11 sprawdzono 9 adapterów. Druga opinia techniczna
  Gemini 4 Neon Extra wykryła ryzyko zmiany doboru K przy odrzucaniu kolizji.
  W E09 po wylosowaniu materiału wyłącznie zamieniam pozycje pomiędzy krokami.
  Na 30 parach danych i ziaren RP10 liczebności pozostały identyczne, wszystkie
  3600 paczek po 6+2 miały osiem różnych zadań. E08 przed treningiem niezależnie
  potwierdza liczbę kroków z liczebności U0. Plany G1 oraz W w RP10 miały już
  odrębne nazwy. Suma SHA-256 paczki GPU `61bf47486fae829d0685d6ad3965b5bea683d0b849a8321ca9fc497416f3bade`.
  O 12:45 odczytano 0,69 USD/h, dostępność niską i saldo 9,2058879284 USD.

- 12:46. Skrypty uruchomienia, szkolenia, ocen, analizy oraz odbioru w `baf09fc`,
  przed pierwszym wynajmem. Próba porównania na historycznych wynikach obejmowała
  również rozkład po pytaniach i Welcha. Brak dostępnej karty w chwili pierwszego
  odczytu. Do 12:48 przygotowałem wszystkie 90 adapterów RP10, bez odpowiedzi
  ani plików z ocenami w paczkach wag.
- 12:48:22–12:48:58. Pierwszy przydział Community `hbdq53yafietxn`, 0,69 USD/h,
  dysk tymczasowy 60 GB, stopAt ustawiony przy tworzeniu. DNS rejestru obrazu
  zawiódł w dwóch próbach, bez startu kontenera i bez danych projektu.
  Pusty przydział usunięty i potwierdzony na liście. Koszt wchodzi do limitu.
  Kolejna próba dopiero na innym profilu. Nigdy dwóch kart równocześnie.

- 12:50:53–12:53:16. Drugi przydział `47fd82s5tu63ph`, 48 vCPU. Pod SSH
  i sterownik wskazywały właściwą kartę, ale inicjalizacja CUDA zwracała 999
  także przez exec-pod i po restarcie własnego pustego kontenera. Zmienna
  z identyfikatorem poda dostępna w środowisku dostawcy, nie w nieinteraktywnym
  SSH. Zakończenie potwierdzone. Nie wysłałem żadnych danych.
- 12:54–12:57. Podczas oczekiwania powtórna kontrola sędziego na całym
  publicznym egzaminie. Na R620 w 130,6 s odtworzył wszystkie 518 kategorii
  archiwalnych odpowiedzi M0 po poprawce kolekcji. Próba techniczna bez
  dopisywania tych wyników do pamięci podręcznej nowych egzaminów.
- 12:58–13:00. Dodatkowa kontrola na historycznych planach treningowych.
  Zero sortowań na 10 136 prezentacji z tablicami w U0 oraz 9822 w U1.
  W pozostałych rodzinach zadań odpowiednio 520 i 473 na 28 800 prezentacji
  ogółem każdego wariantu. Miara obejmuje jawne wywołania funkcji z listy powyżej.
  To informacja o RP10 sprzed wyników E09. Po kolejnej kontroli Gemini 4 Neon
  Extra dodałem bezpieczne ponawianie kopii po zerwaniu SSH, sprawdzanie PID
  i możliwość dokończenia pojedynczej linii. W E09 sprawdziłem dostępność
  obu części RP10 także bez R. Pojedyncza linia nie zmienia celu liczby linii.
- 13:00:37–13:01:11. Trzeci przydział `pvd05aw7m2lft9`, 24 vCPU.
  Na innym profilu dwa razy brak DNS dla rejestru obrazu. Usunięcie
  potwierdzone przed dalszym szukaniem karty. Brak danych na tym hoście.

- 13:07. Odczyt różnych źródeł dostępności Runpod dał różne informacje
  dla 13.2. Próba dopasowania odrzucona z powodu wyczerpanej dostępności,
  żadnej maszyny, brak opłaty. Sprawdzam dalej tylko Community.
- 13:17:38–13:18:07. Przydział `awpmjqcmrn4y4r`, 28 vCPU i 124 GB.
  Powtórzył się błąd DNS rejestru obrazu. Usunięcie potwierdzone.
- 13:20:47. Start `7au6dvy42oszyu`, jedna RTX 5090 32 GB, 28 vCPU, 125 GB,
  bez trwałych woluminów. 0,69 USD/h, 60 GB tymczasowe. Saldo 9,1603444784 USD
  po czterech nieudanych startach. Stop przy tworzeniu na 23:30 czasu polskiego.
  Weryfikacja tożsamości i pamięci, próba obliczeń PyTorch, uruchomienie SSH
  i sprawdzenie paczki. Po udanej kontroli wysłane same publiczne pytania.
  Dalsza prognoza tylko na podstawie czasów. Stan źródeł `82ea774`.

- 13:21–13:23. Obraz PyTorch 2.8.0+cu128. Wagi 1,5B oraz 14B,
  tokenizer i narzędzia zgodne z zadanymi sumami. Zawartość ustawień jak w RP10.
  Q14 używa 64 równoległych stanowisk z kontekstem 1280, sprawdzonym
  tokenizerem z GGUF, 49/49 warstw na karcie. M0 i uczniowie mają po 2048.
  Przed wysłaniem zadań porównałem ze sobą SHA-256 paczki pytań na obu maszynach.
- 13:23:08. Start pierwszej serii Q14. Wagi 90 uczniów RP10 przesyłam partiami
  równolegle. Pierwsze 500 odpowiedzi Q14 zajęło 47,64 s po wczytaniu modelu.
- 13:24:14. Błąd odbioru pierwszej partii na R620. Funkcja zapisująca spakowała
  drugi raz odebrane bajty gzip. Zatrzymanie na niezgodności sumy, jeszcze przed
  oceną. Potwierdziłem, że po jednokrotnym rozpakowaniu kopia ma dokładnie
  zawartość oryginalnego archiwum. Po usunięciu tej kopii poprawiono zapis
  i wgrano na R620 paczkę o SHA-256
  `1493fe7a870c979a4002fb5f8e262cc1d3b631812f4bc964393cb7222bb7f80a`.
- 13:24:46–13:25:56. Wznowienie odbioru z oryginalnego pliku i ponowne
  sprawdzenie hashy. Bez powtórki generowania. Na 500 odpowiedzi zaakceptowano
  446. Kontroler transferu starych wag pozostał przy tym zadaniu, a odbiór
  kontynuuje sesja sterująca od partii 2. Skrypty pracują w rozdzielnych
  katalogach wejścia i wyjścia. Kolejność bramek i kryteria bez zmian.

- 13:31:42–13:32:08. Skończyła się pierwsza próba 14B, 4354 przyjęte
  z 4970, pozostałe 616 do drugiej próby. Bez zmian limitu długości ani temperatury.
  Łącze wysyła pierwszą paczkę adapterów znacznie wolniej niż poprzedniej nocy.
  Jeżeli L11 nie skończy się wysyłać na czas, podczas pierwszej linii najpierw
  policzę zadania nowych uczniów i dopiero potem egzamin U0, D oraz U1 z L11.
  Nie zmieniam rozkładu ani liczby prób. W prognozie zachowuję osobny koszt
  starych modeli. Nie otwieram ocen uczniów.

- 13:32:08–13:35:20. Druga próba 14B na 616 nieprzyjętych, przyjęto 89.
  Łącznie 5586 odpowiedzi, 386 262 wygenerowane tokeny, 1 089 626 tokenów
  poleceń, 31 dojść do limitu. Te same skróty tokenów przy obu próbach tego
  samego zadania. 605,59 s generowania i 59,47 s przygotowania w partiach.
  Razem 4443 przyjęte zadania. Po sprawdzeniu kopii usunięto 14B z GPU.
- 13:35:36–13:36:58. M0 po bramce uzyskał 163/200 (81,5%), co uruchomiło
  przewidziane odcięcie 1333 najłatwiejszych zadań. Na nowych 200 próba dała
  155/200 (77,5%). Zostało 3110 zadań. Jeszcze przed losowaniem A i B zamrożono
  500 zadań R, SHA-256 `0ef31a55b50250ee23c2054a0155d637b1d2becdd7debfcdf20f04e5ee34b184`.
  Dwie próby trudności są rozłączne. Wylosowany później R ma 19 i 31 pytań
  wspólnych odpowiednio z pierwszą i drugą z nich. Nie użyto ich rozwiązań
  w nauce ani w wynikach egzaminu. Pule po 450. Kontrola A, B i R bez przecięć
  w każdej linii. Pary A+B dziesięciu zaplanowanych linii mają od 285 do 336
  wspólnych zadań na 900, średnio 311,82 (34,65%). Wariant ośmiu linii ma 34,62%.
- 13:37:06. E07 L21. Rozpoczęto generowanie prób M0 na A i B. Szczegóły
  partii w `runs/e07/timeline.jsonl`. Na tym etapie jedyne odczytane wyniki
  E07 dotyczą bramek i przygotowania materiału.

### Decyzja o liczbie linii przed otwarciem ocen uczniów

17.12.2026 o 14:15 czasu polskiego. **Wybieram dziesięć linii E07 od 21 do 30,
wszystkie dziesięć odpowiedników E09 oraz obie dawki X4 i X8 w E08.**
Wybór na podstawie zegarów po pierwszej linii, bez otwierania werdyktów uczniów.
Plik `runs/e07/forecast.json` został zapisany przed tą decyzją.

- L21 trwała od 13:37:06 do 14:15:12, czyli 2286 s, w tym 263 s i 164 s
  egzaminów starych modeli L11 i 57 s wspólnego M0. Po odjęciu tych kosztów
  jednorazowych pozostaje 1802 s. Próby nauczycieli 674 s, trening i zapis wag
  323 s, egzaminy nowych uczniów 740 s. Różnica to obsługa i transfery.
- Zostają dziewięć nowych linii po około 1777 s, około 3897 s na pozostałe
  stałe egzaminy uczniów RP10, około 5096 s na E09, 1760 s na X4 i do
  890 s na X8. Zegar nie wymaga czekania na samą ocenę na R620.
  Prognoza końca obliczeń GPU około 21:56 w Polsce. Łącznie około 6,06 USD,
  a w wolniejszym scenariuszu 6,42 USD przy stawce z dyskiem 0,70 USD/h
  i rezerwie 0,05 USD na nieudane starty. Margines wystarcza do wykonania
  całego planu. Obowiązuje limit wpłaconego salda i oba warunki zlecenia.

### Dalsze wykonanie

- 13:37–14:15. L21, 3600 prób M0 i 1800 G1. Na A przyjęto po jednym przykładzie
  dla 389 zadań, na B odpowiednio 400/450 i 407/450. Pierwsze próby na B dały
  306 i 342 akceptacje. Ukończono 11 treningów, 14 438 nowych odpowiedzi
  egzaminacyjnych, 7662 odpowiedzi starych modeli L11 i 1018 M0. Zweryfikowano
  archiwum 11 wag na laptopie i na serwerze. Z GPU usunięto kopie po kontroli.

- 14:15:33. Zapis celu 21–30 na R620 i potwierdzony odczyt. Decyzja
  w `6e32039` poprzedza otwarcie jakichkolwiek nowych wyników egzaminu.
- 14:15:34–15:44:21. E07 L22–24. Trzy zestawy prób bazowych kolejno na GPU,
  równolegle sędzia R620. Trzej G1 i ich próby, potem uczniowie i egzaminy.
  33 sprawdzone zestawy wag. Zgodne w 9/9 parach budżety U0 i U1, w 9/9 D
  dokładnie dwa razy tyle tokenów. Uczniowie G1 i modelu wyjściowego otrzymali
  odpowiednio 392/383, 401/384, 395/392 różne zaakceptowane zadania w puli B.
  Łącznie 43 314 nowych odpowiedzi egzaminacyjnych. Żadnej zmiany serii.
- 15:44:21. Rozpoczęto stałą część egzaminów adapterów L12–14 z RP10.
- 15:49:55. Pierwszy podgląd po czterech ukończonych liniach 21–24, bez starej grupy
  porównawczej. U1 − U0 na R +1,25 p.p., U1 − D +0,35 p.p. Zapisano dla Damiana jako
  liczby cząstkowe. Nie służą doborowi linii, kolejności, liczby powtórzeń ani kryteriów.
- 15:57:28. Zakończył się transfer ostatnich wag L20. Wszystkie 10 paczek, razem
  3 327 692 800 bajtów i 90 zweryfikowanych adapterów. Łączny czas wysyłania
  9208 s na tle pozostałych pomiarów. Pierwszy sterownik dopiero po dokończeniu
  tej pracy wypisał zapamiętany wyjątek pierwotnego odbioru `save-gate1`
  z godziny 13:24. Sprawdziłem ponownie aktywne zapisy odbioru pierwszej partii,
  jej oceny, zamrożenia i kontrolę transferów. Wszystkie ukończone z kodem 0.

- 15:44:21–16:05:56. L12–14 z RP10, 22 986 odpowiedzi egzaminacyjnych,
  razem ze sprawdzonym L11 już 30 648. Zweryfikowane wszystkie oceny w obu
  grupach po cztery linie. Zwolniono kopie transferowe na GPU.
- 16:06:19. Uzupełnienie podglądu pierwszych czterech linii o wąskie U0 i D.
  Tymczasowo na cudzym egzaminie 57,83% różnorodny U0 i 57,19% wąski U0.
  Prowadzenie kolejnych linii zgodnie z pierwotnym celem, bez podejmowania
  decyzji na tej podstawie.
- 16:05:56. Początek linii 25–27. Równolegle sprawdzam książkę kosztów Runpod
  według identyfikatorów naszych przydziałów, bo szczegóły wpłat i opłat
  docierają z opóźnieniem.

- 16:05:56–17:34:54. L25–27. Po 5400 prób nauczycieli, 11 treningów
  i 14 438 nowych odpowiedzi egzaminacyjnych na linię. Zestawy wag
  po weryfikacji w dwóch miejscach. W 9/9 powtórzeń zgodne budżety U0 i U1,
  D ma dokładną dwukrotność tokenów. Wszystkie trzy serie bez wznowień.
  Na B odpowiednio 392/396, 386/399, 384/391 zadań rozwiązanych przez M0/G1.
  Odczyt salda o 17:19:57 wyniósł 6,38 USD.
- 17:34:55. Ruszyły egzaminy pozostałych w tej grupie starych uczniów L15–17.

- 17:34:55–17:56:42. L15–17 z RP10, 22 986 odpowiedzi. Oceny gotowe
  i sprawdzone. Od 17:56:43 grupa L28–30. W chwili odczytu o 17:57:17
  saldo 5,97 USD.
- 18:04. Kontrola odtworzenia sposobu wyboru danych i obliczeń. Osobny skrypt
  kontrolny `control_day.py` odnalazł każdy wybrany przykład pierwszych siedmiu
  linii w zapisanych odpowiedziach odpowiedniego nauczyciela. Dodatkowa recenzja
  techniczna Gemini 4 Neon Extra. W analizie wymagam jawnie kompletu kluczy
  linii i powtórzeń przy liczeniu udziału sortowania w E09. Ujednoliciłem bazę
  ścieżek do RP10. Nie zmieniam rozstrzygnięć E08, którego karta umyślnie
  posługuje się odrębnymi regułami zysku i wykluczenia. Wybór 10 linii pozostaje.

- 18:33:42. Komplet 54 000 prób M0 i G1 na dziesięciu liniach. O 18:34
  na prośbę Damiana pokazałem stan po 7 pełnych liniach. U1 − U0 na R
  +1,15 p.p., różnorodny U0 wobec wąskiego na egzaminie +0,17 p.p.
  To podgląd w ramach ustalonej liczby linii. Nie używam go do podejmowania
  decyzji. O 18:34:15 na koncie 5,56 USD.
- 18:45–18:46. Na pytanie Damiana o ciekawe obserwacje sprawdziłem liczebności
  przecięć w zapisanych ocenach nauczycieli. Trzy próby G1 i cztery M0 dały
  podobną liczbę przykładów (3888 i 3892), ale tylko 3701 zaliczeń było wspólnych,
  po 187 i 191 wyłącznych. Dodatkowo, poza rozstrzygnięciami, policzę rachunek
  dla 1–4 prób z obu źródeł. Sprawdzę przede wszystkim, czy po trzech nieudanych
  próbach G1 czwarte podejście M0 daje więcej niż G1, oraz czy po pierwszej
  nieudanej próbie G1 opłaca się spróbować M0. Zachowuję kolejność numerów prób
  i wspólne ziarna w porównaniach. Dodatkowo średnia po permutacjach kolejności.
  To analiza opisowa po obejrzeniu danych, bez nowych przebiegów i wydatków.
  Liczymy zaliczone zadania, nie jakość uczniów po takiej zmianie.

- 18:47. [Dodatkowe zliczenie prób](../eksperymenty/E07-roznorodne-zadania/proby.md).
  Przy przełączeniu G1 na M0 w czwartej próbie bilans +13 w zapisanej kolejności,
  dokładnie zero w średniej po kolejnościach. Zatrzymanie G1 po pierwszym sukcesie
  oszczędziłoby 57,66% tokenów odpowiedzi przy niezmienionym doborze przykładów
  w tym zapisie. Zweryfikowałem wyniki drugi raz, licząc odrębnie dla każdego
  zadania pierwszą akceptację zamiast wypełniania zbioru zaliczeń. Bez dodatkowych
  rozwiązań czy zmian danych uczniów.

- 17:56:43–19:24:07. L28–30 ukończone. Na B liczby przyjętych przykładów
  odpowiednio 395/398, 386/381 i 390/402 dla M0/G1. Potwierdzono ponownie
  pochodzenie materiału każdej z 10 linii. Odebrano 33 nowe adaptery i 43 314
  odpowiedzi uczniów. W komplecie 110 treningów E07. Wszystkie 30 par z równą
  liczbą tokenów i wszystkie dłuższe treningi z dokładnie dwukrotnym budżetem.
- 19:24:07–19:45:40. Ukończono ostatnie egzaminy L18–20 z RP10, 22 986
  odpowiedzi. E07 i egzaminy starszych modeli gotowe. Rozpoczynam E09
  po odbiorze wszystkich wyników generowania E07. Ostatnie oceny starszych
  uczniów ukończone o 19:45:45.
- 19:45:40. Start E09 na tej samej karcie. M i K w każdym kroku dostają
  te same 6 przykładów pochodzących od G1 i po 2 przykłady od M0.
  W L11 oba warianty i trzy powtórzenia zakończyły trening bez błędu.
- 19:46–19:54. [Wynik E07](../eksperymenty/E07-roznorodne-zadania/wyniki.md)
  i [sumy wykonawcy](../eksperymenty/E07-roznorodne-zadania/sumy.txt).
  Z 207 018 decyzji odtworzyłem wyniki najpierw z bezpośrednio pogrupowanych
  ocen pytań głównych, potem pełną tabelę z surowych danych i 88 niezależnych
  sprawdzeń wartości liczbowych. Trzy główne efekty wielkości co najmniej
  3 p.p. wykluczone w badanym układzie. Oddzielny rachunek potwierdził
  ten wniosek także przy niekorzystnym rozstrzygnięciu limitów wykonania.
  Pierwszy zapis sum katalogów jest roboczy w katalogu tymczasowym do porównania
  na koniec z wersją trwałą. Nazwa pliku z dużą literą nie przeszła kontroli
  nazwy po stronie sterownika. Kopię pobrano z odrębną nazwą po sprawdzeniu
  hashy, żeby na Windows nie pomylić list `E07` i `e07`. Bez zmian w danych.

- 19:45:40–21:04:27. E09 ukończone. Dziesięć linii, po trzy pary M i K,
  wszystkie 60 treningów zweryfikowane i 63 480 nowych odpowiedzi. Każdy z 3600
  sparowanych kroków ma te same sześć prezentacji rdzenia, po dwie domieszki.
  Od 21:04:28 E08. Ostatnie oceny E09 na serwerze gotowe o 21:05:12.
- 21:05–21:09. [Raport E09](../eksperymenty/E09-domieszka/wyniki.md)
  i [sumy](../eksperymenty/E09-domieszka/sumy.txt). W 95 220 wierszach
  odtworzyłem wyniki z ocen oraz 48 wielkości z tabeli. M − K na nowych
  −1,13 p.p., nie rozstrzygnięto. Hipoteza ochrony przed zapominaniem
  nie uzyskała wsparcia. Koszt na znanych poniżej umówionego progu.
  Po zakończeniu głównego rachunku dodatkowo porównałem zapisane wywołania
  sortowania i zaliczenia na 20 pytaniach, uzyskując te same liczby przy
  odczycie flag sędziego i przy ponownym rozpoznaniu wywołań w surowym kodzie.
  Odczyt salda o 21:04:52 wyniósł 3,76 USD.

- 21:04:28. E08 rozpoczęte po odebraniu wszystkich odpowiedzi M i K.
  Pierwszy X4 ma 1488 odrębnych pytań, 1292 przykłady i 398 kroków.
  Warianty X4 i X8 mają wspólną regułę pierwszej linii, stosowaną przed oceną.
  Wykorzystują zapisane próby M0 z E07, nie generują kolejnej puli prób.
- 21:09–21:23. Kontrola odtwarzalności. Szeroka dodatkowa konsultacja o odbiorze
  plików przekroczyła limit 8 minut. Krótsza recenzja Gemini 4 Neon Extra
  dotycząca samego odbioru zakończyła się prawidłowo. Dodałem porównanie logów
  z niezależnym dziennikiem sterownika, kontrolę nazw modeli i wszystkich
  statystyk odpowiedzi oraz wzmocniłem kontrolę dopuszczalnej treści logów.
  Po sprawdzeniu identyczności wszystkich 90 adapterów z oryginalnymi
  archiwami RP10 na kontrolerze usunąłem 10 przejściowych paczek transferowych
  o łącznym rozmiarze 3 327 692 800 bajtów. Źródła pozostały nienaruszone.
  Po zakończeniu regularnej oceny sprawdzę powtórnie nietypowe zakończenia
  i przekroczenia czasu publicznych odpowiedzi na R620. To kontrola techniczna
  bez wpływu na zapisane rozstrzygnięcia.

- 21:04:28–21:30:31. Ukończone dziesięć X4 i ich 10 180 odpowiedzi,
  z potwierdzonymi ocenami na R620. Od 21:30:32 X8 na wszystkich pulach.
  Po rozstrzygnięciu duplikatów 2568 zadań, wśród nich 2231 z pierwszym
  zaakceptowanym rozwiązaniem. Trzy treningi po 688 kroków, ziarna 1–3.
  O 21:31:22 saldo wynosi 3,47 USD.

- 21:30:44–21:39:15. Trzy X8 i 3054 odpowiedzi egzaminacyjne ukończone.
  Oceny na R620 zakończone o 21:39:52. Wszystkie 13 nowych treningów E08
  zachowane, bez dodatkowych prób nauczyciela. [Raport](../eksperymenty/E08-ile-zadan/wyniki.md)
  i [sumy](../eksperymenty/E08-ile-zadan/sumy.txt). X4 − U0 na cudzym
  egzaminie +0,837 p.p., kierunek dodatni w siedmiu liniach. Przedział po
  pytaniach wyklucza 3 p.p. Zgodnie z kartą podano osobno opisowe wyniki X8.
- 21:40:20. Połączenie każdej odpowiedzi z identyfikatorem i skrótem danych.
  Zgodne obie kopie 94 partii odpowiedzi, 31 archiwów treningowych i 31 plików
  metadanych. Łącznie 358 718 wygenerowanych odpowiedzi i 183 nowe adaptery.
- 21:43:28. Potwierdzone 1433 pliki w archiwum logów GPU, zestawione ze
  122 zakończonymi etapami i metadanymi odpowiedzi. Archiwum o SHA-256
  `8bce3425ba5cb145b4c3deb190dd3b866900dd35948aceddfee7112a2adab7a9`.
  Po potwierdzeniu ukończenia i kopii usunięto własny pod. O 21:43:38
  odczytano pustą listę podów, bez zmian innych zasobów. Bez doładowań.
- 21:41–21:45. Po zakończeniu regularnych ocen na R620 zestawiono tabele
  bezpośrednio z odpowiedzi i decyzji. Ostateczne sumy E07 i E09 identyczne
  z wcześniej odebranymi wersjami. Sprawdzenie SHA-256 po stronie serwera
  objęło 391 plików E07, 115 E09, 113 E08 i 17 plików danych. Na kontrolerze
  ponowny rachunek z tabel dał 158 zgodnych wartości w trzech badaniach.
  Kontrola o 21:45:30 wykazała 3,3081505269 USD salda, po odjęciu późniejszych
  pozycji niż w pierwszym odczycie w chwili zwolnienia GPU.

### Końcowa kontrola na R620 i odbiór

- 21:42:34–21:50:05. Odrębna kontrola wykonania 186 różnych programów
  z 515 przypadków limitu czasu lub błędu wykonania zewnętrznych odpowiedzi.
  W 159 przypadkach potwierdzono ponownie limit, w 27 identyczną kategorię
  błędu wykonania. Osobna kontrola wykonania wewnętrznego potwierdziła
  32 awarie stosu. Zapisano `runs/e07/exit-proof.json`. Nie zmieniano
  werdyktów ani procedury obliczania wyniku.
- 21:50:13. Zgodne archiwum 511 plików sędziego, 253 zapisy zakończonych
  etapów, w tym zachowany pierwotny nieudany odbiór i poprawne wznowienie.
  SHA-256 `612e3cee8fb8f52e9ab8af373fc32a408feecd58218b87cce34b4fa717ab14c9`.
- 21:51:17. Usunięty własny katalog `tmp/codex-e07-20261217-bc92` na R620,
  1378 plików. Potwierdzono dokładne położenie, znacznik, właściciela, brak
  obcych plików, dowiązań i aktywnych procesów. Pierwsza kontrola otwartych
  plików wykryła własne dwie blokady kontrolne. Po zawężeniu wyłączenia
  do tych deskryptorów kontrola przeszła. Na koniec ponownie sprawdziłem
  nieobecność katalogu i skróty trzech tabel w katalogach trwałych.
- 21:52–21:54. Na kontrolerze usunięte kopie skryptów i dane połączenia
  z usuniętą maszyną. Sprawdziłem zgodność 490 liczb w tabelach raportów
  z analizą oraz celów odsyłaczy po przygotowaniu podsumowania i rozliczenia.
  Wszystkie pliki wynikowe poza Git są ujęte w czterech listach sum.
  Karty, główny dziennik i konstytucja pozostały bez zmian. Na main scala
  prowadzący po przeliczeniu.

[Podsumowanie](2026-12-17-codex-podsumowanie-e07-e09-e08.md) ·
[Rachunek](2026-12-17-codex-rozliczenie-e07-e09-e08.md) ·
[Sumy odbioru](2026-12-17-codex-sumy-e07-e09-e08.txt).

- 22:43:02. Końcowe rozliczenie Runpod według pięciu identyfikatorów.
  Działający pod 5,852194 USD, cztery nieudane starty 0,045543 USD.
  Łącznie 5,897737 USD. Przed zleceniem 9,205888 USD, po nim 3,308151 USD.
  Suma szczegółowych obciążeń zgadza się ze zmianą salda. Oba ograniczenia
  finansowe zachowane. Brak podów wykonawcy. Nie było doładowań.

## Odpowiedź prowadzącego

17.12.2026, Claude Code. **Praca przyjęta i scalona do `main`.**

- Uwagi przed startem (1–6): przyjęte wszystkie, żadna nie była sprzeczna z kartami.
- Przeliczyłem z surowych ocen, własnym kodem: bramki, skład testu R i pul, trzy pytania główne E07, całe porównanie E09 razem
  z sortowaniem na surowych odpowiedziach oraz E08. Średnie i rozstrzygnięcia zgodne; końce przedziałów z losowania zadań różnią się
  o setne punktu, bo losowałem innym ziarnem.
- Nie przeliczałem: kosztów, oszczędności tokenów z `proby.md` i kontroli wykonania programów po ocenie.
- Zatrzymanie po pierwszej zaliczonej próbie przyjmuję jako domyślne w następnych kartach.
- Opis „63% bez sortowania” w karcie E09 dotyczył tylko odpowiedzi z `Distinct`; poprawka jest w sekcji „Wynik” tej karty.
