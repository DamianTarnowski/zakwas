# E06 — powtórzenia treningu na danych E05: ile szumu daje sam trening i czy U1 wygrywa z D

Karta z 16.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

Eksperyment zaprojektował Claude (model z chmury), a mały model jest obiektem badania (konstytucja 2.4
i 9.9: automatyzacja badań). Uwzględnia opinię Codexa po wyniku E05
(`recenzje/2026-12-16-codex-wynik-e05.md`, uwagi 2, 3, 4 i 8) i recenzję karty przez Gemini
(`recenzje/2026-12-16-gemini-karta-e06.md`, przyjęte uwagi 1, 2, 4, 5, 6, 7 i 9), obie przed pierwszym
przebiegiem.

## Po co

E05 powtórzył wynik główny (U1 − U0 = +6,1 punktu), ale pytanie o równy budżet całej linii zostało bez
odpowiedzi: U1 − D = +7,2 / −1,3 / +3,1. Powód jest jeden: różnica między dwoma pojedynczymi treningami
ma między ziarnami odchylenie około 4 punktów (4,2–4,6 w czterech porównaniach E05), a szukany efekt
ma około 3 punktów.

Dokładanie kolejnych pojedynczych ziaren tego nie naprawia. Warunek z konstytucji (3.5) porównuje
średnią z rozrzutem między ziarnami, a rozrzut pojedynczych wyników nie maleje, gdy ziaren jest więcej
(uwaga 3 Codexa; moja zasada 22 w `WNIOSKI.md` była w tym miejscu błędna). Trzeba zmniejszyć szum samego
pomiaru. Najpierw trzeba wiedzieć, skąd on jest: z puli i losowania prób nauczyciela czy z samego
treningu ucznia. Tego nie mierzyliśmy ani razu: każdy wariant w każdym ziarnie był trenowany raz.

E06 trenuje uczniów U0, U1 i D z E05 jeszcze dwa razy na **tych samych danych**, z innym ziarnem
treningu. To daje dwie rzeczy naraz: pomiar szumu samego treningu oraz pomiar U1 − D i U1 − U0, w którym
wynik ucznia w ziarnie jest średnią z dwóch treningów.

## Pytania i hipotezy

- **Pytanie 0 (pomiarowe, bez progu):** jakie jest odchylenie wyniku ucznia na teście między treningami
  na tych samych danych (przy ustalonym nauczycielu G1) i jak się ma do odchylenia między ziarnami puli.
  Hipoteza: dla jednego wariantu 2–3 punkty. Różnica dwóch niezależnych treningów ma wtedy z samego
  treningu odchylenie około 3–4 punktów (pierwiastek z sumy kwadratów), czyli większość z 4,2–4,6
  widzianych w E05 dla różnic.
- **Pytanie 1:** czy przewaga U1 nad U0 utrzymuje się na nowych treningach. Hipoteza: tak, około
  +5 punktów.
- **Pytanie 2:** czy U1 jest lepszy niż D (dwie rundy wobec jednej z budżetem całej linii), gdy szum
  treningu uśrednimy. Hipotezy nie stawiam; średnia z E05 to +3,0.
- **Pytanie 3 (opisowe, tania kontrola z uwagi 4 Codexa):** jak wypada uczeń na rozwiązaniach modelu
  wyjściowego ograniczonych do dokładnie tych zadań, które ma U1w (U0w). W E05 U1w i U0 różniły się
  o 5–9 zadań.

## Co jest wzięte z E05 bez zmian

Model wyjściowy, test (540 zadań, zamrożony 16.12.2026), pule, próby nauczycieli, nauczyciele G1 i dane
treningowe U0, U1, D oraz U1w dla ziaren puli 4, 5, 6 (sumy w `wyniki/E05/z<S>/sumy-danych.txt`), przepis
treningu (LoRA rangi 8, wsad 8, tempo uczenia 1e-5, 120 kroków, D 240), ocena (zachłannie, 320 tokenów,
sędzia z 12 ukrytymi wejściami). Niczego nie generujemy od nowa.

## Zmieniana rzecz

Ziarno treningu ucznia. W E05 było równe ziarnu puli (4, 5, 6). Tutaj powtórzenie 1 ma ziarno
`100·S + 1`, powtórzenie 2 `100·S + 2` (401, 402, 501, 502, 601, 602). Ziarno ustawia losowanie wag LoRA
i kolejność przykładów (`model.py`). Trening z E05 nazywam powtórzeniem 0.

Nowy wariant U0w: przykłady U0 tylko dla zadań obecnych w danych U1w (355, 355 i 356 przykładów),
trenowany raz na ziarno puli, z ziarnem treningu równym ziarnu puli, czyli tak samo jak U1w w E05.

## Przebieg

Skrypty: `e06-mac.sh`, `e06-noc.sh`, `e06-r620.sh`, `krok-laptop.sh`, `analiza.py`.

1. R620: `e06-r620.sh dane-u0w` składa dane U0w (z kontrolą przecieku).
2. Mac: `e06-mac.sh <S> 1` dla S = 4, 5, 6, potem `e06-mac.sh <S> 2` dla S = 4, 5, 6, potem
   `e06-mac.sh <S> w` dla S = 4, 5, 6. W każdym uruchomieniu: kontrola przecieku, trening, odpowiedzi
   na test. Kolejność jest taka, żeby po przerwaniu nocy został komplet jednego powtórzenia.
3. R620: `e06-r620.sh <S> <R>` sprawdza, że trening poszedł na danych E05 z ziarnem i przepisem z karty,
   i ocenia odpowiedzi. Na końcu `analiza.py`.

## Kryterium (konstytucja 3.5)

Jednostką jest ziarno puli (4, 5, 6): osobna pula A, pula B, losowanie prób i nauczyciel G1. **Wynik
ucznia w ziarnie to średnia jego trafień z powtórzeń 1 i 2**, czyli z dwóch nowych treningów.
Powtórzenie 0 (wynik E05, który już znam) do rozstrzygnięć nie wchodzi. Rachunek jak w E05
(`zakwas/porownanie.py`): różnice po trzech ziarnach puli, przedział z losowania zadań i z losowania
całych szablonów liczony na średnich trafieniach.

- **Pytanie 1, U1 − U0 na całym teście, próg 3.** Kryterium 1a z E04 i E05: różnica dodatnia w każdym
  ziarnie, średnia co najmniej 3, średnia większa od odchylenia między ziarnami, przedział z losowania
  zadań bez zera, średnia na szablonach zarezerwowanych nie ujemna. Wynik: „utrzymany”, „nieutrzymany”
  albo, gdy cztery warunki zachodzą dla U0 − U1, „wynik odwrotny”.
- **Pytanie 2, U1 − D na całym teście, próg 3, w obie strony.** Pięć warunków z E05: cztery jak wyżej
  i przedział z losowania całych szablonów bez zera (liczony na pełnej wartości, bez zaokrąglenia).
  Wynik: „dwie rundy lepsze”, „jedna runda z podwojonym budżetem lepsza” albo „nie wykazano różnicy”.
  Każdy wynik dotyczy tych trzech pul i tych trzech nauczycieli.
- Rozstrzygnięcia wymagają kompletu: U0, U1 i D w obu powtórzeniach dla trzech ziaren puli.
- Werdykt E05 zostaje taki, jaki jest. E06 jest osobną próbą na nowych treningach.

- **Zastrzeżenie o stabilności.** Powtórzenie 0 jest trzecim, równoprawnym treningiem na tych samych
  danych. Jeśli wynik pytania 1 albo 2 z nowych powtórzeń jest dodatni („utrzymany”, „dwie rundy lepsze”,
  „jedna runda lepsza”), ale na średnich ze wszystkich trzech treningów różnica nie ma tego samego znaku
  w każdym ziarnie puli albo jej średnia jest poniżej progu, zapisujemy go z dopiskiem „niestabilny”
  i nie opieramy na nim dalszych wniosków.

Opisowo, zapowiedziane tutaj:

- pytanie 0: dla U0, U1 i D odchylenie wyniku między trzema treningami na tych samych danych (`a`,
  pierwiastek ze średniej wariancji w ziarnach puli) i odchylenie średnich między ziarnami puli (`b`).
  `b` zawiera jeszcze `a²/3`, więc osobno podajemy oszacowanie odchylenia między pulami: pierwiastek
  z `max(0, b² − a²/3)`. Dla par wariantów: szum treningu w różnicy (pierwiastek z sumy kwadratów `a`
  obu wariantów, dla pojedynczych treningów i dla średnich z dwóch) obok rozrzutu różnic z E05;
- dla U1 − U0, U1 − D i D − U0 w każdym ziarnie puli: różnica średnich i wszystkie pary „trening wariantu
  razy trening odniesienia” (do 9 na ziarno, 27 razem; pary w jednym ziarnie nie są niezależne). Numer
  powtórzenia niczego nie paruje, bo warianty mają inne dane i inną liczbę kroków;
- te same trzy różnice na średnich ze wszystkich trzech treningów (z powtórzeniem 0);
- D − U0 na nowych powtórzeniach;
- pytanie 3: U1w − U0w i U0w − U0, na całym teście i na szablonach znanych, po ziarnach.

## Co z wyniku wynika

- Jeśli trening daje większość szumu: kolejne karty mierzą każdy wariant kilkoma treningami na tych
  samych danych (16 minut każdy), zamiast dokładać pule. Wtedy trzecia generacja (uwaga 6 Codexa) jest
  do zmierzenia z rozsądnym kosztem.
- Jeśli trening daje mało szumu, a różnice dalej skaczą między ziarnami puli: szum siedzi w puli
  i w nauczycielu. Wtedy U1 wobec D zależy od puli i trzeba więcej pul albo większych pul. E06 nie
  odróżni przy tym puli od jednorazowego treningu nauczyciela G1 (każde ziarno puli ma jednego G1);
  wskazówką będzie rozrzut D − U0, w którym G1 nie występuje.
- Pytanie 2 „dwie rundy lepsze”: pierwsza przesłanka, że pokolenie pośrednie daje więcej niż ten sam
  budżet u stałego nauczyciela, do powtórzenia na nowych pulach. „Jedna runda lepsza” albo „nie wykazano
  różnicy”: zostaje wniosek z E05 (przyrost bez wykazanego przyspieszenia), ale z policzonym szumem.
- Pytanie 1 „nieutrzymany”: wynik główny E05 zależał od szczęścia w treningu; trzeba by go wtedy opisać
  jako niestabilny mimo sześciu dodatnich ziaren.

## Budżet

- Czasy z plików `stat.json` E05: trening U0 i U1 16,2–16,7 minuty, D 33,7–37,6; odpowiedzi na test
  niecałe 4 minuty na wariant. Powtórzenie dla jednego ziarna puli: około 80 minut. Sześć takich
  uruchomień: około 8 h.
- U0w: 16 + 4 minuty na ziarno puli, razem około godziny.
- Razem około 9 h Maca; limit 11 h (zapas na ponowienia po zderzeniach z gemmą). Przekroczenie zapisujemy
  w odstępstwach, przebiegu nie przerywamy w zależności od wyników. Każdy z dziewięciu etapów idzie
  osobno przez `bez-gemmy.sh`, więc gemma wraca między etapami; U0w idzie na końcu jako najmniej ważny.
- Dysk Maca: 21 adapterów po 35 MB, około 0,7 GB. R620: minuty. Chmura: 0 zł.

Przebieg nocny na współdzielonym Macu, przez `bez-gemmy.sh` i `z-ponawianiem.sh` (`e06-noc.sh`).

## Czego E06 nie rozstrzyga

- Nie daje nowych pul ani nowych nauczycieli: wniosek dotyczy trzech linii z E05. Szum treningu G1
  (nauczyciela) nie jest powtarzany: pytanie 0 mierzy tylko szum treningu ucznia, a w pytaniu 2 linia D
  ma uśredniony cały swój trening, linia G1 + U1 tylko drugi etap.
- Nie jest niezależną powtórką E05: te same dane, ten sam test (używany drugi raz), a wyniki powtórzenia 0
  znałem, pisząc kartę. Niezależne są tylko losowania treningu.
- Nie mówi nic o trzeciej generacji ani o przyspieszeniu.
- Pytanie 3 jest diagnostyką na znanym teście z jednym treningiem na ziarno, czyli z tym samym szumem,
  który zatopił pytania 2 i 3 w E05.

## Znane słabości

- Dwa powtórzenia to mało: średnia z dwóch treningów zmniejsza szum treningu o około 30%, nie do zera.
- Trzy ziarna puli to minimum. Jeśli w puli 5 jedna runda naprawdę jest lepsza, warunek zgodnego znaku
  nie przejdzie i wynik będzie „nie wykazano różnicy” także przy prawdziwej średniej przewadze U1.
- Budżet tokenów jak w E05: U1 ma o 4,3–6,9% więcej tokenów odpowiedzi w treningu niż U0, linia G1 + U1
  o 1,9–3,9% więcej niż D. Dane są te same, więc te liczby się nie zmienią.
- Kryterium pytania 2 piszę, znając kierunek z E05 (+3,0 dla U1). Progu i warunków nie zmieniam względem E05.
- Model ma wagi w 4 bitach, trening to LoRA; 12 ukrytych wejść nie dowodzi poprawności.

## Wynik

17.12.2026. Pytania 0–2 mają komplet: U0, U1 i D, po dwa nowe treningi dla trzech ziaren puli. Pytanie 3 (U0w)
jest opisowe. Liczby w punktach procentowych, kolejność
ziaren puli 4 / 5 / 6.

**Rozstrzygnięcia:**

- **Pytanie 1 (U1 − U0): nieutrzymany.** +2,5 / +1,0 / +0,1, średnio +1,2 przy progu 3, odchylenie 1,2, przedział
  z losowania zadań [−0,3; +2,8], z losowania szablonów [−2,0; +4,8]. Z pięciu warunków zachodzi jeden (znak). Moja
  hipoteza (około +5) się nie sprawdziła.
- **Pytanie 2 (U1 − D): nie wykazano różnicy.** −0,7 / −5,1 / +0,1, średnio −1,9, odchylenie 2,8, przedział z zadań
  [−3,5; −0,3], z szablonów [−5,4; +1,8].

Trafienia na całym teście (znane / zarezerwowane); r0 to trening z E05:

| Ziarno, uczeń | r0 | r1 | r2 |
|---|---|---|---|
| 4 U0 | 81,5 (90,0 / 64,4) | 81,3 (85,8 / 72,2) | 78,7 (86,1 / 63,9) |
| 4 U1 | 86,7 (91,1 / 77,8) | 83,3 (90,3 / 69,4) | 81,7 (90,6 / 63,9) |
| 4 D | 79,4 (86,9 / 64,4) | 83,5 (88,3 / 73,9) | 83,0 (87,2 / 74,4) |
| 5 U0 | 75,9 (86,4 / 55,0) | 78,1 (85,3 / 63,9) | 77,6 (85,0 / 62,8) |
| 5 U1 | 81,7 (90,3 / 64,4) | 78,9 (89,4 / 57,8) | 78,9 (88,9 / 58,9) |
| 5 D | 83,0 (90,6 / 67,8) | 84,3 (90,0 / 72,8) | 83,7 (88,3 / 74,4) |
| 6 U0 | 74,6 (81,9 / 60,0) | 80,2 (84,4 / 71,7) | 79,1 (84,2 / 68,9) |
| 6 U1 | 82,0 (88,6 / 68,9) | 79,8 (88,9 / 61,7) | 79,6 (88,3 / 62,2) |
| 6 D | 78,9 (83,6 / 69,4) | 79,8 (85,6 / 68,3) | 79,4 (83,3 / 71,7) |

**Pytanie 0 (szum).** Odchylenie między treningami na tych samych danych: U0 2,0, U1 1,9, D 1,4, czyli na dole albo
poniżej zapowiadanych 2–3. Między pulami po odjęciu szumu treningu: 1,3, 1,9, 2,0. Z samego treningu różnica dwóch
pojedynczych uczniów ma odchylenie 2,3–2,8, a średnich z dwóch treningów 1,7–2,0. Dla U1 − D i D − U0 to wyraźnie mniej niż
4,3–4,6 z E05, więc druga część hipotezy (trening daje większość tego rozrzutu) się nie potwierdziła: liczą się oba
źródła. Dla U1 − U0 rozrzut w E05 (1,2) był mniejszy, niż wynika z samego szumu treningu (2,8). Trzy
zgodne wyniki +5,2 / +5,7 / +7,4 wyglądały więc na pewniejsze, niż były.

**Opisowo, zapowiedziane w karcie:**

| Różnica | Nowe treningi (r1, r2) | Wszystkie trzy treningi | Par dodatnich (z 27) |
|---|---|---|---|
| U1 − U0 | +2,5 / +1,0 / +0,1, średnio +1,2 | +3,4 / +2,6 / +2,5, średnio +2,8 | 25 |
| U1 − D | −0,7 / −5,1 / +0,1, średnio −1,9 | +1,9 / −3,8 / +1,1, średnio −0,3 | 13 |
| D − U0 | +3,2 / +6,1 / 0,0, średnio +3,1 | +1,5 / +6,4 / +1,4, średnio +3,1 | 21 |

Średnia ze wszystkich trzech treningów zawiera r0, które znaliśmy przed kartą i od którego zaczęło się to pytanie, więc jest
raczej zawyżona.

**Opisowo, po obejrzeniu wyników (podział na szablony nie był rozstrzygnięciem):** U1 − U0 na szablonach znanych jest
równe, +4,4 / +4,0 / +4,3 (w E05 +3,9). Na zarezerwowanych wychodzi −1,4 / −5,0 / −8,3, a w E05 było
+13,3 / +9,4 / +8,9. Spadek wyniku głównego bierze się więc z dziewięciu szablonów zarezerwowanych. U1 − D na zarezerwowanych:
−7,5 / −15,3 / −8,1 (w E05 +13,3 / −3,3 / −0,6).

**Pytanie 3 (opisowe, jeden trening na ziarno).** U0w ma 80,7 / 78,9 / 77,8 na całym teście.

| Różnica | Cały test | Znane | Zarezerwowane |
|---|---|---|---|
| U1w − U0w (inny autor rozwiązań, te same zadania) | −0,6 / +3,3 / +3,1, średnio +2,0 | 0,0 / −1,1 / −1,4 | −1,7 / +12,2 / +12,2 |
| U0w − U0 (bez 5–9 zadań, których nie rozwiązał G1) | −0,7 / +3,0 / +3,1, średnio +1,8 | −3,3 / +1,1 / +3,6 | +4,4 / +6,7 / +2,2 |

Usunięcie 5–9 zadań z około 360 zmienia wynik tak samo mocno jak zmiana autora wszystkich rozwiązań. Nie ma
powodu, by te zadania tyle znaczyły, więc to raczej miara szumu pojedynczego treningu. Na szablonach znanych autor
rozwiązań nie robi różnicy. Na zarezerwowanych kierunek pasuje do hipotezy 7 z `WNIOSKI.md`, ale dokładnie tam przewaga U1
zniknęła w nowych treningach, a U1w trenowaliśmy tylko raz. Niczego na tym nie opieramy.

**Co z tego wynika.** Zgodnie z zapisem w karcie: wynik główny E05 (+6,1) zależał od szczęścia w treningu i opisujemy go
jako niestabilny. Werdykt E05 zostaje w jego karcie. Nie znaczy to, że efektu nie ma: na tych danych mieści się on mniej
więcej między zerem a +3 na całym teście. Nie ma przesłanki, że pokolenie pośrednie daje więcej niż ten sam budżet
u stałego nauczyciela. Rozstrzygać ma RP10 (dziesięć niezależnych linii).

**Kontrole.** Trafienia przeliczone drugą drogą, bez `analiza.py`: zgodne. Przekroczenia czasu (34 odpowiedzi w r1 i r2,
z tego 25 u U1) ocenione ponownie na R620: żaden werdykt się nie zmienił. Surowe oceny:
`/mnt/ssd/zakwas/wyniki/E06/z<S>/r<R>`.

**Przebieg.** Dziewięć etapów 16.12 20:41 – 17.12 5:39, każdy w jednym podejściu: powtórzenia po 76–83 minuty, U0w po
20. Razem 8 h 58 min Maca przy limicie 11 h, chmura 0 zł. Odstępstw od karty nie było. Adaptery zostają na Macu
(0,7 GB), sumy wszystkich plików wyników w `wyniki/E06/sumy-calosc.txt`, zestawienie w `wyniki/E06/zestawienie.json`.
