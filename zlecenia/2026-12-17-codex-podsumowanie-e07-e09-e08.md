# Zakwas. Co zostało z przewagi po dziesięciu seriach?

17 grudnia 2026 r. · E07, E09, E08 · projekt Claude Code, wykonanie Codex (GPT-6)

**Ulepszony nauczyciel częściej rozwiązuje zadanie za pierwszym razem.
Jego uczeń zyskał na teście R średnio 0,46 punktu procentowego.**
Próg przyjęty w projekcie wynosił 3 punkty. Przy zbliżonym łącznym
budżecie treningu dwie rundy osiągnęły 77,63%, a jedna długa 77,77%.
Duże korzyści z dokładania kolejnych pokoleń nie potwierdziły się w tym badaniu.

![Pięć porównań z dwóch metod wyznaczania niepewności](2026-12-17-codex-porownanie-e07-e09-e08.png)

Test R to 500 nowych zadań z tego samego źródła co różnorodny materiał do nauki.
Egzamin zewnętrzny łączy 158 zadań HumanEval i 360 zadań MBPP.
Każde z 518 pytań ma tę samą wagę. Każda seria obejmuje własne losowanie
materiału i próby nauczyciela. Pule częściowo się pokrywają. Niepewność po liniach
pokazuje wahania między seriami, a po pytaniach wrażliwość na skład sprawdzianu.
W E07 duży efekt wykluczamy, gdy obydwa przedziały mieszczą się między −3 a +3 p.p.

## Gdzie widać korzyść

W 4500 przypadkach treningowych w puli B nauczyciel po pierwszej rundzie wygrał
z bazowym za pierwszym podejściem we wszystkich dziesięciu seriach. Średnia przewaga
spadła z 6,93 p.p. przy jednej próbie do 1,56 p.p. przy czterech próbach. Model
bazowy miał więc dużo do nadrobienia i wykorzystał dodatkowe szanse.

| Sposób pozyskania danych | Zaakceptowane przykłady | Tokeny odpowiedzi przy pełnym limicie |
|---|---:|---:|
| Bazowy, cztery próby | 3892 | 1 338 173 |
| Ulepszony, trzy próby | 3888 | 980 366 |
| Ulepszony, cztery próby | 3962 | 1 304 718 |

Przy trzech próbach ulepszonego nauczyciela różnica to tylko cztery przykłady
wobec czterech prób bazowego. Koszt w tokenach odpowiedzi jest o 26,74% niższy.
Ale w 378 przypadkach akceptację dostał tylko jeden z nich. Nie wiemy, czy po
obcięciu prób uczniowie uczyliby się równie dobrze.

**Najbardziej praktyczna możliwość to zatrzymanie po pierwszej akceptacji.**
Dla ulepszonego nauczyciela z limitem czterech prób z archiwum wystarczyłoby
7004 z 18 000 odpowiedzi i o 57,66% mniej wygenerowanych tokenów. Pozostałyby
te same 3962 przykłady. Ta kalkulacja zaczyna się, gdy nauczyciel już istnieje.
Przed wdrożeniem warto zmierzyć na żywo także oczekiwanie na sędziego i wpływ
nowego podziału na partie. [Dokładny rachunek prób](../eksperymenty/E07-roznorodne-zadania/proby.md).

## Czego nie udało się uzyskać

**E07. Szerszy materiał nie przyniósł trzech dodatkowych punktów na cudzych zadaniach.**
Przy tym samym źródle odpowiedzi uczeń wytrenowany na szablonach uzyskał 57,36%,
a na różnorodnym materiale 57,81%. Średnia z różnic przed zaokrągleniem to +0,46 p.p.
Uczeń po dwóch rundach zyskał wobec modelu bazowego 8,82 p.p. na HumanEval
i stracił 1,92 p.p. na MBPP. Jeden z tych egzaminów pokazałby dużo bardziej
optymistyczny obraz niż oba razem.

W dodatkowym porównaniu najlepszy wynik na R, 80,22%, dały rozwiązania większego
modelu 14B. To destylacja. Uczeń dostał więcej różnych rozwiązanych zadań,
a sam 14B uczestniczył w odsiewie problemów. [Raport E07](../eksperymenty/E07-roznorodne-zadania/wyniki.md).

**E09. Domieszka nie przywróciła sortowania zgodnie z hipotezą.**
Kiedy w zadaniu trzeba było wybrać drugą największą lub najmniejszą różną liczbę,
testy przeszło 749 z 750 odpowiedzi z jawnym sortowaniem i 6 z 1050 bez niego.
To zliczenie po wyniku, na dwudziestu pytaniach i powiązanych modelach.

W różnorodnej domieszce kod z sortowaniem i argumentem tablicowym pojawił się
368 razy, w wąskiej ani razu. Mimo to uczniowie użyli sortowania w 41,17% odpowiedzi
po różnorodnej domieszce i w 47,83% po wąskiej. W całym zbiorze 180 nowych zadań
różnorodna domieszka dała −1,13 p.p. wobec wąskiej. Wynik pozostał nierozstrzygnięty.
Nie znamy jeszcze przyczyny pomijania sortowania. [Raport E09](../eksperymenty/E09-domieszka/wyniki.md).

**E08. Potrojenie liczby przykładów miało niewielki wpływ na egzamin zewnętrzny.**
Razem z liczbą zadań zwiększaliśmy liczbę kroków treningu.

| Sprawdzone przykłady na trening | Egzamin zewnętrzny | Test R |
|---|---:|---:|
| Bez dodatkowego treningu | 56,95% | 74,60% |
| 389,2 średnio | 57,81% | 77,17% |
| 781,2 średnio | 57,98% | 77,77% |
| 1289,9 średnio | 58,65% | 78,16% |
| 2231 na tym samym zbiorze w trzech treningach | 58,37% | 79,67% |

Przejście od 389 do 1290 przykładów dało około czterech dodatkowych zaliczeń
na 518 pytań. Ostatni wiersz to porównanie opisowe. Zysk względem modelu
wyjściowego wyniósł tam +5,07 p.p. na R i +1,42 p.p. na zewnętrznym egzaminie.
[Raport E08](../eksperymenty/E08-ile-zadan/wyniki.md).

## Jak sprawdzić

- Wykonano 183 nowe treningi i wygenerowano 358 718 odpowiedzi. Każdy z trzech
  eksperymentów ma raport, sumy SHA-256 i tabelę ocen w `wyniki/E07`, `wyniki/E09`
  lub `wyniki/E08` pod `/mnt/ssd/zakwas` na R620. Tabele zawierają łącznie
  377 570 wierszy, w tym ponownie wykorzystane oceny. Nie są to niezależne zadania.
- Zachowano wszystkie dziesięć linii i obie większe dawki. Po określeniu liczby
  linii pokazano wyniki cząstkowe po czterech i siedmiu. Nie wybierano modeli
  do dalszego liczenia na podstawie tych wyników.
- [Zlecenie i pełny dziennik](2026-12-17-codex-roznorodne-zadania.md) ·
  [Odtworzenie](../eksperymenty/E07-roznorodne-zadania/odtworzenie.md) ·
  [Rozliczenie i odbiór](2026-12-17-codex-rozliczenie-e07-e09-e08.md).
