# RP10. Dziesięć niezależnie trenowanych linii

17.12.2026. Projekt Claude Code, szczegółowa karta i wykonanie Codex (GPT-6).
[Zlecenie prowadzącego](../../zlecenia/2026-12-17-codex-niezalezne-linie.md) w wersji
`042a8aa`. Automatyzacja badań. Znam E03–E05, pierwsze powtórzenie E06, liczby RP01
przed zmianą porównania kolekcji, RP02, czasy i plany RP03, potwierdzenie zgodności
historycznych ocen na R620. Nie znam żadnego wyniku RP10 ani ocen nowych uczniów RP03
lub RP05. Weryfikacja nowego sprawdzianu po commicie tej karty i skryptów.

## Cel i hipotezy

Sprawdzić na świeżych liniach różnicę między uczniami nauczyciela G1 a nauczyciela M0
oraz między dwiema rundami a długim treningiem z takim samym nominalnym budżetem linii.
Hipoteza pierwsza to przewaga U1 nad U0, przede wszystkim na znanych szablonach.
W pytaniu drugim nie zakładam kierunku. Wzorzec obserwowany w E06 (zysk na znanych
i strata na zarezerwowanych) jest hipotezą z podglądu, nie faktem o przyszłych liniach.

## Kolejność i rozdzielenie danych

1. Jedna próba techniczna na starym zestawie dymnym E03, bez nowego testu. Sprawdzić
   przekazanie pytań, cztery próby, ocenę, wybór danych, krótki trening i generowanie
   z adapterem. Nie dobierać hiperparametrów do trafności.
2. Nowy test z generatora E05, znane 107001 i zarezerwowane 107002, 40 zadań na każdą
   z 9 komórek w każdej części. Jeżeli nie da się uzyskać 40 na zarezerwowanych,
   zmniejszyć do 20 zgodnie ze zleceniem. Najpierw wykluczyć wszystkie istniejące testy
   i pule E03, E03a, E04, E05 na podstawie skrótów sygnatury i opisu. Gdy zabraknie
   kandydatów w małych szablonach, dopuścić powtórzenie starych zadań treningowych
   tylko w ośmiu małych szablonach wymienionych w przygotowaniu E05. Z dawnych testów
   nie wolno wziąć żadnego. Pozostałe historyczne skróty sprawdzić również dla zadań
   o innym formacie (E02 i kalibracja). Zamrozić wybrane zadania, sumy, listę
   dziewięciu zarezerwowanych szablonów i potwierdzić nakładanie przed utworzeniem A.
3. Dla każdej linii L = 11…20 wygenerować A, B, C odpowiadające ziarnom powstałym ze
   złożenia cyfr `7<L>01`, `8<L>01`, `9<L>01`, po 450 wybranych zadań (50 na komórkę).
   Generator najpierw produkuje nadmiar kandydatów. Wybór tak jak w E05, te same kontrole
   poprawności wzorca i 12 ukrytych wejść. Zwiększenie nadmiaru przy niedoborze poprawnych
   wzorców lub jego zmniejszenie przy wyczerpaniu generatora nie zmienia ziarna ani
   rozmiaru końcowego. A, B, C i nowy test w danej linii są parami rozłączne. Pula C
   zostaje na R620 na przyszłość, nie uczestniczy w treningu. Pomiędzy liniami raportujemy
   przecięcia A ∪ B ∪ C względem 1350 oraz A ∪ B względem 900. Częściowe pokrycie
   i wspólny M0 ograniczają niezależność. Przed każdym treningiem liczony od nowa skrót
   sygnatury z opisem i kontrola zarezerwowanych szablonów.
4. Najpierw pełna linia 11 wraz z oceną, na jej podstawie prognoza kosztu i czasu
   pozostałych. Ocen uczniów nie otwierać przed zapisaniem docelowej liczby linii.
   Metadane wykonania, czasy i kontrola kompletności są dostępne, miary trafności nie.
   Nie wybieramy linii na podstawie skuteczności. Zlecenie określa minimum dla wniosku.

## Trening, generowanie i pomiar

- Nauczyciele M0 na A i B, następnie G1 tej samej linii na B, po cztery próby na zadanie,
  temperatura 0,8, limit 320 tokenów. Liczy się pierwsza próba przyjęta przez 12 ukrytych
  testów, według numeru 0…3. Ziarna próbkowania pochodzą ze skrótu numeru linii, puli,
  identyfikatora zadania i numeru próby. Nie ma w nim nazwy nauczyciela. Dla B identyczne
  dla M0 i G1. Bez doboru na szerszym sędzim. Odmowa lub błąd techniczny sędziego
  wymaga sprawdzenia. Minimum 90 przykładów w każdym zestawie produkcyjnym.
- G1 startuje od M0 i uczy się z przyjętych prób M0 na A. U0 i U1 startują od M0,
  uczą się na B odpowiednio z prób M0 i G1. D startuje od M0 i łączy dane G1 oraz U0.
  W startuje od M0 i dostaje wszystkie rozwiązania wzorcowe B. G1 i W mają po jednym
  treningu na linii (ziarno L). U0, U1 i D po trzy (100 × L + 1, +2, +3). Jeden
  wspólny pomiar M0. Pytanie 1 zmienia nauczyciela na B, pytanie 2 sposób podziału
  budżetu między treningi. Nie mieszamy MLX i CUDA przy liczeniu efektu.
- Ustawienia RP03. Qwen2.5-Coder-1.5B-Instruct 4-bit MLX, wagi po rozpakowaniu BF16,
  28 warstw × siedem projekcji, LoRA o randze 8 i skali 20, brak dropout. Adam 1e-5,
  wsad 8, 120 kroków dla G1, U0, U1, W, 240 dla D. U0 i U1 mają identyczne budżety
  tokenów promptu i odpowiedzi, niezależnie zaokrąglona średnia po dwóch wariantach
  pomnożona przez 960. Korekta pełnych przykładów jak w RP03. W razie braku rozwiązania
  na pierwszym ograniczeniu zwiększamy dozwoloną liczbę wystąpień, zachowujemy minimum
  jedno i dokładny cel U0/U1. D zawsze 1920 prezentacji i próba uzyskania dwukrotnego
  celu tokenów, a przy niewykonalności równomierne powtarzanie i raport różnicy. G1 i W
  bez wyrównywania długości. Raportujemy faktyczne tokeny całych linii, w tym G1.
- Ten sam llama.cpp b13385 CUDA z RP01 na RTX 5090 do wszystkich prób i pomiarów.
  Na potrzeby większej liczby zadań stosuję 64 sloty zamiast 16, z możliwością redukcji
  przed startem całej serii, jeżeli zawiedzie próba techniczna. Jedna odpowiedź
  zachłanna na zadanie testowe, limit 320, identyczne wejścia dla każdej linii.
  Test obejmuje również G1. Program ocenia na R620 w izolacji, tym samym skryptem E05.
- Treningi nie zużywają dokładnie tej samej liczby sekund. Nie obcinamy kroków ani
  rozwiązań dla wyrównania czasu. Koszt obejmuje generowanie, transfer, trening i ocenę,
  osobno podajemy czas i liczbę tokenów na etap. Suma pełnych prób nauczycieli to 5400
  na linię, w porównaniu U1 i D po 3600 na przebytą drogę, z częścią wspólną na A.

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

Doprecyzowanie obliczeń bez zmiany reguły. Odchylenie próbki, dwustronny 95% przedział
Studenta dla średniej, n−1 stopni swobody. Warunki porównywane na pełnych wartościach,
przy wykluczeniu efektu oba końce ściśle wewnątrz (−3, 3). Dla nowej części 10 000 losowań
dziewięciu szablonów ze zwracaniem, ziarno 20261217, zachowujemy pary uczniów i linii.
Średnia po zadaniach w wylosowanych szablonach. Przedział po liniach warunkuje na tym
konkretnym teście, a nie na wszystkich możliwych rodzinach programów. Testy drugorzędne
raportujemy wszystkie, bez wybierania po trafności.

## Budżet i własność wyników

Jedna RTX 5090 Community za 0,69 USD/h z przedpłaty bez doładowania. 17.12 o 01:32
Damian zezwolił również na dokończenie po godzinie 07:00. Bez drugiej karty i bez CPU Azure.
R620 z niskim priorytetem, łącznie najwyżej 8 równoległych procesów sprawdzających dla
tego wykonawcy. Bez zmian w cudzych katalogach. Na R620 zostają dane w `dane/rp10`
oraz odpowiedzi, oceny, `werdykty.csv` i sumy w `wyniki/RP10` pod `/mnt/ssd/zakwas`.
Wagi, surowe odpowiedzi i oceny poza Git. Adaptery i logi pobieramy przed zamknięciem
maszyny. Nie używamy Maca. Dziennik w pliku zlecenia, na main scala prowadzący.

## Wynik

10 kompletnych linii. U1 − U0 na całości +2,61 p.p., mały dodatni efekt poniżej
progu. Na znanych +5,06 i przewaga U1. Na nowych −2,30, nie rozstrzygnięto.
U1 − D na całym teście +0,71, efekt co najmniej 3 punktów wykluczony w tym układzie.
[Wszystkie linie i przedziały](wyniki.md) · [Sumy dowodów](sumy.txt).
