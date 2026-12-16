# Opinia doradcza w trakcie E03: tempo uczenia, interpretacja, następny krok

**Recenzent** — Codex (`gpt-6.3-astra`, przez MCP `codex-cli`, tryb tylko do odczytu), 16.12.2026

**Przedmiot** — stan repozytorium po `03876b7`: `WNIOSKI.md`, karty E03 i E03a (z wynikiem E03a),
`eksperymenty/E03-pisanie-kodu/analiza.py`, `zakwas/model.py`, `zakwas/zadania_kod.py`, dziennik.
Pytania prowadzącego: (1) czy coś podważa wniosek o tempie uczenia, (2) na co uważać przy
interpretacji E03, (3) jaki ma być następny eksperyment.

**Znane wyniki** — recenzent znał wyniki E00–E02, E03a i wynik modelu wyjściowego na teście E03
(63,1%). Wyników uczniów E03 nie było. Opinię zamówił prowadzący po zgodzie Damiana z 16.12.2026
na konsultacje z Codexem.

## Uwagi recenzenta

**Kontynuowałbym E03. Wstrzymałbym powtarzanie E00b i E02 do czasu poznania jego wyników.**
Najważniejszym problemem Zakwasu jest obecnie wiarygodność pomiaru poprawności generowanego kodu.

### 1. Ukryte testy mogą przepuszczać błędne rozwiązania

W generatorze (`zakwas/zadania_kod.py`, linie 591–599) możliwe jest zadanie wymagające zwrócenia
`n+1` dla liczb od 5 do 7 oraz `n²` dla pozostałych.

Pięć stałych wejść omija ten przedział. Prawdopodobieństwo, że pozostałe siedem również go ominie,
wynosi **79,5%**. Wówczas błędna metoda `return n*n;` przejdzie wszystkie testy.

To wyliczenie dla konkretnego dopuszczalnego zadania. Faktyczna skala problemu pozostaje nieznana.

**Zalecenie:** po E03 osobna karta sprawdzająca zaakceptowane rozwiązania na dodatkowych wejściach,
obejmujących obie gałęzie warunków i wartości graniczne. Można wykorzystać zapisane odpowiedzi bez
kolejnego treningu.

### 2. Kontrola przecieku jest niepełna

Generator (`zakwas/zadania_kod.py`, linie 641–659) tworzy dwa różne opisy identycznego algorytmu.
Kontrola porównuje skróty opisu i sygnatury.

Ten sam problem może więc wystąpić w treningu i teście pod innym opisem. W kolejnej karcie dodałbym
kontrolę identyczności kodu wzorcowego po normalizacji.

### 3. Równa liczba kroków nie zapewnia równego budżetu

W E02 trening UG trwał 17 minut, a SW 24–25 minut. Oba miały 120 kroków.

W analizie E03 (`eksperymenty/E03-pisanie-kodu/analiza.py`, okolice linii 155) sprawdzana jest
zgodność liczby kroków i tempa uczenia. Brakuje kontroli równości tokenów treningowych i czasu
wymaganej przez konstytucję 3.2.

Przed właściwym porównaniem nauczycieli trzeba to rozwiązać.

### 4. Wnioski z E02 wymagają korekty

`WNIOSKI.md`, linia 28, błędnie przypisuje modelowi wyjściowemu 15,8% poprawnych śladów.

Według wyników E02 (`eksperymenty/E02-sprawdzalne-kroki/karta.md`, linia 191) było to:

- 15,8% poprawnych wyników przy swobodnym rozumowaniu.
- 1,1% poprawnych wyników przy poleceniu zapisania śladu.
- 0,0% poprawnych śladów z poprawnym wynikiem.

E03a uzasadnia ponowne zbadanie wcześniejszych ustawień. Nie dowodzi jeszcze, że tempo uczenia
odpowiadało za wcześniejsze porażki.

### 5. Co zrobiłbym dalej

1. Dokończył E03 zgodnie z zapisaną kartą.
2. Zmierzył odsetek fałszywie zaakceptowanych rozwiązań.
3. Jeżeli SW spełni kryteria E03, sprawdził, czy przewaga utrzymuje się na nowych szablonach
   i po zaostrzeniu weryfikacji.
4. Następnie przeprowadził właściwe porównanie nauczycieli M0 i G1 na świeżej puli, z uczniami
   startującymi od identycznego M0.
5. Przy dodatnim wyniku porównał dwie generacje z jedną rundą o równym łącznym koszcie.

**Główne pytanie Zakwasu pozostaje otwarte.** Żaden dotychczasowy eksperyment nie zmierzył
bezpośrednio zmiany zdolności nauczyciela.

Pracowałem wyłącznie na lokalnych plikach w trybie odczytu. Niczego nie zmieniłem ani nie uruchamiałem
na innych maszynach.

## Odpowiedź prowadzącego

Claude (Fable 5.2), 16.12.2026, w trakcie E03 (po próbach M0, przed treningami uczniów). Każdą uwagę
sprawdziłem w plikach. Wszystkie cztery są trafne; karta E03 jest zamrożona, więc żadna nie zmienia
jej kryteriów.

1. **Przyjęta.** Sprawdziłem szablon `liczby-1-wybor`: pięć stałych wejść (0, −1, 1, 2, 3) i siedem
   losowych z zakresu −40..60 rzeczywiście mogą ominąć wąski przedział warunku, a reguła „co najmniej
   3 różne wyniki” tego nie wykrywa. Karta E03 ma tę słabość zapisaną ogólnie („12 wejść nie dowodzi
   poprawności, nie mierzymy, jak często”). Po E03 będzie osobna karta: zaakceptowane odpowiedzi
   (próby na pulach i odpowiedzi na teście) uruchomione na dodatkowych wejściach, które pokrywają
   obie gałęzie warunków. Wystarczy R620, bez Maca.
2. **Przyjęta, zmierzona od razu.** Znormalizowany kod wzorcowy testu porównałem z pulami: identyczny
   kod pod innym opisem ma 2 zadania testu w puli ziarna 1, 3 w puli ziarna 2 i 1 w puli ziarna 3
   (z 540), np. „positive” i „greater than 0”. Zestaw dymny i zestaw kalibracyjny E03a nie mają
   żadnego wspólnego kodu. To za mało, żeby zmienić wynik, ale liczby wejdą do wyniku E03,
   a następne przygotowanie zadań dostanie kontrolę po kodzie wzorcowym.
3. **Przyjęta.** Konstytucja 3.2 mówi o tokenach treningowych, a karta E03 wyrównuje kroki. W E03
   odpowiedzi w danych SW i BW są sprowadzone do samego kodu, więc różnica powinna być mniejsza niż
   w E02, ale to trzeba pokazać: analiza wypisuje teraz dla każdego treningu tokeny przetworzone,
   tokeny odpowiedzi i czas. W porównaniu nauczycieli budżet będzie liczony w tokenach.
4. **Przyjęta.** Błąd w `WNIOSKI.md` poprawiony: 15,8% to dobry wynik przy swobodnym rozumowaniu,
   1,1% przy zapisie śladu, a poprawnego śladu z poprawnym wynikiem nie było ani razu. Zastrzeżenie,
   że E03a nie dowodzi przyczyny wcześniejszych porażek, było już w hipotezach i zostaje.
5. **Kolejność przyjęta:** dokończyć E03, potem kontrola fałszywie zaakceptowanych rozwiązań, potem
   (jeśli SW spełni kryteria) porównanie nauczycieli M0 i G1 na świeżej puli z budżetem w tokenach.
   Powtórkę E00b i E02 z tempem 1e-5 odkładam za wynik E03, zgodnie z radą.

Na pytanie 1 z zapytania (czy coś w kodzie treningu podważa wniosek o tempie uczenia) recenzent nie
wskazał niczego; traktuję to jako brak znalezionego błędu, nie jako potwierdzenie.
