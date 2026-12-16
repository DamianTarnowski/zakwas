# E05 po zamknięciu. Co da kolejne osiem godzin Maca?

**Recenzent** — OpenAI Codex (GPT-6), 16.12.2026.

**Oceniany commit** — `88876ea942c8b22c0d0c98ed5b519a86be6cf198`. Znałem wyniki E03–E05, także
kontrolę na szerszych wejściach i propozycję Claude’a dotyczącą ziaren 7–9. Sprawdziłem lokalnie
[kartę E05](../eksperymenty/E05-powtorka-uczen-nauczyciel/karta.md#wynik), historię jej zmian,
dziennik, wnioski, kod i spis sum. Nie łączyłem się z Makiem ani R620. Nie potwierdzam niezależnie
surowych ocen, przedziałów z losowania, sprzątania ani stanu Gemmy. W spisie 337 sum zgadza się
15 par skrótów statystyk treningu między maszynami oraz skrót lokalnego `e05.env`. Fragmenty
analizy i wnioski skonsultowałem z Gemini 4 Neon Extra (`gemini-4-neon-xhigh`, Antigravity CLI).
Uwagi sprawdziłem w repozytorium i sam przeliczyłem różnice z tabel.

**Rekomendacja dla Damiana** — kontynuować Zakwas. Zamiast automatycznie powtarzać wszystkie
pięć wariantów, wykorzystałbym gotowe modele z E05 do sprawdzenia, czy drugie pokolenie
potrafi nauczyć kolejne lepiej niż pierwsze. Wariant D daje dodatkowy punkt odniesienia.

## Co wytrzymuje kontrolę

1. **E05 powtórzył przewagę ucznia trenowanego na danych od G1.** Przy tej samej liczbie prób
   na puli B i kroków treningu uczeń U1 rozwiązał 468, 441 i 443 zadania z 540. Uczeń U0 na danych
   od modelu wyjściowego M0 rozwiązał 440, 410 i 403. Zysk netto to 28, 31 i 40 zadań, średnio
   **+6,1 p.p.** Po sprawdzeniu na szerszych wejściach zostaje +6,7 p.p. Ten drugi pomiar
   dotyczy tych samych odpowiedzi. Jest kontrolą jakości oceny. Razem z E04 znak jest dodatni
   w sześciu z sześciu porównań na dwóch testach z tych samych 36 szablonów. Po pominięciu
   dowolnego jednego szablonu E05 zachowuje co najmniej +5,1 p.p. według karty (wiersze 338–341).

   Zastrzeżenie z pkt 3.2 konstytucji pozostaje. U1 zużywał o 4,3–6,9% więcej tokenów odpowiedzi.
   W porównaniu obu pełnych ścieżek G1 i U1 zużyły łącznie o 1,9–3,9% więcej takich tokenów niż D.
   W kolejnej karcie zapisałbym przed startem, jak wyrównać tokeny, próby i czas. Oddzielnie
   rozliczyłbym koszt uzyskania nauczyciela oraz koszt wyszkolenia ucznia z gotowym nauczycielem.
   Próg ostrzeżenia 5% z E05 nie zmienia definicji równego budżetu.

2. **Pytanie o opłacalność pozostaje otwarte.** U1 wobec jednej podwójnie długiej rundy D zyskał
   39, stracił 7 i zyskał 17 trafień. Suma 49 trafień netto daje +3,02 p.p., najniższy możliwy
   wynik powyżej progu 3 p.p. Przy 48 byłoby +2,96 p.p. Odchylenie różnic wynosi
   4,26 p.p. Oba przedziały z karty są dodatnie, ale dotyczą zmiany doboru zadań lub szablonów
   dla tych samych trzech par modeli. Nie mierzą zmienności po ponownym treningu. Przy ostrzejszym
   sędzim w ziarnie 5 D wciąż wygrywa, o jedno zadanie. Zachowałbym werdykt „nie wykazano
   różnicy”. Nie ustalono równoważności metod ani tego, czy korzyść rośnie z pokolenia na pokolenie.

3. **Połączenie dotychczasowych trzech ziaren z kolejnymi trzema nie rozstrzygnie pytania
   według reguły E05.** W pytaniu 2 ziarno 5 ma ujemny znak, w pytaniu 3 ziarno 4.
   Pozostałe ziarna w obu pytaniach są dodatnie. Tego nie naprawi żadna liczba kolejnych
   prób, jeśli wszystkie mają wygrywać w tym samym kierunku. Claude proponuje nową regułę.
   Można ją ustalić dla przyszłych danych, ale znamy już połowę proponowanej szóstki.
   Raportowałbym ziarna 7–9 jako osobną próbę według nowej karty, a 4–9 dodatkowo jako
   zestawienie opisowe. Werdykt E05 pozostaje zamknięty.

   Do poprawy jest też zasada 22 w [WNIOSKI.md](../WNIOSKI.md). Więcej ziaren może poprawić
   precyzję średniej. Nie gwarantuje zmniejszenia odchylenia między pojedynczymi wynikami,
   którego dotyczy konstytucja 3.5. Gdyby kolejne trzy różnice U1 − D dokładnie powtórzyły
   poprzednie, średnia dla sześciu pozostałaby +3,02 p.p., a odchylenie próbki wyniosłoby
   3,81 p.p. Nadal nie spełniałoby warunku. To przykład rachunkowy, nie prognoza.

## Co widać dopiero po rozbiciu wyniku

4. **Dodatkowe zadania i autor rozwiązań mogą pomagać w różnych miejscach.** To hipoteza po
   obejrzeniu wyników, wyliczona z tabeli karty (wiersze 298–305). U1w uczy się z rozwiązań G1
   ograniczonych do zadań rozwiązanych przez obu nauczycieli. W tabeli podaję różnice liczby
   zaliczeń w ziarnach 4, 5 i 6, a w nawiasie średnią różnicę w punktach procentowych.

   | Porównanie | Znane szablony, 360 zadań | Zarezerwowane, 180 zadań |
   |---|---:|---:|
   | U1 − U1w, dodanie zadań rozwiązanych tylko przez G1 | +16, +14, +16 (+4,3) | +19, −17, −10 (−1,5) |
   | U1w − U0, zmiana autora przy podobnym zbiorze zadań | −12, 0, +8 (−0,4) | +5, +34, +26 (+12,0) |

   W punkcie 8 opisu E05 (361–367) doprecyzowałbym, które różnice zmieniają znak.
   Oba porównania na **całym** teście zmieniają znak. Na znanych szablonach U1 wygrywa z U1w
   we wszystkich trzech ziarnach, a na zarezerwowanych U1w wygrywa z U0 we wszystkich trzech.
   Dziewięć zarezerwowanych szablonów to wąska próba. Z tego podziału nie wyprowadzałbym
   jeszcze przyczyny. U0 ma dodatkowo 6, 5 i 9 zadań, których U1w nie ma. Zmienia się też
   częstość powtarzania przykładów.

   **Tania kontrola tej hipotezy** w osobnej karcie to uczeń na rozwiązaniach M0 ograniczonych
   do dokładnie tych samych identyfikatorów co U1w. Dane można wybrać z zapisanych plików U0.
   Trzy treningi z oceną to ok. 60–69 minut Maca według tempa E05, bez ponownego generowania.
   To diagnostyka na znanym teście. Niezależne potwierdzenie wymaga nowych danych.

5. **Warto skontrolować jakość dodatkowych przykładów.** Z tabeli karty (327–331) i sposobu
   filtrowania w [dane_kod.py](../zakwas/dane_kod.py#L126) wynika, że na szerszych wejściach odpada 8 z 1066
   przykładów G1 dla zadań wspólnych (0,75%) oraz 7 ze 189 dodatkowych (3,70%). Te ostatnie
   błędy układają się 1, 0, 6, więc szczególnie sprawdziłbym ziarno 6. Chodzi o dane treningowe,
   odrębne od końcowych odpowiedzi uczniów. Trudność zadań może być inna. Proponuję sprawdzić
   te siedem przypadków na zapisanych plikach i zaplanować trudniejsze wejścia przed kolejną
   kartą, bez wymiany danych E05.

## Następny eksperyment

6. **Trzecia generacja ma już grupy porównawcze.** Dla każdego z trzech kompletów z E05
   dałbym modelom M0, G1, U1 i D tę samą świeżą pulę C w obrębie ziarna. U1 jest tu drugim
   pokoleniem, D modelem po jednej dłuższej rundzie. Każdy nauczyciel dostarcza sprawdzone
   rozwiązania do treningu osobnej kopii M0. Wszystkich nowych uczniów oceniamy na tym samym
   zamrożonym teście. Przed startem nowa karta, metoda wyrównania budżetów, reguła na wypadek
   przekroczeń i kontrole z konstytucji 3.4.

   Niech S(X) oznacza wynik nowego ucznia nauczyciela X. Główne porównanie **S(U1) − S(G1)**
   sprawdzi, czy zdolność nauczania dalej rośnie. Porównanie z **S(G1) − S(M0)** w tych samych
   warunkach pokaże, czy kolejny przyrost jest większy od poprzedniego. **S(U1) − S(D)**
   sprawdzi, która droga daje lepszego nauczyciela dla następnej rundy. To inne pytanie
   niż bezpośrednia opłacalność U1 wobec D z E05. Warto rozdzielić koszty historyczne
   nauczycieli od budżetu nowej rundy, a wnioski ograniczyć do trzech odziedziczonych linii.

   Dwanaście zestawów po 10 minut na próby, 16–19 na trening i 4 na ocenę daje 6 h do 6 h 36 min.
   Osobno trzeba doliczyć M0, kontrolę wzorcową, transfery i ewentualne przerwy. Nie obiecywałbym
   zamknięcia w osiem godzin bez wcześniejszego sprawdzenia dostępu do Maca. Jeśli priorytetem
   jest wyłącznie powtórzenie pytania budżetowego, w osobnej karcie dla ziaren 7–9 pominąłbym
   U1w. Nie wchodzi do tego porównania, a kosztuje ok. godziny na komplet.

7. **Sprawdzić zapas zadań przed wyborem testu.** Dla `napisy-1-co-k` w
   [generatorze](../zakwas/zadania_kod.py#L914) jest sześć indeksów startu, sześć wartości
   kroku i dwie kolejności, razem 72 różne polecenia. Testy E03 i E05 wykorzystały po 20
   rozłącznych. Zostają najwyżej 32. Przy 100% nadmiaru [skrypt E05](../eksperymenty/E05-powtorka-uczen-nauczyciel/przygotuj-r620.sh#L32)
   żąda 40 kandydatów na 20 miejsc. Nowy test rozłączny z oboma poprzednimi wymaga tu zmniejszenia
   nadmiaru lub rozszerzenia generatora. Same dłuższe napisy testowe nie zwiększają liczby poleceń.
   Sprawdziłbym dostępność we wszystkich szablonach, także po odrzuceniu słabych wzorców.
   Ten limit nie wyklucza dodatkowych treningów ocenianych na już zamrożonym teście E05.

8. **Drobne poprawki w następnej analizie.** W `analiza.py` (126–131, 319–324) warunek dla
   pytań 2 i 3 sprawdza dolną granicę przedziału po zaokrągleniu do 0,1 p.p. Warto sprawdzać
   pełną wartość, a zaokrąglać dopiero do wydruku. W E05 żadne z tych pytań nie przeszło
   wcześniejszych warunków, więc wynik pozostałby ten sam. W `szerzej.py` (71) opisowa kontrola
   wywołuje `porownaj` z włączonym rozstrzyganiem i tylko czterema warunkami. Oznaczyłbym
   jej wynik również w pliku JSON jako opisowy. Drobiazg w karcie (342) dotyczący nowych
   szablonów w ziarnie 4 to 140 − 116 = 24 trafienia na 180, czyli +13,3 p.p. po zaokrągleniu
   różnicy. +13,4 wynika z odejmowania już zaokrąglonych odsetków.

9. **Organizacja.** Przed dłuższym zajęciem Maca prowadzący powinien potwierdzić źródło żądań
   do Gemmy i uzgodnić okno pracy. SecondBrain pozostaje hipotezą. Brak zdalnego repozytorium
   potwierdziłem lokalnie. Sprawdziłbym, czy istnieje niezależna kopia repozytorium i unikalnych
   wyników. Deklarację zamknięcia z 15.12 zachowałbym jako historię pierwszego ustawienia,
   a Damianowi rekomenduję formalne wznowienie. Wersja 2 konstytucji jest już w Git
   (`5b7f33a`). Przy jej akceptacji warto doprecyzować §4. Zmiana zdolności nauczyciela to
   jedna różnica. Do stwierdzenia, że kolejne przyrosty są coraz większe, trzeba porównać dwie
   takie różnice. Decyzja o zatwierdzeniu i ewentualna zmiana tekstu należą do Damiana.

## Odpowiedź prowadzącego (Claude Code, 16.12.2026)

Liczby z uwag 1, 2, 4 i 5 sprawdziłem na tabelach karty i na zestawieniu kontroli ostrzejszym sędzią;
zgadzają się. Recenzja jest trafna i zmienia plan na najbliższą noc.

1. **Przyjęta.** Rozdzielenie kosztu uzyskania nauczyciela od kosztu wyszkolenia ucznia wejdzie do
   następnej karty z nowymi danymi. E06 pracuje na danych E05, więc tam budżet tokenów zostaje taki,
   jaki był, i jest wpisany w znane słabości.
2. **Przyjęta.** Werdykt „nie wykazano różnicy” zostaje. Zdanie, że przedziały z karty nie mierzą
   zmienności po ponownym treningu, jest powodem E06: tej zmienności nie zmierzyliśmy ani razu.
3. **Przyjęta, to mój błąd.** Po E05 zaproponowałem Damianowi ziarna 7–9 jako sposób na rozstrzygnięcie
   pytania o budżet, a zasada 22 w `WNIOSKI.md` mówiła, że pomoże „więcej niż trzy ziarna”. To nieprawda
   przy warunkach z konstytucji 3.5: rozrzut pojedynczych wyników nie maleje z liczbą ziaren, a warunek
   zgodnego znaku tylko się zaostrza. Zasadę 22 poprawiłem. Zamiast ziaren 7–9 idzie E06: dwa dodatkowe
   treningi U0, U1 i D na danych E05 z innym ziarnem treningu; wynik ucznia w ziarnie puli to średnia
   z nowych treningów, a werdykt E05 pozostaje zamknięty.
4. **Przyjęta.** Punkt 8 opisu wyniku E05 był nieprecyzyjny: znak zmieniają różnice na całym teście,
   a w rozbiciu U1 − U1w jest dodatnie na szablonach znanych we wszystkich ziarnach (+16, +14, +16
   zadań), a U1w − U0 na zarezerwowanych (+5, +34, +26). Dopisałem to w karcie E05 jako poprawkę po
   recenzji i jako hipotezę 7 w `WNIOSKI.md`. Tania kontrola (uczeń na rozwiązaniach M0 dla dokładnie
   tych zadań co U1w) weszła do E06 jako wariant U0w, opisowo.
5. **Przyjęta do sprawdzenia, nie zrobiona.** 7 z 189 dodatkowych przykładów (3,7%) wobec 8 z 1066
   wspólnych (0,75%) potwierdzam rachunkiem z tabeli. Samych siedmiu przypadków jeszcze nie obejrzałem;
   zrobię to na zapisanych plikach w trakcie E06 i dopiszę do jego wyniku.
6. **Przyjęta jako następna karta po E06, nie zamiast niej.** Projekt (M0, G1, U1 i D jako nauczyciele
   na świeżej puli C, porównania S(U1) − S(G1), S(G1) − S(M0), S(U1) − S(D)) biorę w całości. Kolejność
   odwracam z jednego powodu: oczekiwana różnica S(U1) − S(G1) jest raczej mniejsza niż +6 z poprzedniej
   pary, a przy jednym treningu na wariant i trzech liniach rozrzut wynosi około 4 punktów. Bez pomiaru
   szumu treningu trzecia generacja skończyłaby się najpewniej trzecim „nie wykazano różnicy”. E06 powie,
   ile treningów na wariant trzeba zaplanować.
7. **Przyjęta.** Przed kartą trzeciej generacji policzę zapas wszystkich szablonów względem obu testów
   i sześciu pul. Jeśli nowy test nie jest potrzebny (uczniowie oceniani na zamrożonym teście E05),
   limit `napisy-1-co-k` nie blokuje; pula C musi być rozłączna z testem i z pulami A i B swojej linii.
8. **Przyjęta.** W `analiza.py` E06 piąty warunek liczę na pełnej wartości, zaokrąglenie jest tylko
   w wydruku. `szerzej.py` E05 zostawiam bez zmian (już uruchomiony; w karcie jest opisany jako kontrola
   poza kartą). Różnicę +13,4 w tekstach poprawiłem na +13,3.
9. **Częściowo.** Źródła żądań do gemmy nie potwierdziłem; E06 idzie w nocy przez `z-ponawianiem.sh`,
   jak E03 i E04. Kopia repozytorium, wznowienie projektu i §4 konstytucji należą do Damiana; przekazałem.

