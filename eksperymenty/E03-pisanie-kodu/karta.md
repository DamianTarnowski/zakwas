# E03 — pisanie kodu z ukrytymi testami: czy runda samouczenia pomaga, gdy weryfikator tylko sprawdza

Karta z 16.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

Eksperyment zaprojektował Claude (model z chmury), a mały model jest obiektem badania. W nazewnictwie
konstytucji (punkty 2.4 i 9.9) to automatyzacja badań. Opisy zadań, rozwiązania wzorcowe i wejścia do
testów też napisał Claude (przez generator), a nie mały model.

## Skąd ten eksperyment

Trzy dotychczasowe próby (E00b, E00c, E02) były na zadaniach „co wypisze program”. Wynik za każdym
razem ten sam: runda samouczenia nie poprawia modelu 1.5B, a w E02 nawet bezbłędne ślady z kompilatora
dały tylko +6,1 punktu. Dwie rzeczy w tamtym środowisku działały przeciw samouczeniu:

1. Model nie umie liczyć w pamięci, a tego z kilkuset przykładów się nie nauczy. Jego poprawne próby
   to przypadki, w których rachunek akurat wyszedł.
2. W E02 weryfikator znał całą odpowiedź (ślad), więc samouczenie nie mogło dać więcej niż zwykła
   nauka z odpowiedzi wzorcowych.

Tutaj zmieniamy środowisko na to z punktu 6.2 konstytucji: **model pisze metodę w C#, a program
sprawdza ją na ukrytych testach.** Weryfikator mówi tylko „przeszło” albo „nie przeszło”, poprawnych
rozwiązań jest wiele, a pisanie krótkich metod to zadanie, do którego ten model (Qwen2.5-Coder) był
szkolony. Jeśli samouczenie ma gdzieś w tym budżecie zadziałać, to tutaj.

Konstytucja przewidywała to środowisko po E1. E1 się nie odbył, bo w poprzednim środowisku nie było
przyrostu po pierwszej rundzie. 16.12.2026 Damian polecił wziąć następny pomysł z listy i wybór
zostawił prowadzącemu. Ta karta jest kalibracją nowego środowiska (odpowiednik E00b), a nie E1:
sprawdza, czy pierwsza runda w ogóle coś daje.

## Zadania

Generator `zakwas/zadania_kod.py`. Zadanie to opis po angielsku i sygnatura, na przykład:

```
public static int Solve(int[] a)
Return the number of elements of a that are divisible by 3 and strictly greater than every element
that comes before them in a. The first element of a counts if it is divisible by 3.
```

- Trzy rodziny: tablice (`int[] a`), liczby (`int n`), napisy (`string s`). Trzy poziomy: 1 to jeden
  warunek i jedno przejście, 2 to złożenie dwóch rzeczy, 3 wymaga stanu albo zagnieżdżenia.
- 36 szablonów: w każdej z 9 komórek (rodzina, poziom) trzy znane i jeden zarezerwowany dla testu.
  Szablon składa się z wymiennych warunków („even”, „between 2 and 9 inclusive”, „a vowel”), więc daje
  wiele różnych zadań. Zadania z szablonów znanych w teście różnią się od zadań pul parametrami;
  szablony zarezerwowane nigdy nie trafiają do pul.
- Każde zadanie ma rozwiązanie wzorcowe i 12 wejść testowych (w tym brzegowe: pusta tablica, zero,
  pusty napis, liczby ujemne). Oczekiwane wyniki liczy sędzia, uruchamiając rozwiązanie wzorcowe.
  Zadanie odpada, gdy wzorzec rzuca wyjątek albo daje mniej niż 3 różne wyniki (wtedy przeszłaby
  odpowiedź zwracająca stałą). Dlatego generujemy dwa razy więcej zadań, niż potrzeba, i z każdej
  komórki bierzemy N dobrych, na zmianę z każdego jej szablonu. Przygotowanie zadań sprawdza, że
  każdy szablon ma w każdym zestawie co najmniej połowę równego udziału.
- Model nie widzi ani wejść, ani wyników, ani przykładów. Polecenie (pełny tekst w `zakwas/model.py`,
  tryb „kod”) prosi o samą metodę w jednym bloku kodu.

## Sędzia i piaskownica

`zakwas/sprawdz.py` na R620, razem ze sprawdzaczem w C# (`zakwas/sprawdzacz`, Roslyn).

- Z odpowiedzi bierzemy pierwszy blok kodu (albo cały tekst, gdy bloku nie ma). Dyrektywy `using`
  przenosimy na górę; jeśli odpowiedź nie jest kompletnym typem, jej treść trafia do klasy.
- Odpowiedź jest **dobra**, gdy się kompiluje, zawiera dokładnie jedną statyczną metodę `Solve`
  o zadanej sygnaturze i na wszystkich 12 wejściach daje wynik równy oczekiwanemu. Pozostałe
  kategorie: `kompilacja`, `sygnatura`, `niedozwolone`, `wyjatek`, `zly-wynik`, `czas`, `awaria`.
- Kod modelu działa w piaskownicy `bwrap`: bez sieci, bez katalogów domowych i dysków z danymi,
  system plików tylko do odczytu, osobna przestrzeń procesów, sterta do 512 MB. Limit 10 sekund
  na odpowiedź; po przekroczeniu albo po śmierci procesu jedna powtórka na świeżym procesie.
- Druga warstwa: lista dozwolonych typów (liczby, napisy, kolekcje, LINQ, `Math`, `StringBuilder`).
  Odwołanie do czegokolwiek spoza listy (pliki, sieć, procesy, wątki, refleksja, `dynamic`,
  `unsafe`) daje kategorię `niedozwolone` i liczy się jako błąd. Podajemy, ile takich odpowiedzi było.
- Sędzia przeszedł przed startem test na 26 ręcznie napisanych odpowiedziach: poprawnych w różnych
  postaciach, błędnych, uciętych i wrogich (pętla bez końca, przepełnienie stosu, zjadanie pamięci,
  czytanie pliku, sieć, proces, czytanie wejścia sprawdzacza). Każda trafiła do właściwej kategorii.

## Warianty

Model: `mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit` (ten sam co w E00b–E02). Wszyscy uczniowie
startują od modelu wyjściowego M0 i dostają tyle samo kroków treningu.

| Wariant | Dane treningowe |
|---|---|
| M0 | brak; model wyjściowy |
| SW — samouczenie z weryfikatorem | 4 próby M0 na każdym zadaniu puli; pierwsza próba, która przeszła ukryte testy (jedno zadanie to jeden przykład) |
| BW — samouczenie bez weryfikatora | tyle samo zadań co w SW, wylosowanych z całej puli; odpowiedzią jest próba numer 0, bez sprawdzania |
| UG — górna granica | rozwiązania wzorcowe wszystkich zadań puli (450 przykładów) |

We wszystkich trzech wariantach odpowiedź w danych ma tę samą postać: sam kod w jednym bloku.
Z próby modelu zostaje to, co wycina sędzia (pierwszy blok kodu albo cały tekst); wyjaśnienia wokół
kodu odpadają.

Grupy kontrolne z konstytucji 3.4: model wyjściowy (M0), stały nauczyciel (w jednej rundzie
nauczycielem jest M0, czyli SW) i górna granica (UG). BW dodajemy, bo konstytucja 2.3 mówi, że wiedza
przychodzi z weryfikatora: jeśli BW dorówna SW, przyrost nie bierze się ze sprawdzania, tylko z samego
dostrojenia do postaci zadań. BW to te same próby co w SW (temperatura 0,8), tylko bez wyboru,
więc pytanie 2 porównuje „z wyborem przez weryfikator” z „bez wyboru”. Nie rozdziela tego, co daje
sama kompilacja, od tego, co dają ukryte testy.

## Liczby (plik `e03.env`)

- Test, zamrożony, ziarna generatora 9301 i 9302: 360 zadań na szablonach znanych (po 40 na komórkę)
  i 180 na zarezerwowanych (po 20 na komórkę), razem 540. Ocena zachłanna, limit 320 tokenów.
- Pula: 450 zadań na ziarno (po 50 na komórkę), ziarno generatora `5<S>01`. Pule są rozłączne z testem
  i ze sobą. Kontrola przecieku przy składaniu danych na R620 i jeszcze raz na Macu przed każdym treningiem.
- Próby nauczyciela: 4 na zadanie, temperatura 0,8, ziarno losowania `<S>1`.
- Trening: 120 kroków, wsad 8, LoRA rangi 8 na wszystkich warstwach, tempo uczenia 1e-4, ziarno `<S>`
  (jak w E02).
- Ziarna: 1, 2, 3.

## Budżet

- Mac mini ze zdjętą gemmą: **do 5 godzin łącznie**. Szacunek: próba dymna 5 minut, M0 na teście
  i próby na trzech pulach 35 minut, ziarno 60–70 minut (trzy treningi po 15–18 minut, trzy oceny
  po 4 minuty), ziarno z samym UG około 20 minut.
- Jeśli próba dymna pokaże, że jeden trening potrwa ponad 30 minut, wszystkie treningi mają 80 kroków
  zamiast 120 (plik-znacznik `dane/e03/krotszy-trening` na Macu, założony przed pierwszym treningiem;
  zapis w odstępstwach).
- R620: przygotowanie zadań i ocena, minuty. Dysk na Macu: do 0,5 GB. Chmura: 0 zł.
- Dane między Makiem a R620 przenosi laptop, więc przebieg ma trzy etapy na Macu: próby, ziarno 1,
  ziarna 2 i 3.

## Kolejność i reguły ustalone z góry

1. Przygotowanie zadań na R620 (raz). Próba dymna na osobnym zestawie 90 zadań (nie test): tor,
   tempo, długości odpowiedzi wzorcowych w tokenach.
2. M0 na teście i próby M0 na pulach wszystkich trzech ziaren (jeden etap na Macu; jeśli zadziała
   reguła z punktu 3 albo 5, próby dla dalszych ziaren zostaną niewykorzystane).
3. **Pasmo.** Jeśli M0 ma na całym teście mniej niż 15% albo więcej niż 80%, kończymy bez treningów:
   zadania w tej postaci są za trudne albo za łatwe, żeby zmierzyć przyrost. Poprawka generatora
   wymaga nowej karty i nowego testu.
4. SW i BW trenujemy tylko wtedy, gdy SW ma co najmniej 90 przykładów (przy 120 krokach to niecałe
   11 przejść przez dane; mniejszy zbiór byłby głównie wkuwany).
5. Ziarno 1 w całości. **Reguła stopu:** jeśli SW w ziarnie 1 nie jest lepszy od M0 (różnica ≤ 0)
   albo nie było go z czego trenować (punkt 4), SW i BW w dalszych ziarnach nie trenujemy. Warunek
   „różnica dodatnia w każdym ziarnie” jest wtedy niespełnialny, więc odpowiedź na pytanie 1 brzmi
   „brak efektu”. W ziarnach 2 i 3 trenujemy wtedy samego UG, żeby pytanie 3 (kontrola środowiska)
   miało komplet trzech ziaren; liczby SW i BW z ziarna 1 podajemy opisowo.
6. W przeciwnym razie ziarna 2 i 3 w całości.

## Kryterium

Miara główna: odsetek zadań całego testu (540), w których zachłanna odpowiedź przechodzi wszystkie
ukryte testy. Zestawienie i rozstrzygnięcia liczy `analiza.py` na R620. Przedział ufności: bootstrap
po zadaniach testu (10 000 losowań, warstwowo po części znanej i nowej, stałe ziarno) dla różnicy
uśrednionej po ziarnach (`zakwas/porownanie.py`, ten sam rachunek co w E02).

Wspólne warunki każdego pytania: różnica dodatnia w każdym z trzech ziaren, średnia co najmniej równa
progowi, średnia większa od odchylenia standardowego różnic między ziarnami i 95% przedział, który
nie obejmuje zera. Bez kompletu trzech ziaren zestawienie niczego nie rozstrzyga (poza regułą stopu).

O **przeniesieniu na nowe szablony** mówimy tylko wtedy, gdy na 180 zadaniach z szablonów
zarezerwowanych średnia różnica wynosi co najmniej 3 punkty, a jej przedział nie obejmuje zera.

**Pytanie 1 — czy runda samouczenia z weryfikatorem poprawia model (SW wobec M0).** Próg: 5 punktów
procentowych. To jest pytanie główne karty. Dodatkowy warunek: średnia różnica na szablonach
zarezerwowanych nie może być ujemna (przyrost na szablonach znanych nie może być okupiony
pogorszeniem na nowych).

**Pytanie 2 — czy przyrost bierze się z weryfikatora (SW wobec BW).** Próg: 3 punkty. Rozstrzygamy
tylko przy efekcie w pytaniu 1; inaczej podajemy różnicę opisowo.

**Pytanie 3 — czy model uczy się z rozwiązań wzorcowych (UG wobec M0).** Próg: 5 punktów. To kontrola
środowiska: jeśli UG nie daje przyrostu, brak efektu w pytaniu 1 nic nie mówi o samouczeniu.

Opisowo, bez rozstrzygania (zapowiedziane tutaj, żeby nie były dopisywane po fakcie): trafność
pojedynczej próby M0 na puli i odsetek zadań rozwiązanych choć raz w 4 próbach, odległość SW od UG,
wyniki po poziomach, rodzinach i szablonach, rozkład kategorii błędów, liczba odpowiedzi
`niedozwolone`, `czas` i `awaria`.

Czego wynik będzie dotyczył: jednego modelu, tych trzech rodzin zadań i tego budżetu.

## Co z wyniku wynika

- Efekt w pytaniu 1: po raz pierwszy mamy środowisko, w którym pierwsza generacja jest lepsza od
  modelu wyjściowego. Następna karta może wtedy zadać pytanie główne projektu (czy uczeń jest lepszym
  nauczycielem niż M0), najlepiej razem z porównaniem budżetów z pomysłu P5.
- Brak efektu w pytaniu 1 przy efekcie w pytaniu 3: model uczy się tych zadań z cudzych rozwiązań,
  ale nie z własnych sprawdzonych. Wtedy opis (pytanie 2, kategorie błędów) mówi, gdzie szukać.
- Brak efektu w obu: w tym budżecie model nie uczy się tych zadań wcale i samouczenie nie ma tu
  czego wzmacniać.

## Czego E03 nie rozstrzyga

- Pytania głównego projektu. To dopiero pierwsza runda.
- Czy przyrost utrzyma się w drugiej rundzie i czy opłaca się wobec jednej większej rundy (P5).
- Czy SW różni się od UG jakością danych, czy liczbą: UG ma 450 przykładów, a SW tyle, ile M0
  rozwiązał. Wszyscy mają tyle samo kroków, więc mniejsze zbiory są powtarzane częściej.

## Znane słabości

- Zadania z szablonów znanych w teście są bliskie zadaniom pul (ten sam szablon, inne parametry).
  Przyrost na nich to dostrojenie do rozkładu zadań. Dlatego osobno liczymy szablony zarezerwowane.
- 12 wejść nie dowodzi poprawności: błędna metoda może przejść testy i trafić do danych SW.
  Nie mierzymy, jak często.
- BW różni się od SW nie tylko brakiem sprawdzania, ale i składem: SW zawiera wyłącznie zadania,
  które M0 rozwiązał, czyli częściej łatwe. Pytanie 2 miesza więc sprawdzanie ze składem danych;
  tak właśnie wygląda samouczenie, gdy weryfikatora nie ma.
- Wszyscy uczniowie mają 120 kroków, więc mniejszy zbiór jest powtarzany częściej: UG przechodzi
  przez dane około 2 razy, SW i BW tyle razy, ile wynika z liczby przykładów (przy 90 przykładach
  prawie 11). Słaby wynik małego SW może więc oznaczać przeuczenie, a nie złe dane. Liczbę przejść
  podajemy w wyniku.
- Próba dymna mierzy tempo treningu na rozwiązaniach wzorcowych. Odpowiedzi modelu bywają dłuższe,
  więc treningi SW i BW mogą trwać dłużej, niż wynika z tej próby.
- Opisy i wzorce pisał jeden autor. Jeśli opis rozmija się ze wzorcem, zadanie jest nierozwiązywalne
  dla M0, SW i BW, a UG uczy się „naszego” odczytania. Próbkę par opis–wzorzec z każdego szablonu
  dostał do przejrzenia recenzent.
- Lista dozwolonych typów może odrzucić poprawną odpowiedź, która sięga po typ spoza listy.
  Dotyczy to wszystkich wariantów tak samo; liczbę takich odpowiedzi podajemy.
- Limit czasu zależy od obciążenia R620, więc pojedyncze werdykty `czas` mogą nie być powtarzalne.
- Przed startem ścieżki kodu sędziego, składania danych i analizy były sprawdzane na odpowiedziach
  napisanych ręcznie i na sztucznych tabelach ocen. To testy programu; żaden wniosek z nich nie pochodzi.
- M0 oceniamy raz (ocena zachłanna jest deterministyczna). Uczniowie różnią się między ziarnami
  pulą, próbami nauczyciela i początkowymi wagami adaptera.
- Model ma wagi w 4 bitach, trening to LoRA przez 120 kroków. O pełnej precyzji i dłuższym treningu
  wynik nic nie mówi.

## Wynik

(dopisujemy po przebiegach)
