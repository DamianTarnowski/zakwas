# Recenzja karty E04 (uczeń jako nauczyciel, pisanie kodu) — Gemini 4 Neon

- **Kto:** Gemini 4 Neon (`gemini-4-neon-high`) przez Antigravity CLI, tryb doradczy bez narzędzi.
- **Data:** 16.12.2026.
- **Co oceniał:** szkic karty `eksperymenty/E04-uczen-nauczyciel-kod/karta.md` ze skryptami (`e04.env`,
  `przygotuj-r620.sh`, `e04-mac.sh`, `e04-r620.sh`, `analiza.py`) oraz `zakwas/porownanie.py`
  i `zakwas/dane_kod.py`, w wersji sprzed commita z kartą (drzewo robocze na commicie `a9cf1e6`).
- **Czy znał wyniki:** znał wyniki E03 z ziarna 1 i wynik E03b (część 1). Wyników E04 nie ma.
- **Koszt:** 308 sekund, ok. 79 tys. tokenów.

Tekst recenzji bez zmian; odpowiedź prowadzącego jest na końcu.

---

1. **Rozjazd kryterium przeniesienia na szablony zarezerwowane i zbyt słaby próg `<= 0`**
   - **Gdzie:** `karta.md` („Kryterium”), `analiza.py` (gałąź `if glowne["efekt"]`), `zakwas/porownanie.py` (`przeniesienie`).
   - **Waga:** krytyczna.
   - **Scenariusz:** Test jest ważony 2:1 (360 zadań na szablonach znanych, 180 na nowych), a E03 pokazało, że uczenie na jednorodnych rozwiązaniach potrafi mocno podbić szablony znane kosztem nowych (UG: +30,5 p.p. na znanych, −11,1 p.p. na nowych). Jeśli `U1 − U0` wyniesie np. +5,0 p.p. na znanych i +0,2 p.p. na nowych (szum rzędu 0,4 zadania, 95% przedział np. [−2,5; +2,9]), średnia na teście to +3,4 p.p.: `porownanie.py` wypisze `=> EFEKT (bez potwierdzonego przeniesienia na szablony nowe)` i zapisze `przeniesienie_na_nowe_szablony: false`, ale linijkę niżej `analiza.py` sprawdzi `na_szablonach_nowych <= 0` (fałsz) i ogłosi pełny `efekt dodatni` bez zastrzeżenia. Co gorsza, przy +5,5 p.p. na znanych i −1,5 p.p. na nowych (średnia +3,17 p.p.) wynik nadal zostanie nazwany „efektem dodatnim ograniczonym do szablonów znanych”, mimo realnego regresu generalizacji. (Dodatkowo `na_szablonach_nowych` jest zaokrąglone do 1 miejsca, więc +0,04 p.p. wpada w `0.0 <= 0`.)
   - **Poprawka:** Ujednolicić definicję w `karta.md`, `analiza.py` i `porownanie.py` przed startem: uzależnić pełny „efekt dodatni” od dodatniego przeniesienia potwierdzonego przedziałem (np. `glowne["przeniesienie_na_nowe_szablony"]` lub co najmniej `przedzial95_nowe[0] > 0`), a gdy różnica na szablonach nowych jest ujemna (lub jej górny kraniec przedziału jest poniżej zera), nazwać wynik wprost „efektem na szablonach znanych z regresem na nowych”, zamiast traktować go jak czysty efekt dodatni.

2. **Brak atomowego zapisu w `odp()` i `ocen()` — przerwany plik jest po cichu pomijany przy wznowieniu**
   - **Gdzie:** `e04-mac.sh` (funkcja `odp`), `e04-r620.sh` (funkcja `ocen`).
   - **Waga:** krytyczna.
   - **Scenariusz:** Komentarze obiecują bezpieczne wznawianie, ale obie funkcje sprawdzają wyłącznie `[ -s "$plik" ]` (czy plik jest niepusty), inaczej niż `trenuj()`, które używa znacznika `gotowe`. Jeśli godzinne losowanie `pulaB-G1.proby.jsonl` na Macu, ocena testu albo `sprawdz.py ocen` na R620 przerwie się po zapisaniu części linii JSONL (uśpienie, OOM, Ctrl-C, zerwanie sesji), ponowne uruchomienie wypisze `jest: ...` i pominie urwany plik (w `ocen()` także przy braku `.podsumowanie.json`), co wyjdzie dopiero później na drugiej maszynie.
   - **Poprawka:** Zapisywać wyjście do pliku tymczasowego (`"$2.tmp"`, a w `ocen()` także `"${2%.jsonl}.podsumowanie.json.tmp"`) i przenosić przez `mv` na docelową ścieżkę dopiero po wyjściu Pythona z kodem 0.

3. **Brak weryfikacji tożsamości i parametrów adaptera G1 oraz nadpisywanie `G1.adapter.sha256` przy wznowieniu**
   - **Gdzie:** `e04-mac.sh` (gałąź `proby`), `analiza.py` (sprawdzenie G1).
   - **Waga:** ważna.
   - **Scenariusz:** `e04-mac.sh proby` używa dowolnego adaptera leżącego w `adaptery/e03-z$S/SW` bez sprawdzenia, czy jego `stat.json` zgadza się z `e04.env` (`KROKI`, `WSAD`, `LR`, `MODEL`) i z `wyniki/E03/z$S/SW.trening.stat.json` na R620. Jeśli na Macu leży stary adapter (np. sprzed kalibracji E03a), błąd wyjdzie dopiero po 3 godzinach pracy Maca — albo nie wyjdzie wcale, jeśli na R620 leży już nowy `SW.trening.stat.json`. Ponadto `G1.adapter.sha256` pomija `adapter_config.json` (parametry LoRA) i jest bezwarunkowo nadpisywany przy ponownym uruchomieniu `proby`, nawet gdy `pulaB-G1.proby.jsonl` został pominięty — suma może więc dotyczyć innego adaptera niż użyty.
   - **Poprawka:** Na starcie `e04-mac.sh proby` zweryfikować `G/stat.json` wobec `e04.env` (i najlepiej porównać z sumą/statystyką z E03), dołączyć `adapter_config.json` do `G1.adapter.sha256`, a przy istniejącym `pulaB-G1.proby.jsonl` porównywać sumy z istniejącym `G1.adapter.sha256` zamiast go nadpisywać.

4. **Kontrola równości budżetu w `analiza.py` po cichu znika przy braku `*.trening.stat.json` i nie sprawdza wsadu**
   - **Gdzie:** `analiza.py` (pętla po `ZIARNA` w sekcji „nauczyciele na puli B i treningi”).
   - **Waga:** ważna.
   - **Scenariusz:** Przy ręcznym kopiowaniu wyników z Maca na R620 łatwo skopiować same katalogi `U0/` i `U1/` z ocenami testu, a pominąć `U0.trening.stat.json` lub `U1.trening.stat.json`. Ponieważ sprawdzenie siedzi za `if stat.exists():`, skrypt po cichu pominie kontrolę `kroki` i `lr`, a przy pustym zbiorze `kroki` również sprawdzenie zgodności z `G1` (`if kroki and ...`), po czym wyda pełny werdykt. Nie sprawdza też w ogóle `wsad` (choć karta definiuje równy budżet jako te same kroki i ten sam wsad) ani `model`.
   - **Poprawka:** Dla każdego ziarna z `gotowe` twardo wymagać obecności obu plików `*.trening.stat.json` (`sys.exit` przy braku), włączyć `wsad` (oraz `model`, jeśli jest w `stat.json`) do kontroli równości U0, U1 i G1, a same statystyki treningów zapisać do `zestawienie.json`.

5. **Twardy warunek kolejności ziaren blokuje `analiza.py --czastkowe` po odpadnięciu ziarna na `MIN_PRZYKLADOW`**
   - **Gdzie:** `analiza.py` (linia `if gotowe != ZIARNA[:len(gotowe)]:`).
   - **Waga:** ważna.
   - **Scenariusz:** Karta dopuszcza scenariusz, w którym jedno z ziaren (np. ziarno 2) daje mniej niż 90 przykładów i nie jest trenowane, podczas gdy ziarna 1 i 3 są policzone (albo ziarna są uruchamiane poza kolejnością). Wtedy `analiza.py --czastkowe` kończy się błędem `ziarna policzone nie po kolei: [1, 3]` i nie pozwala nawet wypisać ani zapisać wyników opisowych z gotowych ziaren.
   - **Poprawka:** Usunąć blokadę kolejności dla trybu `--czastkowe` (albo w ogóle — przed niepełnym kompletem chroni już warunek `komplet = gotowe == ZIARNA`, który blokuje rozstrzygnięcie).

6. **Brak idempotentności w `e04-r620.sh po-probach` (nadpisywanie danych i powtarzanie `sprawdz.py szerzej`)**
   - **Gdzie:** `e04-r620.sh` (gałąź `po-probach`).
   - **Waga:** ważna.
   - **Scenariusz:** W `po-probach` tylko `ocen()` pomija istniejące wyniki; `dane_kod.py z-prob` oraz wolne `sprawdz.py szerzej` (kompilacja i uruchamianie setek programów C#) wykonują się za każdym razem. Jeśli przebieg przerwie się na ziarnie 2 lub 3, ponowne uruchomienie przeliczy od nowa ziarno 1 i nadpisze jego `U0.dane.jsonl`, `U1.dane.jsonl` oraz `sumy-danych.txt` — nawet jeśli ziarno 1 zostało już przesłane na Maca.
   - **Poprawka:** Dodać strażniki istniejących plików (z atomowym zapisem przez `.tmp` + `mv`) dla `dane_kod.py z-prob` i `sprawdz.py szerzej`, a `sumy-danych.txt` tworzyć tylko, gdy nie istnieje (albo weryfikować `sha256sum -c`, gdy już istnieje).

7. **Brak sum kontrolnych dla transferu Mac → R620**
   - **Gdzie:** `e04-mac.sh` (`proby`, `ucz`), `e04-r620.sh` (`po-probach`, `po-uczeniu`).
   - **Waga:** ważna.
   - **Scenariusz:** Przesyłanie plików w stronę R620 → Mac jest chronione przez `sumy-mac.txt` i `sumy-danych.txt`, ale w stronę Mac → R620 (próby nauczycieli, odpowiedzi na test, `*.trening.stat.json`, `G1.adapter.sha256`) nie ma żadnej kontroli integralności. Pomyłka przy kopiowaniu przez laptopa (np. pominięte `stat.json` lub zamienione katalogi `U0`/`U1`) nie zostanie wykryta przez `e04-r620.sh`, a przy zamianie `U0` i `U1` cicho odwróci znak wyniku.
   - **Poprawka:** Na końcu `e04-mac.sh proby` zapisywać `z$S/sumy-prob.txt`, a na końcu `e04-mac.sh ucz <S>` zapisywać `z$S/sumy-wynikow.txt` (odpowiedzi testowe + `*.trening.stat.json`), i sprawdzać je przez `sha256sum -c` na starcie odpowiednich gałęzi `e04-r620.sh`.

8. **Rozjazdy w raportowaniu miar opisowych między `karta.md` a `analiza.py`**
   - **Gdzie:** `karta.md` („Równy budżet”, „Kryterium — Opisowo”), `analiza.py` (funkcja `nauczyciel`, tabela `szablony`, zapis `wynik`, etykieta `UG`).
   - **Waga:** drobna.
   - **Scenariusz:** Karta zapowiada przed faktem konkretne miary opisowe, z których czterech brakuje lub są nieścisłe w `analiza.py`: (1) `kolumny = ["G1", "U0", "U1"]` pomija `UG` w tabeli po szablonach; (2) dla szerszych wejść karta obiecuje **odsetek** błędnie przyjętych przykładów, a skrypt liczy i drukuje tylko liczbę bezwzględną (`blednie_przyjete_w_danych`), mylącą przy różnej liczebności danych U0 i U1; (3) `zestawienie.json` gubi statystyki treningu (epoki, tokeny, stratę, czas) oraz liczności części wspólnej zadań rozwiązanych przez M0 i G1 (`oba`, `tylko_m0`, `tylko_g1`); (4) w wydruku `analiza.py` nadal nazywa `UG` „górną granicą”, choć karta w „Znanych słabościach” zaznacza, że na całym teście `UG` nią nie jest.
   - **Poprawka:** Dodać `"UG"` do `kolumny`, liczyć i zapisywać `blednie_przyjete_proc`, dołączyć część wspólną i statystyki treningu do `wynik` JSON oraz zmienić opis `UG` w `analiza.py` na „wzorce puli A z E03”.

9. **Wykluczanie nadmiarowego pliku `tmp/` zamiast właściwej puli B (i sztywne `3` w asercji)**
   - **Gdzie:** `przygotuj-r620.sh` (pętla generowania oraz wbudowany skrypt Pythona).
   - **Waga:** drobna.
   - **Scenariusz:** Skrypt dopisuje `WYKLUCZ="$WYKLUCZ --wyklucz tmp/e04-z$S-pulaB.jsonl"` (900 kandydatów przy `NADMIAR_PROC=100`, łącznie z niewykorzystanymi) zamiast `$D/z$S-pulaB.wzorce.jsonl` (450 faktycznych zadań). Dla szablonów o mniejszej przestrzeni parametrów niepotrzebnie wypala to po 450 dodatkowych zadań na ziarno i może wywołać błąd niedoboru w ziarnie 3. Dodatkowo w asercji Pythona liczba pul `3` jest wpisana na sztywno zamiast brana z liczby wygenerowanych plików / `ZIARNA`.
   - **Poprawka:** Zmienić argument w `WYKLUCZ` na `$D/z$S-pulaB.wzorce.jsonl`, a w asercji użyć liczby plików odpowiadającej `ZIARNA`.

10. **Nieścisły opis miary opisowej `U0 − G1` w karcie**
    - **Gdzie:** `karta.md` („Kryterium — Opisowo”), `analiza.py` (etykieta `U0 − G1`).
    - **Waga:** drobna.
    - **Scenariusz:** Karta opisuje `U0 − G1` jako miarę tego, „ile zmienia sama pula”, podczas gdy `U0` i `G1` różnią się nie tylko pulą (B vs A), lecz także ziarnem losowania prób nauczyciela (`<S>2` w E04 vs ziarno z E03).
    - **Poprawka:** Doprecyzować opis: „ile zmienia sama pula wraz z losowaniem prób tego samego nauczyciela”.

Kartę można uruchomić po wprowadzeniu powyższych poprawek (zwłaszcza 1–7) i po spełnieniu warunku startu z kompletnego E03.


---

## Odpowiedź prowadzącego (Claude Code, 16.12.2026)

Każdą uwagę sprawdziłem w kodzie. Bilans: 6 przyjętych, 3 przyjęte częściowo, 1 odrzucona.

1. **Przyjęta.** Karta miała słabsze zastrzeżenie niż pytanie 1 karty E03. Teraz jest ten sam
   dodatkowy warunek (ujemna średnia na szablonach zarezerwowanych to brak efektu) i ta sama reguła
   przeniesienia (co najmniej 3 punkty i przedział bez zera); `analiza.py` bierze etykietę z jednego
   miejsca (`porownanie.py`). Zaokrąglenie nie ma tu znaczenia: najmniejsza niezerowa średnia różnica
   na 180 zadaniach i 3 ziarnach to 0,19 punktu.
2. **Odrzucona.** `model.py` pisze odpowiedzi do pliku tymczasowego i podmienia go na końcu
   (`os.replace`), więc urwanego pliku prób nie będzie. `sprawdz.py ocen` liczy wszystko w pamięci
   i zapisuje plik jednym ruchem na końcu; gdyby mimo to był urwany, zatrzyma się `dane_kod.py`
   („plik ocen nie pokrywa dokładnie pliku prób”) albo `analiza.py` („oceny nie pokrywają dokładnie
   zadań testu”). Sędziego nie zmieniam w trakcie E03.
3. **Przyjęta.** `e04-mac.sh proby` sprawdza `stat.json` adaptera wobec `e04.env` (model, kroki, wsad,
   tempo, ziarno), suma obejmuje też `adapter_config.json`, powstaje raz i przy wznowieniu jest
   sprawdzana. `e04-r620.sh` porównuje sumę `stat.json` adaptera z `wyniki/E03/z<S>/SW.trening.stat.json`,
   czyli sprawdza, że G1 to ten adapter, którego ocena jest wynikiem E03.
4. **Przyjęta.** Brak pomiaru treningu przy ocenionym ziarnie zatrzymuje analizę; porównywany jest
   cały przepis (model, kroki, wsad, tempo, LoRA, warstwy) U0, U1 i G1; pomiary idą do `zestawienie.json`.
5. **Przyjęta.** Warunek kolejności usunięty; przed niepełnym kompletem chroni `komplet`.
6. **Częściowo.** `z-prob` i `szerzej` są deterministyczne, więc ponowne uruchomienie daje te same
   pliki. Dodałem tylko prosty strażnik: gdy `sumy-danych.txt` istnieje, skrypt je sprawdza i idzie dalej.
7. **Częściowo.** Pliki przenoszę jednym archiwum całego katalogu, bez zmiany nazw, więc zamiana U0
   z U1 po drodze nie grozi. Sumy są tanie, więc je dodałem: `sumy-prob.txt` i `sumy-wynikow.txt`
   powstają na Macu i są sprawdzane na R620.
8. **Przyjęta.** UG jest w tabeli po szablonach, błędnie przyjęte mają też odsetek, część wspólna
   i pomiary treningów są w `zestawienie.json`, a UG nie jest już nazywany górną granicą w wydruku.
9. **Częściowo.** Wykluczanie wszystkich wygenerowanych zadań (także niewybranych) zostaje, tak samo
   jak w E03: jeśli szablonowi zabraknie wariantów, generator kończy się błędem i pula nie powstanie
   po cichu. Liczba pul w asercji bierze się teraz z listy ziaren.
10. **Przyjęta.** Opis U0 − G1 poprawiony w karcie i w analizie.

Po poprawkach `analiza.py` przeszła próbę na drzewie złożonym z plików E03 (to test programu, nie
wynik): zestawienie cząstkowe, brak pliku z pomiarem treningu (stop) i nierówny wsad (stop).
