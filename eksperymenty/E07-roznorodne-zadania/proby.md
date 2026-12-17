# E07. Po ilu próbach opłaca się zmienić nauczyciela?

Dodatkowa analiza z 17 grudnia 2026 r., po poznaniu wyników prób nauczycieli.
Wykorzystuję wyłącznie już zapisane decyzje sędziego na puli B. Nie jest to część
rozstrzygnięcia karty ani nowy trening. Jednostką w tabeli jest zadanie w konkretnej
linii. W 10 liniach mamy 4500 takich przypadków, część zadań powtarza się między liniami.

**Model po pierwszej rundzie ma największą przewagę za pierwszym podejściem.**
Przy dalszych podejściach model bazowy rozwiązuje coraz więcej zadań, na których
początkowo się mylił. Przy czterech próbach różnica maleje z 312 do 70 przykładów.

| Liczba prób na zadanie | Bazowy M0 | Ulepszony G1 | Różnica w p.p. |
|---|---:|---:|---:|
| 1 | 3062 | 3374 | +6,93 |
| 2 | 3578 | 3734 | +3,47 |
| 3 | 3778 | 3888 | +2,44 |
| 4 | 3892 | 3962 | +1,56 |

M0 w czterech próbach i G1 w trzech rozwiązują niemal tyle samo. Mają wspólne
3701 zaliczeń. Dalsze 187 zalicza jedynie G1, a 191 jedynie M0. W pozostałych
421 przypadkach obaj nie dostarczają przykładu. Sama liczba podobnej wielkości
nie oznacza równoważnego materiału treningowego.

## Czy po porażce G1 warto oddać kolejną próbę M0?

**Nie znalazłem trwałej korzyści.** Rozpatruję najpierw rzeczywistą kolejność prób,
a potem wszystkie uporządkowane wybory numerów bez powtarzania. Ten sam numer
wskazuje to samo ziarno dla obu nauczycieli na tym samym zadaniu. Po pierwszym
sukcesie kolejne odpowiedzi nie zmieniają już wyboru. W tabeli G oznacza G1,
a M oznacza M0. Na przykład GGGM daje G1 trzy szanse, a po trzech porażkach
ostatnią próbę otrzymuje M0.

| Zamiana | Zmiana liczby zaliczeń | Średnia zmiana po kolejnościach |
|---|---:|---:|
| GM zamiast GG | −56 | −49,92 |
| GGM zamiast GGG | −33 | −12,17 |
| GGGM zamiast GGGG | +13 | 0,00 |
| MMMG zamiast MMMM | +41 | +39,25 |

Po trzech porażkach G1 w początkowym porządku numerów M0 ratuje 58 przypadków,
których G1 już nie rozwiązał. Traci jednak 45, które G1 by rozwiązał. Wystarczy
zmienić wybór próby końcowej, by ten bilans przestał wyglądać korzystnie.
To porównanie czterech zapisanych możliwości końcowej próby na zadanie.
Permutacje nie dają dodatkowych niezależnych powtórzeń.

## Ile można oszczędzić bez zmiany nauczyciela

| Źródło i limit | Zaliczenia | Tokeny wszystkich prób | Próby do pierwszej akceptacji | Ich tokeny |
|---|---:|---:|---:|---:|
| M0, do 4 | 3892 | 1 338 173 | 7582 | 617 214 |
| G1, do 3 | 3888 | 980 366 | 6392 | 496 144 |
| G1, do 4 | 3962 | 1 304 718 | 7004 | 552 480 |

Przy generowaniu wszystkich prób wariant G1 do trzech zużył o 26,74% mniej tokenów
od M0 do czterech. Gdy w obu wariantach kończymy po pierwszej akceptacji,
oszczędność spada do 19,62%. Przy identycznym limicie czterech podejść i takim samym
zatrzymywaniu G1 dostarczył o 70 przykładów więcej przy 10,49% mniej tokenów.
W samym G1 rezygnacja z dalszych prób po akceptacji oszczędziłaby **57,66%** tokenów
odpowiedzi i zachowała w tym zapisie dokładnie te same pierwsze zaakceptowane rozwiązania.

Liczymy od chwili, gdy G1 już istnieje. Nie wliczono kosztu jego uzyskania, promptów,
weryfikacji ani czekania na serwer. Po zmianie kolejności i rozmiarów partii model może
zwrócić inny tekst. Oszczędności czasu i kosztu uczenia nie da się ustalić wyłącznie
z tych liczb. W E07 każdy nauczyciel faktycznie dostał wszystkie cztery próby.

**Kontrola.** [Program zliczający](zmiana_nauczyciela.py) czyta tylko zbiory
`wyniki/E07/base21` do `base30` i `mentor21` do `mentor30` na R620. Dwa sposoby
zliczenia dały identyczne liczby zaliczeń, prób i tokenów dla wszystkich 30 sekwencji
o długości od 1 do 4. W szczególności sprawdziłem bezpośrednio wszystkie cztery wybory
ostatniego ziarna po trzech niepowodzeniach i dwanaście par w dwóch próbach.
Wyniki po liniach i kolejnościach są w `runs/e07/teacher-switch.json` poza Git.
