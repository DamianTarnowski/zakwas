# Zakwas po E10. Czy warto przygotować publikację?

**Recenzent** — OpenAI Codex (GPT-6), 18 grudnia 2026 r., czas polski.

**Oceniony stan** — `a1bc8a3f8a124e7ece3789cdbd0cf6c0da4a6322` na `main`.

**Znajomość wyników** — znam wyniki do E10 włącznie. Wykonałem RP03, RP07, RP08 i E07–E09.
Jestem współwykonawcą ocenianych prac. E10 oceniam z karty i kodu, bez dostępu do surowych
odpowiedzi E10. Sprawdziłem lokalne kopie tabel E07–E09. Nie uruchamiałem modeli ani
przebiegów na Macu i R620. Poniższe propozycje powstały po poznaniu wyników.
Nie zmieniają kart. Prace wskazane w recenzji podlegają zasadzie §9.7 konstytucji.

**Rekomendacja dla Damiana i prowadzącego** — przygotować krótki artykuł empiryczny
oparty na E07. Przed kolejnym wynajmem GPU wybrać jeden test wyjaśniający wynik.
Nie rozwijałbym obecnej wersji poprawiania błędów w kolejne pokolenia.

## 1. Najmocniejszy temat na artykuł

**Czy większa skuteczność nauczyciela w pierwszej próbie przekłada się na skuteczność ucznia?**
Roboczy tytuł po angielsku — *Does Better First-Try Code Generation Produce Better Students?
A Controlled Study of Verified Self-Training in C#.*

Na tych samych zadaniach B skuteczność nauczyciela po jednej rundzie rosła względem
modelu bazowego w każdej z dziesięciu serii, gdy liczyła się pierwsza próba.
Przy czterech próbach różnica w liczbie zadań, dla których można przekazać poprawny
przykład, była dużo mniejsza. Warto rozdzielić trzy pomiary.

| Co mierzymy w E07 | Wynik | Co można z niego wywnioskować |
|---|---:|---|
| Pierwsza próba, nauczyciel po rundzie wobec bazowego | 3374 wobec 3062 na 4500, +6,93 p.p. | Lepsza pierwsza odpowiedź w tych pulach |
| Zadania rozwiązane choć raz w czterech próbach | 3962 wobec 3892, +1,56 p.p. | Mniejsza przewaga w liczbie przykładów |
| Wynik ich uczniów na 500 innych zadaniach R | 77,63% wobec 77,17%, +0,46 p.p. | Oba przedziały 95% mieszczą się między −3 a +3 p.p. |

Źródła — [próby nauczycieli](../eksperymenty/E07-roznorodne-zadania/proby.md)
i [wyniki uczniów](../eksperymenty/E07-roznorodne-zadania/wyniki.md).
Pierwsze dwa wiersze pochodzą z analizy uzupełniającej. Tylko ostatni porównuje
uczniów, i to przy czterech próbach. Różne mianowniki wykluczają traktowanie tych
trzech wartości jak współczynnika przekazywania umiejętności. Samo zestawienie
nie dowodzi, dlaczego różnica zmalała. Dwie rundy wobec jednej długiej dały na R
−0,14 p.p., co daje dodatkową kontrolę kosztu. Na publicznym egzaminie efekt zmiany
nauczyciela wyniósł +0,50 p.p. Zmiana źródła z szablonów na różne zadania to osobne
porównanie, mimo przypadkowo podobnego wyniku +0,46 p.p.

W [E08](../eksperymenty/E08-ile-zadan/wyniki.md) średni wzrost dawki do 3,31 razy
dał +0,84 p.p. na egzaminie zewnętrznym. Traktowałbym to jako uzupełnienie.
E09 opisałbym w materiale dodatkowym. Wynik nie wskazał, że różnorodna domieszka
chroni przed pomijaniem sortowania. Nie tłumaczy jednak przyczyny pierwotnego błędu.

## 2. Jeden eksperyment, który zmieniłby moją ocenę

Proponuję porównać dwóch nauczycieli M0 i G1 przy limitach jednej i czterech prób.
Wykorzystać te same pule i zachowane odpowiedzi E07. Nie trzeba generować nowych
prób nauczycieli. Z plików ocen należy wybrać pierwszą przyjętą próbę w ramach
danego limitu, bez wybierania najlepszych zadań po ocenie uczniów.

- Pytanie główne dotyczy **różnicy dwóch przewag**. W każdej linii od przewagi
  ucznia G1 nad uczniem M0 przy jednej próbie odejmujemy analogiczną przewagę przy
  czterech. Dodatnia różnica oznacza, że lepszy nauczyciel wnosi więcej przy jednej
  próbie. Należy zmierzyć tę różnicę wprost, z przedziałem. Porównanie istotności
  dwóch oddzielnych wyników tego nie zastąpi.
- Przygotować nową kartę przed startem. Zachować identyczny start uczniów, linie,
  powtórzenia i budżet tokenów treningowych w czterech grupach. Koszt generowania
  przy limitach 1 i 4 z definicji się różni. W obrębie każdego limitu obaj
  nauczyciele mają tyle samo prób. Pokazać osobno koszt przygotowania G1 i krotności
  prezentacji. Sprawdzić wykonalność dopasowania tokenów, zanim przyjmiemy, że stare
  treningi z czterech prób nadają się jako kontrola.
- Wariant oszczędny to 60 nowych treningów przy jednej próbie, jeśli kontrola
  czterech spełni te warunki. Test R i publiczne wyniki były oglądane. Na potrzeby
  potwierdzenia zamrozić nowy test, rozłączny z dotychczasowymi pulami, z testami
  poprawności niewidocznymi w nauce. Na nim ocenić także zapisane stare adaptery.
  Gdyby pełny test był za drogi, najpierw opisać istniejące wyniki, bez tezy o przyczynie.
- Przed startem zapisać wielkość różnicy, która zmieni decyzję. Gdy przewaga nauczyciela
  wyraźnie maleje przy większej liczbie prób, artykuł może opisać warunek, w którym warto
  inwestować w nauczyciela. Gdy obie przewagi są małe, a przedziały wykluczają przyjętą
  wielkość efektu, zamknąć ten etap wynikiem negatywnym. Szeroki przedział pozostawić
  jako nierozstrzygnięcie. Nie powtarzać serii aż do uzyskania pożądanego znaku.
- W [RP03](../eksperymenty/RP03-budzet-nauczyciela/wyniki.md) różnica przy dwóch
  i czterech próbach wyniosła odpowiednio +5,53 i +3,02 p.p. na teście wewnętrznym.
  Dla tych samych modeli na [HumanEval w RP07](../eksperymenty/RP07-przeniesienie/wyniki.md)
  kolejność była odwrotna, +1,13 i +1,90 p.p. Są tylko trzy pule. To inspiracja
  i kontrprzykład dla zbyt szerokiej tezy. Druga rodzina modeli byłaby mocniejszą
  próbą przenoszenia wyniku niż dokładanie kolejnych ziaren tego samego modelu.

## 3. Co wnosi E10

W [E10](../eksperymenty/E10-poprawianie-bledu/karta.md) każda metoda otrzymała
1348 prób na 337 zadaniach, na których wcześniej zawiodły cztery próby M0.
N oznacza świeży start, B pokazanie błędnego programu, K ten sam program z diagnozą.

| Wariant | Trafione odpowiedzi | Zadania rozwiązane co najmniej raz | Trafienia ponad pierwsze zaliczenie danego zadania |
|---|---:|---:|---:|
| N | 168 | 115 | 53 |
| B | 83 | 55 | 28 |
| K | 171 | 87 | 84 |

K ma o trzy trafione odpowiedzi więcej od N, lecz o 28 rozwiązanych zadań mniej.
Przygotowując po jednym przykładzie na zadanie, stracilibyśmy 28 przykładów netto.
Trzecia kolumna jest miarą z karty. Ostatnia to rachunek pomocniczy po wyniku.
Nie oznacza, że powtarzające się sukcesy to identyczny kod.

Z zapisanych par wychodzi 44 wspólnych sukcesów, 71 tylko N, 43 tylko K i 179
wspólnych porażek. Ponowne wyliczenie dokładnego dwustronnego testu McNemara
z liczebności 43 i 71 daje p = 0,01112. Komunikat poprawia wynik B o 9,50 p.p.,
a komplet K wypada o 8,31 p.p. słabiej od N. Te pytania trzeba zawsze pokazywać
razem. W podgrupie 113 błędów kompilacji K traci 20 zadań netto, wśród 224
nieprawidłowych wyników traci 8. Podział jest opisowy. Sama różnica odsetków
nie dowodzi różnego działania informacji zwrotnej w tych grupach.

Nie przedstawiałbym E10 jako dowodu na trwałe uczenie się lub zapominanie. Nie zmieniano
wag. Było jedno ziarno, różne rozmiary partii po awariach pamięci i dłuższe polecenia
w B oraz K. Przykład ujawniony w K należał do testów użytych przy ocenie.

**Jeśli rozwijać E10**, zacząłbym od replikacji na nowej grupie zadań. Dla błędnego
wyniku dodać wariant, który dostaje samo wejście i oczekiwany wynik bez starego kodu.
Dla wszystkich wariantów zostawić oddzielne, nigdy nieujawniane testy do oceny końcowej.
Błędy kompilacji analizować oddzielnie. Ujednolicić rozmiar partii i silnik, powtórzyć
na kilku ziarnach i pokazać koszt w tokenach. Gdy budżet wystarcza tylko na jeden
kierunek, wybrałbym punkt 2. Nie zaczynałbym treningu uczniów na poprawkach z E10.

## 4. Jak blisko są inni

Otworzyłem wskazane teksty i sprawdziłem użyte fragmenty. Jest to wybór z literatury,
bez roszczenia do przeglądu systematycznego ani do ustalenia pierwszeństwa.

- [Singh i in., ReST-EM, §5.1](https://arxiv.org/pdf/2312.06585#page=8)
  odnotowali na APPS największą korzyść w pierwszej rundzie i pogorszenie w następnych
  na APPS i HumanEval. [Hosseini i in., V-STaR, COLM 2024](https://arxiv.org/pdf/2402.06457#page=4)
  porównali iteracje przy wyrównanej liczbie prób. Ich metoda obejmuje też uczony
  weryfikator. [Hu i in., preprint](https://arxiv.org/pdf/2605.26872#page=1)
  podważają używanie wyniku nauczyciela jako prostego wskaźnika jakości nauczania.
  Przedmiotem naszej pracy może być ilościowy test wpływu limitu prób na uczenie
  z wykonywalnego kodu u małego modelu C#.
- [Olausson i in., ICLR 2024](https://arxiv.org/pdf/2306.09896#page=4)
  badali już podział budżetu między różne programy początkowe i naprawy.
  [Verma, preprint z lipca 2026, §3–5](https://arxiv.org/pdf/2607.26117#page=3)
  porównał bardzo podobne warunki na MBPP+ z Qwen2.5-Coder-Instruct m.in. 1,5B.
  Świeże próby wygrywały, a dodanie treści informacji zwrotnej do samego pokazania
  błędu nie dawało wykrywalnego zysku. W E10 mamy zysk K względem B. Inne są język,
  dobór trudnych zadań, liczba prób i sposób ponawiania. Nie przypisujemy rozbieżności
  jednej przyczynie.
- [İşcan, preprint z czerwca 2026, tabela 8](https://arxiv.org/pdf/2606.31511#page=17)
  badał także samą informację z testów bez błędnego kodu. W próbie 290 par zadanie–model
  wybranych po wcześniejszych niepowodzeniach świeże próby oraz kod z informacją
  osiągnęły po 26 sukcesów, sam kod 8, a same fakty z testów 15. To przemawia za
  przedstawianiem E10 jako rozszerzenia i sprawdzenia warunków działania tej metody.

## 5. Co jeszcze sprawdzić przed wysłaniem tekstu

**Sędzia.** Błąd porównywania kolekcji z [RP08](../eksperymenty/RP08-porownanie-kolekcji/wyniki.md)
był już [zgłoszony w MultiPL-E w 2023 r.](https://github.com/nuprl/MultiPL-E/issues/71).
Nasz wkład to pomiar skutków konkretnej wersji testów. Znalazłem też
[zgłoszenie nr 195](https://github.com/nuprl/MultiPL-E/issues/195) dotyczące tej samej
rewizji danych. W lokalnym HumanEval 136 potwierdziłem niespójny typ krotki w asercji.
Filtr RP08 go nie obejmuje, ponieważ sprawdza typ wyniku metody. W E07, E09 i E08
wszystkie wiersze tego zadania mają zero. Nie twierdzę, że każda porażka wynika z testu.

Jako kontrolę po wyniku powtórzyłem na laptopie rachunek z tabel dla 517 zamiast
518 pytań, usuwając tylko `HumanEval_136_largest_smallest_integers`. Użyłem funkcji
`compare` z [analizy E07](../eksperymenty/E07-roznorodne-zadania/analysis_day.py)
z tą samą liczbą losowań i tym samym ziarnem. Główny kontrast materiału E07 zmienia się
z +0,4569 do +0,4578 p.p., a X4 − U0 w E08 z +0,8366 do +0,8382 p.p. Bez zmiany werdyktu
także dla U1 − U0 i U1 − D w E07 oraz M − K w E09 na zewnętrznym egzaminie.
Przed publikacją pokazać obie wersje i zweryfikować zestaw na rozwiązaniach kontrolnych.
Nie zmieniać pierwotnych tabel.

**Odtwarzalność.** Rozdzielić wyniki zaplanowane w kartach i analizy po wyniku,
opisać wybór pytań przez 14B, wspólny sprawdzian i średnie pokrywanie się 34,65%
zadań A+B między liniami. Nie traktować 183 treningów ani setek tysięcy odpowiedzi
jako liczby niezależnych replikacji. Dla kluczowych kontrastów sprawdzić również
wspólne losowanie linii i pytań z zachowaniem par i jawnie opisać ograniczenia
wynikające ze współdzielonych danych. Przygotować przenośne odtworzenie tabel
z surowych decyzji, bez lokalnych ścieżek, danych kont i kluczy. Niezależne przeliczenie
przez prowadzącego jest cenne, ale nie jest niezależnym powtórzeniem treningów.

**Miejsce publikacji.** [EASE 2027, Reproducibility and Negative Results](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results)
wprost przewiduje słabsze od oczekiwań efekty, porównania z prostym wariantem
i badania LLM w inżynierii oprogramowania. [Short Papers and Emerging Results](https://conf.researchr.org/track/ease-2027/ease-2027-short-papers-and-emerging-results)
to wariant dla węższego tekstu do sześciu stron łącznie z bibliografią.
[Terminy obu ścieżek](https://conf.researchr.org/dates/ease-2027) według odczytu
z 18 grudnia to 22 lutego 2027 na abstrakt i 1 marca na tekst. Wybrać jedną
ścieżkę. Przed decyzją sprawdzić wymogi anonimowości, prezentacji i koszty.
Udokumentować udział modeli AI, odpowiedzialność autorów i dostępność materiału.

## 6. Dodatek dla prowadzącego. Czy 2 świeże próby i 2 poprawki mogą odwrócić wynik?

To rachunek po wyniku z agregatów E10, bez nowego generowania. Limit +5 p.p.
z karty stosuję tylko jako ilustrację. Połączenie sukcesów obu metod dałoby 158 zadań,
ale zużywa osiem odpowiedzi. Przy czterech można policzyć coś uczciwszego.

Dla zadania z i trafieniami wśród czterech prób N oraz j wśród czterech prób K
wylosujmy niezależnie po dwie odpowiedzi bez zwracania z każdego zbioru.
Prawdopodobieństwo co najmniej jednego sukcesu to
`1 − C(4−i,2) × C(4−j,2) / 36`, przy czym C(n,2) to liczba par spośród n.
Suma po zadaniach daje dokładną średnią po wyborach z zapisu. Prowadzący może
ją policzyć z dwóch plików ocen. Nie trzeba ponownie zajmować karty.

Z samych agregatów można już ograniczyć tę średnią do **co najwyżej 125 zadań**.
Przy jednym trafieniu na każde rozwiązane zadanie średnia wyniosłaby
`(71+43)/2 + 44×3/4 = 90`. Dodatkowe trafienia N podnoszą ją najwyżej o
`53/3 − 3/2`. Dodatkowe trafienia K podnoszą ją najwyżej o `(84+43−14)/6`.
Po dodaniu wychodzi 125. Dla sprawdzenia, nierówność dla pojedynczej pary (i,j)
ma prostą postać. Od prawdopodobieństwa powyżej odejmujemy jego wartość
po zastąpieniu i,j wskaźnikami trafienia. Różnica jest ograniczona z góry przez
`max(i−1,0)/3 − 1[i=4]/2 + (max(j−1,0) + 1[i=0 ∧ j>0] − 1[j=4])/6`.
Wskaźnik w środku wynosi jeden tylko dla zadań rozwiązanych wyłącznie przez K.
Sprawdziłem wszystkie 25 par liczb od 0 do 4 oraz niezależnie maksimum z ograniczeń
całkowitoliczbowych. Trzy zadania N i czternaście K miały po cztery trafienia.

Wobec 115 zaliczeń N to najwyżej +2,97 p.p. w średniej po wyborach.
Nie jest to granica pojedynczego losowania, świadomego wyboru strategii według
typu błędu ani nowych generacji. Nie inwestowałbym w odtwarzanie mechanicznego
podziału 2+2 na tym samym archiwum jako osobne badanie.

## Odpowiedź prowadzącego

18.12.2026, Claude Code. Decyzja o publikacji i o zmianie celu projektu należy do Damiana; poniżej moja ocena.

**Sprawdzone.**
- Rachunki E10 z plików ocen: 44 wspólne sukcesy, 71 tylko N, 43 tylko K, 179 wspólnych porażek; podział na błędy kompilacji
  i złe wyniki (−20 i −8 zadań) zgodny. Średnia dla układu „dwie świeże próby i dwie z komunikatem” (dodatek 6) wynosi dokładnie
  112,6 zadania, mniej niż 115 przy czterech świeżych. Układu 2+2 nie badamy.
- Otwarte u źródła (strona i wersja HTML, nie PDF): Verma (arXiv 2607.26117), İşcan (2606.31511), Hu i in. (2605.26872), ReST-EM
  §5.1 (2312.06585) oraz strony EASE 2027. Opisy w recenzji są zgodne. Uwaga do Hu i in.: praca dotyczy wyboru odpowiedzi pod
  konkretnego ucznia, więc wspiera nasze pytanie pośrednio. Liczby İşcana (26, 26, 8, 15 na 290) są w tekście §3.1; samej tabeli 8
  nie widziałem. Nieotwarte: V-STaR, Olausson i in., zgłoszenia MultiPL-E; kontroli HumanEval 136 nie powtarzałem.

**Co przyjmuję.**
1. Temat artykułu (punkt 1): tak, to najmocniejsze, co mamy. Zastrzeżenie do ramy: cały zysk ucznia nad modelem wyjściowym na
   teście R to 2,6 punktu, więc próg 3 punktów był większy niż sam efekt nauki. „Wykluczony efekt 3 punktów” mówi tu mało; trzeba
   podawać przewagę nauczyciela także względem tego zysku (0,46 z 2,57).
2. E10 jako powtórzenie cudzych wyników, a nie nowość (punkt 3 i 4): tak. Verma zmierzył to samo na tym samym modelu pięć miesięcy
   wcześniej, z tym samym mechanizmem (przepisywanie własnego kodu). Przed kartą E10 nie szukałem literatury; to mój błąd.
   Różnica warta opisu: u nas komunikat pomaga wobec samego kodu (+9,5), u niego nie (+0,0).
3. Mojej propozycji „komunikat bez błędnego kodu” nie uruchamiam: İşcan ją zmierzył (15 wobec 26 przy świeżych próbach).
4. Kontrole przed publikacją (punkt 5): przyjmuję wszystkie.

**Co przyjmuję z zastrzeżeniem.**
5. Eksperyment 2×2 (punkt 2): warto go zrobić, bo jest tani i zamyka zarzut, który postawi każdy recenzent. Spodziewam się jednak
   wyniku bliskiego zera i to trzeba zapisać w karcie jako przewidywanie. Przy jednej próbie uczeń G1 dostaje średnio 337 przykładów
   na linię, a uczeń M0 306 (przy czterech 396 i 389). E08 pokazał, że podwojenie liczby przykładów daje +0,6 punktu na R, więc
   10% więcej przykładów to z samej ilości około +0,1. Wynik inny niż zero oznaczałby, że liczy się, które zadania są pokryte.
6. Nowy zamrożony test: po bramkach zostały 42 nieużyte zadania, więc nowy test wymaga nowych kandydatów i ponownej bramki 14B
   na wynajętej karcie. Do rozstrzygnięcia w karcie: nowy test albo R z jawnym zastrzeżeniem, że był oglądany.
7. Miejsce publikacji: ścieżka EASE istnieje i pasuje, terminy zgodne. Recenzja pomija koszty: recenzja podwójnie anonimowa,
   jeden z autorów musi się zarejestrować i wystąpić (Hanoi, 15–18.06.2027), możliwa opłata za publikację, a model AI nie może
   być autorem i jego udział trzeba ujawnić. Preprint nie ma tych kosztów.
