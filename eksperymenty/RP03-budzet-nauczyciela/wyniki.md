# RP03. Po dwóch próbach ulepszony nauczyciel pomaga, zwłaszcza w znanych zadaniach

**79,28% wobec 73,74%** po wyrównaniu liczby tokenów treningowych. Każdy nauczyciel
mógł wykonać po dwie próby na zadanie. Wynik główny to **+5,53 p.p.** dla ucznia
G1 względem ucznia M0. Każda pula dała dodatnią różnicę. Główny warunek
[karty RP03](karta.md) został spełniony. Większość zysku przypada na znane szablony.

**Nie rekomenduję jeszcze obniżenia limitu z czterech do dwóch prób.** Uczniowie G1
po dwóch próbach stracili średnio tylko 0,41 p.p. wobec czterech. Jednak w jednej
puli stracili 2,47 p.p., a dolna granica przedziału wyniosła −2,10. Obie liczby
przekraczają tolerowaną stratę 2 p.p. Brak wykazanej przewagi czterech prób nie daje
gwarancji bezpieczeństwa cięcia.

## Sprawdzian

M0 jest modelem wyjściowym. B oznacza trening na sprawdzonych odpowiedziach M0, S na
odpowiedziach jego ucznia G1. Cyfra to limit prób nauczyciela. W to trening na wzorcach
z tej samej puli B. Uczniowie startowali od M0. Wszyscy odpowiadali jeden raz na każde
z tych samych 540 pytań. Znane oznacza nowe zadania ze znanych szablonów, nowe oznacza
szablony, których nie było w treningu.

| Model | Całość | Znane, 360 | Nowe, 180 | Pula 4 | Pula 5 | Pula 6 |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 58,89% | 61,94% | 52,78% | wspólny | wspólny | wspólny |
| B2 | 73,74% | 79,10% | 63,02% | 75,31% | 73,70% | 72,22% |
| S2 | 79,28% | 86,48% | 64,88% | 76,98% | 81,67% | 79,20% |
| B4 | 76,67% | 82,16% | 65,68% | 77,65% | 76,98% | 75,37% |
| S4 | 79,69% | 87,78% | 63,52% | 79,44% | 79,07% | 80,56% |
| W | 75,99% | 94,26% | 39,44% | 78,89% | 74,26% | 74,81% |

Dla czterech wariantów po dziewięć treningów, czyli trzy pule i po trzy powtórzenia.
W trenowano raz na pulę. Różnice liczono przed zaokrągleniem. Wariant W dobrze opanował
rodzaje zadań, dla których dostał wzorce, a na nowych typach zadań wypadł wyraźnie
poniżej modelu wyjściowego. Rozwiązanie wzorcowe nie daje empirycznej górnej granicy
wyniku na dowolnym sprawdzianie.

| Porównanie | Pula 4 | Pula 5 | Pula 6 | Średnia | Odch. między pulami | 95% po szablonach |
|---|---:|---:|---:|---:|---:|---:|
| S2 − B2 | +1,67 | +7,96 | +6,98 | +5,53 | 3,39 | +1,69 do +9,46 |
| S2 − S4 | −2,47 | +2,59 | −1,36 | −0,41 | 2,66 | −2,10 do +1,19 |
| S2 − B4 | −0,68 | +4,69 | +3,83 | +2,61 | 2,88 | −0,59 do +5,99 |
| S4 − B4 | +1,79 | +2,10 | +5,19 | +3,02 | 1,88 | +0,12 do +6,38 |
| B2 − B4 | −2,35 | −3,27 | −3,15 | −2,92 | 0,50 | −4,23 do −1,77 |

Wszystkie wartości drugiej tabeli w punktach procentowych. Trzy dolne wiersze mają
charakter opisowy. Przedział uwzględnia losowanie całych szablonów osobno w obu częściach
testu. Nie mówi, co zrobi czwarty nauczyciel. Mniejszy limit prób mocniej zaszkodził
uczniom M0. Przewaga S2 nad B2 może więc w części wynikać z ubóstwa danych B2. Nie
oddziela to skutku pokrycia zadań od wpływu samej postaci rozwiązania.

## Dlaczego E06 może widzieć inny wynik

Porównaniem najbliższym U1 − U0 z E05 jest tu S4 − B4. Na znanych zadaniach było
**+5,62 p.p.**, w poszczególnych pulach +6,02, +3,61 i +7,22. Na nowych **−2,16 p.p.**,
w pulach −6,67, −0,93 i +1,11. Trzy powtórzenia uśrednione po pulach dały na pełnym
teście +0,86, +4,01 oraz +4,20. Na nowych szablonach było to −5,00, +1,85 oraz −3,33.

Na tych samych danych odchylenie sparowanej różnicy między treningami wynosi 2,88 p.p.
na całości, 2,91 na znanych i 6,75 na nowych. Wybierając po jednym z trzech powtórzeń
na każdą pulę i zachowując pary, otrzymujemy 27 kombinacji. Ich średnie na całym teście
sięgają od +0,49 do +5,93 p.p. To opis wrażliwości na wybór treningu, nie 27 niezależnych
eksperymentów. W szczególności nie wybieramy największego wyniku.

Przy dwóch próbach S2 − B2 na znanych to +7,38 p.p. Na nowych średnia to +1,85, lecz
pojedyncze pule dały −7,41, +5,93 i +7,04. Rozbicie według powtórzeń dodano po poznaniu
wstępnego E06, przed odczytem wyników RP03. Sprzęt, dokładność obliczeń i sposób
powtarzania przykładów różnią się od MLX. Nie należy dodawać tych liczb do średniej E06.
[RP04](../RP04-zgodnosc-silnikow/karta.md) oddziela zmianę samego silnika generowania.

## Rzeczywiste budżety

| Pula | B2 | S2 | B4 | S4 | W | Tokeny wejścia | Tokeny odpowiedzi z końcem |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 312 | 398 | 361 | 415 | 450 | 119 586 | 69 636 |
| 5 | 313 | 409 | 360 | 422 | 450 | 119 818 | 69 810 |
| 6 | 311 | 405 | 365 | 418 | 450 | 120 969 | 72 213 |

B i S mają po 960 prezentacji pełnych przykładów. Liczby przykładów w tabeli dotyczą
przyjęcia przez 12 testów, przed kontrolą szerszymi wejściami. Dwie ostatnie kolumny
są identyczne dla wszystkich 12 treningów B i S w każdej puli. W nie podlega wyrównaniu.
Aby wyrównać tokeny, zmieniono od 8 do 49 prezentacji na 960, średnio 27,06. Zmienia to
częstość występowania niektórych przykładów. Średnia straty jest liczona po tokenach
w każdej paczce, więc równość łącznej liczby tokenów nie gwarantuje identycznych wag
pojedynczych przykładów. W obrębie powtórzenia zgadzały się też rozmiary dopełnień
i początkowe wagi LoRA. Nie wyrównano historycznego kosztu uzyskania G1.

## Czas i kontrola wykonania

- Porównanie techniczne na 415 przykładach U1 z puli 4 przy 120 krokach. Na 5090
  18,726 s wobec 979,7 s na Macu, około 52,3 razy szybciej dla pętli treningowej.
  Liczba tokenów straty to odpowiednio 72 402 i 72 719. Inny silnik, kolejność i
  precyzja obliczeń. Tego treningu nie zaliczaliśmy do 39 uczniów.
- Dla 39 uczniów czas pętli wyniósł 548,78 s łącznie, mediana 13,53 s, zakres
  13,24–27,81 s. Trzy polecenia z ładowaniem i zapisem zajęły około 616 s.
  Nie jest to cena całej sesji obejmującej przygotowanie, transfery i ocenę.
- 21 060 odpowiedzi egzaminacyjnych, 1 553 815 wygenerowanych tokenów według licznika
  llama.cpp. Generowanie po wczytaniu zajęło 1146,82 s. Limit 320 osiągnięto 6 razy.
  Wszystkie skróty tokenów poleceń zgadzają się z M0. Sędzia jest programem z E05
  uruchomionym w izolacji na R620. Ten sprawdzian nie korzysta z publicznych asercji
  MultiPL-E badanych w RP08.

[Odtworzenie](odtworzenie.md) · [Dziennik](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Dane poza Git w katalogach `runs/rp03` i `runs/rp01/block-all`. Wyniki liczone z plików
`runs/rp01/internal-1.jsonl`, `internal-2.jsonl`, `internal-3.jsonl` i wspólnego M0
w `internal-0.jsonl`. Tabele maszynowe w `runs/rp03/{paired,domains,training-summary}.json`.
