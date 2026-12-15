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

Dopisane 15.12.2026. Kod przebiegu: commit `db29665`. Surowe odpowiedzi, dane treningowe i logi: R620
`/mnt/ssd/zakwas/wyniki/E02`, adaptery: Mac `~/zakwas/adaptery/e02-z{1,2,3}`, sumy kontrolne w
`sumy.txt`. Zestawienie liczy `analiza.py` (`wyniki/E02/zestawienie.json`).

### Rozstrzygnięcie

**Pytanie 1: brak efektu w rozumieniu karty.** Nauka ze śladów wzorcowych daje średnio +6,1 punktu
ponad punkt odniesienia przy progu 10. Przyrost jest dodatni w każdym ziarnie i odróżnialny od zera,
ale za mały. Przeniesienie na nowe szablony niepotwierdzone.

**Pytanie 2: nie.** Runda samouczenia w zapisie śladu pogarsza model średnio o 6,3 punktu.

**Pytanie 3: bez porównania.** SK nie był trenowany w żadnym ziarnie, bo M0 dał 3, 0 i 2 przykłady
z dobrym śladem. Odpowiedzią jest sam odsetek: filtr kroków usuwa albo zamienia 92,5%, 100% i 95,2%
przykładów SW, czyli prawie każda próba M0 z dobrym wynikiem ma błędny ślad.

| Wariant | Wynik (450 zadań) | Znane (300) | Nowe (150) | Dobry ślad i wynik | Bez `OUTPUT:` | Poziom 1 | Poziom 2 | Poziom 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| M0, zapis śladu | 1,1% | 0,3% | 2,7% | 0,0% | 97,8% | 2,7% | 0,7% | 0,0% |
| M0, rozumowanie (punkt odniesienia) | 15,8% | 21,7% | 4,0% | | 64,4% | 46,0% | 1,3% | 0,0% |
| UG, ziarno 1 | 21,1% | 28,0% | 7,3% | 18,9% | 2,7% | 38,7% | 4,0% | 20,7% |
| UG, ziarno 2 | 20,2% | 28,7% | 3,3% | 15,6% | 2,2% | 34,0% | 5,3% | 21,3% |
| UG, ziarno 3 | 24,4% | 32,0% | 9,3% | 20,4% | 3,3% | 47,3% | 5,3% | 20,7% |
| SW, ziarno 1 | 6,4% | 8,3% | 2,7% | 0,2% | 34,0% | 14,7% | 2,0% | 2,7% |
| SW, ziarno 2 | 11,3% | 16,0% | 2,0% | 0,0% | 14,9% | 17,3% | 8,7% | 8,0% |
| SW, ziarno 3 | 10,7% | 13,3% | 5,3% | 0,2% | 19,8% | 19,3% | 5,3% | 7,3% |

| Pytanie | Różnice po ziarnach | Średnia | Próg | Odchylenie między ziarnami | 95% przedział | Nowe szablony |
|---|---|---:|---:|---:|---|---|
| 1: UG − odniesienie | +5,3 / +4,4 / +8,7 | +6,1 | 10 | 2,2 | [+2,9; +9,3] | +2,7, przedział [−1,6; +6,7] |
| 2: SW − odniesienie | −9,3 / −4,4 / −5,1 | −6,3 | 5 | 2,7 | [−9,4; −3,3] | −0,7, przedział [−4,0; +2,2] |

Dane i treningi: UG 450 przykładów, 120 kroków, 2,13 przejścia przez dane, strata ok. 0,5 → 0,10–0,15,
17 minut. SW 40, 48 i 42 przykłady (próg 40), 120 kroków to 20–24 przejścia, strata → 0,00–0,02,
24–25 minut. Próby M0 na puli (450 zadań × 4): zadania z choć jednym dobrym wynikiem 8,9%, 10,7%, 9,3%.

### Co z tego widać

Liczby po szablonach i przykłady błędów w tej części są opisem, liczonym pomocniczym skryptem z tych
samych plików, poza `analiza.py`. Niczego nie rozstrzygają.

- Zysk UG siedzi w zadaniach poziomu 3, których M0 nie rozwiązywał wcale: 0% → 21% we wszystkich
  ziarnach (Collatz średnio 44%, maksimum tablicy 47%, odwracanie cyfr 49%). Na poziomie 1 UG jest
  średnio słabszy od swobodnego rozumowania M0 (40% wobec 46%), na poziomie 2 prawie nic nie umie (5%).
- Model nauczył się zapisu (97% odpowiedzi kończy się linią `OUTPUT:`, średnio 60–72 tokeny zamiast
  293) i prowadzenia licznika pętli, ale nie rachunku: myli się w dodawaniu i mnożeniu, pomija `if`
  i `break`. W 31–40% zadań błędna jest już pierwsza linia śladu.
- Wynik idzie za śladem. Dobry wynik przy złym śladzie to 10–21 zadań z 450, dobry ślad przy złym
  wyniku 9–19 (głównie odwracanie cyfr: ślad dobry w 92–100%, wynik w 23–77%, bo zostaje wyrażenie
  z ostatniej linii, jak przewidziała karta).
- Szablony nowe z poziomu 2 i 3 (`break`, Fibonacci) mają 0–4%. Przyrost na nowych (+2,7 punktu)
  pochodzi z jednego szablonu poziomu 1 (pętla `while` z licznikiem: 10% → średnio 18%).
- SW uczy się na pamięć 40–48 przykładów prozy M0 z dobrym wynikiem (strata do zera) i wychodzi
  z tego model gorszy od M0 w trybie rozumowania (lepszy tylko od M0 w zapisie śladu, który ma 1,1%).
  To ten sam kierunek co w E00b i E00c, tylko wyraźniejszy, bo danych jest kilka razy mniej (tam 372
  przykłady). Dobry ślad z dobrym wynikiem ma 0–1 zadanie z 450.
- Ziarno 1 przeszło regułę stopu o 0,3 punktu. Ziarno 2 samo by jej nie przeszło (+4,4).

### Odstępstwa od karty

1. Ok. 16:50–16:56 Mac mini i R620 zrestartowały się jednocześnie (zanik zasilania). Ziarno 2 było
   skończone 16 minut wcześniej, ziarno 3 zostało przerwane w trakcie prób M0. Usunąłem niepełny plik
   prób i osieroconą blokadę `bez-gemmy.lock` i policzyłem ziarno 3 od początku tym samym skryptem
   i z tymi samymi ziarnami losowania; nic z przerwanego przebiegu nie weszło do wyniku. Logi:
   `e02-z23.log` (przerwany) i `e02-z3b.log`.
2. Po restarcie dysk `/mnt/ssd` na R620 wymagał naprawy systemu plików (wykonana poza tym projektem).
   Po naprawie sumy zamrożonych zadań i wzorców zgadzają się z `sumy.txt`, a pliki wyników na R620,
   laptopie i Macu są identyczne (62 pliki).
3. Czas Maca ze zdjętą gemmą: ok. 3 godziny 50 minut (próba dymna 3 minuty, M0 9, ziarna 67, 65 i 67,
   przerwane ziarno 3 ok. 20). W budżecie 5 godzin; Damianowi przy wyborze pomysłu podałem 2–3 godziny.
4. SW w ziarnie 1 miał dokładnie 40 przykładów, czyli równo próg. Trenowany zgodnie z regułą.
5. Rozkład po szablonach i analiza błędów śladu nie były zapowiedziane w karcie (patrz wyżej).

### Co dalej

E02 nie daje podstawy do powrotu do pytania głównego: karta wiązała go z przyrostem SW albo SK,
a SW szkodzi. Wybór kierunku należy do Damiana.
