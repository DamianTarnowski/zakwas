# RP01. Szybkie generowanie, bez potwierdzenia przewagi na HumanEval C#

**Uczeń ulepszonego nauczyciela nie wygrał egzaminu zewnętrznego.** Na 158 zadaniach
po porównaniu kolekcji według zawartości osiągnął 56,75% wobec 57,38% ucznia zwykłego
nauczyciela. Różnica −0,63 p.p. odpowiada trzem zadaniom netto w 474 sparowanych próbach.
W pierwotnej, wadliwej wersji testów różnica wynosiła −0,21 p.p. Żadna wersja nie
spełnia kryterium przewagi w żadną stronę. Nie dowodzi to równości modeli.

[Karta](karta.md) · [Odtworzenie](odtworzenie.md) · [Powtarzalność](../RP01b-stabilnosc/wyniki.md)
· [Audyt testów](../RP08-porownanie-kolekcji/wyniki.md) · [Format odpowiedzi](../RP09-format-odpowiedzi/wyniki.md)

## T. Ile trwa generowanie

| Próba | Mac M2 MLX | Azure 8 vCPU | RTX 5090 | Drugi pomiar GPU | Przyspieszenie wobec Maca |
|---|---:|---:|---:|---:|---:|
| M0, 540 zadań | 166,30 s | 1768,34 s | 22,258 s | 21,840 s | 7,47× |
| U1 z puli 4, 180 zadań | 67,20 s | 658,42 s | 10,990 s | 10,793 s | 6,11× |

Oba czasy spełniły warunek co najmniej dwukrotnego przyspieszenia. Pomiar obejmuje
przygotowanie wejść i generowanie po wczytaniu modelu. Nie obejmuje startu maszyny,
transferu, oceny ani treningu. Dla CPU Azure i GPU użyto tych samych plików wag,
tokenizatora, wejść oraz llama.cpp b13385. Wszystkie 29 warstw modelu 1,5B przeniesiono
na GPU. Silniki i wielkości partii różnią się od Maca. Wobec CPU Azure czasy są krótsze
odpowiednio 79,45 i 59,91 razy. [Poprzedni pomiar](../AZ01-transfer-csharp/wyniki.md)
i [oddzielny pomiar treningu](../RP03-budzet-nauczyciela/wyniki.md).

Cztery pierwsze przydziały podów nie pobrały obrazu z powodu błędu DNS, żaden nie
otrzymał danych. Piąty uruchomił się ze zweryfikowanym obrazem PyTorch 2.8.0.
Od przydziału działającego poda do końca pierwszego pomiaru minęło około 3 min 25 s.
Przesłanie wszystkich dodatkowych adapterów zajęło około 26 minut, częściowo równolegle
z generowaniem. Koszt nocnej sesji rozliczamy wspólnie dla eksperymentów na tym samym
podzie. Ceny z czasu działania 0,69 USD za godzinę GPU plus dysk tymczasowy.

## X. Egzamin z oryginalnymi nazwami metod

Dane pochodzą z [MultiPL-E, HumanEval-CS](https://huggingface.co/datasets/nuprl/MultiPL-E/tree/28441b6024e71d4a1c1c0f6bf171c935cd5a43f2/humaneval-cs).
Każdy model rozwiązał te same 158 zadań bez informacji o wyniku weryfikacji. Wynik
oznacza przejście wszystkich sprawdzeń zadania. M0 to model wyjściowy 1,5B. Warianty
U0 i U1 uczono na sprawdzonych próbach M0 i G1. G1 to model po pierwszym treningu.
D oznacza jeden trening o podwójnym budżecie kroków. U1w otrzymał rozwiązania G1 na
części wspólnej. UG pochodzi z wzorców E03. Wersja 3B to większa baza bez dotrenowania.

| Wariant | Pierwotne testy RP01 | Porównanie zawartości RP08 | Zaliczenia RP08 na 158 |
|---|---:|---:|---:|
| M0 | 39,24% | 55,06% | 87 |
| G1 | 38,61% | 55,06% | 82 / 92 / 87 |
| U0 | 40,72% | 57,38% | 95 / 88 / 89 |
| U1 | 40,51% | 56,75% | 90 / 91 / 88 |
| U1w | 40,08% | 55,70% | 82 / 90 / 92 |
| D | 40,93% | 58,02% | 95 / 89 / 91 |
| UG | 30,59% | 43,04% | 65 / 61 / 78 |
| 3B | 29,11% | 32,91% | 52 |

Wersja pierwotna odrzuca poprawne programy zwracające nowe listy lub słowniki.
Wersja RP08 została zdefiniowana po zaobserwowaniu tego problemu. Pokazuje lepiej
trafność użytkową na tych zadaniach, pozostaje kontrolą wtórną. Obydwie wersje stosują
tę samą ścisłą regułę odpowiedzi bez dodatkowej klasy. Zwłaszcza wynik 3B silnie zależy
od formatu, dlatego nie jest to podstawa rankingu rodzin ani wielkości modeli.

| U1 minus U0 | Pula 4 | Pula 5 | Pula 6 | Średnia | Odch. | Przedział 95% po zadaniach |
|---|---:|---:|---:|---:|---:|---:|
| X, pierwotne | −2,53 | +1,90 | 0,00 | −0,21 | 2,22 | −2,74 do +2,32 |
| X, RP08 | −3,16 | +1,90 | −0,63 | −0,63 | 2,53 | −3,59 do +2,32 |
| N, pierwotne | 0,00 | +2,53 | +4,43 | +2,32 | 2,22 | −0,63 do +5,49 |
| N, RP08 | +0,63 | +4,43 | +3,80 | +2,95 | 2,03 | −0,21 do +6,33 |

Jednostką są punkty procentowe. W X po poprawce U1 zyskał 6 / 13 / 7 i stracił
11 / 10 / 8 zadań wobec U0 w kolejnych pulach. Wylosowano 10 000 zestawów sparowanych
zadań, ziarno 20261216. To nie jest przedział dla nowych treningów.

## N. Wrażliwość na nazwę Solve

Po zastąpieniu sygnatury i wywołań nazwą Solve względna różnica wzrosła o 2,53 p.p.
w pierwotnej ocenie oraz 3,59 po poprawce. **W drugim przypadku wynik U1 pozostał
dokładnie 56,75%.** Zmienił się U0, z 57,38% na 53,80%. Wzrost różnicy nie oznacza,
że podanie nazwy Solve poprawiło U1. W dwóch zadaniach ta nazwa obowiązywała już
wcześniej. N to ponowne generowanie, nie automatyczna zmiana nazw w gotowym kodzie.
Przy temperaturze zero nawet taki sam prompt może dać inną odpowiedź.

## Ograniczenia i dowody

Zestaw publiczny mógł być znany bazie. E05 nie wyrównał liczby tokenów treningowych
uczniów. Ten eksperyment ocenia istniejące wagi i konkretny sposób zadania pytania.
Nie jest reprodukcją rankingu producenta. Trzy wiersze ziarna nie są niezależnymi testami.
Wyniki generowania i oceny pozostają poza Git. Katalog `runs/rp01` zawiera
`exam-full`, `exam-scores`, `value-scores`, `exams.json` i `corrected.json`.
Za ocenę odpowiadał R620, bo Runpod nie pozwalał tworzyć izolowanych przestrzeni nazw.
Po decyzji Damiana nie utworzono nowej maszyny Azure.
