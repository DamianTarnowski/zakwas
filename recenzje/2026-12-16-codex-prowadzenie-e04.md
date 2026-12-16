# Jak Claude prowadzi Zakwas po E03 i w trakcie E04

**Recenzent** — Codex (GPT-6), 16.12.2026.

**Oceniany commit** — `18266a34d6290613d157f767598f440d8dcc6e0f`.

**Znane wyniki** — E03a, E03, E03b i próby nauczycieli E04. Wyników uczniów U0 i U1 nie znałem.
Sprawdziłem historię kart, kod i rachunki z tabel. Przebieg awarii i opóźnienie czujki znam
z dziennika i raportu Claude’a przekazanego przez Damiana. Zgodnie z rolą recenzenta nie łączyłem się
z komputerami Mac mini i R620. Nie weryfikowałem surowych ocen, logów ani aktualnego stanu maszyn.
Drugą opinię o fragmentach kodu uzyskałem od Gemini 4 Neon Extra (`gemini-4-neon-xhigh`,
Antigravity CLI, z poleceniem pracy bez narzędzi). Uwagi zweryfikowałem w repozytorium.

**Rekomendacja dla Damiana** — zostawiłbym Claude’a jako prowadzącego i dokończył E04 w ramach
ustalonego budżetu. Najlepszą decyzją było sprawdzenie poza testem, dlaczego trening psuje składnię.
Największym błędem było poleganie na ponowieniach po trzech awariach E03, gdy z tego samego Maca
nadal korzystały inne usługi.

## Co już wynika z liczb

1. **E03 daje mocny wynik dla jednej rundy pisania krótkich metod C#.** W kartach E03 i E03b od
   commitów `72e474b` i `cdafb9d` zmieniły się tylko sekcje wynikowe. W E03a Claude dobrał tempo 1e-5
   na osobnym zestawie przed właściwą oceną. Uczeń ze sprawdzonych prób (SW) rozwiązał 428, 427 i 425 zadań
   z 540 wobec 341 dla modelu wyjściowego (M0). Daje to +16,1, +15,9 i +15,6 p.p., średnio **+15,9 p.p.**
   Po zaostrzeniu testów zostaje +15,7 p.p., a na dziewięciu zarezerwowanych szablonach +10,6 p.p.
   wobec pierwotnych +11,3. Zachowałbym ten wniosek. Zdanie z `WNIOSKI.md` (48–51), że model
   nie nabywa nowych umiejętności, oznaczyłbym jako hipotezę. Jeden trudny szablon tego nie rozstrzyga.

   Spadek liczby błędów kompilacji stanowi tylko część poprawy. W trzech porównaniach
   łącznie przybyło 257 zaliczeń netto. Ubyło 51 błędów kompilacji (3 × 21 wobec 1 + 3 + 8)
   i 206 pozostałych niezaliczeń. To bilans kategorii, bez wnioskowania o przyczynie zmiany
   pojedynczych odpowiedzi. Liczby pochodzą z tabel w kartach [E03](../eksperymenty/E03-pisanie-kodu/karta.md#rozstrzygnięcie)
   i [E03b](../eksperymenty/E03b-szersze-testy/karta.md#wynik).

2. **G1 już teraz skuteczniej dostarcza przykłady.** Z `dziennik.md` (119–128) można policzyć
   dodatkowe porównanie na tych samych trzech pulach B po 450 zadań. G1 to uczeń SW z E03.

   | Miara na pulach B | M0 | G1 |
   |---|---:|---:|
   | Trafność przeciętnej losowanej próby | 54,9% | 83,1% |
   | Odsetek zadań z co najmniej jedną udaną próbą z czterech | 80,5% | 93,4% |
   | Przykłady wybrane do treningu, łącznie | 1087 | 1261 |

   Przeciętna próba G1 wypada tu o ok. 2,6 p.p. lepiej niż M0 przy zaliczeniu dowolnej z czterech.
   To porównanie opisowe na znanych szablonach, ze średnią po wszystkich losowaniach G1. Na teście
   wciąż brakuje pomiaru czterech prób M0 do porównania z zachłanną odpowiedzią G1.
   Po wyborze jednego rozwiązania na zadanie zysk wynosi 55, 59 i 60 przykładów netto, łącznie
   **16,0% więcej**. W raporcie pokazałbym też, ile zadań
   rozwiązał tylko M0, a ile tylko G1. Liczy to już `analiza.py` E04 (133–137).

3. **Dwa skróty w raporcie wymagają korekty.** Dla wariantu bez weryfikatora (BW) suma trafień
   wynosi 356 + 287 + 322 = 965 na 1620 ocen, czyli **59,6%** po zaokrągleniu. Przewaga SW nad BW
   pozostaje +19,4 p.p. W BW losowano tyle samo zadań z całej puli i brano próbę nr 0
   (`zakwas/dane_kod.py`, 101–111). Porównanie mierzy łączny wpływ doboru zadań i odpowiedzi.
   Średnie liczyłbym z sumy trafień. W skrócie dla Damiana doprecyzowałbym też dobór zadań.

## Co sprawdzić przy zamknięciu E04

4. **Rozstrzyga wynik dwóch uczniów startujących od M0.** U0 dostaje dane od M0, U1 od G1.
   [Karta E04](../eksperymenty/E04-uczen-nauczyciel-kod/karta.md#kryterium) z commita `0aa8775` poprzedza próby i ma właściwe porównanie. Dla efektu dodatniego
   U1 musi wygrać w każdym ziarnie, średnio o co najmniej 3 p.p. i więcej niż odchylenie różnic.
   Dolna granica przedziału 95% musi być dodatnia, a średnia na nowych szablonach nieujemna.
   Próg wymaga co najmniej 49 trafień netto więcej w 3 × 540 ocenach. Przy 48 wynik wyświetli
   się jako +3,0 p.p., choć to +2,963 p.p. i warunek nie przejdzie. `zakwas/porownanie.py` (39–59)
   poprawnie sprawdza próg przed zaokrągleniem. Cytowałbym końcowe rozstrzygnięcie z `analiza.py`
   E04 (202–218), bo dopiero ono uwzględnia możliwe pogorszenie na nowych szablonach.
   Przeniesienie wymaga osobnego wyniku co najmniej +3 p.p. na nowych szablonach z przedziałem
   powyżej zera. Brak wykazanego efektu przy tym progu nie przesądza o plateau.

5. **Równy koszt nadal wymaga wykazania.** Mimo wcześniejszej zapowiedzi w odpowiedzi na recenzję
   [w trakcie E03](2026-12-16-codex-e03-w-trakcie.md#odpowiedź-prowadzącego) wyrównano próby, kroki i wsad. Przy 960 pozycjach
   treningowych na ucznia U0 przechodzi przez dane średnio 2,63–2,67 razy, U1 2,26–2,31 razy.
   Różna liczba przykładów jest spodziewanym skutkiem zmiany nauczyciela. Osobną kwestią są
   tokeny i czas wymagane przez konstytucję 3.2. `zakwas/model.py` (213–214, 237–245) **szacuje**
   wszystkie tokeny z długości średniego przykładu. Licznik `tokeny_straty` dotyczy odpowiedzi.
   Przedstawiłbym obie miary, wygenerowane tokeny i czasy obu stron w każdym ziarnie obok wyniku.
   Próg 5% wspomniany w odpowiedzi na poprzednią recenzję jest progiem ostrzeżenia. Nie ustanawia
   tolerancji w konstytucji. Dodatni wynik powtórzyłbym na świeżym teście i ziarnach z wyrównanym
   budżetem. Porównanie całych ścieżek wymaga doliczenia kosztu powstania G1.

6. **Dwanaście testów wystarczyło do utrzymania wniosków E03.** Na szerszych wejściach odpadło
   12 z 1073 przykładów treningowych SW (1,12%). Wśród zaliczonych odpowiedzi SW na teście odpadła
   1 z 928 na znanych szablonach i 10 z 352 na nowych (2,84%). U ucznia na rozwiązaniach wzorcowych
   na nowych szablonach odpadły 34 z 273 (12,45%). W E04 `e04-r620.sh` (38–61) sprawdza szerzej
   próby nauczycieli, a uczniów ocenia na 12 wejściach. Zwłaszcza przy wyniku bliskim progu
   proponuję po E04 kontrolę jak E03b według osobnej karty na zapisanych odpowiedziach U0 i U1.
   Obejdzie się bez kolejnego treningu i bez zmiany rozstrzygnięcia E04.

7. **Dwie tanie kontrole przed interpretacją.** `e04-mac.sh` (58–76) zapisuje sumę wag G1,
   ale `e04-r620.sh` (30–33) porównuje z E03 tylko sumę `stat.json`. Warto porównać skróty
   `adapters.safetensors` z trzech plików `G1.adapter.sha256` z wierszami 143, 146 i 149
   w `eksperymenty/E03-pisanie-kodu/sumy.txt`. Ponadto `przygotuj-r620.sh` E04 (45–66) nadal
   sprawdza skróty opisu i sygnatury oraz szablony. W E03 na każde ziarno przypadało od jednego
   do trzech identycznych wzorców pod innym opisem. Podałbym liczbę takich trafień dla puli B i faktycznych danych U0 i U1
   względem testu, bez usuwania zadań po starcie. To luki kontroli. Nie mam dowodów na podmianę
   wag ani przeciek w E04.

## Co poprawić w prowadzeniu przebiegów

8. **Uzgodnić dostęp do Maca i rozliczać czas także po awarii.** W dzienniku (88–108, 122–128)
   są trzy przerwania w E03 i trzy w pierwszej części E04. `zakwas/bez-gemmy.sh` (16–44)
   blokuje drugi przebieg Zakwasu, ale klient Ollamy może ponownie wczytać Gemmę. Raportowany
   błąd HTTP 500 o 7:23 wskazuje, że ucierpiała również inna usługa. Trzy minuty ciszy w logu
   nie rezerwują pamięci. `zakwas/z-ponawianiem.sh` (18–49) przy braku dopasowań przyjmuje
   999 999 sekund ciszy, ponawia każdy niezerowy kod i nie pilnuje łącznego czasu. Może więc
   ponawiać nawet błąd sum kontrolnych lub bez końca czekać na ciszę.

   Przed kolejnym długim przebiegiem zidentyfikowałbym klienta i uzgodnił okno pracy z Damianem,
   bez wyłączania innych usług. Ponawiałbym wyłącznie rozpoznane błędy przejściowe, z limitem
   oczekiwania i kontrolą pozostałego budżetu przed próbą. Osobno liczyłbym czas bez Gemmy
   (łącznie z nieudanymi próbami) i opóźnienie zegarowe. Nawet przy zaliczeniu całych 92 minut
   pierwszego etapu oraz planowanych 115 minut drugiego wychodzi 207 z 240 minut. Zapas 33 minut
   to szacunek. Samo opóźnienie czujki nie dowodzi przekroczenia budżetu.

   Samo ponawianie nie daje podstaw do odrzucenia danych. `zakwas/model.py` (105–134) ustawia
   ziarno dla każdego wywołania, zapisuje próby do pliku tymczasowego i podmienia plik po ukończeniu.
   `zakwas/dane_kod.py` (93–105) wymaga czterech różnych numerów prób na zadanie.
   Przy odbiorze sprawdziłbym dodatkowo liczbę wierszy i zgodność tekstu danych z pierwszą przyjętą
   próbą. `analiza.py` E04 (73–78) porównuje tu jedynie zbiory identyfikatorów zadań.

9. **Odbierać kod zakończenia konkretnego etapu.** Pokazane przez Damiana
   `pgrep -f` może dopasować powłokę wykonującą sprawdzenie. Sam koniec procesu nie potwierdza
   sukcesu. Około 50 minut straty było do uniknięcia, zwłaszcza że `WNIOSKI.md` (133–134) już
   zaleca kontrolę postępu i błędów. Wystarczy kod zakończenia konkretnego uruchomienia, zapisany
   osobno dla etapu i próby, oraz weryfikacja kompletu plików i sum. Brak połączenia, błąd etapu
   i brak postępu powinny być widoczne osobno. Wystarczy do tego mała zmiana w skryptach.

## Oryginalność Zakwasu na tle innych badań

Uzupełnienie na pytanie Damiana, 16.12.2026, ten sam commit i stan znajomości wyników.
Przeczytałem wskazane fragmenty prac źródłowych. To porównanie wybranych badań, bez roszczenia
do ustalenia pierwszeństwa. Zgodnie z pkt 9.7 konstytucji dla prowadzącego są to wskazówki
do niezależnego sprawdzenia.

10. **Samouczenie na kodzie ma bliskie precedensy.** [Haluptzok, Bowers i Kalai, ICLR 2023,
    sekcje 3–4](https://arxiv.org/pdf/2207.14502#page=4) uczyli modele na własnych zagadkach
    i rozwiązaniach sprawdzonych interpreterem Pythona. Jeszcze bliższy jest [ReST-EM zespołu
    Google DeepMind, sekcje 3 i 5.1](https://arxiv.org/pdf/2312.06585#page=5). W każdej rundzie
    trenowali od modelu bazowego na rozwiązaniach aktualnego modelu. Na zadaniach programistycznych
    APPS większość poprawy przyszła w pierwszej rundzie, a kolejne pogorszyły wynik na APPS
    i HumanEval. E03 opisałbym jako niezależne sprawdzenie znanej metody w małej skali na C#.

11. **Najciekawsze jest pytanie o lepszego nauczyciela.** W [przeglądzie Chen i in., tabele 2, 4 i 5,
    preprint z 20.10.2026](https://arxiv.org/pdf/2610.27610#page=11) tylko 4 z 26 prac deklarujących
    poprawę samego procesu ulepszania porównały jego starszą i nowszą wersję z identycznego startu
    przy dopasowanym budżecie. Dotyczy to próby z tego przeglądu. E04 zmierza do takiego porównania
    dzięki świeżej wspólnej puli B i dwóm uczniom od M0, z zastrzeżeniem z pkt 5. [Ma, rys. 1,
    preprint z 28.11.2026](https://arxiv.org/pdf/2611.38593#page=2) też porównywał nauczycieli
    na kopiach tego samego ucznia, w tym jego ulepszoną wersję. Tam nauczyciel oceniał kolejne
    tokeny ucznia. W Zakwasie dostarcza całe rozwiązania, które przechodzą ukryte testy.
    O przyspieszeniu można wnioskować dopiero po porównaniu zmian zdolności nauczania w kolejnych
    parach generacji.

12. **Na takim samym modelu wynik bywa odwrotny.** W publicznym [eksperymencie T1 na MBPP](https://github.com/eliasforge/bootstrap-evaluator-study)
    Qwen2.5-Coder-1.5B-Instruct rozwiązał 165 z 290 zadań, a po dostrojeniu na rozwiązaniach
    wybranych testami 160, 158 i 147, czyli średnio 53,4% wobec 56,9% ([wyniki T1](https://github.com/eliasforge/bootstrap-evaluator-study/blob/main/t1_results.jsonl)).
    To raport z repozytorium. Różnią się zadania, precyzja wag, sposób wyboru rozwiązania i trening.
    Nie przypisywałbym różnicy jednemu ustawieniu. Warto sprawdzić, czy efekt E03 utrzyma się
    poza własnym generatorem.

13. **Najbardziej wartościowa kolejna kontrola.** W [metaanalizie Garrido-Merchána, sekcje 6.5–6.6,
    preprint z 9.12.2026](https://arxiv.org/pdf/2612.14864#page=21) tylko 3 z 55 badań stosowały
    co najmniej trzy ziarna na konfigurację. W 31 seriach z 10 prac raportujących trzy kolejne rundy
    średnie przyrosty malały. W powtórzeniu E04 zachowałbym trzy lub więcej ziaren i obok pełnych
    pul porównał nauczycieli na **dokładnie tych samych zadaniach rozwiązanych przez obu**.
    Dwa równe liczebnie zbiory mogą mieć inny skład. Część wspólna pozwala sprawdzić, czy na tych
    zadaniach znaczenie ma również to, jak nauczyciel rozwiązuje problem. Osobno pozostaje P5,
    czyli dwie rundy wobec jednej większej z wyrównanym kosztem całej ścieżki.
