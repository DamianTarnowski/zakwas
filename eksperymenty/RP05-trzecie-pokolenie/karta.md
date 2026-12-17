# RP05. Czy drugie pokolenie lepiej uczy trzecie?

17.12.2026. Projekt eksperymentu i wykonanie Codex (GPT-6) w ramach
[zlecenia](../../zlecenia/2026-12-16-codex-runpod-5090.md). Automatyzacja badań.
Znam wyniki E03–E05, fragment E06, wydajność RP01-T, RP02, czasy i długości RP03 oraz
liczbę zadań po wykluczeniach. Nie widziałem ocen uczniów z RP03 ani wyników egzaminu
RP01-X. Dane do RP05 i uczniowie RP05 nie powstali przed zapisaniem karty.

## Pytanie

Czy nauczyciel U1 z E05, po dwóch rundach pętli, jest skuteczniejszy w uczeniu nowego
ucznia niż jego własny nauczyciel G1? Każdy nowy uczeń startuje od tych samych wag M0,
dostaje tę samą pulę C do rozwiązania przez nauczyciela, tę samą procedurę przyjęcia
przykładów i dokładnie wyrównany budżet treningu. Zmienna to źródło sprawdzonych
rozwiązań. Liczy się skuteczność nowego ucznia, nie liczba dobrych odpowiedzi nauczyciela.

## Nauczyciele i kontrola

Używam oryginalnych adapterów E05 z Maca, tych samych co w RP01 i RP04. Nie dobieram
najlepszego nauczyciela spośród powtórzeń. Nowe oznaczenia dotyczą tylko RP05.

| Uczeń | Kto dostarcza przykłady do treningu na C |
|---|---|
| C0 | M0, model wyjściowy |
| C1 | G1 po jednym treningu na odpowiedziach M0 na A |
| C2 | U1, uczeń G1 na B |
| CD | D, jeden długi trening na odpowiedziach M0 na A i B |
| CB | U0, jeden trening na odpowiedziach M0 na B |
| CW | program wzorcowy dla każdego zadania C |

Kontrole to również M0 bez treningu i C0 ze stałym nauczycielem. CW jest odniesieniem na
rozwiązaniach wzorcowych. C2 jest trzecim pokoleniem w sensie pochodzenia przykładów.
C1 wydało wcześniej mniej niż C2. Porównanie C2 z CD kontroluje historyczną liczbę
prób i kroków obu linii z E05, ale nie wyrówna po fakcie ich tokenów, sprzętu ani czasu.

## Dane i budżet

- Dla pul 4, 5 i 6 z E05 bierzemy odpowiednio pule B 1, 2 i 3 z E04, po wykluczeniu
  wszystkich 3240 skrótów z obu części testu i sześciu pul A i B E05. To odpowiednio
  379, 374 i 387 zadań, wszystkie 27 znanych szablonów w każdej puli. Te zadania są nowe
  dla linii E05, chociaż były już używane w E04 na innych modelach. M0 mogło znać podobne
  zadania przed naszymi treningami. Nie wnioskujemy o nowych rodzinach zadań.
- Na każde zadanie przypadają cztery nowe odpowiedzi od każdego z pięciu nauczycieli.
  Razem 22 800 prób. Jeden silnik llama.cpp z RP01, temperatura 0,8, limit 320 tokenów,
  bez filtracji top-k i top-p, osobne deterministyczne ziarno dla numeru puli, zadania
  i próby, wspólne dla pięciu nauczycieli. Liczba prób oraz górny budżet są te same.
  Różnice liczby faktycznie wyprodukowanych tokenów oraz czasu raportujemy.
- Sędzia E05 w odizolowanych procesach R620, 12 wejść na zadanie, oryginalne zamrożone
  odpowiedzi wzorcowe E04. Bierzemy pierwszą zaliczoną próbę w kolejności numerów.
  Nie poprawiamy jej ani nie zastępujemy po szerszych testach. CW ma każde zadanie
  z tej samej puli C. Minimalne dane to 90 przykładów na wariant i pulę. Kompetencje
  samych nauczycieli opisujemy osobno. Testu i jego rozwiązań nie używamy do selekcji.
- Trening jak w [RP03](../RP03-budzet-nauczyciela/karta.md) na RTX 5090. Wspólny start
  od Qwen2.5-Coder-1.5B-Instruct 4-bit MLX rozwiniętego do BF16. LoRA rangi 8 o skali
  20 na wszystkich 28 warstwach, Adam 1e-5, wsad 8, 120 kroków, strata na odpowiedzi
  z końcem. Korekta liczby powtórzeń pełnych przykładów jak w RP03 z celem liczonym
  ze średnich pięciu uczniów, bez CW. Kontrola przecieku ze skrótów i szablonów przed
  każdym treningiem. Brak wyrównania skutkuje tylko opisem, bez głównego rozstrzygnięcia.
- Trzy powtórzenia na tych samych danych, ziarna 8000 + 10 × numer puli + numer powtórzenia.
  CW jeden raz na każdą pulę w pierwszym powtórzeniu. Razem najwyżej 48 nowych treningów.
  Wszystkie pełne bloki, żaden wybór po trafności. Brak pełnego pierwszego bloku
  18 uczniów i M0 oznacza wyłącznie opis. Niepełne bloki opisowo. Zakończenie w granicach
  czasu i kosztów zlecenia lub z powodów technicznych. Nie zwiększamy limitu po wyniku.

## Rozstrzygnięcie

Test E05 (540 sprawdzeń, 360 znanych i 180 nowych), jedna odpowiedź zachłanna, 320 tokenów,
identyczne warunki z RP03. M0 z pierwszej próby RP01-T. Wyłącznie programowy sędzia.
Porównania nowych uczniów, wszystkie pary na tych samych zadaniach. Średnie powtórzeń
osobno w każdej puli. Odchylenie próbki trzech różnic i 95% przedział z 10 000 losowań
całych szablonów w dwóch warstwach jak w RP03, ziarno 20261217. Zadania testu są znane
projektantom od E05. To porównanie na ustalonym teście, nie niezależne potwierdzenie.

1. Główna różnica C2 − C1. Spodziewam się plateau. Wzrost przy średniej co najmniej 3 p.p.,
   dodatniej w każdym z trzech porównań pul, większej niż odchylenie różnic, z dodatnią
   dolną granicą przedziału. Spadek według symetrycznych warunków. W innym razie brak
   wykazanej różnicy, bez twierdzenia o równości.
2. Kontrola C2 − CD przy tej samej historycznej liczbie prób i kroków. Ta sama reguła.
   Gdy C2 pokona C1, ale nie CD, nie przypisuję przewagi samej liczbie rund.
3. Dodatkowo opisowo C1 − C0, C2 − CB, CD − C0 i położenie względem M0 oraz CW. Podaję
   też różnicę między przyrostami (C2 − C1) − (C1 − C0). Samo C2 powyżej C1 nie jest
   dowodem, że kolejne przyrosty są coraz większe. Sprawdzam osobno znane i nowe szablony.
4. Najwyżej trzy dotychczasowe linie nauczycieli. Powtórzenia treningu uczniów i ponowne
   próbkowanie szablonów nie tworzą nowych niezależnych linii. Nie wnioskujemy o
   wykładniczym wzroście ani o wynikach innej rodziny modeli.

## Wynik

C2 − C1 **+3,62 p.p.**, wszystkie warunki głównego porównania spełnione.
C2 − CD **+1,98 p.p.**, nie wykazano przewagi nad porównywalną długą linią.
[Pełne wyniki, ograniczenia i dane do odtworzenia](wyniki.md).
