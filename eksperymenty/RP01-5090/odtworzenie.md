# Nocny sprawdzian na CUDA i sędzia C#

Skład wejść jest taki sam jak w [AZ01](../AZ01-transfer-csharp/odtworzenie.md).
Dodatkowo potrzebne są adaptery U1w z E05 dla pul 4, 5 i 6. Oryginały są na Macu.
Zawartość sprawdzić względem sum E03 i E05. Wspólny katalog RP01 poza Git ma
podkatalogi `adaptery/e03-z{1,2,3}/UG`, `adaptery/e05-z{4,5,6}/{G1,U0,U1,U1w,D}`
z wagami i konfiguracją oraz `azure-reference` z rozpakowanym, zweryfikowanym
archiwum AZ01-T. W pliku `adapters.sha256` są pary skrót–ścieżka względem tego katalogu.

## Maszyna generująca

- Jedna RTX 5090 Community, 30 GB dysku tymczasowego, brak dodatkowego woluminu, obraz
  `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404`, tylko SSH na 22/tcp. Każdorazowo
  sprawdzić cenę i dostępność na koncie. Ustawić czas zatrzymania po stronie dostawcy.
  Nie przekazywać klucza prywatnego, tokenu API, katalogu domowego ani danych z innych
  projektów. Nie wolno zakładać, że stan RUNNING oznacza udany start obrazu. Sprawdzić
  dziennik systemowy, bezpośrednie SSH, `nvidia-smi` i faktyczne przeniesienie warstw na GPU.
- Na kontrolerze `python stage.py KATALOG` tworzy paczkę pilota. Wysyłamy i sprawdzamy
  sumę archiwum przed rozpakowaniem. W katalogu głównym próby na GPU uruchamiamy
  `bash init.sh`, następnie `.venv/bin/python gpu.py recheck M0 U1-z4`. Próba ma
  oryginalny tokenizer i wagi Q4_1. Zapisany skrót bazowych wag i adaptera musi się
  zgadzać ze skrótem z AZ01-T. Do sprawdzenia czasu służy `timing.py`, z dwoma
  argumentami będącymi katalogami AZ01-T i kopii dowodów RP01.
- Pełny sprawdzian wymaga dosłania pozostałych adapterów, weryfikacji
  `sha256sum --quiet -c adapters.sha256`, konwersji `.venv/bin/python gpu.py adapters`
  i `.venv/bin/python convert.py 3B`. W nocnej próbie transfer i konwersja przebiegały
  grupami. Wymagać zgodności wszystkich 15 powtarzanych konwersji z archiwum AZ01,
  a przy U1w sprawdzić zgodność każdej macierzy z oryginałem. Rejestrować skróty.
- Dla każdej grupy `.venv/bin/python gpu.py exam WARIANTY` i
  `.venv/bin/python gpu.py solve WARIANTY`. Użyte grupy w kolejności to M0 i para U0/U1
  puli 4, pary U0/U1 pul 5 oraz 6, dodatkowe 3B, następnie UG, G1, D, U1w po trzy
  ziarna. Format wariantu z adapterem np. `U1-z4`. Zestaw podstawowy powtarzamy
  w osobnym katalogu `detail` w trybie exam (RP01b). Odpowiedzi pierwotne zostają.
  Skrypty kontaktują się wyłącznie z lokalnym serwerem modelu na GPU.
- Przy zakończeniu pobrać odpowiedzi, statystyki, sumy i unikalne wagi, sprawdzić
  zawartość, dopiero potem usunąć własny pod. Potwierdzić brak maszyny i woluminu
  oraz sprawdzić saldo. Samo zatrzymanie nie stanowi dowodu, że usunięto dysk.

## Przeniesienie wyników

Na GPU nie uruchamiamy wygenerowanego kodu. Kontroler weryfikuje sumę paczki wyników
i rozpakowuje wyłącznie pliki danych przez `collect.py ARCHIWUM KATALOG SHA256`.
`exam_data.py KATALOG all` sprawdza każdą parę identyfikator–skrót promptu, liczniki
tokenów i kompletność. Przesyłać na R620 tylko ponownie zapisane rekordy i oryginalny
kod sędziego z repozytorium. Tryby `core` i `more` pozwalają zrobić to w dwóch częściach.

## Weryfikacja bez Azure

Własny prywatny katalog R620, znacznik `.rp-owner`, podkatalogi `evidence` oraz
`{named,solve,detail}/evidence`. W katalogu głównym umieścić `judge.py` z AZ01,
`questions.json` i `checks.json` ze zweryfikowanego podziału, `stand.py`, `score.py`
i `exam_data.py`. Wykonanie wymaga rzeczywistej izolacji. Sprawdzić w konfiguracji
bubblewrap brak interfejsu poza lokalnym, brak dostępu do danych i katalogów domowych,
brak praw administratora i brak specjalnych uprawnień procesu. Linux na R620 ma
SDK 11.0.101 pod `/usr/lib/dotnet`. Bezpiecznego zatrzymania wymaga każdy błąd izolacji.

Po weryfikacji sum i ścieżek rozpakować dane. Uruchamiać pojedyncze etapy z `nice -n 15`
i co najwyżej sześcioma procesami ocen. Nazwy plików `*.code` poniżej oznaczają
rzeczywisty kod wyjścia polecenia, zapisany przez powłokę uruchamiającą po zakończeniu
etapu. Nigdy nie tworzyć pliku z zerem, jeśli polecenie nie zakończyło się poprawnie.

1. `python3 stand.py` (stand.code) dopasowuje ścieżki i nieuprzywilejowaną piaskownicę
   do R620. Próby kontrolne i pełna kompilacja wszystkich sygnatur w obu warunkach.
2. `python3 score.py core 6` (exam1.code), potem `python3 score.py more 6` (exam2.code).
   Pamięć identycznych odpowiedzi ma klucz z rodzaju testu, ID i pełnego tekstu. Używamy jej
   tylko przy tych samych plikach pytań, sędziego i wersji środowiska. Każde oznaczenie
   błędu wykonania i limitu czasu wymaga sprawdzenia, czy zawiniła odpowiedź, czy środowisko.
3. Po pobraniu wyników `python exams.py KATALOG_GPU KATALOG_OCEN PODSUMOWANIE.json`.
   [RP08](../RP08-porownanie-kolekcji/karta.md) to oddzielne przeliczenie wykrytej
   wady publicznych asercji. Stosuje osobne ścieżki i nie nadpisuje pierwotnego wyniku.

Przy wznawianiu nie mieszać plików różnych badań ani nie wybierać najlepszej odpowiedzi.
Do scharakteryzowania innego przebiegu liczy się cały rozkład wyników i czas, bo nawet przy
temperaturze zero zdarzają się różnice tekstu.
