# RP11. Najbardziej przewidywalny kod nie dał lepszych uczniów niż losowanie

**Nie ma praktycznej podstawy, by dodawać osobny etap wybierania kodu według
przewidywalności przez model bazowy.** W zestawieniu z losowym poprawnym rozwiązaniem
dostaliśmy −0,23 p.p. W zestawieniu z najmniej przewidywalnym +0,55 p.p. Oba przedziały
po dziesięciu liniach mieszczą się między −3 a +3 p.p. Zgodnie z [kartą](karta.md)
**efekt co najmniej 3 punktów wykluczony w tym układzie**. Mniejsze różnice nadal są
możliwe.

To wynik o jednej konkretnej regule wyboru materiału z odpowiedzi tego samego nauczyciela.
Pokrewieństwo stylu zaobserwowane w [RP10](../RP10-niezalezne-linie/wyniki.md) jest
odrębnym zjawiskiem. Tutaj pytaliśmy o przydatność kodu, który wyjściowy uczeń z góry
umiał lepiej przewidywać. Nie sprawdziliśmy wszystkich możliwych cech dobrego nauczyciela.

## Reguły i wyniki

G1 w każdej linii próbował rozwiązać zadanie z puli B cztery razy. Korzystamy z zapisanych
prób z RP10, bez dodatkowego losowania przez model. Pośród zadań, dla których co najmniej
dwa różne programy przeszły 12 ukrytych testów, wybieramy jeden kod. N bierze kod
najbardziej przewidywalny dla M0, O najmniej przewidywalny, L losową przyjętą próbę.
Trzy grupy startują od M0, dostają dokładnie te same zadania i taki sam budżet tokenów.

| Uczeń | Całość | Znane | Nowe | Zaliczenia na 16 200 |
|---|---:|---:|---:|---:|
| N | 79,46% | 88,60% | 61,19% | 12 873 |
| O | 78,91% | 87,56% | 61,61% | 12 784 |
| L | 79,70% | 88,68% | 61,74% | 12 911 |

M0 z RP10 zdobył 60,37%, U1 na pierwszym przyjętym rozwiązaniu wszystkich dostępnych
zadań 79,96%, a W na wzorcach 79,98%. U1 i W mają większe zbiory. Bliskość ich średnich
z uczniami N, O lub L nie jest kontrolowanym porównaniem metod wyboru.

| Różnica | Średnia | Odch. | Przedział t 95% | Werdykt |
|---|---:|---:|---:|---|
| N − O, całość, główne | +0,55 | 2,82 | −1,46 do +2,56 | Efekt co najmniej 3 punktów wykluczony w tym układzie. |
| N − O, nowe | −0,43 | 4,26 | −3,48 do +2,62 | Nie rozstrzygnięto. |
| N − O, znane | +1,04 | 3,53 | −1,49 do +3,56 | Nie rozstrzygnięto. |
| N − L, całość | −0,23 | 2,27 | −1,86 do +1,39 | Efekt co najmniej 3 punktów wykluczony w tym układzie. |

Różnice i odchylenia w p.p. Dolne trzy porównania są drugorzędne. L wygrywa z N w sześciu
liniach, O w trzech. Nie wybieramy zwycięzcy na podstawie najwyższej średniej. Dodatkowe
porównanie na zarezerwowanych szablonach nie potwierdziło przewidywania o szczególnej
korzyści z N. Jednostką jest jedna z dziesięciu linii, nie pojedyncza odpowiedź.

## Co rzeczywiście zmienił dobór materiału

Średni ujemny logarytm prawdopodobieństwa (NLL) mówi, jak trudne było odgadnięcie
kolejnych tokenów odpowiedzi przy znanym prawdziwym początku. Mniej oznacza większą
przewidywalność. Do obliczenia użyto M0 bez adaptera, tego samego polecenia i formatu
co przy nauce, łącznie ze znacznikiem końca. Średnie przed powtórzeniami liczymy po
wybranych odpowiedziach. Ostatnie kolumny podają średnie straty po 30 treningach.

| Wariant | NLL przed nauką | NLL po uwzględnieniu powtórzeń danych | Śr. długość | Tokeny odpowiedzi w zbiorze | Strata w kroku 120 | Śr. z końcowych 12 kroków |
|---|---:|---:|---:|---:|---:|---:|
| N | 0,07471 | 0,07543 | 71,87 | 256 777 | 0,03466 | 0,03399 |
| O | 0,13534 | 0,13423 | 68,59 | 245 060 | 0,08329 | 0,08745 |
| L | 0,10034 | 0,10044 | 70,01 | 250 157 | 0,05769 | 0,06089 |

Kod N był przeciętnie o 3,28 tokenu dłuższy niż O. Wyjściowa korelacja Pearsona między
NLL a długością wynosiła −0,193 wśród 10 966 różnych par zadanie–kod i −0,152 wśród
12 785 przyjętych prób w tej grupie. Średnie NLL to odpowiednio 0,10313 i 0,09785.
Kontrola tokenów nie wymazała różnicy w przewidywalności. Mniejsza strata treningowa
nie przełożyła się jednak na większą skuteczność.

L losuje jednostajnie wśród przyjętych prób, więc powtórzony kod ma większą szansę
wylosowania. N i L wybrały identyczny kod w 1381 z 3573 przypadków (38,65%).
Nie było zadania, dla którego minimum NLL równało się maksimum. Zasada dla remisów
to wcześniejsza próba. Zliczenie 3573 obejmuje zadania w poszczególnych liniach,
bez założenia ich rozłączności między liniami.

## Wszystkie linie i budżety

Poniżej liczba kwalifikujących się zadań, liczba zgodnych wyborów N i L, rzeczywiste
liczby tokenów na jeden trening, wyniki średnie z trzech treningów i różnice w p.p.
Każdy trening obejmował 960 prezentacji pełnych przykładów. W każdej linii liczba tokenów
obu części zgadza się dla wszystkich dziewięciu treningów.

| Linia | Zadania | N = L | Wejście | Odpowiedź | N | O | L | N − O | N − L |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 11 | 364 | 156 | 119433 | 66368 | 73,83% | 78,46% | 77,16% | −4,63 | −3,33 |
| 12 | 347 | 136 | 119541 | 66523 | 79,14% | 77,28% | 76,91% | +1,85 | +2,22 |
| 13 | 340 | 121 | 118416 | 65611 | 78,64% | 78,21% | 80,31% | +0,43 | −1,67 |
| 14 | 353 | 133 | 119695 | 65634 | 82,78% | 78,77% | 79,94% | +4,01 | +2,84 |
| 15 | 370 | 126 | 119728 | 67661 | 80,31% | 80,06% | 82,35% | +0,25 | −2,04 |
| 16 | 368 | 148 | 118210 | 66030 | 80,49% | 77,59% | 81,17% | +2,90 | −0,68 |
| 17 | 362 | 158 | 117961 | 66614 | 82,04% | 81,60% | 81,17% | +0,43 | +0,86 |
| 18 | 371 | 133 | 118874 | 72374 | 78,64% | 81,11% | 79,75% | −2,47 | −1,11 |
| 19 | 333 | 121 | 119377 | 66379 | 76,60% | 72,53% | 73,77% | +4,07 | +2,84 |
| 20 | 365 | 149 | 118964 | 69910 | 82,16% | 83,52% | 84,44% | −1,36 | −2,28 |

Na każdym zbiorze uczono od nowa i używano tego samego ziarna w porównywanej trójce.
Każda trójka miała identyczne początkowe wagi LoRA. Wyrównanie tokenów
wymieniło średnio 1,35% prezentacji dla N, 1,38% dla O i 0,42% dla L. Każdy przykład
występował od jednego do czterech razy. To zmienia częstość przykładów. Żaden nie był
skracany ani pomijany. Na trzech listach różnych przykładów zapisano po 442 966 tokenów
polecenia. W trakcie nauki, licząc powtórzenia, średnio na trening każdego wariantu
przypadło 119 019,9 tokenu wejścia i 67 310,4 tokenu odpowiedzi.

## Kontrole i granice wyniku

- Sędzia jest ten sam co w RP10. Nie używa kryterium przewidywalności. Źródłowe próby
  z RP10 wykorzystano po zapisie werdyktów tamtego badania. Treningi nie miały
  wspólnych zadań z testem, ponownie sprawdzono 540 skrótów i dziewięć zarezerwowanych
  szablonów. Wszystkie 48 600 poleceń testowych odpowiadało wejściom M0.
- Niezależnie odtworzono wybory z zapisanych prób, krotności prezentacji i przesunięcia
  tokenów. Przeliczenie z surowego CSV dało różnice +89 zaliczeń N wobec O oraz −38
  wobec L. Przedziały t policzone drugą drogą zgadzają się do dwóch miejsc.
- Wtórna kontrola po wyniku. 131 odpowiedzi przekroczyło limit programu, po 33, 68 i 30
  w N, O, L. Wszystkie w głównym wyniku pozostają porażkami. Nawet gdyby dowolny podzbiór
  tych porażek uznać za sukces, skrajne możliwe końce przedziałów t to −1,84 i +2,88
  dla N − O oraz −1,94 i +1,71 dla N − L. Wniosek o progu 3 punktów pozostaje. To
  granice wrażliwości, nie nowe przedziały ufności. `timeout_bounds.py` rozważa dla
  każdej linii oba końce zakresu zmian. Górna granica t jest wypukła, dolna wklęsła,
  dlatego wystarczy sprawdzić wierzchołki. Nie było awarii procesu w tym teście.
- Test obejmuje jeden model, rodzaj zadań i sposób kodowania. Nie izoluje innych
  czynników stylu ani podobieństwa do nauczyciela. Łatwiejsze zadania mogą częściej
  mieć dwie różne poprawne próby. Przedziały dotyczą tych linii i tego testu.
  Warunek trzech punktów nie oznacza wykluczenia małego efektu.

## Czas i dowody

Zapisano kartę i skrypty przed startem w `155fec9`, liczbę dziesięciu linii
w `f31101a`. Pomiar NLL z uruchomieniem modelu ok. 67 s. 90 pętli treningowych łącznie
1203,91 s. Generowanie po wczytaniu 1941,92 s i 3 590 287 tokenów, 5 dojść do limitu.
Weryfikacja z przekazaniem i zapisem przez sędziego 608,52 s. Część operacji biegła
równolegle. Sterownik od 06:46:00 do 07:51:23 czasu polskiego, około 65 minut, z transferem
wag, co przy 0,69 USD/h odpowiada ok. 0,75 USD za tę część sesji samego GPU.

Na R620 zbiory w `/mnt/ssd/zakwas/dane/rp11`, odpowiedzi, decyzje i sumy w
`/mnt/ssd/zakwas/wyniki/RP11`. SHA-256 `werdykty.csv`
`f3a7c83c22fdfac237ea61bb4a837debeabe2d918c3b6869424b7215255f6b34`.
Zweryfikowano 41 plików danych i 133 pliki wyników. Na kontrolerze `runs/rp11` zawiera
archiwa wszystkich adapterów i logi sterownika. Do weryfikacji z repozytorium
`python analysis.py KATALOG 20`, następnie `python audit.py KATALOG 20` z katalogu
skryptów, gdzie KATALOG to pełna ścieżka do `runs/rp11` obok `runs/rp10`.
[Zlecenie i dziennik](../../zlecenia/2026-12-17-codex-wybor-rozwiazan.md).
