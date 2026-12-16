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

Dopisane 16.12.2026; tego samego dnia poprawione po opinii Codexa
(`recenzje/2026-12-16-codex-wynik-e03.md`): opis wariantu BW, zastrzeżenie o jednym szablonie przy UG
i skrypt `opis.py`. Liczby i rozstrzygnięcia bez zmian. Kod przebiegu: commit `e6456f8` (tor i analiza)
oraz `f962242` (ponawianie etapu na Macu). Surowe odpowiedzi, dane treningowe, oceny i logi: R620 `/mnt/ssd/zakwas/wyniki/E03`,
adaptery: Mac `~/zakwas/adaptery/e03-z{1,2,3}`, sumy kontrolne w `sumy.txt`. Zestawienie liczy
`analiza.py` (`wyniki/E03/zestawienie.json`).

### Rozstrzygnięcie

**Pytanie 1: efekt, z przeniesieniem na nowe szablony.** Uczeń po jednej rundzie samouczenia
z weryfikatorem rozwiązuje średnio 79,0% testu wobec 63,1% modelu wyjściowego: +15,9 punktu przy progu 5.
Na szablonach zarezerwowanych dla testu +11,3 punktu, przedział bez zera. To pierwszy dodatni wynik
samouczenia w projekcie.

**Pytanie 2: efekt.** Uczeń bez weryfikatora (tyle samo zadań, wylosowanych z całej puli, z próbą numer 0
bez sprawdzania) ma średnio 59,5%: o 19,4 punktu mniej niż uczeń z weryfikatorem i o 3,6 punktu mniej niż
model wyjściowy. Przyrost nie bierze się więc z samego dostrojenia do postaci zadań, tylko z wyboru przez
weryfikator. Ten wybór to dwie rzeczy naraz: same poprawne odpowiedzi i same zadania, które model umiał
rozwiązać (znana słabość z karty); E03 ich nie rozdziela.

**Pytanie 3: efekt, bez potwierdzonego przeniesienia.** Uczeń na rozwiązaniach wzorcowych ma średnio
81,5% (+18,3 punktu), ale cały przyrost jest na szablonach znanych. Na zarezerwowanych wypada średnio
o 3,3 punktu gorzej niż model wyjściowy (przedział obejmuje zero), a znak tej różnicy zależy od jednego
szablonu (niżej).

Model wyjściowy mieści się w pasmie z karty (63,1%). Reguła stopu po ziarnie 1 nie zadziałała. Wszystkie
ziarna miały ponad 90 przykładów SW.

| Wariant | Test (540) | Znane (360) | Nowe (180) | Poziom 1 | Poziom 2 | Poziom 3 | Nie kompiluje się |
|---|---:|---:|---:|---:|---:|---:|---:|
| M0 | 63,1% | 67,8% | 53,9% | 68,3% | 67,8% | 53,3% | 21 |
| SW, ziarno 1 | 79,3% | 87,2% | 63,3% | 78,9% | 86,1% | 72,8% | 1 |
| SW, ziarno 2 | 79,1% | 88,1% | 61,1% | 77,8% | 82,8% | 76,7% | 3 |
| SW, ziarno 3 | 78,7% | 82,5% | 71,1% | 82,8% | 90,6% | 62,8% | 8 |
| BW, ziarno 1 | 65,9% | 70,6% | 56,7% | 70,6% | 61,7% | 65,6% | 25 |
| BW, ziarno 2 | 53,1% | 56,4% | 46,7% | 61,7% | 49,4% | 48,3% | 55 |
| BW, ziarno 3 | 59,6% | 63,1% | 52,8% | 65,0% | 65,0% | 48,9% | 34 |
| UG, ziarno 1 | 79,8% | 98,3% | 42,8% | 82,8% | 71,1% | 85,6% | 23 |
| UG, ziarno 2 | 81,9% | 97,5% | 50,6% | 86,1% | 81,1% | 78,3% | 7 |
| UG, ziarno 3 | 82,8% | 95,0% | 58,3% | 84,4% | 81,7% | 82,2% | 19 |

| Pytanie | Różnice po ziarnach | Średnia | Próg | Odchylenie między ziarnami | 95% przedział | Nowe szablony |
|---|---|---:|---:|---:|---|---|
| 1: SW − M0 | +16,1 / +15,9 / +15,6 | +15,9 | 5 | 0,3 | [+12,5; +19,3] | +11,3, przedział [+5,9; +16,9] |
| 2: SW − BW | +13,3 / +25,9 / +19,1 | +19,4 | 3 | 6,3 | [+16,8; +22,2] | +13,1, przedział [+8,3; +18,0] |
| 3: UG − M0 | +16,7 / +18,7 / +19,6 | +18,3 | 5 | 1,5 | [+13,8; +22,9] | −3,3, przedział [−13,1; +6,5] |
| opisowo: UG − SW | +0,6 / +2,8 / +4,1 | +2,5 | brak | 1,8 | [−0,8; +5,8] | −14,6, przedział [−22,8; −6,5] |

Dane i treningi (tempo uczenia 1e-5, 120 kroków, wsad 8):

| Ziarno | Pojedyncza próba M0 na puli | Zadania rozwiązane choć raz w 4 próbach | Przykłady SW i BW | Poprawne wśród przykładów BW | Tokeny treningu SW / BW / UG (tys.) | Przejścia przez dane SW i BW / UG |
|---|---:|---:|---:|---:|---|---|
| 1 | 54,6% | 78,7% | 354 | 200 | 184 / 185 / 192 | 2,71 / 2,13 |
| 2 | 55,1% | 80,4% | 362 | 194 | 184 / 187 / 192 | 2,65 / 2,13 |
| 3 | 53,9% | 79,3% | 357 | 186 | 186 / 186 / 193 | 2,69 / 2,13 |

Strata na końcu treningu: SW 0,07, BW 0,08–0,09, UG 0,00. Każdy trening trwał 16–17 minut. Budżety
tokenów różnią się o najwyżej 5% (SW wobec UG), więc porównania są blisko równego budżetu z konstytucji.
Odpowiedzi `niedozwolone` nie było w żadnym wariancie; `czas` i `awaria` to 0–10 odpowiedzi na wariant.

### Co z tego widać

Liczby po szablonach, po zadaniach i przykłady błędów w tej części są opisem: trzy ziarna i 13–20 zadań
na szablon. Liczy je `analiza.py` i napisany po przebiegach `opis.py`; rodzaje błędów kompilacji są
z jednorazowego przeglądu ocen. Niczego nie rozstrzygają.

- **Zysk SW jest największy tam, gdzie M0 trafiał rzadko, ale nie nigdy.** `liczby-2-budowa` 7% → średnio
  81%, `liczby-3-ciag` 7% → 88%, `napisy-2-przesun` 31% → 92%, `napisy-2-pary` 50% → 88%. W puli M0
  rozwiązywał te zadania w jednej z kilku prób (np. `napisy-2-przesun` 7–8 zadań z 17), a weryfikator
  wybierał właśnie te próby.
- **Czego M0 nie rozwiąże w czterech próbach, tego SW się nie nauczy.** `tablice-3-rekordy`: 0, 2 i 2
  przykłady SW na 17 zadań puli i wynik na teście 0, 1 i 1 z 13 (UG: 13 z 13). Samouczenie wzmacnia to,
  co model już czasem umie; nowej umiejętności nie daje.
- **SW potrafi też zepsuć.** `liczby-3-pary-cyfr`: M0 11 z 13, SW 11, 9 i 2. Względem M0 SW naprawia
  102–111 zadań testu i psuje 15–27 (ziarno 1: 102 i 15, ziarno 2: 111 i 25, ziarno 3: 111 i 27).
- **Na nowych szablonach SW zyskuje w większości, ale nie wszędzie.** Na plus średnio: `napisy-1-co-k`
  20% → 45%, `liczby-2-nastepna` 45% → 67%, `tablice-2-rozstep` 55% → 73%, `liczby-1-dzielniki` 60% → 78%.
  Na minus: `napisy-2-odwroc-slowa` 95% → 87%, `tablice-1-skrajny` 35% → 32%. Rozrzut między ziarnami na
  pojedynczym szablonie jest duży (np. `liczby-2-nastepna` 10, 11 i 19 zadań z 20).
- **Bez weryfikatora uczeń utrwala błędy nauczyciela.** W danych BW poprawnych jest 52–57% przykładów.
  BW ma 25, 55 i 34 odpowiedzi, które się nie kompilują (M0 21, SW 1, 3 i 8): te same rodzaje błędów,
  które M0 robi przy losowaniu z temperaturą 0,8 (np. `for (int x : a)`, pusty literał znakowy,
  `Aggregate` z argumentami w złej kolejności). W ziarnie 2 BW naprawia 30 zadań i psuje 84.
- **Uczeń na rozwiązaniach wzorcowych na nowych szablonach dużo naprawia i dużo psuje.** Na znanych ma
  95–98%, na zarezerwowanych 43–58% wobec 53,9% M0; względem M0 naprawia tam 40–49 zadań i psuje 41–60.
  Psuje głównie na trzech szablonach: `napisy-2-odwroc-slowa` 19 z 20 → 1 z 20 we wszystkich ziarnach
  (gubi „in reverse order”), `liczby-1-dzielniki` 12 → 4, 3 i 9 (pętla do pierwiastka liczy dzielniki
  podwójnie), `tablice-3-drugi` 9 → 10, 1 i 4. Zyskuje na `tablice-1-skrajny` (7 → 15, 20 i 14)
  i `napisy-1-co-k` (4 → 13, 13 i 10). Kontrola na szerszych wejściach (E03b) odbiera UG jeszcze 8–13
  zadań na ziarno, wszystkie na szablonach zarezerwowanych.
- **Ujemny znak UG − M0 na nowych szablonach wisi na jednym szablonie.** Po pominięciu
  `napisy-2-odwroc-slowa` różnica wynosi +7,5 punktu zamiast −3,3; po pominięciu innego pojedynczego
  szablonu od −9,6 do +0,4. Nie można więc powiedzieć, że UG ogólnie przenosi się gorzej niż M0; można,
  że jego wynik na nowych szablonach jest nierówny i zależy od szablonu.
- **SW jest na nowych szablonach lepszy od UG i ten wynik jest stabilniejszy.** Średnio +14,6 punktu,
  po pominięciu dowolnego jednego szablonu od +6,2 do +22,7 (na całym teście UG ma +2,5). Przyrost SW
  nad M0 na nowych szablonach po pominięciu jednego szablonu wynosi od +9,6 do +13,8. Dane SW to
  354–362 rozwiązania w stylu samego modelu, po jednym na zadanie; dane UG to 450 rozwiązań jednego
  autora. Nie rozdzielaliśmy, czy o różnicy decyduje styl, czy to, że SW nie ma przykładów z zadań,
  których M0 nie umie.
- **Przy ostrzejszym sędzim nic się nie zmienia** (E03b): SW − M0 +15,7 zamiast +15,9, SW − BW +19,0
  zamiast +19,4, UG − M0 +16,8 zamiast +18,3; znaki i rozstrzygnięcia te same.

### Odstępstwa od karty

1. **Tempo uczenia 1e-5 zamiast 1e-4.** Próba dymna pokazała, że przy 1e-4 uczeń psuje składnię. Przed
   pierwszym treningiem na zadaniach E03 powstała karta E03a z regułą wyboru ustaloną z góry; wybrała
   1e-5 (wartość domyślną mlx-lm). Wszystkie treningi E03 mają to tempo; `analiza.py` sprawdza, że jest
   równe we wszystkich wariantach.
2. Po zapisaniu karty zmieniły się skrypty: `e03-mac.sh` czyta tempo uczenia z pliku `dane/e03/tempo-uczenia`
   (po E03a), a `analiza.py` wypisuje tokeny i czasy treningów i sprawdza równość tempa. Kryteria
   i sędzia bez zmian.
3. Ziarna 2 i 3 były uruchamiane dwa razy. Pierwsze próby (start 3:50 i 3:56) przerwał błąd braku
   pamięci, bo inne narzędzie wysłało żądanie do Ollamy na Macu i gemma wczytała się w trakcie treningu;
   nic z nich nie weszło do wyniku. Od 4:09 etapy szły przez nowy `zakwas/z-ponawianiem.sh`. Ziarno 3
   zostało przerwane tak samo jeszcze raz o 5:58, już po wszystkich trzech treningach, w trakcie
   odpowiedzi SW na szablony zarezerwowane; ponowienie dokończyło same odpowiedzi na test. Żaden trening
   w wyniku nie był przerywany ani wznawiany.
4. Czas Maca ze zdjętą gemmą: około 3 godzin 40 minut (próba dymna 4 minuty, M0 i próby 32, ziarna 58,
   58 i 59, przerwane próby 8). W budżecie 5 godzin.
5. Kontrola przecieku porównuje skróty opisów. Po przebiegu próby wyszło (uwaga z opinii Codexa), że
   2, 3 i 1 zadanie testu ma rozwiązanie wzorcowe identyczne co do znaku z zadaniem z puli ziarna 1, 2
   i 3, przy innym opisie. To najwyżej 0,6% testu; wyniku nie poprawiałem.
6. W puli ziarna 2 szablon `napisy-3-czestosc` ma 9 zadań zamiast 16–17, w puli ziarna 3 ma 13
   (generator odrzuca zadania o zbyt mało zróżnicowanych wynikach). Komórka ma mimo to 50 zadań.
7. Rozkład po zadaniach (naprawione i zepsute), różnice po pominięciu jednego szablonu, rodzaje błędów
   kompilacji i kontrola na szerszych wejściach (E03b) nie były zapowiedziane w karcie.

### Co dalej

Karta wiązała efekt w pytaniu 1 z powrotem do pytania głównego projektu. Karta E04
(`eksperymenty/E04-uczen-nauczyciel-kod`) została zapisana i zrecenzowana przed końcem E03 i ruszyła
16.12.2026 po tym rozstrzygnięciu: uczeń SW z E03 jest w niej nauczycielem następnej generacji.

Czego ten wynik nie mówi: czy przyrost utrzyma się w drugiej rundzie, czy zachodzi dla innego modelu
i innych zadań oraz czy wyniki E00b i E02 (zadania „co wypisze program”, tempo 1e-4) zmieniłyby się
przy tempie 1e-5.
