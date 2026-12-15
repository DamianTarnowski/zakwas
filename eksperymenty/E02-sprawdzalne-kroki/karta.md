# E02 — sprawdzalne kroki: czy model umie się nauczyć liczenia pętli

Karta z 15.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

Eksperyment zaprojektował Claude (model z chmury), a mały model jest obiektem badania. W nazewnictwie
konstytucji (punkty 2.4 i 9.9) to automatyzacja badań. Wariant UG uczy się z zapisu, który wytwarza
kompilator, więc to uczenie nadzorowane z weryfikatora, a nie samodoskonalenie.

Numer E02 jest kolejnym numerem karty. To nie jest „E2” z punktu 6 konstytucji (zadania z pisaniem kodu
i piaskownicą), tylko dalszy ciąg kalibracji po E00b i E00c.

## Skąd ten eksperyment

E00b i E00c: po rundzie samouczenia na własnych rozumowaniach model 1.5B nie jest lepszy przy żadnej
liczbie kroków (27,8% przed, 18–29% po). Projekt został 15.12.2026 zamknięty wynikiem negatywnym,
a Damian tego samego dnia wybrał jako następny pomysł P3 z recenzji Codexa
(`recenzje/2026-12-15-codex-kierunki-po-e1.md`): kroki, które da się sprawdzić programem.

Dwie rzeczy, których dotąd nie wiemy:

1. Czy ten model tą metodą (LoRA, ok. tysiąca przykładów) **w ogóle potrafi się nauczyć** wykonywania
   programu, gdy dostaje bezbłędne dane. Jeśli nie, żadna odmiana samouczenia tu nie pomoże.
2. Czy w samouczeniu przeszkadzają rozumowania, które trafiają w wynik mimo błędów po drodze.

## Co zmieniamy w torze

Tylko rodzina **pętle** (13 szablonów, w tym 3 zarezerwowane dla testu). Model nie pisze swobodnego
rozumowania, tylko **ślad**: po każdym pełnym obiegu ciała najbardziej wewnętrznej pętli jedną linię
ze stanem zmiennych, na końcu linię `OUTPUT:`. Przykład odpowiedzi:

```
i=1 s=5
i=2 s=9
i=3 s=15
OUTPUT: 15
```

- Które zmienne wchodzą do śladu, wyznacza `zakwas/slad.py` z kodu programu (zmienne sterujące pętli
  `for` i zmienne zmieniane w ciele, bez zmiennych pomocniczych zadeklarowanych w samym ciele).
  Ich lista i postać linii są w poleceniu dla modelu.
- **Ślad wzorcowy liczy kompilator**: `zakwas/wzorzec.py --slad` uruchamia ten sam program z jedną
  dopisaną instrukcją wypisującą stan na końcu ciała pętli. Zadanie odpada, jeśli ślad ma mniej niż
  1 albo więcej niż 16 linii albo jeśli program ze śladem kończy się innym wynikiem niż zwykły.
- Sędzia (`zakwas/sedzia.py`, tryb „kroki”): **wynik** jest dobry, gdy ostatnia niepusta linia to
  `OUTPUT:` z dokładnym wyjściem programu (jak w E00b). **Ślad** jest dobry, gdy do tego wszystkie linie
  przed `OUTPUT:` są linia w linię równe wzorcowym (pomijamy puste linie i nadmiarowe odstępy).
  W tym trybie pomijamy też linie będące samym ogrodzeniem bloku kodu (```), bo owinięcie odpowiedzi
  w blok to nie błąd liczenia. Tryb „rozumowanie” ocenia jak w E00b, bez tej zmiany.
- Limit odpowiedzi: 240 tokenów. Przygotowanie zadań sprawdza, że każda odpowiedź wzorcowa (także
  w teście) ma mniej znaków niż ten limit; token to co najmniej jeden znak, więc na pewno się mieści.
  Próba dymna mierzy dodatkowo długości w tokenach na pulach.
- Generator w wersji 3 (`--wersja 3`): szablon pętli zagnieżdżonych ma szerszą przestrzeń (w wersji 2
  było tylko 81 różnych programów, co nie starczyłoby na rozłączne pule i test). Reszta szablonów
  bez zmian; dawne pliki odtwarza wersja 2.

Polecenie dla modelu (pełny tekst w `zakwas/model.py`, tryb „kroki”) nie zawiera przykładowego
rozwiązania, tylko nazwy zmiennych i postać linii.

## Warianty

Model: `mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit` (ten sam co w E00b). Wszyscy uczniowie startują
od modelu wyjściowego M0 i dostają tyle samo kroków treningu.

| Wariant | Dane treningowe |
|---|---|
| M0 (ślad) | brak; model wyjściowy z poleceniem śladu |
| M0 (rozumowanie) | brak; model wyjściowy z poleceniem z E00b i limitem 320 tokenów, na tych samych zadaniach |
| UG — górna granica | ślady wzorcowe z kompilatora dla całej puli (450 przykładów) |
| SW — samouczenie, filtr „wynik” | 4 próby M0 na puli; pierwsza próba z dobrym wynikiem, ślad niesprawdzany |
| SK — samouczenie, filtr „kroki” | te same 4 próby; pierwsza próba z dobrym wynikiem i dobrym śladem |

**Punkt odniesienia** to lepszy z dwóch wyników M0 na całym teście. Dzięki temu UG nie dostaje
przewagi za samo opanowanie formatu, którego M0 nie zna.

Grupy kontrolne z konstytucji 3.4: model wyjściowy (dwa razy), stały nauczyciel (SW: nauczycielem jest
M0) i górna granica (UG). Odpowiedzią wzorcową w tym formacie jest ślad z kompilatora, więc definicja
z 3.4 („trening na odpowiedziach wzorcowych”) zostaje bez zmian; Damian zgodził się na takie jej
zastosowanie, wybierając ten pomysł.

## Liczby (plik `e02.env`)

- Test, zamrożony, ziarna generatora 9101 i 9102: 300 zadań na szablonach znanych (po 100 na poziom)
  i 150 na szablonach tylko testowych (po 50 na poziom). Ocena zachłanna.
- Pula treningowa: 450 zadań na ziarno (po 150 na poziom), ziarno generatora `4<S>01`. Pule są
  rozłączne z testem i ze sobą; kontrola przecieku przed każdym składaniem danych.
- Próby nauczyciela: 4 na zadanie, temperatura 0,8, ziarno losowania `<S>1`.
- Trening: 120 kroków, wsad 8, LoRA rangi 8 na wszystkich warstwach, tempo uczenia 1e-4, ziarno `<S>`.
  Dla UG to ok. 2,1 przejścia przez dane; dla SW i SK więcej, bo przykładów jest mniej.
- Ziarna: 1, 2, 3.

Reguły ustalone z góry (liczy je skrypt, wynik w `decyzja.json`):

- SW trenujemy tylko wtedy, gdy ma co najmniej 40 przykładów. To samo SK.
- SK trenujemy tylko wtedy, gdy filtr kroków zmienia co najmniej 10% przykładów SW (usuwa zadanie
  albo wybiera inną próbę). Przy mniejszej różnicy dane są prawie te same i trening by niczego nie
  rozstrzygnął.

## Budżet

- Mac mini ze zdjętą gemmą: **do 5 godzin łącznie**. Szacunek: próba dymna 10 minut, M0 na teście
  10 minut, ziarno 60–90 minut (próby 10, trzy treningi po 15–25, oceny 10). Ziarno, które trwa ponad
  2,5 godziny, przerywamy.
- Jeśli próba dymna pokaże, że jeden trening potrwa ponad 30 minut, zmniejszamy liczbę kroków do 80
  dla wszystkich wariantów i wszystkich ziaren, przed startem ziarna 1, i zapisujemy to w odstępstwach.
  Technicznie: plik-znacznik `dane/e02/krotszy-trening` na Macu; `e02.env` zostaje bez zmian.
- R620: przygotowanie zadań i ocena, minuty. Dysk na Macu: do 0,5 GB. Chmura: 0 zł.

## Kolejność i reguła stopu

1. Przygotowanie zadań na R620 (raz), próba dymna na Macu na osobnym zestawie 24 zadań (nie test).
2. M0 na teście w obu trybach.
3. Ziarno 1 w całości.
4. **Reguła stopu:** jeśli w ziarnie 1 UG ma mniej niż 5 punktów procentowych ponad punkt odniesienia,
   kończymy. Wniosek: w tym budżecie model nie uczy się liczenia pętli nawet z bezbłędnego śladu.
   Ziaren 2 i 3 wtedy nie liczymy, bo nie zmienią tego wniosku. Liczby SW i SK z ziarna 1 podajemy
   wtedy tylko opisowo, bez rozstrzygania pytań 2 i 3.
5. W przeciwnym razie ziarna 2 i 3.

## Kryterium

Miara główna: trafność **wyniku** na całym teście (450 zadań). Zestawienie i rozstrzygnięcia liczy
`analiza.py` na R620. Przedział ufności: bootstrap po zadaniach testu (10 000 losowań, warstwowo po
części znanej i nowej, stałe ziarno) dla różnicy uśrednionej po ziarnach.

Wspólne warunki każdego pytania: różnica dodatnia w każdym z trzech ziaren, średnia co najmniej równa
progowi, średnia większa od odchylenia standardowego różnic między ziarnami i 95% przedział, który
nie obejmuje zera. Przedział z bootstrapu mierzy tylko niepewność doboru zadań, dlatego rozrzut
ziaren jest osobnym warunkiem. Bez kompletu trzech ziaren zestawienie niczego nie rozstrzyga.

O **przeniesieniu na nowe szablony** mówimy tylko wtedy, gdy na 150 zadaniach z szablonów nowych
średnia różnica wynosi co najmniej 3 punkty, a jej przedział nie obejmuje zera. Punktem odniesienia
jest tam lepszy z dwóch wyników M0 na tej części testu. W przeciwnym razie efekt opisujemy jako
„bez potwierdzonego przeniesienia”.

**Pytanie 1 — czy model uczy się z bezbłędnych danych (UG wobec punktu odniesienia).** Próg: 10 punktów
procentowych.

**Pytanie 2 — czy runda samouczenia w zapisie śladu poprawia model (SW wobec punktu odniesienia).**
Próg: 5 punktów. Jeśli SW w którymś ziarnie nie był trenowany (mniej niż 40 przykładów), odpowiedź
brzmi „nie: M0 za rzadko trafia w tym zapisie, żeby było z czego uczyć”.

**Pytanie 3 — czy sprawdzanie kroków poprawia dane (SK wobec SW).** Próg: 3 punkty. Uwaga do
interpretacji: SK ma nie więcej przykładów niż SW przy tej samej liczbie kroków, więc częściej je
powtarza, a filtr kroków może częściej odrzucać zadania trudniejsze. Różnica SK − SW miesza więc
jakość danych z ich liczbą i składem; dodatni wynik będzie przesłanką, a nie dowodem, że pomaga samo
sprawdzanie kroków. Niezależnie od tego podajemy, jaki odsetek przykładów SW ma
błędny ślad przy dobrym wyniku. Jeśli SK nie był trenowany we wszystkich ziarnach, pytanie zostaje
bez porównania, a odpowiedzią jest sam ten odsetek.

Czego wynik będzie dotyczył: jednej rodziny zadań, jednego modelu i tego budżetu.

## Czego E02 nie rozstrzyga

- Pytania głównego projektu (czy uczeń jest lepszym nauczycielem). Do niego można wrócić osobną kartą
  dopiero wtedy, gdy SW albo SK da przyrost.
- Czy nauka śladu pomaga w innych rodzinach zadań albo w swobodnym rozumowaniu.
- Czy przewaga UG bierze się z jakości danych, czy z ich liczby: UG ma 450 przykładów, a SW i SK tyle,
  ile M0 rozwiązał. Wszyscy mają tyle samo kroków, więc mniejsze zbiory są powtarzane częściej.

## Znane słabości

- Test „nowych szablonów” to tylko 3 szablony (po jednym na poziom), więc wynik na nich jest zgrubny.
- Ślad pokazuje stan na końcu obiegu, a nie każdą operację. Model może mieć dobry ślad i mimo to
  pomylić się w wyrażeniu z ostatniej linii programu (np. `rev % 100`).
- M0 nie widział tego zapisu. Jeśli w ogóle nie trzyma formatu, SW i SK mogą nie mieć danych; wtedy
  odpowiadamy tylko na pytanie 1.
- Model wyjściowy i limit tokenów w trybie rozumowania są takie jak w E00b, ale zestaw zadań jest nowy,
  więc liczb nie wolno porównywać z E00b wprost.
- Kartę i kod recenzował przed startem Gemini 4 Neon; uwagi i odpowiedzi są w
  `recenzje/2026-12-15-gemini-karta-e02.md`. Nie dodaliśmy wariantu SW zmniejszonego do rozmiaru SK
  (uwaga 7), więc pytanie 3 zostaje z zastrzeżeniem opisanym wyżej.

## Wynik

(dopisujemy po przebiegach)
