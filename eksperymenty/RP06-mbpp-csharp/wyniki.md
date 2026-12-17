# RP06. Na drugim zestawie zewnętrznym U1 miał mniej zaliczeń niż U0

**55,19% wobec 57,22%** na 360 sprawdzalnych zadaniach po kontroli porównań kolekcji.
We wszystkich trzech pulach wynik U1 był niższy niż U0. To porównanie **wyłącznie
opisowe**. Zgodnie z [kartą](karta.md) nie stosujemy formalnej reguły zwycięstwa, bo
26 z 386 publicznych sygnatur nie skompilowało się ze swoimi testami przed oceną modeli.
Nie wolno liczyć tych zadań jako porażek modeli. Nie uzupełnialiśmy ich innymi.

Pytanie było takie samo jak w RP01. Czy na niezależnych zadaniach uczeń na przykładach
od G1 (U1) wypada lepiej niż uczeń na przykładach od modelu wyjściowego (U0)?
Oba egzaminy spoza generatora nie potwierdziły tej przewagi. Nie utożsamiamy wyniku
na tym publicznym zbiorze z ogólną umiejętnością pisania kodu.

## Liczby

Wszystkie procenty w obu kolumnach mają ten sam mianownik po 360 zadań na wariant.
W pierwotnej wersji działają oryginalne porównania C#. W RP08 sprawdzono zawartość
kolekcji zamiast tożsamości obiektów. Ostatnia kolumna podaje liczbę zaliczeń po tej
zmianie, ziarna 4, 5, 6 dla E05 oraz 1, 2, 3 dla UG.

| Wariant | Pierwotne asercje | Po kontroli RP08 | Zaliczenia |
|---|---:|---:|---:|
| M0 | 44,17% | 57,78% | 208 |
| G1 | 42,69% | 55,83% | 201 / 197 / 205 |
| U0 | 44,26% | 57,22% | 208 / 208 / 202 |
| U1 | 42,41% | 55,19% | 200 / 195 / 201 |
| D | 42,96% | 55,83% | 197 / 205 / 201 |
| U1w | 42,13% | 54,54% | 191 / 198 / 200 |
| UG | 37,78% | 51,11% | 181 / 173 / 198 |
| 3B | 44,17% | 57,78% | 208 |

Pierwotna różnica U1 − U0 wynosiła −1,85 p.p. (−0,56, −3,89 i −1,11).
Po zmianie wynosi **−2,04 p.p.** (−2,22, −3,61 i −0,28), odchylenie 1,67.
W parach U1 zyskał 10 / 9 / 18 zadań i stracił 18 / 22 / 19. Przedział po
10 000 sparowanych losowań zadań wynosi od −3,80 do −0,28 p.p. Dotyczy warunkowo
tych zadań i tych nauczycieli. Nie naprawia wad przekładu ani nie daje wniosku
o nowych pulach. W dodatku zbiór mógł być znany modelowi bazowemu.

Wynik wersji 3B na tym zestawie dużo mniej zależy od błędów formatu niż w HumanEval.
Po dodatkowym zdjęciu zewnętrznej klasy programowo zyskała pięć trafień i osiągnęła
213/360 (59,17%). To wtórna kontrola RP09. Warianty główne bez takich zmian.

## Warunki i dowody

Zbiór [MultiPL-E, MBPP C#](https://huggingface.co/datasets/nuprl/MultiPL-E/tree/28441b6024e71d4a1c1c0f6bf171c935cd5a43f2/mbpp-cs).
[Lista 26 wyłączeń, kontrola kompilacji i izolacji](kontrola.md). Powstało 7720
odpowiedzi na 386 poleceń, z czego 7200 podlegało ocenie. Po usunięciu powtórzeń
tego samego tekstu na tym samym zadaniu sędzia wykonał 3152 odrębne sprawdzenia.
Na 81 zadaniach z kolekcjami zmiana warunku RP08 dotyczyła 1620 odpowiedzi i pozwoliła
odzyskać 935 zaliczeń. Nie spowodowała utraty żadnego. Testy po wyłączeniach
obejmują 1117 asercji. W pierwotnej ocenie 1028 odpowiedzi nie skompilowało się,
133 rzuciły wyjątek, 36 przekroczyło czas, 10 przerwało program.

Generowanie po wczytaniu modeli zajęło 433,64 s, 589 950 tokenów, 58 odpowiedzi
osiągnęło limit. `split.py` rozdziela dane. `mbpp.py` korzysta z tego samego
generatora co RP01. `pack.py` sprawdza identyfikatory, skróty tokenów i metadane.
Sędzia `mbpp_judge.py` na R620 i `structural_judge.py` z RP08 pozostawiają osobne
zestawy ocen. W `runs/rp06` są oba podsumowania `transfer-results.json` (drugie
pod `structural`), a w `runs/rp01/mbpp1.tgz` są odpowiedzi. Do powtórzenia rachunku
służy `external_results.py` z RP07 w trybie rp06. [Sumy kontrolne](sumy.txt).
