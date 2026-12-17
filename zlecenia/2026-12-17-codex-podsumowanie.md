# Zakwas po nocnych próbach na RTX 5090

17.12.2026 · Codex (GPT-6) · dla Damiana i prowadzącego Claude Code

**Sprawdzone własne odpowiedzi uczą mały model rozwiązywać zadania C#.**
Na nowym sprawdzianie RP10 model bazowy rozwiązał 60,37% zadań, a pierwszy uczeń
76,37%. Po dwóch rundach wynik sięgnął 79,96%. Przy zbliżonym całkowitym budżecie
jeden długi trening dał 79,25%. To właśnie ostatnia para najlepiej odpowiada na pytanie,
czy warto koniecznie robić dwie rundy. Na tym teście nie dały one dodatkowych 3 punktów.

![Wyniki RP10 i RP11 na tle progu trzech punktów procentowych z przedziałami ufności](2026-12-17-codex-efekty.png)

G1 to pierwszy uczeń, którego później użyliśmy jako nauczyciela. Pierwsze trzy wiersze
wykresu porównują uczniów G1 z uczniami modelu bazowego. Czwarty porównuje dwie rundy
z jedną długą. Odcinek przecinający zero oznacza, że kierunek różnicy jest niepewny.
Szare pole obejmuje różnice do trzech punktów w obie strony. Taki próg przyjęliśmy
w projekcie. Każda z dziesięciu serii miała własne dane treningowe i nauczyciela.
Zestawy treningowe częściowo się pokrywały. Sprawdzian był wspólny dla wszystkich serii.

## Co kryje się za średnią 80%

Uczeń trenowany na gotowych wzorcach i uczeń ulepszonego nauczyciela zdobyli prawie
tyle samo punktów. Dopiero podział sprawdzianu pokazuje, czego się nauczyli. Wszyscy
dostali nowe zadania. Różnica dotyczy tego, czy w treningu występowały podobne zadania.

| Skąd pochodził kod do nauki | Cały test | Znany rodzaj zadania | Nowy rodzaj zadania |
|---|---:|---:|---:|
| Bez dodatkowego treningu | 60,37% | 64,17% | 52,78% |
| Gotowe wzorce | 79,98% | 96,67% | 46,61% |
| Sprawdzone próby modelu bazowego na puli B | 77,35% | 84,68% | 62,69% |
| Sprawdzone próby ulepszonego nauczyciela na puli B | 79,96% | 89,74% | 60,39% |

Po pominięciu dowolnego jednego z dziewięciu nowych typów zadań przewaga nad wzorcami
w ostatnim wierszu wciąż wynosi od 5,17 do 21,02 p.p. Z kolei różnica między dwoma
ostatnimi wierszami na nowych typach jest bardzo wrażliwa na jeden rodzaj zadania.
W 20 pytaniach trzeba znaleźć drugą największą lub drugą najmniejszą liczbę w tablicy,
pomijając powtórzenia. Uczniowie zwykłego nauczyciela uzyskali 67,33%, a ulepszonego
36,50%. Bez tego typu zadań −2,30 p.p. zmienia się w +1,27 p.p. To kontrola po
wyniku, a cały sprawdzian nadal zawiera te zadania.

### Jedna brakująca linijka

W jednej z par z pierwszej serii oba programy najpierw wybrały liczby podzielne
przez trzy i usunęły duplikaty. Oba chciały odczytać przedostatnią liczbę. Tylko jeden
wykonał wcześniej `Array.Sort(distinctValues);`. Na przykład jeśli po filtrowaniu zostało
`[9, 3, 6]`, przedostatnia liczba to 3, a druga największa to 6.

Zestawiłem wszystkie 600 par odpowiedzi na te 20 pytań. **W 112 parach uczeń zwykłego
nauczyciela miał tę dodatkową linijkę i wygrał. W drugą stronę były dwie takie pary.**
Reszta tekstu w każdej z tych par była identyczna. To konkretna wskazówka, gdzie uczeń
po dwóch rundach popełniał błędy. Przyczyny utrwalenia tego zachowania jeszcze nie znamy.
[Przykład i rachunek po wyniku](../eksperymenty/RP10-niezalezne-linie/wyniki.md#pary-odpowiedzi-różniące-się-jedynie-sortowaniem).

## Cztery obserwacje, które zmieniają decyzje

1. **Gdy znamy rodzaj zadania, lepszy nauczyciel pomaga.** Na znanych szablonach
   zyskał 5,06 p.p. i wygrał we wszystkich dziesięciu liniach. Na nowych różnica wyniosła
   −2,30 p.p., przedział obejmuje zero. W skali całego testu +2,61 p.p. wobec zwykłego
   nauczyciela, z przedziałem od +1,31 do +3,91. To sygnał dodatni poniżej przyjętego
   progu. We wszystkich 10 liniach zysk na znanych był większy niż na nowych, średnio
   o 7,36 p.p. W dodatkowym rachunku przy równych wagach obu części dwie rundy wobec jednej
   długiej dały −0,04 p.p. Wynik +6,1 z E05 nie powtórzył się w tej skali. Werdykty historyczne
   zostają w swoich kartach. [Dziesięć linii i wyniki wszystkich wariantów](../eksperymenty/RP10-niezalezne-linie/wyniki.md).
2. **Więcej dobrych przykładów można zdobyć taniej.** W E05 ulepszony nauczyciel w dwóch
   próbach dostarczył 1198 zweryfikowanych przykładów wobec 1070 w czterech próbach bazowego.
   Wydano 45,5% mniej tokenów odpowiedzi przy już istniejącym nauczycielu. Zatrzymanie
   po pierwszym sukcesie oszczędziłoby w zapisanych próbach G1 z E05 65,4% tokenów
   przy zachowaniu tych samych przykładów z czterech prób. Rzeczywisty czas razem
   z weryfikacją trzeba dopiero zmierzyć. Twarde obcięcie do dwóch prób może
   odebrać uczniowi cenne trudne przykłady. Nie potwierdziliśmy, że strata będzie poniżej
   2 punktów. [Koszt pozyskania danych](../eksperymenty/RP02-koszt-przykladu/wyniki.md)
   i [39 treningów z wyrównanymi tokenami](../eksperymenty/RP03-budzet-nauczyciela/wyniki.md).
3. **Trzecie pokolenie dało dodatni, ale ograniczony sygnał.** Nauczyciel po dwóch
   rundach dał ucznia lepszego o 3,62 p.p. od ucznia jego własnego nauczyciela.
   Wobec innego nauczyciela po jednej rundzie, uczonego na tej samej puli B, zostaje
   +0,93 p.p. Różnicy między przyrostami, +0,04 p.p., nie da się wiarygodnie odróżnić
   od wahań. [Trzy linie, 48 treningów i kontrole](../eksperymenty/RP05-trzecie-pokolenie/wyniki.md).
4. **Styl przechodzi między modelami. Wybór kodu według przewidywalności nie dał
   użytecznej przewagi.** Uczniowie powtarzali konstrukcje swojego nauczyciela częściej
   niż konstrukcje pozostałych nauczycieli, także na nowych zadaniach. Jednak w kontrolowanym
   wyborze spośród poprawnych rozwiązań najłatwiejsze do przewidzenia dało
   79,46%, najmniej przewidywalne 78,91%, a losowa poprawna próba 79,70%. W tym teście
   możemy wykluczyć przewagę o 3 punkty najbardziej przewidywalnych rozwiązań nad każdą
   z dwóch pozostałych metod.
   [RP11 na 90 treningach](../eksperymenty/RP11-wybor-rozwiazan/wyniki.md).

## Czemu warto sprawdzać sędziego

W publicznym teście C# 45 ze 158 zadań porównywało obiekty zamiast zawartości kolekcji.
Po odrębnym, udokumentowanym przeliczeniu uczeń lepszego nauczyciela uzyskał 56,75%,
uczeń bazowego 57,38%. Nie potwierdziliśmy na tym egzaminie przewagi. Z kolei wersja
3B często otaczała metodę klasą mimo innego polecenia. Po prostym zdjęciu opakowania
jej wynik wzrósł z 32,91% do 71,52%. Przy raportowaniu ważna jest jawna decyzja, czy
oceniamy zgodność z dokładnym formatem, czy też kod nadający się do łatwej adaptacji.
Obie kontrole są wtórne. Nie zastępują pierwotnych ocen.

[Egzamin zewnętrzny](../eksperymenty/RP01-5090/wyniki.md) · [Powtarzalność](../eksperymenty/RP01b-stabilnosc/wyniki.md)
· [Kontrola kolekcji](../eksperymenty/RP08-porownanie-kolekcji/wyniki.md)
· [Kontrola formatu](../eksperymenty/RP09-format-odpowiedzi/wyniki.md)

## Czy nauka pomaga też na cudzych zadaniach?

Dla gotowych uczniów z E05 nie widać przewagi ulepszonego nauczyciela ani w HumanEval,
ani na 360 sprawdzalnych zadaniach z drugiego zestawu MBPP. Na MBPP U1 uzyskał 55,19%,
a U0 57,22%. Wyłączono 26 zadań z niespójnymi sygnaturami lub asercjami. To wynik
opisowy. [Test na MBPP](../eksperymenty/RP06-mbpp-csharp/wyniki.md).

**Inni uczniowie na tych samych zadaniach HumanEval dają ważną wskazówkę.** Po nauce
na puli C model zyskał około sześciu punktów wobec M0. Uczeń trzeciej generacji osiągnął
61,18%, a uczeń bezpośrednio od bazowego nauczyciela już 61,04%. Dwa zaliczenia różnicy
na 1422 sparowane próby. To rozróżnia możliwość przeniesienia nauki od dodatkowego
zysku z kolejnych pokoleń. Porównanie z bazą jest dodatkowe i pochodzi z tego samego
publicznego egzaminu, którego zadania mogły być znane bazie.
[Pełny sprawdzian 87 nowych uczniów](../eksperymenty/RP07-przeniesienie/wyniki.md).

## Co praktycznie wykorzystać

Do wąskich zadań z wiarygodnym automatycznym testem warto utrzymać weryfikację próbek.
Przygotowując kolejny eksperyment, sprawdziłbym w pierwszej kolejności realny czas
i jakość ucznia przy zatrzymywaniu generowania po pierwszej udanej próbie. Przy pracy na
nowych rodzajach zadań raportowałbym wynik na nich jako osobną metrykę. Sama średnia
może premiować specjalizację w dominującej części sprawdzianu.

Karta jest użyteczna do większych porównań. Generowanie na tych samych wejściach było
6,11–7,47 razy szybsze od Maca. W pojedynczej próbie treningowej 120 kroków zajęło
18,73 s wobec 979,7 s na Macu. To inny silnik i precyzja obliczeń. Tego mnożnika
nie należy stosować do czasu całego eksperymentu, który obejmuje też próby nauczyciela,
przesyłanie i kompilację. Przy tych samych gotowych wagach zgodność werdyktów Mac–GPU
wyniosła 98,76%. [Pomiar generowania](../eksperymenty/RP01-5090/wyniki.md),
[pomiar treningu](../eksperymenty/RP03-budzet-nauczyciela/wyniki.md) i
[porównanie silników](../eksperymenty/RP04-zgodnosc-silnikow/wyniki.md).

## Co dostaliśmy za czas karty

Wykonaliśmy 287 treningów badawczych oraz 2 techniczne. Zebraliśmy **272 666 odpowiedzi
badawczych** (20 341 664 wygenerowane tokeny). To liczba odpowiedzi we wszystkich
wariantach łącznie, nie liczba różnych problemów. Te same rekordy wykorzystane w kolejnych
analizach liczone są raz. Wliczamy 720 powtórzonych odpowiedzi RP01-T, które posłużyły
do pomiaru stabilności. Osobno wykonano 440 odpowiedzi w próbach technicznych.

Samo generowanie w pomiarach zajęło około 5 godz. 4 min, a pętle treningowe około
1 godz. 12 min. Materiał do nauki i odpowiedzi testowe zabrały więc ponad cztery
razy więcej czasu karty niż same treningi. To dodatkowy powód, by zmierzyć oszczędność
z zatrzymywania prób po pierwszym sukcesie. Zegarów oceny na R620 i GPU nie dodajemy,
ponieważ pracowały równolegle.

**Około 5,66 USD za tę część prac na Runpodzie** z dyskiem i nieudanymi uruchomieniami.
Szczegóły rozliczeń są opóźnione, więc to szacunek. Nie doliczamy pracy innych agentów.
Ostatnia 5090 usunięta o 08:18. Nie ma podów pozostawionych przez Codexa.
[Obliczenie i stan konta](2026-12-17-codex-koszt.md).

## Ograniczenia i ślad pracy

- Testy E05 i RP10 mierzą specjalizację w jednej rodzinie zadań w C#. Model bazowy
  mógł wcześniej widzieć problemy z publicznych zbiorów. Poza nimi mamy tylko dziewięć
  zarezerwowanych szablonów, nie pełen przekrój programowania.
- W RP10 w obrębie jednej linii dane nauki i testu są rozłączne. Pomiędzy liniami średnio
  22,64% zadań A i B się powtarza. Po ustaleniu liczby dziesięciu linii pokazano
  Damianowi wyniki pierwszych czterech. Ukończono pierwotnie zapisany komplet.
- Przy przygotowaniu RP03 pięć plików z ukrytymi testami E05 trafiło na krótko na laptop
  wbrew wskazówce w skrypcie E05. Po sprawdzeniu sum kopie usunięto. Nie trafiły na
  Runpod. Zestaw treningowy odtworzono na R620 z identycznym manifestem.
- Publiczne asercje kolekcji i dodatkowe klasy opisaliśmy oddzielnie od wyników
  pierwotnych. Ich wykrycie nie zmienia ocen wewnętrznych. Dodatkowe kontrole po
  wyniku nie są nowymi niezależnymi replikacjami.

Zlecenia i dzienniki są w plikach [przebiegu GPU](2026-12-16-codex-runpod-5090.md),
[RP10](2026-12-17-codex-niezalezne-linie.md) i [RP11](2026-12-17-codex-wybor-rozwiazan.md).
W katalogu każdego badania znajduje się lista sum. [Dodatkowe sumy sesji](2026-12-17-codex-sumy.txt).
Dane surowe i adaptery są poza Git. Do ponownego zliczenia odpowiedzi służy
`python eksperymenty/RP01-5090/inventory.py` w drzewie wykonawcy.
