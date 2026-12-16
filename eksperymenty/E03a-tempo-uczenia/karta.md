# E03a — kalibracja tempa uczenia przed E03

Karta z 16.12.2026, zapisana przed przebiegiem. Po przebiegu dopisujemy tylko sekcję „Wynik”.
Projekt: Claude (model z chmury); mały model jest obiektem badania.

## Skąd ta karta

Próba dymna E03 (16.12.2026, zestaw dymny, nie test) pokazała, że model po 10 krokach treningu na
rozwiązaniach wzorcowych pisze gorzej niż przed treningiem: 12 z 90 zadań zamiast 50 z 90, w tym
67 odpowiedzi, które się nie kompilują (pętla ze składnią Javy, dopisana metoda `Main`, niezamknięty
blok). Dziesięć kroków to za mało na wniosek, ale to pierwszy raz, kiedy widzimy z bliska, co trening
robi z odpowiedziami.

Od E00b trenujemy z tempem uczenia 1e-4 przy skali LoRA 20 na wszystkich 28 warstwach. Domyślne
ustawienia mlx-lm 0.32.2 (sprawdzone w zainstalowanym `mlx_lm/lora.py`) to 1e-5 przy tej samej skali
i 16 warstwach, czyli nasze tempo jest dziesięć razy wyższe. E00c sprawdzał liczbę kroków, ale tempa
uczenia nikt dotąd nie ruszał. Jeśli jest za wysokie, górna granica w E03 wypadnie słabo i cały
eksperyment niczego nie powie o samouczeniu.

E03 nie dotknął jeszcze testu ani pul: M0 na teście nie był liczony. Kalibracja używa wyłącznie
nowego zestawu i zestawu dymnego.

## Co robimy

- Nowy zestaw kalibracyjny: 450 zadań (po 50 na komórkę), ziarno generatora 5801, ten sam generator
  i te same reguły co pule E03, rozłączny z testem, pulami i zestawem dymnym E03.
- Trzy treningi modelu wyjściowego na rozwiązaniach wzorcowych tego zestawu (jak wariant UG w E03):
  tempo uczenia **1e-4, 3e-5, 1e-5**. Reszta jak w karcie E03: 120 kroków, wsad 8, LoRA rangi 8
  ze skalą 20 na wszystkich warstwach, ziarno 0.
- Ocena: zestaw dymny E03 (90 zadań, zachłannie), sędzia z E03. Punkt odniesienia: M0 z próby dymnej
  E03, 50 z 90 (55,6%).

## Reguła ustalona z góry

Miara: liczba zadań zestawu dymnego rozwiązanych przez ucznia.

1. Tempo dla E03 to ramię z najlepszym wynikiem, ale od zapisanego w karcie E03 tempa 1e-4 odchodzimy
   tylko wtedy, gdy najlepsze ramię wygrywa z nim o co najmniej 3 zadania. Przy remisie między
   niższymi tempami bierzemy wyższe.
2. E03 rusza z wybranym tempem bez względu na to, czy którekolwiek ramię jest lepsze od M0.
   O tym, czy model uczy się z rozwiązań wzorcowych, rozstrzyga pytanie 3 karty E03 na pełnym teście.
3. Zmianę tempa (jeśli będzie) wpisujemy do wyniku E03 jako odstępstwo od karty. Na Macu ustawia ją
   plik `dane/e03/tempo-uczenia` założony przed pierwszym treningiem; `e03.env` zostaje bez zmian,
   bo jest objęty sumami kontrolnymi zamrożonych zadań.

## Budżet

Mac mini ze zdjętą gemmą: do 70 minut (trzy treningi po około 17 minut, trzy oceny po minucie).
R620: minuty. Chmura: 0 zł.

## Czego ta kalibracja nie rozstrzyga

- Jedno ziarno i 90 zadań: różnica 3 zadań to około 3 punktów procentowych, w granicach szumu.
  Reguła wybiera ustawienie do E03, a nie ogłasza, że któreś tempo jest lepsze.
- Tempo dobrane na rozwiązaniach wzorcowych może nie być najlepsze dla danych samouczenia. Wszyscy
  uczniowie E03 dostają to samo.
- Nie sprawdzamy skali LoRA, liczby warstw ani liczby kroków.
- Nie mówi wprost, czy wyniki E00b, E00c i E02 zależały od tempa uczenia. Jeśli niższe tempo wyraźnie
  wygra, to jest to hipoteza do osobnego sprawdzenia, nie wniosek.

## Wynik

Przebieg 16.12.2026, 50 minut Maca (trzy treningi po 16 minut, trzy oceny po pół minuty). Sumy
kontrolne plików: `sumy.txt` obok karty; pliki na R620 w `/mnt/ssd/zakwas/wyniki/E03a`, adaptery
na Macu w `~/zakwas/adaptery/e03a-lr*`.

| Tempo uczenia | Rozwiązane z 90 | Nie kompiluje się | Zły wynik | Strata po 120 krokach |
|---|---|---|---|---|
| bez treningu (M0, próba dymna E03) | 50 (55,6%) | 4 | 31 | — |
| 1e-4 (dotychczasowe) | 61 (67,8%) | 24 | 5 | 0,0097 |
| 3e-5 | 85 (94,4%) | 0 | 5 | 0,0017 |
| 1e-5 (domyślne w mlx-lm) | 89 (98,9%) | 0 | 1 | 0,0008 |

**Rozstrzygnięcie według reguły:** najlepsze jest 1e-5 i wygrywa z 1e-4 o 28 zadań (próg 3), więc
E03 idzie z tempem uczenia **1e-5**. Plik `dane/e03/tempo-uczenia` na Macu założony przed pierwszym
treningiem E03.

Co widać poza regułą (opisowo, jedno ziarno, 90 zadań):

- Przy 1e-4 model uczy się zadań (5 złych wyników zamiast 31), ale psuje składnię: 24 odpowiedzi
  się nie kompilują, najczęściej przez niedomknięty albo zbędny nawias w warunku
  (`if ((x >= 2 && x <= 9) s += x;`). Przy niższych tempach takich odpowiedzi nie ma.
- Zestaw dymny ma te same szablony co zestaw kalibracyjny, więc 98,9% to wynik na szablonach
  znanych. Jak jest na szablonach zarezerwowanych, pokaże dopiero E03.
- Wszystkie treningi w E00b, E00c i E02 miały tempo 1e-4. Tamte zadania były inne (model podawał
  wynik albo ślad programu), więc nie wiemy, czy tam też szkodziło. To hipoteza do sprawdzenia
  osobną kartą, a nie wniosek z tej kalibracji.
