# Zakwas — wnioski

Jedno miejsce na to, czego się w projekcie dowiedzieliśmy. Karty eksperymentów mówią, co wyszło
w jednym przebiegu; tutaj jest to, co z nich wynika razem. Prowadzący dopisuje wnioski po każdym
eksperymencie (także nieudanym) i po każdej rzeczy, która zmienia sposób pracy.

Każdy wpis ma źródło i siłę:

- **zmierzone** — jest karta, przebieg i liczby;
- **hipoteza** — pasuje do tego, co widzieliśmy, ale nikt tego nie sprawdził;
- **zasada pracy** — czego się nauczyliśmy o samym prowadzeniu badań.

Stan na 16.12.2026.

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

## Hipotezy

1. **Brak przyrostu w E00b, E00c i E02 mógł być w części skutkiem za wysokiego tempa uczenia.**
   Nie wiemy, w jakiej części: tamte zadania wymagają rachunku w pamięci, a to może być granica
   modelu niezależna od treningu. Do sprawdzenia: powtórka E00b albo E02 z tempem 1e-5 na nowym
   teście (tamte testy były już oglądane).
2. **Zamknięcie projektu z 15.12.2026 opierało się na wynikach z tym samym tempem uczenia.**
   Jeśli hipoteza 1 się potwierdzi, pytanie główne projektu (czy uczeń jest lepszym nauczycielem)
   jest znowu otwarte.
3. **Samouczenie ma sens tam, gdzie weryfikator tylko sprawdza, a model już coś umie.** To jest
   założenie, z którym ruszył E03; odpowiedź będzie w jego wyniku.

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

## Otwarte pytania

- Czy runda samouczenia z weryfikatorem poprawia model w pisaniu kodu (E03, w toku).
- Czy przyrost, jeśli będzie, bierze się z weryfikatora, czy z samego dostrojenia do postaci zadań.
- Czy wyniki E00b i E02 zmienią się przy tempie 1e-5.
- Pytanie główne projektu: czy uczeń po rundzie samouczenia jest lepszym nauczycielem następnej
  generacji niż model wyjściowy przy równym budżecie.
