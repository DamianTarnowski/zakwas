# RP07. Część poprawy widać poza generatorem, przewaga kolejnego nauczyciela pozostaje niepewna

**Po nauce na puli C uzyskaliśmy około 61% na HumanEval C# wobec 55,06% bazy.**
Równie dobry wynik dał jednak uczeń trenowany na sprawdzonych odpowiedziach samej
bazy (C0, 61,04%) i uczeń trzeciej generacji (C2, 61,18%). To 868 i 870 zaliczeń
na 1422 sparowane próby. **Tylko dwa zaliczenia różnicy** pośród 9 treningów na
158 zadaniach. Te liczby nie pozwalają przypisać wzrostu o około 6 punktów samemu
łańcuchowi pokoleń.

Oba główne porównania z [karty](karta.md) pozostały nierozstrzygnięte. Wynik nie
potwierdza pełnego przenoszenia zysku znanego z wewnętrznych zadań. Nie daje też
podstaw, by twierdzić, że żaden trening na sprawdzonym kodzie nigdy się nie przenosi.

## Porównania tych samych modeli na dwóch egzaminach

Najpierw podajemy wynik na publicznym zestawie po oddzielnej kontroli RP08, czyli
z porównaniem zawartości kolekcji. Porównanie z wewnętrznym egzaminem pokazuje skalę
różnicy, nie jest wspólną estymacją z dwóch zbiorów.

| Uczniowie | Różnica w Zakwasie | HumanEval po RP08 | Trzy pule na HumanEval | Odch. | Przedział 95% po zadaniach |
|---|---:|---:|---:|---:|---:|
| S2 − B2, główne RP03 | +5,53 | +1,13 | −4,01 / +4,22 / +3,16 | 4,48 | −0,91 do +3,23 |
| C2 − C1, główne RP05 | +3,62 | +1,69 | +4,43 / −1,90 / +2,53 | 3,25 | −0,84 do +4,15 |
| S2 − S4, dodatkowe | −0,41 | −0,28 | −0,21 / −0,21 / −0,42 | 0,12 | −1,41 do +0,91 |
| S4 − B4, dodatkowe | +3,02 | +1,90 | −1,27 / +3,38 / +3,59 | 2,74 | −0,42 do +4,36 |
| C1 − C0, dodatkowe | +3,58 | −1,55 | −0,21 / −1,27 / −3,16 | 1,24 | −3,94 do +0,49 |
| C2 − CD, dodatkowe | +1,98 | −0,56 | +0,21 / −3,16 / +1,27 | 2,31 | −3,09 do +1,90 |

Jednostki w p.p. Średnia trafień najpierw po trzech powtórzeniach treningu danego
wariantu w każdej puli, potem różnica wariantów. Trzy pule mają jednakową wagę.
Do przedziału wylosowano z powtórzeniami 158 sparowanych zadań 10 000 razy,
ziarno 20261216. To zmienność doboru publicznych zadań. Nie są to kolejne linie
treningu. Nawet przy dodatniej średniej wynik może zmienić znak na innej puli.

## Dane sprzed i po naprawie porównania kolekcji

RP01 ujawnił wadę 45 z 158 testowanych metod. Dla każdej odpowiedzi najpierw
zapisano wynik oryginalnego testu, potem na tych samych tekstach zastosowano
[RP08](../RP08-porownanie-kolekcji/wyniki.md). Nie usuwano klasy z odpowiedzi.
Podajemy obie wersje. Pierwotne różnice główne wyniosły +1,83 i +1,34 p.p.
Przedziały po zadaniach wynosiły odpowiednio +0,14 do +3,66 oraz −0,91 do +3,59.
Pierwsza różnica jest dodatnia w dwóch z trzech pul i ma odchylenie 3,72, więc nawet
w tej wersji nie przechodzi kryterium.

| Wariant | Kto dostarczył kod | Oryginalne testy | Po RP08 | Trafienia po RP08 |
|---|---|---:|---:|---:|
| M0 | bez treningu | 39,24% | 55,06% | 87/158 |
| B2 | M0, do dwóch prób | 41,42% | 58,58% | 833/1422 |
| S2 | G1, do dwóch prób | 43,25% | 59,70% | 849/1422 |
| B4 | M0, do czterech prób | 41,35% | 58,09% | 826/1422 |
| S4 | G1, do czterech prób | 43,74% | 59,99% | 853/1422 |
| W | wzorce z B | 35,23% | 49,37% | 234/474 |
| C0 | M0 na C | 44,73% | 61,04% | 868/1422 |
| C1 | G1 po jednym treningu na A | 43,11% | 59,49% | 846/1422 |
| C2 | U1 po dwóch rundach | 44,44% | 61,18% | 870/1422 |
| CD | D po jednym długim treningu | 44,30% | 61,74% | 878/1422 |
| CB | U0 po jednym treningu na B | 43,67% | 60,20% | 856/1422 |
| CW | wzorce z C | 36,71% | 50,42% | 239/474 |

Uczniowie ze sprawdzonych prób modelu potrafili tu przekroczyć M0. Uczniowie na
wzorcach ponownie zostali poniżej poziomu wyjściowego. Te obserwacje odnoszą się do
konkretnej bazy i konkretnego sposobu pytania. Nie stwierdzają przyczyny.

## Kontrola dodatkowa po wyniku

Dla porównania z M0, po obejrzeniu wyników, obliczono przedziały tą samą metodą
losowania zadań. C2 − M0 to +6,12 p.p. (od +2,18 do +10,27), C0 − M0 to +5,98
(od +2,32 do +9,99), C2 − C0 zaledwie +0,14 (od −2,67 do +2,95). U C2 względem
C0 częstość zaliczeń wzrosła na 31 zadaniach, spadła na 27 i pozostała taka sama
na 100. Porównanie z M0 wykorzystuje jeden przebieg bazowy. Nie korygujemy tu
wielokrotnych porównań. Te przedziały nie zastępują głównych kryteriów.

Nie ma sprzeczności z wynikiem RP01. Tu używamy uczniów po nowych treningach CUDA,
przy wyrównanych budżetach, a tam gotowych adapterów z E05. Ponadto wyższa skuteczność
wobec bazy i wyższa skuteczność wobec innego ucznia odpowiadają na różne pytania.
To ten sam publiczny egzamin, nie nowa niezależna replikacja. Możliwe jest wcześniejsze
poznanie zadań przez model bazowy.

## Kontrola wykonania

Wszystkie 39 modeli RP03 dały 6162 odpowiedzi w 444,73 s po wczytaniu. Wszystkie
48 modeli RP05 dało 7584 w 554,39 s. Łącznie 13 746 odpowiedzi, 1 227 615
wygenerowanych tokenów, 79 osiągnięć limitu. Skróty wszystkich wejść porównano z M0.
Każdy wynik mógł zostać powtórnie użyty tylko dla tego samego tekstu na tym samym zadaniu
z oryginalną nazwą. Po uwzględnieniu zachowanych ocen zostało 1122 i 1221 nowych
sprawdzeń. Kontrola kolekcji przywróciła odpowiednio 1014 i 1251 zaliczeń bez straty.

Sędzia `extra_judge.py` na R620 wykorzystuje to samo środowisko co RP01 i
[sprawdzone przyspieszenie kompilatora](../RP06-mbpp-csharp/kontrola.md).
`external_results.py` w trybie rp03 i rp05 liczy wyniki z odpowiedniego pliku ocen
oraz `--baseline` z tą samą regułą. `recount.py runs` sprawdza każdą parę zadanie–tekst
z pamięcią ocen i odtwarza różnice główne. Dane w `runs/rp03` i `runs/rp05` w plikach
`transfer-results.json`, `structural/transfer-results.json` i `transfer-exploratory.json`.
Archiwa `runs/rp01/external-rp03.tgz` i `runs/rp01/external-rp05.tgz`.
[Sumy kontrolne](sumy.txt).
