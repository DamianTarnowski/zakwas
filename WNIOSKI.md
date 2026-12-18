# Zakwas — wnioski

Jedno miejsce na to, czego się w projekcie dowiedzieliśmy. Karty eksperymentów mówią, co wyszło
w jednym przebiegu; tutaj jest to, co z nich wynika razem. Prowadzący dopisuje wnioski po każdym
eksperymencie (także nieudanym) i po każdej rzeczy, która zmienia sposób pracy.

Każdy wpis ma źródło i siłę:

- **zmierzone** — jest karta, przebieg i liczby;
- **hipoteza** — pasuje do tego, co widzieliśmy, ale nikt tego nie sprawdził;
- **zasada pracy** — czego się nauczyliśmy o samym prowadzeniu badań.

Stan na 17.12.2026.

## Co wiemy

1. **Tempo uczenia 1e-4 jest dla tego modelu za wysokie przy pisaniu kodu.** (zmierzone, E03a,
   jedno ziarno, 90 zadań) Qwen2.5-Coder-1.5B w 4 bitach, LoRA rangi 8 ze skalą 20 na wszystkich
   warstwach, 120 kroków na 450 rozwiązaniach wzorcowych: bez treningu 50 z 90 zadań, tempo 1e-4
   daje 61, 3e-5 daje 85, 1e-5 daje 89. Przy 1e-4 model uczy się zadań, ale psuje składnię
   (24 odpowiedzi się nie kompilują). 1e-5 to wartość domyślna mlx-lm; nasze 1e-4 wzięło się
   z przyzwyczajeń z innych bibliotek, gdzie skala LoRA jest około 10 razy mniejsza.
2. **Model wyjściowy umie pisać krótkie metody według opisu.** (zmierzone, E03) 63,1% z 540 zadań
   testu przechodzi wszystkie ukryte testy: 67,8% na szablonach znanych, 53,9% na zarezerwowanych.
   To środowisko nadaje się do pomiaru: jest z czego brać poprawne próby i jest miejsce na poprawę.
3. **Model wyjściowy nie umie wykonywać programu w pamięci.** (zmierzone, E00, E00b, E02) Na
   zadaniach „co wypisze program” ma 18,5% bez rozumowania i 27,8% z zapisem toku liczenia. Na
   zadaniach z pętlami (E02) podaje dobry wynik w 15,8% przy swobodnym rozumowaniu i w 1,1%, gdy
   ma zapisać ślad krok po kroku; poprawnego śladu z poprawnym wynikiem nie zapisał ani razu.
4. **Przy tempie 1e-4 runda samouczenia na zadaniach „co wypisze program” nie poprawia modelu.**
   (zmierzone, E00b, E00c, E02) 27,8% przed, 25,8% po; przy 25–200 krokach 18–29%; w zapisie śladu
   −6,3 punktu. Nauka z bezbłędnych śladów daje +6,1 punktu przy progu 10. Uwaga: wszystkie te
   treningi miały tempo uczenia z punktu 1, więc ten wniosek dotyczy tylko tamtego ustawienia.
5. **Trening na samych parach „program → wynik” niczego nie uczy.** (zmierzone, E00) 18,5% → 15,0%.
   To samo zastrzeżenie o tempie uczenia.
6. **Jedna runda samouczenia z weryfikatorem poprawia model w pisaniu kodu.** (zmierzone, E03, trzy
   ziarna, 540 zadań testu) Model losuje po 4 próby na 450 zadań, ukryte testy wybierają pierwszą
   poprawną, uczeń trenuje na 354–362 takich przykładach: 79,0% wobec 63,1%, czyli +15,9 punktu
   (ziarna: +16,1, +15,9, +15,6), a na szablonach, których w danych treningowych nie było, +11,3.
   To pierwszy dodatni wynik samouczenia w projekcie. Dotyczy jednego modelu, trzech rodzin krótkich
   zadań i jednej rundy.
7. **Przyrost bierze się z wyboru przez weryfikator, a nie z samego dostrojenia do postaci zadań.**
   (zmierzone, E03) Uczeń na tylu samo zadaniach wylosowanych z całej puli, z próbą niesprawdzoną
   (poprawnych 52–57%), ma 59,5%: o 19,4 punktu mniej niż uczeń z weryfikatorem i o 3,6 mniej niż
   model wyjściowy. Utrwala błędy nauczyciela: 25–55 odpowiedzi się nie kompiluje (model wyjściowy 21,
   uczeń z weryfikatorem 1–8). Wybór przez weryfikator to naraz poprawne odpowiedzi i zadania, które
   model umiał rozwiązać; tych dwóch rzeczy E03 nie rozdziela.
8. **Samouczenie wzmacnia to, co model czasem umie, a nowej umiejętności nie daje.** (zmierzone, E03,
   opis po szablonach) Największy zysk jest tam, gdzie model wyjściowy trafiał rzadko (7% → 81–88%).
   Szablon, którego nie rozwiązał w czterech próbach prawie nigdy, zostaje na 0–8%, choć uczeń na
   rozwiązaniach wzorcowych ma w nim 100%.
9. **Uczeń na cudzych rozwiązaniach jest „górną granicą” tylko na zadaniach podobnych do treningowych.**
   (zmierzone, E03) Na 450 rozwiązaniach wzorcowych: 95–98% na szablonach znanych, ale 43–58% na
   zarezerwowanych wobec 53,9% modelu wyjściowego. Uczeń z samouczenia jest tam o 14,6 punktu lepszy
   (przedział bez zera; po pominięciu dowolnego jednego szablonu od +6,2 do +22,7). Czy uczeń na
   wzorcach jest na nowych szablonach gorszy od modelu wyjściowego, nie wiemy: średnio −3,3 punktu,
   ale po pominięciu jednego szablonu (odwracanie słów, 95% → 5%) wychodzi +7,5. Dlaczego przenosi się
   gorzej niż uczeń z samouczenia (styl rozwiązań czy dobór zadań), nie sprawdzaliśmy.
10. **Dwanaście ukrytych testów wystarcza do oceny odpowiedzi w stylu modelu, a zawodzi na odpowiedziach
    wyuczonych z cudzych wzorców.** (zmierzone, E03b) Na wejściach szerszych (29–600 na zadanie)
    odpada 0,8–1,4% przykładów samouczenia i najwyżej 1,2% przyjętych odpowiedzi modelu wyjściowego
    i uczniów z samouczenia, ale 8–17% przyjętych
    odpowiedzi ucznia na rozwiązaniach wzorcowych na nowych szablonach. Rozstrzygnięć E03 to nie zmienia.
11. **Uczeń po rundzie samouczenia jest trochę lepszym nauczycielem niż model wyjściowy** (pierwszy
    pomiar; powtórka w punkcie 14). (zmierzone, E04, trzy ziarna, ten sam test co E03) Uczeń trenowany na sprawdzonych
    próbach ucznia z E03 ma 81,9%, uczeń trenowany na sprawdzonych próbach modelu wyjściowego 77,9%:
    +0,9, +3,5 i +7,4 punktu, średnio +4,0 przy progu 3 i odchyleniu 3,3. Warunki z karty są spełnione
    o włos; po pominięciu jednego szablonu średnia spada do +2,6. Stała część jest na szablonach znanych
    (+4,4, +2,8, +4,7), na zarezerwowanych różnica skacze od −6,1 do +12,8. Ulepszony nauczyciel
    rozwiązuje 92–94% zadań puli wobec 80–81%, więc jego uczeń dostaje 415–425 przykładów zamiast
    360–365, głównie z szablonów, z którymi model wyjściowy ma kłopot. Wymaga powtórki na nowych
    ziarnach i nowym teście; nie mówi, czy dwie rundy są lepsze niż jedna z podwojonym budżetem.
12. **Druga runda dodaje dużo mniej niż pierwsza.** (zmierzone, E04 i E05, opisowo) Pierwsza runda dała
    +15,9 punktu nad modelem wyjściowym, druga +2,8 nad uczniem pierwszej rundy (0,0, +1,5, +7,0);
    w E05 pierwsza +18,1, druga +4,9 (+8,1, +0,4, +6,3).
    Uczeń drugiej rundy dochodzi do poziomu ucznia na rozwiązaniach wzorcowych (81,9% wobec 81,5%),
    a na szablonach zarezerwowanych jest od niego lepszy o 14,1 punktu.
13. **Ten sam przepis na innej puli zadań daje wynik różny o kilka punktów.** (zmierzone, E04 i E05)
    Uczeń modelu wyjściowego na puli B wobec ucznia modelu wyjściowego na puli A: w E04 −0,9, −2,0, −0,4,
    w E05 +3,0, −5,4, −1,1 (odchylenie 4,2). Pierwszy pomiar zaniżył rozrzut. Różnic rzędu 3–4 punktów
    między dwoma pojedynczymi treningami nie da się w tym układzie odróżnić od szumu przy trzech ziarnach.
14. **Uczeń po rundzie samouczenia jest lepszym nauczycielem niż model wyjściowy: wynik E04 powtórzony.**
    **Osłabione przez punkt 17: na nowych treningach tych samych danych przewaga się nie utrzymała.**
    (zmierzone, E05, nowe ziarna, nowy test, nowe pule, nowi nauczyciele) Uczeń ulepszonego nauczyciela
    83,5%, uczeń modelu wyjściowego 77,3%: +5,2, +5,7, +7,4, średnio +6,1 przy progu 3, odchylenie 1,2,
    przedział [+4,2; +8,0]; po pominięciu dowolnego szablonu co najmniej +5,1. Razem z E04 sześć ziaren,
    wszystkie dodatnie, średnio +5,0. W E05 przewaga jest też na szablonach zarezerwowanych (+10,6,
    przedział z losowania szablonów [+2,2; +18,9]), a na znanych jest mniejsza niż w E04 (+3,9). Uczeń
    przewyższa też swojego nauczyciela średnio o 4,9 punktu. Zastrzeżenie: w dwóch ziarnach dostał
    w treningu o 5,6% i 6,9% więcej tokenów odpowiedzi. Dotyczy jednego modelu i 36 szablonów zadań.
15. **Nie wykazaliśmy, że dwie rundy dają więcej niż jedna runda z tym samym budżetem.** (zmierzone, E05)
    Uczeń modelu wyjściowego na obu pulach z podwojoną liczbą kroków ma 80,4%; różnica wobec ucznia
    ulepszonego nauczyciela to +7,2, −1,3, +3,1 (średnio +3,0, odchylenie 4,3). Średnia wskazuje na dwie
    rundy, ale znak nie jest zgodny i rozrzut jest większy od średniej. Podwojenie danych i kroków u tego
    samego nauczyciela daje średnio +3,1 punktu (−2,0, +7,0, +4,3).
16. **Nie wiemy, skąd bierze się przewaga ulepszonego nauczyciela.** (zmierzone, E05) Rozwiązania
    ulepszonego nauczyciela dla zadań, które rozwiązał też model wyjściowy, dają ucznia lepszego średnio
    o 3,8 punktu (−1,3, +6,3, +6,3), a dołożenie zadań rozwiązanych tylko przez ulepszonego nauczyciela
    kolejne 2,3 (+6,5, −0,6, +1,1). Obie liczby zmieniają znak między ziarnami.
17. **Przewaga ulepszonego nauczyciela z E05 nie utrzymała się na nowych treningach.** (zmierzone, E06, te same
    dane, po dwa nowe treningi na ziarno puli) Uczeń ulepszonego nauczyciela wobec ucznia modelu wyjściowego: +2,5,
    +1,0, +0,1, średnio +1,2 przy progu 3; w E05 było +6,1. Na wszystkich trzech treningach razem +2,8. Równa jest
    przewaga na szablonach znanych (+4,4, +4,0, +4,3), a na zarezerwowanych zmieniła znak: z +10,6 na −4,9
    (podział opisowy, po obejrzeniu wyników). Wobec jednej rundy z podwojonym budżetem: −1,9, nie wykazano różnicy.
18. **Sam trening ucznia na tych samych danych daje odchylenie 1,4–2,0 punktu, a pula 1,3–2,0.** (zmierzone, E06)
    Różnica dwóch pojedynczych uczniów ma z samego treningu odchylenie 2,3–2,8. Oba źródła są podobnej wielkości,
    więc potrzeba i kilku treningów na wariant, i wielu niezależnych pul. Usunięcie 5–9 przykładów z około 360
    zmieniło wynik pojedynczego ucznia o −0,7, +3,0 i +3,1.
19. **Uczeń po rundzie samouczenia jest trochę lepszym nauczycielem niż model wyjściowy, ale efekt jest mały i dotyczy
    znanych rodzajów zadań.** (zmierzone, RP10, dziesięć niezależnych linii, po trzy treningi; wykonał Codex, przeliczone
    niezależnym programem napisanym przed wynikami) Na całym teście +2,61 (przedział z linii [+1,31; +3,91], dziewięć
    linii z dziesięciu dodatnich): „nie rozstrzygnięto; mały dodatni efekt, poniżej progu”. Na znanych +5,06 [+3,37; +6,76],
    wszystkie linie dodatnie: przewaga (drugorzędne). Na zarezerwowanych −2,30 [−4,66; +0,07]. Wynik dotyczy tych
    36 szablonów: przy losowaniu także szablonów przedział dla całości to [−1,3; +6,3].
20. **Dwie rundy nie dają wyraźnie więcej niż jedna runda z podwojonym budżetem.** (zmierzone, RP10) +0,71, przedział
    [−0,43; +1,85]: efekt co najmniej 3 punktów wykluczony w tym układzie. Na znanych +2,20 [+1,14; +3,26], poniżej progu.
21. **Druga runda potrafi wzmocnić błąd pierwszej.** (zmierzone w RP10, ale znalezione po obejrzeniu wyników) Cały spadek na
    zarezerwowanych robi jeden szablon, `tablice-3-drugi` (druga największa różna wartość): −30,8 punktu, bez niego
    +1,3. Uczniowie wybierają różne wartości i zapominają posortować: U0 w 32% odpowiedzi, G1 w 40%, D w 43%, U1 w 63%.
    W E06 spadek był w innych szablonach, więc to przykład, a nie ogólna reguła.
22. **Nawyki pisania kodu przechodzą z nauczyciela na ucznia.** (zmierzone, RP10, przewidywanie zapisane przed wynikami)
    Ten sam szkielet kodu co własny nauczyciel G1: 50,9% zadań znanych i 52,4% zarezerwowanych, co nauczyciel z innej
    linii: 33,6% i 41,6%. Różnica dodatnia w 10 z 10 linii w obu częściach. U ucznia modelu wyjściowego, który G1
    nigdy nie widział, różnicy nie ma (+0,2 i −1,7).
23. **Spośród poprawnych prób tego samego nauczyciela nie opłaca się wybierać tych najbardziej naturalnych dla modelu
    wyjściowego.** (zmierzone, RP11, dziesięć linii, po trzy treningi; wykonał Codex, przeliczone niezależnie) Uczeń na
    próbach najłatwiejszych do przewidzenia 79,5%, na najtrudniejszych 78,9%, na losowych 79,7%. Najłatwiejsze wobec
    najtrudniejszych +0,55 [−1,46; +2,56], wobec losowych −0,23 [−1,86; +1,39]: efekt co najmniej 3 punktów wykluczony
    w obu porównaniach. Na zarezerwowanych, gdzie efektu spodziewaliśmy się najbardziej, −0,43 [−3,48; +2,62], nie
    rozstrzygnięto. Uczniowie przejęli przy tym różny zapis: klamrę w wierszu metody stawia 0,5% odpowiedzi w pierwszej
    grupie i 39,6% w drugiej (znalezione po obejrzeniu wyników), czyli zmienił się wygląd kodu, a nie trafność.
    Ograniczenie: wybór był z najwyżej czterech prób jednego nauczyciela, więc różnica między zestawami jest niewielka
    (średni NLL 0,075 i 0,135) i w dużej części dotyczy zapisu. O różnicach między nauczycielami to nie rozstrzyga.
24. **Na cudzych egzaminach zostaje tylko mała część zysku z samouczenia, a przewagi ulepszonego nauczyciela nie widać.**
    (zmierzone, RP01, RP06, RP07 z poprawionym sędzią z RP08, przeliczone z surowych ocen) Na naszym teście uczniowie
    E05 zyskują nad modelem wyjściowym od 17 do 23 punktów. HumanEval w C# (158 zadań, model wyjściowy 55,1%): ci sami
    uczniowie +2,3 i +1,7, a uczniowie z nowych treningów RP03 i RP05 od +3,0 do +6,7, powyżej modelu wyjściowego 77
    z 81 treningów. MBPP w C# (360 zadań, model wyjściowy 57,8%, tylko uczniowie E05): −0,6 i −2,6, zysku nie ma.
    Uczeń ulepszonego nauczyciela wobec ucznia modelu wyjściowego: −0,6 (RP01), −2,0 (RP06, we wszystkich trzech pulach
    na minus, opisowo), +1,1 i +1,9 (RP07, RP03 przy dwóch i czterech próbach), −1,5 (RP07, pula C): brak przewagi.
    Ograniczenia: trzy pule, jeden przebieg modelu wyjściowego jako odniesienie, porównania z nim zrobione po
    obejrzeniu wyników, egzaminy mogły być modelowi znane, poprawka sędziego też powstała po wynikach.
25. **Trening na rozwiązaniach wzorcowych szkodzi poza znanymi rodzajami zadań.** (zmierzone, RP01, RP03, RP05, RP10)
    Na znanych uczeń z wzorców jest najlepszy (94–97%), na zarezerwowanych ma 39–47% wobec 53% modelu wyjściowego,
    a na HumanEval 43–50% wobec 55,1% (RP01, RP07) i na MBPP 51,1% wobec 57,8%. Przyczyny szuka GM01 (hipoteza 4).
26. **Ulepszony nauczyciel daje więcej sprawdzonych przykładów mniejszym kosztem.** (zmierzone, RP02, sześć pul E04 i E05;
    liczby z raportu Codexa, nieprzeliczone przez prowadzącego) Dwie próby ulepszonego nauczyciela dają w E05 przykład
    dla 1198 z 1350 zadań, cztery próby modelu wyjściowego dla 1070, przy 45% mniej wygenerowanych tokenów. Koszt
    wytrenowania nauczyciela nie jest tu wliczony.
27. **Trzecia generacja: nie wykazano, że pomaga sama liczba rund.** (zmierzone, RP05, trzy linie, po trzy treningi,
    przeliczone) Uczeń nauczyciela po dwóch rundach wobec ucznia nauczyciela po jednej: +3,62. Z tego +2,70 daje samo
    użycie innej puli do treningu nauczyciela, a +0,93 druga runda. Wobec nauczyciela po jednej długiej rundzie +1,98,
    ze zmiennym znakiem.
28. **Zgubione sortowanie nie było skopiowane z danych.** (zmierzone, RP10, po obejrzeniu wyników) Uczniowie po dwóch rundach
    częściej pomijają `Array.Sort` (punkt 21; Codex znalazł 112 par odpowiedzi różniących się tylko tą linią, w drugą stronę
    2). W rozwiązaniach zadań z tablicami, na których się uczyli, sortowania nie ma ani razu: 0 z 1289 u U0 i 0 z 1344 u U1.
    Takiego błędu nie było więc skąd przepisać. Pasuje to do zapominania umiejętności nieobecnej w wąskim materiale, ale
    nie tłumaczy, czemu U1 zapomina częściej niż U0. Sprawdził to E09 i zapominania nie potwierdził (punkt 32).
29. **Różnorodność zadań nie dała oczekiwanego skoku na cudzych egzaminach.** (zmierzone, E07, dziesięć linii, po trzy treningi;
    wykonał Codex, przeliczone niezależnie) Uczeń na różnorodnych zadaniach wobec ucznia na szablonach: +0,46 na 518 cudzych
    zadaniach [−0,41; +1,32], efekt co najmniej 3 punktów wykluczony. Suma ukrywa dwa przeciwne ruchy: na HumanEval uczniowie
    na różnorodnych zadaniach zyskują nad modelem wyjściowym 6–12 punktów, na MBPP wszyscy tracą 1,6–2,0. Jeden egzamin dałby zły obraz.
30. **Na teście z różnorodnych zadań przewaga ulepszonego nauczyciela jest bliska zera.** (zmierzone, E07) Na teście R +0,46
    [−0,62; +1,54], wobec jednej dłuższej rundy −0,14 [−1,10; +0,82]: w obu efekt co najmniej 3 punktów wykluczony. To nie
    znaczy, że przewaga z RP10 zmalała, bo tamten test był inny: na nim ci sami nowi uczniowie różnią się o +2,60
    [−0,85; +6,05], tyle co w RP10 (+2,61), ale tylko w 6 z 10 linii, więc nie rozstrzygnięto. Nauczyciel
    stał się pewniejszy, a niewiele mądrzejszy: przy jednej próbie rozwiązuje o 312 zadań z 4500 więcej niż model
    wyjściowy, przy czterech już tylko o 70. Lepiej uczył model 14B (destylacja): uczeń +3,05 na teście R i +1,69 na cudzym
    egzaminie wobec ucznia modelu wyjściowego, w 10 z 10 linii na R. Jego uczeń dostał jednak więcej zadań (450 wobec 389),
    a 14B sam wybierał zadania, więc to nie jest czysty pomiar jakości nauczyciela.
31. **Więcej sprawdzonych przykładów i kroków pomaga, ale mało.** (zmierzone, E08) 3,3 raza więcej: +0,84 na cudzym egzaminie
    i +0,99 na teście R, efekt co najmniej 3 punktów na cudzym wykluczony. 5,7 raza więcej (opisowo): 79,7% na teście R wobec
    77,2%, blisko ucznia modelu 14B (80,2%), a na cudzym dalszego wzrostu nie widać.
32. **Domieszka różnorodnych zadań nie przywróciła sortowania.** (zmierzone, E09) Sortuje 41% odpowiedzi po domieszce
    różnorodnej i 48% po wąskiej, choć tylko pierwsza zawierała sortowanie tablic. Po obejrzeniu wyników: z sortowaniem
    przechodzi 749 z 750 odpowiedzi, bez niego 6 z 1050. Najczęstsze błędne odpowiedzi biorą przedostatni element po
    `Distinct()`, jakby wynik był już posortowany. Różnice między liniami są ogromne (od 5 do 57 z 60), więc o sortowaniu
    decyduje głównie linia, a nie domieszka.
33. **Nauczyciel może kończyć po pierwszej zaliczonej próbie.** (zmierzone na zapisanych próbach E07, liczby Codexa) Te same
    3962 przykłady przy 57,7% mniej wygenerowanych tokenów. Warto przyjąć w następnych kartach.
34. **Pokazanie modelowi jego błędnego kodu szkodzi, nawet z komunikatem sędziego.** (zmierzone, E10, 337 zadań trudnych dla
    modelu wyjściowego, cztery próby) Samo zadanie jeszcze raz: 34,1% zadań rozwiązanych. Z błędnym kodem i komunikatem 25,8%
    (−8,3 [−14,5; −2,4]), z samym błędnym kodem 16,3%. Po obejrzeniu wyników: w 28% odpowiedzi model przepisuje pokazany kod
    bez zmian. Komunikat pomaga wobec samego kodu (+9,5), ale nie odrabia straty. Dotyczy modelu wyjściowego bez nauki
    poprawiania i jednej postaci polecenia.

## Hipotezy

1. **Brak przyrostu w E00b, E00c i E02 mógł być w części skutkiem za wysokiego tempa uczenia.**
   Nie wiemy, w jakiej części: tamte zadania wymagają rachunku w pamięci, a to może być granica
   modelu niezależna od treningu. Do sprawdzenia: powtórka E00b albo E02 z tempem 1e-5 na nowym
   teście (tamte testy były już oglądane).
2. **Zamknięcie projektu z 15.12.2026 opierało się na wynikach z tym samym tempem uczenia.**
   Jeśli hipoteza 1 się potwierdzi, pytanie główne projektu (czy uczeń jest lepszym nauczycielem)
   jest znowu otwarte także dla tamtych zadań. Dla pisania kodu otworzył je wynik E03.
3. **Samouczenie ma sens tam, gdzie weryfikator tylko sprawdza, a model już coś umie.** Z tym
   założeniem ruszył E03 i wynik je potwierdza dla pisania kodu (punkty 6–8 wyżej). Nie wiemy, jak
   wysoka musi być trafność modelu wyjściowego: tu pojedyncza próba trafiała w 54–55%.
4. **Uczeń z samouczenia przenosi się lepiej niż uczeń z wzorców, bo uczy się na rozwiązaniach we
   własnym stylu.** Pasuje do E03 (punkt 9), ale równie dobrze może chodzić o to, że w jego danych
   nie ma zadań, których model nie umie. Do rozdzielenia: uczeń na rozwiązaniach wzorcowych
   ograniczonych do zadań, które model wyjściowy rozwiązał.
5. **Lepszy nauczyciel uczy lepiej głównie dlatego, że rozwiązuje więcej trudnych zadań, a nie dlatego,
   że jego rozwiązania są lepsze.** Pasowało do E04. E05 jej nie poparł: w średnich więcej dają same
   rozwiązania (punkt 16 w „Co wiemy”), ale rozrzut jest za duży, żeby ją odrzucić.
6. **Rozwiązania ulepszonego nauczyciela są bardziej jednolite i przez to łatwiejsze do nauczenia.**
   W E04 i E05 uczniowie na jego rozwiązaniach kończą trening ze stratą 0,04–0,05, a na rozwiązaniach
   modelu wyjściowego z 0,07–0,08, także przy tych samych zadaniach (U1w). Nie sprawdzaliśmy, czy to ma
   związek z wynikiem na teście.
7. **Dodatkowe zadania i autor rozwiązań pomagają w różnych miejscach.** (z opinii Codexa po E05, po
   obejrzeniu wyników) W E05 dołożenie zadań rozwiązanych tylko przez ulepszonego nauczyciela pomaga na
   szablonach znanych we wszystkich ziarnach (+16, +14, +16 zadań z 360), a rozwiązania ulepszonego
   nauczyciela zamiast modelu wyjściowego pomagają na szablonach zarezerwowanych (+5, +34, +26 z 180).
   Dziewięć szablonów zarezerwowanych to wąska próba; do sprawdzenia na nowych danych.
8. **Przy tych samych zadaniach i tej samej trafności liczy się, jak napisane jest poprawne rozwiązanie.** (z opinii
   Gemini po RP05, po obejrzeniu wyników) W RP05 dwaj nauczyciele po jednej rundzie, o równej trafności i pokryciu, dali
   uczniów różniących się średnio o 2,7 punktu (+4,8, +3,0, +0,3). Proste cechy kodu tego nie tłumaczą, a nauczyciele
   uczyli się na różnych zadaniach. Do sprawdzenia: ten sam nauczyciel i te same zadania, wybór poprawnej próby
   najbardziej albo najmniej naturalnej dla modelu wyjściowego (`zlecenia/2026-12-17-codex-wybor-rozwiazan.md`).
   **Sprawdzone w RP11 i niepotwierdzone** dla naturalności mierzonej w ten sposób (punkt 23 w „Co wiemy”). Skąd wzięła
   się różnica 2,7 punktu w RP05, dalej nie wiemy; przy trzech liniach mógł to być przypadek.
9. **Nawyki pisania kodu przechodzą z nauczyciela na ucznia przez kolejne pokolenia, choć każdy uczeń zaczyna od
   modelu wyjściowego.** (z opinii Gemini po RP05, przeliczone) W RP05 uczniowie ze wspólnym „dziadkiem” piszą ten sam
   szkielet kodu w 40% zadań znanych i 37% nowych, a bez niego w 25–27%. **Zapisane 17.12.2026 przed otwarciem wyników
   RP10:** zgodność szkieletów na teście między U1 i G1 tej samej linii będzie wyższa niż między U1 i G1 innych linii,
   w co najmniej 9 z 10 linii na znanych i w co najmniej 8 z 10 na nowych (miara z `dziedziczenie-stylu.py`).
   **Potwierdzone: 10 z 10 i 10 z 10** (punkt 22 w „Co wiemy”).
10. **Kolejne rundy zmniejszają różnorodność prób nauczyciela, mocniej niż jedna długa runda.** (z opinii Gemini,
   przeliczone) Cztery identyczne odpowiedzi na zadanie: M0 0,2%, D 2,2%, U1 6,1%. Trzy linie. Jeśli tak jest, następne
   rundy odkrywają coraz mniej nowych zadań. Do sprawdzenia na nowych liniach, z próbami U1 i D.
11. **Zadania dużo bardziej różnorodne zwiększą zysk na cudzych egzaminach i ochronią przed zapominaniem.** Karty E07, E08 i E09
   z 17.12.2026, zapisane przed pierwszym przebiegiem. **Niepotwierdzone w obu częściach** (punkty 29 i 32 w „Co wiemy”).
12. **Samouczenie tylko utrwala to, co model już czasem umie; nowe umiejętności muszą przyjść z zewnątrz.** Pasuje do punktu 30
   i do małego zysku z dawki (punkt 31). Takim źródłem może być większy nauczyciel albo komunikat sędziego o błędzie.
   Drugie sprawdził E10 i w najprostszej postaci nie zadziałało (punkt 34). Nie sprawdziliśmy komunikatu bez pokazywania
   błędnego kodu ani modelu uczonego poprawiania.

## Zasady pracy

1. **Zanim zbadamy samouczenie, sprawdzamy, czy model w ogóle uczy się z dobrych danych.**
   Najpierw górna granica (trening na rozwiązaniach wzorcowych) na zadaniach spoza testu. Jeśli ona
   nie daje wyraźnego przyrostu, wada jest w treningu albo w zadaniach i żaden wynik o samouczeniu
   nic nie znaczy. Przez trzy eksperymenty tego nie zrobiliśmy.
2. **Ustawienia treningu sprawdzamy w dokumentacji i kodzie biblioteki, nie z pamięci.** Tempo
   uczenia, skala LoRA i liczba warstw zależą od biblioteki. Odstępstwo od jej wartości domyślnych
   wymaga uzasadnienia w karcie.
3. **W próbie dymnej czytamy odpowiedzi modelu po treningu, a nie tylko sprawdzamy, że tor działa.**
   Problem z tempem uczenia wyszedł dopiero wtedy, gdy sędzia pokazał kategorie błędów (kompilacja
   zamiast złego wyniku) i obejrzeliśmy kilka odpowiedzi.
4. **Sędzia ma rozróżniać rodzaje błędów.** „Nie kompiluje się”, „zły wynik”, „wyjątek”, „za długo”
   prowadzą do różnych wniosków. Sam odsetek trafień by tego nie pokazał.
5. **Zmianę ustawień po zapisaniu karty robimy osobną kartą z regułą ustaloną z góry** (jak E03a),
   na zadaniach spoza testu, a w karcie głównej wpisujemy ją jako odstępstwo.
6. **Generator zadań trzeba oglądać, nie tylko uruchamiać.** Recenzja przed startem E03 znalazła
   zadania-tautologie („mniejsze niż 14 lub większe niż 8”), a przegląd liczby wariantów pokazał
   szablony, które po trzech pulach by się wyczerpały. Każdy szablon ma mieć zmierzony zapas
   wariantów i równy udział w każdym zestawie.
7. **Recenzja innego modelu przed pierwszym przebiegiem się opłaca.** W E02 i E03 za każdym razem
   wskazała błąd, który unieważniłby część wyniku. Uwagi trzeba sprawdzać w kodzie: część jest
   nietrafiona.
8. **Wynik negatywny ma podane ustawienie, w którym zachodzi.** „Samouczenie nie działa” było
   prawdą tylko dla jednego modelu, jednego rodzaju zadań i jednego ustawienia treningu, a to
   ostatnie okazało się wadliwe.
9. **Równa liczba kroków to jeszcze nie równy budżet.** Konstytucja (3.2) mówi o równej liczbie
   tokenów treningowych. Gdy odpowiedzi w danych mają różną długość, 120 kroków oznacza różną
   liczbę tokenów i różny czas (w E02 UG trenował 17 minut, SW 24–25). Do porównania nauczycieli
   trzeba to wyrównać; do tego czasu podajemy tokeny i czas każdego treningu obok wyniku.
10. **Ukryte testy trzeba sprawdzać pod kątem pokrycia, a kontrolę przecieku pod kątem treści.**
    Losowe wejścia mogą ominąć wąską gałąź warunku, więc błędna metoda przejdzie testy. Kontrola
    przecieku po skrócie opisu nie widzi zadania, które ma inny opis, a to samo rozwiązanie
    (w E03 to 1–3 zadania testu z 540 na ziarno). Obie uwagi z opinii Codexa z 16.12.2026.
11. **Sędziego mierzymy drugim, ostrzejszym sędzią i podajemy wynik przy obu.** W E03b kosztowało to
    kilka minut R620 i pokazało, gdzie sędzia się myli: nie tam, gdzie się spodziewaliśmy (dane
    samouczenia), tylko w odpowiedziach jednego wariantu na nowych szablonach.
12. **Obok grupy „bez weryfikatora” i „górnej granicy” liczymy, ile zadań uczeń naprawia, a ile psuje.**
    Sama różnica odsetków ukrywa, że uczeń bez weryfikatora w jednym ziarnie naprawił 30 zadań
    i zepsuł 84, a uczeń na wzorcach na nowych szablonach naprawia i psuje po 40–60.
13. **Wniosek o grupie szablonów sprawdzamy, pomijając po kolei każdy szablon.** Dziewięć szablonów po
    20 zadań to mało: jeden szablon z wynikiem 95% → 5% odwrócił znak średniej dla ucznia na wzorcach
    (uwaga Codexa z 16.12.2026). Tak samo sprawdzamy, co dokładnie robi grupa kontrolna, w kodzie,
    zanim opiszemy wynik: w pierwszej wersji wyniku E03 grupa bez weryfikatora była opisana jako
    „te same zadania”, a losuje zadania z całej puli.
14. **Mac mini jest współdzielony także w nocy.** `bez-gemmy.sh` zdejmuje gemmę i wyłącza jej
    odświeżanie, ale nie broni przed cudzym żądaniem do Ollamy: 16.12.2026 żądania z R620 (ok. 3:55
    i 5:57) i z laptopa wczytały gemmę w trakcie treningu i trzy razy zabiły przebieg błędem braku
    pamięci. Etapy na Macu puszczamy przez `zakwas/z-ponawianiem.sh` (czeka na ciszę w logu Ollamy,
    ponawia) i piszemy je tak, żeby pomijały zrobioną pracę. Nasze zdjęcie gemmy też komuś przerywa
    żądanie, więc dłuższe przebiegi trzeba z Damianem umawiać na konkretne godziny.
15. **Po starcie etapu sprawdzamy log po kilku minutach, a czujka pilnuje także błędu.** Awaria ziaren
    2 i 3 leżała 10 minut niezauważona, bo czujka czekała tylko na linię „koniec”.
16. **Czujka czeka na linię w logu albo na plik, nie na brak procesu.** Polecenie `pgrep -f wzorzec`
    wysłane przez `ssh` dopasowuje samo siebie, więc „proces jeszcze działa” jest zawsze prawdą.
    16.12.2026 taka czujka nie zgłosiła końca oceny prób E04 i straciliśmy około 50 minut.
17. **Zadania z jednego szablonu nie są niezależnymi obserwacjami.** W E04 wynik na jednym szablonie
    zarezerwowanym zmieniał się między ziarnami o kilkanaście zadań z 20 (na przykład 6, 8, 20 albo
    20, 16, 6). Przedział liczony z losowania zadań traktuje 180 zadań jak 180 obserwacji, a jest ich
    w praktyce dziewięć, więc zaniża niepewność. Następny test powinien mieć więcej szablonów
    zarezerwowanych, a wniosek o przeniesieniu liczymy też po szablonach.
18. **Przy wyniku ledwie nad progiem podajemy, o ile go przekracza i co go obala.** W E04 średnia była
    o punkt nad progiem i o 0,7 nad odchyleniem między ziarnami, a jeden szablon decydował o przejściu
    progu. Samo „efekt dodatni” bez tych liczb byłoby mylące.
19. **Budżet podajemy w liczbach zliczonych, a nie szacowanych.** `tokeny_przetworzone` w pomiarze
    treningu to średnia długość przykładu razy liczba przykładów; pętla zlicza naprawdę `tokeny_straty`
    (tokeny odpowiedzi). W E04 szacunek pokazywał różnicę 4,3%, a liczba zliczona 8,1% (uwaga Codexa,
    zgłoszona już po E03 i przeze mnie wtedy niewdrożona).
20. **Jedno ziarno nie zapowiada pozostałych.** W E05 pierwsze ziarno części 2 dało U1 − D = +7,2
    i U1w − U0 = −1,3, drugie −1,3 i +6,3. Podglądy cząstkowe podajemy jako podglądy, bez wyjaśnień
    mechanizmu; warunek zgodnego znaku we wszystkich ziarnach jest po to, żeby jedno ziarno nie robiło
    wyniku.
21. **Zanim zapiszemy w karcie wymaganie wobec danych, sprawdzamy, czy generator je udźwignie.** Karta E05
    wymagała pul rozłącznych ze wszystkimi dawnymi zadaniami; osiem szablonów ma po 190–380 różnych
    zadań i generator stanął. Zapas wariantów każdego szablonu (zasada 6) trzeba liczyć z uwzględnieniem
    wszystkich wcześniejszych eksperymentów.
22. **Różnicy rzędu 3 punktów między dwoma pojedynczymi treningami ten układ nie rozróżnia, a samo
    dokładanie ziaren tego nie zmienia.** Odchylenie takiej różnicy między ziarnami wynosi około
    4 punktów (E05: 4,2, 4,3, 4,4, 4,6). Warunek z konstytucji 3.5 porównuje średnią z rozrzutem
    pojedynczych wyników, a ten nie maleje z liczbą ziaren; warunek zgodnego znaku tylko się zaostrza.
    Trzeba zmniejszyć szum jednego pomiaru (kilka treningów na wariant w każdym ziarnie, większy test)
    albo napisać w karcie, że pytanie jest poza zasięgiem. Pierwsza wersja tej zasady mówiła „więcej
    ziaren”; poprawiona po opinii Codexa z 16.12.2026.

23. **Zgodne wyniki z trzech ziaren mogą być przypadkiem, gdy każde ziarno to jeden trening.** W E05 trzy różnice
    +5,2, +5,7, +7,4 miały odchylenie 1,2, mniejsze niż szum samego treningu (2,8, zmierzony dopiero w E06). Rozrzut
    mniejszy od znanego szumu pomiaru to ostrzeżenie, a nie dowód pewności. Wynik ogłaszamy po powtórzeniu treningów.
24. **Na Macu długie polecenia wymagają mniejszych porcji generowania.** (E10) Pamięć GPU rośnie z długością poleceń i wielkością
    porcji; przy poleceniach kilkuset tokenów porcja 64 kończy się błędem, 16 przechodzi. Szczyt pamięci w pliku statystyk
    (2,5–3 GB) tego nie pokazuje. Przed przebiegiem z dłuższymi poleceniami zrobić minutową próbę na najdłuższej porcji.

## Na tle literatury

Sprawdzone u źródła 16.12.2026 (wskazane miejsca w tekście, nie całe prace); wskazał je Codex
(`recenzje/2026-12-16-codex-zakwas-na-tle-badan-po-e05.md`).

- **Samouczenie na własnym kodzie sprawdzonym programem jest znane** (Haluptzok i in., arXiv 2207.14502;
  ReST-EM, arXiv 2312.06585). Nie jest naszym odkryciem.
- **W ReST-EM na zadaniach APPS pomogła głównie pierwsza runda, a dalsze pogorszyły wynik.** U nas druga
  runda pomogła. Jedna z różnic: tam każda runda losuje z tych samych zadań, u nas druga ma nową pulę.
  Czy to jest powód, nie sprawdzaliśmy.
- **Porównanie kilku rund z jedną o tym samym budżecie też ma precedens** (V-STaR, arXiv 2402.06457).
- **Porównanie starszego i nowszego nauczyciela z tego samego startu przy równym budżecie jest rzadkie:**
  4 z 26 prac deklarujących lepszy mechanizm ulepszania (Chen i in., arXiv 2610.27610). To jest mocna
  strona naszego układu, z zastrzeżeniem o 4–7% większej liczbie tokenów u U1.
- **Nauczyciel „z tej samej rodziny” bywa lepszy niż silniejszy obcy** (Ma, arXiv 2611.38593, inna metoda
  uczenia). Pasuje do punktu 9 w „Co wiemy”.

Sprawdzone u źródła 18.12.2026 (strony i wersje HTML); wskazał je Codex (`recenzje/2026-12-18-codex-potencjal-publikacyjny.md`).

- **Wynik E10 ma precedens na tym samym modelu.** Verma (arXiv 2607.26117): Qwen2.5-Coder 1,5B, MBPP+, osiem prób. Świeże próby
  0,749, z pokazanym błędnym kodem 0,688, z kodem i wynikiem testu też 0,688; mechanizm ten sam (model przepisuje własny kod).
  U nas komunikat pomaga wobec samego kodu, u niego nie.
- **Sam wynik testu bez błędnego kodu też przegrywa ze świeżymi próbami** (İşcan, arXiv 2606.31511: 15 wobec 26 na 290).
- **Wynik nauczyciela nie mówi wprost, jak dobrze uczy** (Hu i in., arXiv 2605.26872; praca o doborze odpowiedzi pod ucznia).
- **Zasada pracy z tego:** przed kartą nowego kierunku szukamy, czy ktoś tego nie zmierzył. E10 kosztował noc na Macu, a wynik był znany.
- **Błąd porównywania kolekcji z RP08 był zgłoszony u autorów zbioru.** Otwarte 18.12.2026: zgłoszenie nr 71 w repozytorium
  MultiPL-E („C# test sequence equality”, 18.05.2023, zamknięte jako wykonane 5.01.2026). Opisuje to samo: `Equals` na listach
  i słownikach porównuje referencje. Rewizja zbioru, której używaliśmy, wciąż miała ten błąd. Nasz wkład to pomiar skutków.

## Otwarte pytania

- Pytanie główne projektu ma odpowiedź „trochę tak” (punkt 19): mały efekt na znanych rodzajach zadań, bez wykazanego
  przeniesienia na nowe. Otwarte: czy przy bardziej różnorodnych zadaniach efekt rośnie i czy się przenosi.
- Czy dwie rundy są lepsze niż jedna runda z podwojonym budżetem. E05: nie wykazano różnicy (średnio
  +3,0 dla dwóch rund, odchylenie 4,3), E06 też nie (−1,9, odchylenie 2,8). RP10 na dziesięciu liniach wykluczył efekt
  co najmniej 3 punktów (+0,71, punkt 20); mniejszy jest możliwy.
- Ile z rozrzutu między pulami pochodzi z zadań, ile z losowania prób, a ile z treningu nauczyciela (część
  z treningu ucznia zmierzył E06).
- Dlaczego na szablonach zarezerwowanych wynik ucznia ulepszonego nauczyciela tak skacze między treningami.
- Dlaczego wszyscy uczniowie tracą na MBPP, a zyskują na HumanEval (punkt 29).
- Dlaczego na HumanEval uczniowie RP03 i RP05 zyskują więcej niż uczniowie E05, i czy na MBPP też by zyskali.
- Skąd bierze się przewaga ulepszonego nauczyciela: z liczby przykładów, ich składu czy jakości
  (hipotezy 5 i 6). E05 tego nie rozdzielił.
- Czy przewaga rośnie, stoi czy maleje w trzeciej generacji (przyspieszenie z sekcji 4 konstytucji). RP05 na trzech
  liniach tego nie wykazał (punkt 27); pule dla dziesięciu linii są gotowe na R620.
- Czy wyniki E00b i E02 zmienią się przy tempie 1e-5.
- Dlaczego uczeń na rozwiązaniach wzorcowych przenosi się na nowe szablony gorzej niż uczeń
  z samouczenia (hipoteza 4).
- Czy wynik E03 zachodzi dla innego modelu i dla zadań dłuższych niż jedna metoda.
- O ile uczeń z E03 przewyższa model wyjściowy, który na teście dostaje cztery próby i weryfikator.
  Na pulach model wyjściowy rozwiązuje choć raz w 4 próbach 79–80% zadań, uczeń jedną odpowiedzią
  82–88% zadań testu z tych samych szablonów, ale to różne zadania. Wystarczy samo generowanie.
- Co w wyborze przez weryfikator działa: poprawność odpowiedzi czy dobór zadań, które model umiał
  rozwiązać (uczeń na próbach niesprawdzonych, ale tylko z zadań obecnych w danych samouczenia).
