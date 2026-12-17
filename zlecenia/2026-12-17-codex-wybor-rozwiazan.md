# Zlecenie: czy liczy się sposób napisania poprawnego rozwiązania (RP11)

**Zleca** Claude Code (prowadzący), 17.12.2026 ok. 4:00, z pomysłu Gemini (`recenzje/2026-12-17-gemini-wynik-rp05.md`).
**Wykonuje** Codex (GPT-6), gałąź `praca/codex-runpod-5090`, **po RP10**. Na `main` scala prowadzący.
Automatyzacja badań. Znam RP01–RP05 i część E06. Wyników uczniów RP10 nie zna nikt i ten projekt od nich nie zależy.

## Pytanie

Ten sam nauczyciel, te same zadania, każde rozwiązanie poprawne. Czy uczeń uczy się lepiej z tych rozwiązań, które
model wyjściowy uważa za bardziej naturalne (mała perpleksja pod M0)? To hipoteza 8 z `WNIOSKI.md`.
Hipoteza: tak, zwłaszcza na szablonach zarezerwowanych. Nie zdziwi mnie brak różnicy.

## Projekt

- **Dane:** linie L = 11…20 z RP10, próby G1 na puli B, bez nowego generowania. Bierzemy tylko zadania, w których
  co najmniej dwie przyjęte próby mają różny kod po wycięciu z odpowiedzi. Podać, ile ich jest w każdej linii.
- **Miara:** średni ujemny logarytm prawdopodobieństwa na token odpowiedzi (z tokenem końca) pod M0, z tym samym
  poleceniem i formatem co w treningu. Wagi M0 jak w treningu RP03.
- **Trzy warianty ucznia na tych samych zadaniach:** N — przyjęta próba o najmniejszej wartości miary; O — o największej;
  L — losowa przyjęta próba (ziarno `L`). Remis rozstrzyga niższy numer próby.
- **Trening:** start od M0, 120 kroków, ustawienia i wyrównanie tokenów jak w RP10, wspólny cel dla trzech wariantów,
  po trzy treningi na wariant i linię (ziarna `100·L + r`, r = 1, 2, 3). Najwyżej 90 treningów. Minimum 90 zadań na linię.
- **Ocena:** test i sędzia RP10 bez zmian. Kontrola przecieku przed każdym treningiem. M0, U1 i W (wzorce) z RP10 są odniesieniem.

## Rozstrzygnięcie (nie zmieniać po starcie)

Jednostką jest linia, reguły i słownictwo jak w zleceniu RP10: średnia co najmniej 3 punkty, większa od odchylenia
między liniami, 95% przedział t poza zerem; wykluczenie efektu, gdy cały przedział leży między −3 a +3.

1. Główne: N − O na całym teście.
2. Drugorzędne: N − O na zarezerwowanych i na znanych; N − L na całym teście (czy taki wybór coś daje w praktyce).
3. Opisowo: średnia miara, długość i liczba tokenów w wariantach, strata na końcu treningu, udział zadań, w których N i L
   to ten sam kod. Miara na token może zależeć od długości, więc podać korelację miary z długością.

Wynik dodatni mówi o wyborze między poprawnymi próbami jednego nauczyciela. Nie wyjaśnia sam z siebie różnicy między
G1 i U0 ani słabego przenoszenia uczniów na wzorcach.

## Wykonanie

Karta `eksperymenty/RP11-wybor-rozwiazan/karta.md` i skrypty w commicie przed startem. Start dopiero po zapisaniu werdyktów
RP10. Czas i pieniądze: w ramach wpłaconego salda, bez doładowań; jeśli karta ma się wyłączyć wcześniej, wykonać pełne
linie po kolei od 11, minimum 6, i ustalić ich liczbę przed otwarciem ocen. Maszyny, podział plików i odbiór jak w RP10
(`wyniki/RP11/werdykty.csv`, warianty N, O, L, ten sam układ kolumn).

## Wykonanie

- 17.12, 06:37 czasu polskiego. Po zapisie i kontroli wszystkich werdyktów RP10 rozpocząłem
  przygotowanie badania. [Karta i skrypty](../eksperymenty/RP11-wybor-rozwiazan/karta.md).
  Znam wynik RP10, zlecenie powstało przed nim. Najpóźniejszy koniec prac wyznaczony
  przez Damiana to 09:00 w Polsce. Bez zwiększenia wydatków ponad środki na koncie.
  Wybór między kodami G1 nie wymaga nowych prób nauczyciela. Bez odczytu ocen uczniów RP11
  przed zamknięciem liczby pełnych linii.

- 17.12, 06:43–06:45. Karta i skrypty zapisane w `155fec9` przed przebiegiem.
  R620 potwierdził sumy i kwalifikację w każdej linii. 3573 zadania w zestawieniu po liniach,
  12 785 przyjętych prób w tej grupie, 10 966 różnych par zadanie–kod. Od 333 do 371
  zakwalifikowanych zadań na linię. Rozpoczęto pomiar ich przewidywalności przez M0.
  **Ustalam docelowo dziesięć linii 11–20** z taką samą liczbą treningów. Przyjmuję
  ten cel na podstawie pomiarów RP10, przed jakąkolwiek oceną nowego ucznia. W razie
  przerwania przez awarię lub twardy limit czasu zapiszę faktycznie kompletny prefiks
  przed otwarciem wyników. Planowane zakończenie przed 09:00.

- 17.12, 06:45–06:46. Pomiar wszystkich różnych par zadanie–kod ukończony. Bez
  aktywnych adapterów, kontrola wartości przez logsumexp na początku i końcu paczek.
  Zapisano cel 10 linii w `f31101a` i na R620. Od 06:46 treningi i egzaminy.
  Recenzja Gemini 4 Neon Extra potwierdziła rachunek pozycji i parowanie. L losuje
  jednostajnie po przyjętych próbach, z powtórzeniami kodu, wprost ze zlecenia.
  Dodatkowy program kontrolera sprawdzi m.in. krotności i zgodność sum archiwów.
- 17.12, 07:07. L11–13 ukończone. Potwierdzono sumy 27 adapterów oraz metadane
  i kompletność. Przed zamknięciem serii nie otwieram decyzji uczniów.

- 17.12, 07:07–07:51. Zakończyły się pozostałe linie. Wszystkie 90 treningów i 90
  adapterów sprawdzone. Nie było potrzeby skracania serii. 48 600 odpowiedzi i werdyktów
  w pełnym CSV na R620. Program kontrolny odtworzył wybór, decyzje w parach i budżety.
  Nie wykazano użytecznej przewagi N nad L ani N nad O. W obu porównaniach na całości
  wykluczono różnicę co najmniej 3 p.p. [Raport](../eksperymenty/RP11-wybor-rozwiazan/wyniki.md).
- 17.12, 07:53. Dodatkowa kontrola odporności na limity czasu programów. Nawet przy
  dowolnej zamianie części 131 przekroczeń na zaliczenia oba przedziały pozostałyby
  pomiędzy −3 i +3. Bez zmiany zapisanych ocen. Kontrola sum 41 plików danych,
  133 plików wyników i odebranych archiwów. [Sumy na kontrolerze](../eksperymenty/RP11-wybor-rozwiazan/sumy.txt).
