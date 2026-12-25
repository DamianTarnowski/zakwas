# Zakwas

[English](README.md) · [Przewodnik po wynikach (EN)](docs/reader-guide.md) · [Wnioski](WNIOSKI.md) · [Dziennik](dziennik.md)

**Czy lepszy uczeń staje się lepszym nauczycielem?** Mały model pisze krótkie metody w C#.
Program kompiluje odpowiedzi i uruchamia ukryte testy. Poprawne rozwiązania trafiają do zbioru,
na którym uczy się kolejna kopia modelu wyjściowego.

Nazwa pochodzi od zakwasu. Z jednej porcji zaczyna się następną. Tutaj między pokoleniami
przechodzą przykłady, a każdy uczeń startuje z tych samych wag.

## Jak odczytać trzy wyniki

### Ile zyskał uczeń po jednej rundzie?

W E03 model wyjściowy rozwiązał 63,1% z 540 zadań. Uczniowie trenowani na sprawdzonych odpowiedziach
uzyskali średnio 79,0% w trzech powtórzeniach. To **+15,9 punktu procentowego**. Przy uczeniu na
niesprawdzonych odpowiedziach średnia wyniosła 59,5%. Filtr wybierał równocześnie poprawne rozwiązania
i zadania, które model potrafił rozwiązać.

[Karta E03](eksperymenty/E03-pisanie-kodu/karta.md) · [Tabela i rozstrzygnięcie](eksperymenty/E03-pisanie-kodu/karta.md#rozstrzygnięcie)

### Ile daje zmiana nauczyciela?

W RP10 na innym sprawdzianie porównano dwa warianty treningu. U0 dostał rozwiązania modelu wyjściowego,
a U1 rozwiązania modelu po pierwszej rundzie. Dla każdej z dziesięciu linii najpierw uśredniono po
trzy treningi uczniów każdego wariantu. Dopiero potem porównano warianty.

U1 wygrał w dziewięciu liniach. Średnia przewaga to **+2,61 p.p.** Przedział 95% po liniach
od +1,31 do +3,91 p.p. obejmuje przyjęty z góry próg trzech punktów. Główne pytanie pozostaje
nierozstrzygnięte. Na świeżych zadaniach ze znanych szablonów przewaga wyniosła +5,06 p.p.
Na dziewięciu zarezerwowanych szablonach wynik to −2,30 p.p., z przedziałem od −4,66 do +0,07 p.p.

[Karta RP10](eksperymenty/RP10-niezalezne-linie/karta.md) · [Wszystkie linie](eksperymenty/RP10-niezalezne-linie/wyniki.md#wszystkie-linie) · [Wyniki według typu zadania](eksperymenty/RP10-niezalezne-linie/wyniki.md#rozstrzygnięcia-według-zlecenia)

### Co daje podział tego samego budżetu na dwie rundy?

W drugim porównaniu RP10 punktem odniesienia jest D, czyli uczeń po jednym długim treningu.
Przy takim samym nominalnym budżecie linii U1 uzyskał średnio **+0,71 p.p.** względem D.
Przedział 95% od −0,43 do +1,85 p.p. wyklucza różnicę co najmniej trzech punktów w tym układzie.
Mniejsze różnice są możliwe.

[Budżet RP10](eksperymenty/RP10-niezalezne-linie/karta.md#trening-generowanie-i-pomiar) · [Wynik porównania](eksperymenty/RP10-niezalezne-linie/wyniki.md) · [Inne zadania w E07](eksperymenty/E07-roznorodne-zadania/wyniki.md)

## Materiały do sprawdzenia

- [Jak zaplanowano badania](KONSTYTUCJA.md) i [jak pracują agenci](AGENTS.md)
- [Karty i wyniki](eksperymenty/), [przebiegi](dziennik.md) i [wnioski z całego projektu](WNIOSKI.md)
- [Kod generatorów, sędziego i treningu](zakwas/) oraz [recenzje i odpowiedzi prowadzącego](recenzje/)
- [Pełny opis po angielsku](REPORT.md)

## Stan na 17.12.2026

Co zrobiliśmy i co wyszło (szczegóły i liczby w kartach, przebiegi w `dziennik.md`):

| Eksperyment | Co sprawdzał | Wynik |
|---|---|---|
| E00, rozruch | Czy tor działa na prawdziwych modelach; tryb „model podaje sam wynik programu” | Tor działa. Tryb odpadł: trening na parach program–wynik niczego nie uczy (18,5% → 15,0%). |
| E00b, rozumowanie | Jedna runda samouczenia, gdy model zapisuje tok liczenia | Bez przyrostu: 27,8% przed, 25,8% po. |
| E00c, krzywa uczenia | Czy to wina liczby kroków treningu | Nie: 18–29% przy 25–200 krokach. |
| E1, uczeń jako nauczyciel | Pytanie główne projektu | Nie odbył się, bo pierwsza runda nie dawała przyrostu. |
| E02, sprawdzalne kroki | Czy model uczy się liczenia pętli z bezbłędnych śladów; czy pomaga filtr kroków | Z bezbłędnych śladów +6,1 punktu (próg 10). Samouczenie −6,3 punktu. Filtra kroków nie było na czym sprawdzić. |
| E03a, tempo uczenia | Które tempo uczenia wybrać przed E03 (zadania spoza testu) | 1e-5 zamiast 1e-4: 89 z 90 zadań wobec 61 z 90. |
| E03, pisanie kodu | Jedna runda samouczenia, gdy model pisze metodę, a sprawdzają ją ukryte testy | **Efekt:** 79,0% wobec 63,1% modelu wyjściowego (+15,9 punktu, próg 5), na nowych szablonach +11,3. Bez weryfikatora 59,5%. Na rozwiązaniach wzorcowych 81,5%, ale bez przyrostu na nowych szablonach. |
| E03b, szersze testy | Ile błędnych rozwiązań przepuszcza 12 ukrytych testów | 0,8–1,4% przykładów samouczenia (próg 2%). Rozstrzygnięcia E03 bez zmian. |
| E04, uczeń jako nauczyciel w pisaniu kodu | Pytanie główne projektu: czy uczeń z E03 jest lepszym nauczycielem niż model wyjściowy | Efekt dodatni, mały i kruchy: uczeń ucznia 81,9% wobec 77,9% (+4,0 p.p. przy progu 3, ziarna +0,9 / +3,5 / +7,4). Bez potwierdzonego przeniesienia na nowe szablony. Przesłanka do powtórzenia. |
| E05, powtórka E04 z kontrolą budżetu | Czy wynik E04 powtarza się na nowych ziarnach i nowym teście; czy dwie rundy dają więcej niż jedna z podwojonym budżetem; czy przewaga bierze się z rozwiązań, czy z zadań | **Wynik E04 powtórzony:** uczeń ulepszonego nauczyciela 83,5% wobec 77,3% (+6,1 p.p. przy progu 3, ziarna +5,2 / +5,7 / +7,4), także na szablonach zarezerwowanych (+10,6). Dwie rundy wobec jednej z podwojonym budżetem: nie wykazano różnicy (+7,2 / −1,3 / +3,1). Skąd przewaga: nie rozstrzygnięte. |
| E06, powtórzenia treningu | Ile szumu daje sam trening ucznia (te same dane, inne ziarno treningu) i czy U1 wygrywa z D na średnich z dwóch treningów | **Przewaga z E05 się nie utrzymała:** na nowych treningach tych samych danych +1,2 p.p. zamiast +6,1 (ziarna +2,5 / +1,0 / +0,1, próg 3). Dwie rundy wobec jednej z podwojonym budżetem: nie wykazano różnicy (−1,9). |

15.12.2026, po E00b i E00c, Damian zamknął projekt wynikiem negatywnym: w badanym ustawieniu
(Qwen2.5-Coder-1.5B w 4 bitach, LoRA, zadania „co wypisze program”) jedna runda samouczenia nie
poprawia modelu, więc pytania głównego nie dało się zbadać. Potem poprosił o kolejne pomysły z listy;
każdy ma własną kartę i nie zmienia tamtego wyniku.

Wspólny wniosek z E00b, E00c i E02: ten model nie umie wykonywać programu w pamięci i z kilkuset
przykładów się tego nie uczy. Jego poprawne odpowiedzi to przypadki, w których rachunek akurat
wyszedł, więc uczenie na nich niczego nie wzmacnia. E03 zmienia zadanie na takie, do którego model
był szkolony (pisanie krótkich metod), i weryfikator, który tylko sprawdza, a nie podaje odpowiedzi.

E03 (16.12.2026) dał pierwszy dodatni wynik samouczenia w projekcie, na trzech ziarnach i z kontrolą
bez weryfikatora. Wszystkie wcześniejsze treningi miały tempo uczenia 1e-4, które dla tego modelu
okazało się za wysokie (E03a), więc tamte wyniki negatywne dotyczą tylko tamtego ustawienia. E04 wrócił
do pytania głównego w środowisku E03 i dał małą dodatnią przesłankę: uczeń po rundzie samouczenia jest
nieco lepszym nauczycielem niż model wyjściowy (+4,0 punktu), głównie na szablonach znanych z treningu.

E05 (16.12.2026) powtórzył to na nowych ziarnach, nowych pulach i nowym teście: +6,1 punktu, w każdym
z trzech ziaren, razem z E04 w sześciu z sześciu. To pierwsza odpowiedź „tak” na pytanie główne projektu,
w wąskim sensie: przy tej samej liczbie prób nauczyciela i kroków treningu uczeń ulepszonego nauczyciela
jest lepszy niż uczeń modelu wyjściowego. Nie wykazaliśmy natomiast, że dwie rundy dają więcej niż jedna
runda z budżetem całej linii (średnio +3,0 punktu dla dwóch rund, ale ze zmiennym znakiem), więc
o przyspieszeniu nic jeszcze nie wiemy. Rozrzut między pojedynczymi treningami (około 4 punktów) jest
za duży, żeby to rozstrzygnąć, a samo dokładanie ziaren go nie zmniejsza.

E06 (17.12.2026) powtórzył treningi uczniów E05 na tych samych danych z innym ziarnem treningu. Przewaga
ucznia ulepszonego nauczyciela spadła z +6,1 do +1,2 punktu, poniżej progu. Wynik E05 był więc w dużej
części szczęściem w treningu, a odpowiedź „tak” na pytanie główne jest niestabilna. Równa zostaje tylko
przewaga na szablonach znanych (około +4), na nowych szablonach wynik zmienia znak.

RP10 (17.12.2026, Codex na wynajętej karcie, dziesięć niezależnych linii) daje najmocniejszą odpowiedź, jaką mamy: uczeń
ulepszonego nauczyciela jest lepszy o 2,6 punktu (przedział od 1,3 do 3,9, poniżej progu 3), na znanych rodzajach
zadań o 5,1, a na nowych przewagi nie ma. Dwie rundy wobec jednej z podwojonym budżetem: +0,7, czyli
wyraźnej przewagi nie ma. Szczegóły: punkty 19–22 w `WNIOSKI.md`.

Prace Codexa z nocy 16/17.12.2026 (Azure i wynajęta RTX 5090), scalone po przejrzeniu:

| Eksperyment | Co sprawdzał | Wynik |
|---|---|---|
| AZ01 | Czy opłaca się generować na procesorze w Azure | Nie: 10 razy wolniej niż Mac mini. |
| RP01, RP01b, RP08, RP09 | Czy uczniowie E05 są lepsi na publicznych zadaniach HumanEval w C# | Prawie nie: model wyjściowy 55,1%, uczniowie 57,4% i 56,8%. Po drodze znaleziony błąd w publicznym sędzim (porównywanie list) i wpływ formatu odpowiedzi. |
| RP02 | Ile prób potrzebuje ulepszony nauczyciel | Dwie jego próby dają więcej sprawdzonych przykładów niż cztery próby modelu wyjściowego. |
| RP03 | Wynik E05 przy równej liczbie tokenów i różnej liczbie prób | Przy dwóch próbach +5,5 punktu, przy czterech +3,0 (trzy pule). |
| RP04 | Czy 5090 daje te same wyniki co Mac | Tak: +5,7 wobec +6,1, zgodne 98,8% werdyktów. |
| RP05 | Trzecia generacja | +3,6 punktu nad drugą, ale sama druga runda daje z tego tylko +0,9. |
| RP06 | Uczniowie E05 na drugim cudzym egzaminie, MBPP w C# | Bez zysku: model wyjściowy 57,8%, uczniowie 57,2% i 55,2%. |
| RP07 | Uczniowie RP03 i RP05 na HumanEval | Lepsi od modelu wyjściowego o 3–7 punktów, ale bez przewagi kolejnych pokoleń. |
| RP10 | Pytanie główne na dziesięciu niezależnych liniach | Mały dodatni efekt, opisany wyżej. |
| RP11 | Czy wybierać do nauki kod najbardziej naturalny dla modelu wyjściowego | Nie: +0,55 wobec najmniej naturalnego, −0,23 wobec losowego. |

Najważniejszy wniosek z tych prac: samouczenie na 27 szablonach poprawia model głównie w tych rodzajach zadań (17–23
punkty u uczniów E05), a na cudzych egzaminach zostaje z tego od zera do kilku punktów (punkt 24 w `WNIOSKI.md`).

Wieczorem 17.12.2026 Codex wykonał na tej samej karcie trzy eksperymenty na 4970 różnorodnych zadaniach z zewnątrz:

| Eksperyment | Co sprawdzał | Wynik |
|---|---|---|
| E07 | Czy różnorodne zadania dają więcej na cudzych egzaminach; czy ulepszony nauczyciel i dwie rundy dalej pomagają | Nie w stopniu, o który pytaliśmy: +0,5, +0,5 i −0,1 punktu, efekt 3 punktów wykluczony. Uczeń modelu 14B wyraźnie lepszy (+3,0 na naszym teście). |
| E08 | Czy zysk rośnie z liczbą zadań i kroków | Mało: +0,8 punktu przy 3,3 raza większej dawce. |
| E09 | Czy domieszka różnych zadań chroni przed gubieniem sortowania | Nie: 41% odpowiedzi z sortowaniem wobec 48% przy domieszce wąskiej. |

Wniosek: samouczenie czyni model pewniejszym w tym, co już czasem umie, ale prawie nie daje mu nowych umiejętności
(punkty 29–33 w `WNIOSKI.md`). E10 (noc 17/18.12.2026, Mac mini) sprawdził, czy może je dać komunikat sędziego o błędzie:
w najprostszej postaci nie. Model, który widzi swój błędny kod z komunikatem, rozwiązuje 25,8% trudnych zadań, a przy zwykłych
ponownych próbach 34,1% (punkt 34).

- Karty: `eksperymenty/E00-rozruch`, `E00b-rozumowanie`, `E00c-krzywa`, `E02-sprawdzalne-kroki`,
  `E03-pisanie-kodu`, `E03a-tempo-uczenia`, `E03b-szersze-testy`, `E04-uczen-nauczyciel-kod`,
  `E05-powtorka-uczen-nauczyciel`, `E06-powtorzenia-treningu`, `AZ01-transfer-csharp`, `RP01-5090` do
  `RP11-wybor-rozwiazan`.
  Zrecenzowany, nieuruchomiony szkic E1 na starych zadaniach: `eksperymenty/E01-uczen-nauczyciel`.
- Pomysły na dalsze kierunki: `recenzje/2026-12-15-codex-kierunki-po-e1.md` z odpowiedzią prowadzącego.

## Jak to działa

1. `zakwas/generator.py` losuje programy z nazwanych szablonów (część szablonów jest tylko dla testu).
2. `zakwas/wzorzec.py` na R620 kompiluje je i zapisuje, co naprawdę wypisują.
3. `zakwas/model.py` na Macu każe modelowi odpowiadać albo trenuje adapter LoRA; zawsze przez
   `zakwas/bez-gemmy.sh`, który na ten czas zdejmuje z pamięci `gemma4:26b` i potem ją przywraca.
4. `zakwas/sedzia.py` porównuje odpowiedzi ze wzorcem. `zakwas/dane.py` składa dane treningowe
   z poprawnych prób i pilnuje, żeby nie pokrywały się z testem.

Od E03 jest drugi tor, w którym model pisze kod:

1. `zakwas/zadania_kod.py` losuje zadania „napisz metodę” (opis, sygnatura, rozwiązanie wzorcowe,
   wejścia do ukrytych testów).
2. `zakwas/sprawdz.py` na R620 kompiluje odpowiedzi i uruchamia je na ukrytych testach w piaskownicy
   (`bwrap`, bez sieci i bez dostępu do danych); sprawdzacz w C# jest w `zakwas/sprawdzacz`.
3. `zakwas/dane_kod.py` składa dane treningowe z prób, które przeszły testy, i pilnuje przecieku.
4. `zakwas/szersze.py` i `sprawdz.py szerzej` sprawdzają przyjęte odpowiedzi na szerszym zestawie wejść
   (kontrola sędziego). `zakwas/z-ponawianiem.sh` ponawia etap na Macu, gdy ktoś wczyta gemmę w trakcie.
