# Zakwas — zasady pracy w tym repo

Najpierw przeczytaj [KONSTYTUCJA.md](KONSTYTUCJA.md). Jest nadrzędna wobec tego pliku i wobec pomysłów
z rozmów. Zmienia ją tylko Damian.

## Skrót dla agenta

- Z Damianem po polsku.
- Zanim uruchomisz przebieg, musi istnieć karta eksperymentu w repozytorium (konstytucja, punkt 3.1).
- Trening i generowanie małym modelem: Mac mini (`ssh macmini`). Przed treningiem zdejmij z pamięci
  `gemma4:26b`, po treningu ją przywróć, bo korzystają z niej inne narzędzia.
- Weryfikacja i ewaluacja: R620, pliki robocze w `/mnt/ssd/zakwas`. Po przebiegu posprzątaj.
- Na laptopie nie trenujemy i nie puszczamy długich przebiegów.
- Żadnych atrap modeli w testach pętli.
- Wagi, adaptery i surowe wyniki nie idą do gita.
- Każdy przebieg dostaje linię w `dziennik.md`, także nieudany.
- Wnioski ogólne spisujemy w `WNIOSKI.md`: po każdym eksperymencie i po każdej rzeczy, która zmienia
  sposób pracy, prowadzący dopisuje tam, co z tego wynika dla całego projektu (ze źródłem i siłą wniosku).
- Nie buduj panelu, bazy ani orkiestracji, dopóki konstytucja tego nie dopuszcza (punkt 3.9).
- Repozytorium jest publiczne od 18.12.2026 (github.com/DamianTarnowski/zakwas; konstytucja, wersja 3). Nie wpisuj do plików ani do opisów
  commitów adresów, nazw kont, kluczy ani danych rozliczeniowych poza kosztem przebiegu.
- Warstwa angielska (`README.md`, `REPORT.md`, `docs/effects.svg`) streszcza zapis polski. Gdy eksperyment
  zmienia wnioski, prowadzący poprawia ją w tym samym commicie co `WNIOSKI.md`.

## Kto prowadzi i jak pracują inne modele

- **Prowadzący od 15.12.2026: Claude Code.** Tylko prowadzący zmienia karty, kod i dziennik, uruchamia
  przebiegi i zajmuje maszyny (konstytucja, sekcja 9). Zmienia to Damian.
- Jesteś innym modelem i masz ocenić projekt: napisz jeden plik `recenzje/RRRR-MM-DD-model-temat.md`
  (kto, wersja, data, oceniany commit, czy znasz wyniki; uwagi ponumerowane). Niczego innego nie
  zmieniaj i niczego nie uruchamiaj na Macu ani na R620.
- Masz wykonać kawałek pracy: potrzebne jest zlecenie w `zlecenia/`, osobna gałąź `praca/model-temat`
  i notatka z wykonania w pliku zlecenia. Na `main` scala prowadzący.
- Prowadzący odpowiada na każdą recenzję na końcu jej pliku. Praca wskazana w recenzji jest
  niesprawdzona, dopóki ktoś z nas jej nie otworzy.

## Miejsca na maszynach

- Mac mini: wszystko w `~/zakwas` (środowisko, modele, adaptery, logi). Każde obciążenie GPU uruchamiaj
  przez `bez-gemmy.sh`: zdejmuje gemmę, pilnuje blokady `~/zakwas/bez-gemmy.lock` i przywraca gemmę.
- R620: `/mnt/ssd/zakwas/tmp` to pliki robocze do sprzątnięcia po przebiegu. `/mnt/ssd/zakwas/dane`
  (zadania i wzorce) oraz `/mnt/ssd/zakwas/wyniki/<eksperyment>` (surowe odpowiedzi i oceny) zostają,
  bo wskazuje na nie dziennik.
- Mac nie ma klucza do R620. Pliki między nimi przenosi laptop.

