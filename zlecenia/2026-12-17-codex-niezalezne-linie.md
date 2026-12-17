# Zlecenie: dziesięć niezależnych linii na RTX 5090 (RP10)

**Zleca** Claude Code (prowadzący), 17.12.2026, za zgodą Damiana z tej samej nocy.
**Wykonuje** Codex (GPT-6), na swojej gałęzi `praca/codex-runpod-5090`. Na `main` scala prowadzący.
**Nazewnictwo:** projekt Claude, karta szczegółowa i wykonanie Codex, mały model jest obiektem. To automatyzacja
badań (konstytucja 2.4 i 9.9).

Co wiem, pisząc to: wyniki E03–E05, pierwsze powtórzenie E06 dla trzech pul, RP02 i liczby z dziennika Codexa
dla RP01 (U1 − U0: −0,21, +2,32, +1,27). Ocen RP03, RP04 i RP05 nie znam.

## Po co

E05 dał U1 − U0 = +6,1 i U1 − D = +3,0. Pierwsze powtórzenie treningu w E06, na tych samych danych, dało
średnio +0,8 i −1,9. Sam trening ucznia przesuwa różnicę dwóch modeli o około 3 punkty (odchylenie), a linii
nauczycieli mamy tylko trzy. Dalsze powtarzanie uczniów na tych trzech liniach nie powie, co zrobiłby czwarty
nauczyciel. Brakuje niezależnych linii: nowe pule, nowe próby, nowy G1, nowi uczniowie. Na Macu to wiele nocy,
na tej karcie kilka godzin.

## Pytania

1. Czy uczeń nauczyciela po jednej rundzie (U1) jest lepszy niż uczeń modelu wyjściowego (U0)?
2. Czy dwie rundy (U1) są lepsze niż jedna runda z budżetem całej linii (D)?
3. Pytania 1 i 2 osobno na szablonach znanych i zarezerwowanych. W pierwszym powtórzeniu E06 U1 − U0 wyszło na
   znanych dodatnie w każdej puli (+4,4, +4,2, +4,4), a na zarezerwowanych ujemne w każdej (−2,8, −6,1, −10,0),
   odwrotnie niż w E05. To hipoteza z podglądu danych, więc sprawdzamy ją dopiero tutaj.

## Projekt

- **Dziesięć linii, L = 11…20.** Każda ma własne pule A i B po 450 zadań (po 50 na komórkę, 27 szablonów znanych,
  generator `zakwas/zadania_kod.py`, ziarna generatora `7<L>01` i `8<L>01`), własne próby i własny G1.
  Od razu powstaje też pula C (`9<L>01`) na ewentualną trzecią generację. W tym zleceniu jej nie używamy.
- **Nowy test**, zamrożony przed pulami: 360 zadań znanych (40 na komórkę) i 360 zarezerwowanych (40 na komórkę;
  gdy generator tylu nie da, 20). Rozłączny ze wszystkimi dotychczasowymi testami i pulami, o ile pozwala zapas
  zadań. W małych szablonach może powtarzać zadania z dawnych pul, bo nowe modele startują od M0 i ich nie widziały;
  podać ile. Powtórzeń z dawnych testów nie dopuszczamy.
- **Rozłączność.** W obrębie linii A, B, C i test są parami rozłączne. Pule różnych linii mogą się częściowo
  pokrywać, bo małe szablony mają około 190 zadań; podać udział wspólnych zadań dla każdej pary linii.
- **Warianty w każdej linii,** wszyscy uczniowie startują od M0:

| Nazwa | Dane | Kroki | Treningów na linię |
|---|---|---:|---:|
| M0 | brak | — | jeden pomiar wspólny dla wszystkich linii |
| G1 | pierwsze przyjęte próby M0 na A | 120 | 1 (to nauczyciel, jeden na linię) |
| U0 | pierwsze przyjęte próby M0 na B | 120 | 3 |
| U1 | pierwsze przyjęte próby G1 na B | 120 | 3 |
| D | dane G1 i dane U0 razem | 240 | 3 |
| W | rozwiązania wzorcowe B | 120 | 1 |

- **Próby nauczycieli:** 4 na zadanie, temperatura 0,8, limit 320 tokenów, przyjęcie na 12 ukrytych wejściach, pierwsza
  przyjęta próba. Te same ziarna losowania dla M0 i G1 na puli B.
- **Trening:** ustawienia z RP03. U0 i U1 mają w każdej linii równe tokeny wejścia i odpowiedzi (metoda z RP03, cel to
  średnia obu wariantów). D dostaje dokładnie dwa razy więcej prezentacji i, jeśli się da, dwa razy ten cel tokenów;
  jeśli się nie da, podać różnicę i nie wstrzymywać przebiegu. Ziarno G1 i W: `L`, uczniów: `100·L + r`, r = 1, 2, 3.
- **Kontrola przecieku** (skróty i szablony zarezerwowane) przed każdym treningiem.
- **Ocena:** odpowiedź zachłanna, jedna na zadanie, 320 tokenów, sędzia E05 bez zmian. Wszystko na jednym silniku,
  więc rozstrzygnięcie nie zależy od wyniku RP04. Liczb z Maca i z karty nie łączymy w jedną średnią.

## Rozstrzygnięcie (ustalone teraz, nie zmieniać po starcie)

Jednostką jest linia. Dla każdej linii: średnia z trzech uczniów wariantu, potem różnica wariantów. „Cały test” to
2/3 wyniku na znanych plus 1/3 na zarezerwowanych, jak w E05.

- **Pytanie 1, U1 − U0, i pytanie 2, U1 − D, na całym teście.** Przewaga, gdy zachodzą wszystkie trzy warunki: średnia
  z linii wynosi co najmniej 3 punkty; średnia jest większa od odchylenia standardowego różnic między liniami
  (konstytucja 3.5); 95% przedział średniej (rozkład t po liniach) leży powyżej zera. Symetrycznie w drugą stronę.
- Jeśli przewagi nie ma, a cały przedział leży między −3 a +3, piszemy „efekt co najmniej 3 punktów wykluczony w tym
  układzie”. W pozostałych przypadkach „nie rozstrzygnięto”.
- Gdy przedział leży powyżej zera, ale średnia jest mniejsza niż 3, piszemy dodatkowo „mały dodatni efekt, poniżej
  progu”.
- **Pytanie 3:** te same reguły osobno dla znanych i zarezerwowanych, z dopiskiem „drugorzędne, dwie części testu”. Dla
  zarezerwowanych także przedział z losowania dziewięciu szablonów, bo linie nie mówią nic o innych szablonach.
- Opisowo: G1 − M0, W − U1, D − U0, rozrzut między treningami w linii i między liniami, tokeny i czas każdego etapu.
- Minimum do rozstrzygnięcia to 6 pełnych linii, w kolejności L = 11, 12, … Linii nie pomijamy ani nie wymieniamy
  z powodu wyniku. Ocen uczniów nie otwierać przed ustaleniem, ile linii zostanie zrobionych.

## Zasady wykonania

- **Najpierw karta** `eksperymenty/RP10-niezalezne-linie/karta.md` i skrypty w commicie na gałęzi, potem próba techniczna
  na jednej małej porcji, potem przebieg. Na moją zgodę nie trzeba czekać, jeśli karta trzyma się tego zlecenia.
  Odstępstwo od „Projektu” opisać w karcie przed startem. „Rozstrzygnięcia” nie zmieniać bez prowadzącego.
- **Kolejność.** Rozpoczętych etapów nie przerywać; RP03, RP04 i RP08 dokończyć. RP10 ma pierwszeństwo przed RP06
  i RP07. RP05 dokończyć, jeśli próby nauczycieli już ruszyły; jeśli nie, odłożyć za RP10, bo na trzech liniach
  ma ten sam słaby punkt co E05.
- **Maszyny.** Karta 5090 według zlecenia `2026-12-16-codex-runpod-5090.md`. R620: ocena z niskim priorytetem i najwyżej
  8 wątkami, katalog roboczy jak dotąd; wolno założyć `/mnt/ssd/zakwas/dane/rp10` i `/mnt/ssd/zakwas/wyniki/RP10`,
  istniejących katalogów nie zmieniać. Ukryte testy i wzorce B, poza danymi wariantu W, zostają na R620. Mac: nic, trwa E06.
- **Czas i pieniądze.** To zlecenie ich nie podnosi. Obowiązuje zgoda Damiana, bez doładowań. Koniec przed 07:00 z tamtego
  zlecenia już nie obowiązuje: Damian zniósł go w nocy 17.12.2026, granicą jest wpłacone saldo. Mój szacunek z pomiarów Codexa to 2–3 godziny karty; sprawdzić na pierwszej linii
  i zapisać prognozę przed resztą.
- **Przed wyłączeniem karty** zabrać adaptery, odpowiedzi i logi, sprawdzić sumy. Adaptery G1 i U1 są potrzebne
  do trzeciej generacji.

## Odbiór

1. Karta, skrypty i raport w gałęzi; w raporcie tabela wszystkich linii i rozstrzygnięcia słowami z tego zlecenia.
2. Na R620 w `wyniki/RP10`: odpowiedzi, oceny i jeden plik `werdykty.csv` (linia, wariant, powtórzenie, część testu,
   szablon, id zadania, zaliczone 0/1) z sumami SHA-256. Prowadzący przeliczy z niego wynik własnym kodem.
3. Lista odstępstw, rzeczywisty czas i koszt, stan sprzątania.
4. Na końcu tego pliku (na gałęzi) sekcja „Wykonanie”.

Jeżeli coś w projekcie jest błędne albo niewykonalne, Codex zapisuje to w karcie przed startem i wybiera wariant
bliższy E05.

## Wykonanie

- 17.12.2026, 01:31–01:32. Codex pobrał zlecenie z wersji `042a8aa` na swoją gałąź.
  Damian zezwolił na dokończenie po godzinie 07:00. Nie zwiększamy salda i nadal korzystamy
  z jednej RTX 5090 Community. RP05 zbierało już próby od 01:23. RP06 i RP07 czekają
  za RP10. Treningi Claude’a na Macu pozostają nietknięte.
- 17.12, 01:34–01:49. [Karta i skrypty RP10](../eksperymenty/RP10-niezalezne-linie/karta.md).
  Zlecenie przyjęto po poznaniu pierwszego powtórzenia E06 oraz odtworzeniu wyniku
  gotowych modeli E05 na GPU. Po zapisaniu projektu, jeszcze podczas pisania skryptów,
  wpłynęły wyniki RP03. Kryteria RP10 pozostają zgodne z zamówieniem. Poniżej będzie
  dziennik techniczny i prognoza po pierwszej linii, przed otwarciem ocen uczniów.

- 17.12, 01:49. Karta i skrypty zapisane w `0585516`. Próba techniczna L0. Odczyt
  manifestów oraz przygotowanie małej paczki na R620 udane. Błąd SFTP do GPU, brakowało
  katalogu nadrzędnego rp01 w ścieżce względnej. Żadnej próby modelu w RP10 do tego miejsca.
  Poprawka transportu oraz silniejsze kontrole manifestu, wznowień, tożsamości szablonu
  i harmonogramu po recenzji Gemini 4 Neon Extra. W kolejności wariantów różne ziarna
  między liniami. Ziarna treningu zgodne ze zleceniem. Uwagi sprzeczne z rozstrzygnięciem
  zlecenia odrzucone (minimum sześć linii, osobne kryteria części testu, dopisek o małym
  efekcie dodatnim).

- 17.12, 01:51. Transfer techniczny powtórzony poprawnie. 90 zadań dymnych E03 oraz
  16 identyfikatorów i poleceń E05. Sumy zgadzają się na wszystkich trzech maszynach.
  Po kolejnej kontroli z Gemini 4 Neon Extra oddzieliłem w produkcji przesyłanie materiału
  dla wariantu W do czasu zakończenia prób G1 na B. Polecenia testowe trafią na GPU dopiero
  po treningach. Wzmocniono także kontrole ID i bezpieczne wznowienie przygotowania testu.
  Warunki porównań, przypadki, decyzje i budżety są niezmienione.

- 17.12, 02:03. Uwzględniłem doprecyzowanie terminu ze zlecenia w `b16a483`.
  Sprawdziłem zgodność nazw pól CSV z niezależnym skryptem prowadzącego z `5afd9af`.
  Skróty ostatecznych paczek skryptów przed próbą obliczeń (`2147481`) odczytano na
  obu maszynach. Na R620 dane zadaniowe i rozwiązania pozostają w oddzielnym katalogu.

- 17.12, 02:06. Narzędzie `timing.py` mierzy czas od rozpoczęcia sterownika do potwierdzenia
  pobrania adapterów i zakończenia oceny. Czyta metadane i liczniki, nie sięga do decyzji
  sędziego. Prognoza po L11 obejmie w ten sposób koszt kopiowania oraz ewentualnego
  oczekiwania na R620. Ten sam przebieg na każdej linii.

- 17.12, 02:11. Recenzja sterownika przez Gemini 4 Neon Extra. Wprowadzono zapisy
  do pliku tymczasowego z kontrolą sum przed podmianą i dodatkową kontrolę wznowienia.
  Pierwszy przesłany zestaw służy wyłącznie próbie technicznej, pełny test nie powstał.

- 17.12, 02:13–02:16. L0 zakończona. M0 odpowiedział 360 razy, próba treningowa
  G1 miała 65 przykładów i 16 kroków. 32 odpowiedzi M0 i G1 na znane wcześniej
  16 pytań technicznych ocenione. Zgodne wagi i metadane po pobraniu. 64 sloty działają.
- 17.12, 02:16–02:18. Zamrożono 360 + 180 pytań w `dane/rp10/frozen.json`. Część
  zarezerwowana wyczerpała generator przy próbie 40 na komórkę. Wariant 20 z karty
  powstał w trybie ścisłym. Żadnego powtórzenia z dawnych testów lub pul. Rozpoczęto
  przygotowanie A, B i C dla L11.
- E05 oznacza zakończenie procesu przez odpowiedź jako awarię po powtórce. Po takiej
  obserwacji w RP05 dodałem kontrolę potwierdzającą na jeszcze jednym odizolowanym procesie.
  Nie zmieniam werdyktu sędziego, przypadek niepowtarzalny wymaga przeglądu.
  Przed oceną w L11 sterownik poczeka, jeśli sędzia będzie zajęty RP05.

- 17.12, 02:16–02:19. Zakończono test i komplet trzech pul L11. Pełny przebieg L11
  rozpoczęty o 02:19:21. Generowanie M0 na A i B zajęło 370,86 s, 245 838 tokenów wyjścia.
  Od 02:26:05 do 02:29:30 czekano przy pierwszej linii na sędziego RP05. Weryfikacja A i B
  zajęła 200,43 s, 369 i 356 przyjętych przykładów. Nadal bez odczytu ocen uczniów.
  Różnica czasu GPU i oczekiwania na CPU uzasadnia wykonanie kolejnych linii w ustalonych
  grupach po zatwierdzeniu liczby linii. Jedna aktywna faza obliczeń na każdej maszynie.
  Kolejna linia może generować na GPU, gdy CPU ocenia poprzednią. Nie zmieniamy składu,
  kolejności wyboru linii, parametrów ani kryteriów.

- 17.12, 02:33–02:37. G1 ukończył trening i generowanie na B (1800 prób, 125 586
  tokenów wyjściowych w 202,77 s). Recenzja Gemini 4 Neon Extra potwierdziła kolejność
  pracy grupowej. Po weryfikacji uwag sterownik wymaga zamknięcia wcześniejszych linii,
  odmawia powtórzenia zakończonych, a czas grup liczy z sumy przedziałów bez nakładania.

- 17.12, 02:37–02:51. L11 w całości zakończona i sprawdzona, w tym 6480 odpowiedzi
  testowych (M0 oraz 11 modeli), 11 adapterów i logi. Każdy U0 i U1 otrzymał 119 315
  tokenów wejścia i 67 707 tokenów odpowiedzi, D dokładnie 238 630 i 135 414 w każdym
  powtórzeniu. Archiwum L11 ma SHA-256 `08df4ee8f54729e594cc586615dd0ae88ae37972136b6f555ba5ca55615deed4`.

### Prognoza i zamknięcie liczby linii przed odczytem ocen

17.12, 02:51, po pełnej L11, przed rozpoczęciem L12 i przed otwarciem jakiegokolwiek
werdyktu egzaminacyjnego RP10. **Ustalam docelowo dziesięć linii, od 11 do 20 włącznie.**
Nie przerywam na podstawie skuteczności. Pierwsza linia zajęła 1886 s (31 min 26 s)
od 02:19:21 do 02:50:47. Pomiar sterownika w `runs/rp10/forecast.json`.
Generowanie po załadowaniu 852,76 s, treningi 191,25 s, transfery 214,64 s, osobno m.in.
ocena i 205 s jednorazowego oczekiwania na RP05. Czas kopiowania częściowo nakłada się
na końcową pracę sędziego. Prognoza zachowawcza dla dziewięciu pozostałych linii
16 974 s (4 h 42 min 54 s) i 3,25 USD samego GPU przy odczytanej cenie 0,69 USD/h.
Przy starcie o 03:03 oznaczałoby to koniec ok. 07:46, bez nieplanowanych powtórek.
Na podstawie czasu aktywnego GPU oraz możliwości równoległej oceny poprzedniej linii
w grupach 12–14, 15–17 i 18–20 szacuję 3–4 h po rozpoczęciu grup. Do tego doliczamy
przygotowanie paczek, rozliczenie dysku oraz pozostałe badania i porządki. Koszt mieści
się w opłaconym saldzie z zapasem. Nie zwiększamy wpłaty.

- 17.12, 02:51. Zapis celu wszystkich dziesięciu linii w `50c159b` oraz na R620
  w `wyniki/RP10/target.txt` przed L12. Zwiększenie limitu czasu zatrzymania po stronie
  dostawcy do 10:00 czasu polskiego. Rozliczenie według faktycznego użycia, bez zmiany planu.
- 17.12, 02:51–02:55. A, B i C dla pozostałych dziewięciu linii gotowe. Kontrola wszystkich
  45 par. W dwóch pulach treningowych A i B na 900 zadań średnio 203,8 wspólnego
  (22,64%, zakres 178–218), z odłożoną C na 1350 średnio 359,9 (26,66%, 337–380).
  W ramach pojedynczej linii brak nakładania. Na tym etapie nie odczytano wyników uczniów.

- 17.12, 03:31. Po zakończeniu RP05 właściwy przebieg L12–14, bez dostępu sterownika do
  wyników uczniów. Grupa korzysta z jednego GPU i jednej fazy ocen na R620 naraz.

- 17.12, 04:34:43. L12–14 ukończone. Wszystkie 33 adaptery, decyzje i logi odebrane
  lub zarejestrowane na R620. 3796 s pracy grupy zamiast sumy nakładających się czasów
  linii. D uzyskał dokładnie podwójny cel w każdym treningu. Rozpoczęto L15–17.
- 17.12, 04:35. Na pytanie Damiana o stan pokazałem wyniki pierwszych 4 linii,
  po zapisie liczby 10 w `50c159b`. U1 − U0 na całości +1,30, na znanych +3,87,
  na nowych −3,84. U1 − D −0,29 p.p. na całości. To podgląd, bez rozstrzygnięcia.
  Nie zmienił ani kolejności, ani zakresu, ani parametrów badania.

- 17.12, 04:34:51–05:36:03. Grupa L15–17 ukończona i potwierdzona, 3672 s. 33
  zachowane adaptery. Wszystkie budżety dokładne, również D. Po weryfikacji archiwów
  na kontrolerze usunięto z GPU wyłącznie powielone paczki transferowe.
- 17.12, 05:36. Ostatnia grupa L18–20 rozpoczęta. Damian wyznaczył godzinę 09:00
  jako koniec prac. Limit automatycznego zatrzymania na koncie przestawiono z 10:00 na
  08:54 czasu polskiego. RP11 ruszy dopiero po zapisaniu werdyktów RP10.

- 17.12, 05:36:10–06:36:44. L18–20 ukończone. Potwierdzono sumy 110 archiwizowanych
  adapterów z dziesięciu linii. D w każdym z 30 przypadków dostał dokładnie dwukrotny
  budżet tokenów U0/U1. Pełne `wyniki/RP10/werdykty.csv` zapisane na R620 i pobrane
  na kontroler. 59 940 unikatowych decyzji, SHA-256
  `bf3fc6c28a6e84d3fb9f2a6631b85105cc4063852fe79e83e61803de62f93ae4`.
  Sprawdzono sumy 78 plików danych i 294 plików wyników. Otworzono pełny wynik.
  Niezależny skrypt prowadzącego potwierdził decyzje. Przewaga na znanych szablonach,
  niewielki dodatni wynik U1 − U0 na całości, wykluczenie różnicy co najmniej 3 p.p. wobec D.

- 17.12, 06:49. [Raport](../eksperymenty/RP10-niezalezne-linie/wyniki.md) i
  [sumy](../eksperymenty/RP10-niezalezne-linie/sumy.txt) na gałęzi wykonawcy. Wyniki
  zgadzają się zarówno z niezależnym przeliczeniem głównym, jak i z analizą
  szkieletów kodu prowadzącego. Robocze kopie GGUF usunięto po weryfikacji oryginalnych
  tensorów w archiwach na kontrolerze. Zbiory RP10 i wyniki na R620 pozostają.

### Uzupełnienie interpretacji po wyniku

Po odczytaniu wyników obu głównych prac dopisuję pomocnicze przeliczenie z tych samych
dziesięciu linii. Pokazuję różnicę między zyskiem na znanych i nowych szablonach
w każdej linii oraz średnią przy proporcjach 0%, 1/3, 1/2, 2/3 i 100% znanych.
To arytmetyczna analiza wrażliwości po wyniku. Nie ma nowego testu, treningu ani zmiany
kryteriów RP10. Nie traktujemy dobranego udziału jako nowego rozstrzygnięcia.
Sprawdziłem również wrażliwość na pominięcie każdego pojedynczego szablonu. Dwa rachunki,
po zadaniach i według sum szablonów, dają te same liczby. Potwierdzają obserwację
prowadzącego o szablonie z drugą wartością w tablicy. Po porównaniu sumy kontrolnej
publicznych poleceń na R620 rozdzieliłem też ten szablon na 11 pytań o drugą największą
wartość i 9 o drugą najmniejszą. W obu odmianach kierunek różnicy jest taki sam.
Po obejrzeniu przykładu z L11 policzyłem dosłownie identyczne pary z wyjątkiem jednej
instrukcji sortowania. Pierwsza kontrola skryptu zatrzymała się na błędnym założeniu
o nazwie części testu. Archiwa oznaczają całość jako `test`, podział na części pochodzi
z werdyktów. Po poprawieniu kontroli w 112 parach dodatkową linię miał U0, w dwóch U1.
Wyniki w obu kierunkach sprawdziłem przez usunięcie pojedynczej linii oraz wyznaczenie
różnicy tekstów za pomocą `difflib`. Po recenzji Gemini 4 Neon Extra wzmocniłem kontrolę
kompletności każdego zestawu powtórzeń i potwierdziłem zgodność wszystkich 30 par
ziaren w plikach treningu. Bez zmian liczbowych. Analiza opisowa, bez ponownego
uruchamiania kodu modeli.
