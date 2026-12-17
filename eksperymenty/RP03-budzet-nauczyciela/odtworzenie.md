# Odtworzenie RP03 i RP05

Wyniki są przypisane do konkretnych danych, a nie do wersji biblioteki pobranej pod
zmienną nazwą. Czyste repozytorium i pliki dowodowe są potrzebne razem.
Pierwotna wersja kodu treningu RP03 z kontrolami jest w `f17547d`. Przy RP05 wydzielono
nazwy wariantów i katalogi do `study.py`. Zmienna `ZAKWAS_STUDY` ma domyślną wartość
`RP03`. Przestawienie na `RP05` uruchamia drugi plan. Zbiory planów nie są wymienne.

## Trzy miejsca pracy

1. R620 trzyma wzorce, ukryte wejścia i oceny. Próba wymaga osobnego katalogu w
   `/mnt/ssd/zakwas/tmp`, praw do weryfikacji, działającego izolowanego sprawdzacza
   Zakwasu i kompletu E04/E05. Wartość pliku `.rp-owner` identyfikuje własny przebieg.
   Nie kopiować plików `*.wzorce.jsonl` poza R620.
2. Na GPU potrzebne są zweryfikowane wejścia i środowisko RP01 z plikami
   `generate.py`, `convert.py`, `e05/`, `hf/1.5B`, `weights/` i `bin/`.
   Tylko własny klucz publiczny SSH na koncie. Sprawdzić stan poda i limit czasu.
3. Laptop przenosi paczki danych i sprawdza sumy. Nie wykonuje odpowiedzi modeli.
   Odbiera tylko zwykłe pliki danych według listy dozwolonych nazw. Katalog `runs` nie
   jest śledzony przez Git.

## RP03

W katalogu R620 umieścić `prepare.py` i kopię `sumy.txt` z E05. Polecenie
`python3 -B prepare.py rp03-source` sprawdza archiwalne skróty. Odtwarza dokładnie
pierwsze zaakceptowane rozwiązania, sprawdza je z danymi uczniów E05 i tworzy również
dane z pierwszych dwóch prób oraz rozwiązania wzorcowe do treningu. Na GPU trafia
tylko `rp03-source/students.tgz`. Przed rozpakowaniem sprawdzić SHA-256 pobranego
pliku i listę zawartości. Odtworzony manifest zawartości porównać z zachowanym
`rp03/input.sha256`. Znaczniki czasu archiwum mogą się różnić.

W katalogu głównym próby na GPU umieścić skrypty treningowe i rozpakować sprawdzoną
paczkę. Przepis dla uruchomienia z bieżącym kodem, przy świeżym katalogu, jest poniżej.

```bash
export ZAKWAS_STUDY=RP03 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
bash environment.sh
sha256sum --quiet -c rp03/input.sha256
train-env/bin/python budget.py pilot
train-env/bin/python budget.py blocks
train-env/bin/python train.py 0
train-env/bin/python predict.py 0
for r in 1 2 3; do
  train-env/bin/python train.py "$r" && train-env/bin/python audit.py "$r" || exit 1
done
for r in 1 2 3; do
  train-env/bin/python predict.py "$r" || exit 1
done
```

Zachować pliki planów. Ponowne rozwiązanie problemu całkowitoliczbowego może spełnić
wszystkie ograniczenia innym rozkładem powtórzeń. Do ścisłego sprawdzenia istniejących
wyników używać już zapisanych planów z dowodów, wtedy pominąć polecenia `budget.py`.
W żadnej paczce nie ma drugiego wystąpienia tego samego przykładu. Dla każdej puli
i powtórzenia `audit.py` sprawdza identyczną liczbę tokenów na wejściu i wyjściu oraz
łącznie po dopełnieniu, wspólny skrót początkowych parametrów LoRA, różne wyniki
treningu i wszystkie macierze GGUF. Wariant W ma własne długości wzorców.

## RP05

`reserve.py` z katalogu RP05 tworzy na R620 `candidates/pool-c.jsonl`. Na GPU trafia tylko
ten plik, bez klucza odpowiedzi. `teachers.py` korzysta z pięciu nauczycieli, w tym
czterech rodzin gotowych adapterów z E05. Nie zamieniać ich na adaptery z RP03.
Polecenie `.venv/bin/python teachers.py` produkuje pliki prób w `rp05`.
Na laptopie uruchomić `publish_trials.py` z katalogiem odpowiedzi, wzorcowym plikiem
pytań bez testów i ścieżką wyjściową `trials.jsonl.gz`. Porównać SHA-256 na R620.
Przygotować tam `publish_trials.py`, `reserve.py` oraz `verify_teachers.py` obok plików
poprzednich prób. Weryfikacja `nice -n 15 python3 -B verify_teachers.py SUMA --workers 6`
używa tej samej piaskownicy. Jej wynikiem są oceny i paczka `candidates/data-c.tgz`
z samymi danymi do nauki i zabezpieczeniem przed przeciekiem.

Na GPU sprawdzić i rozpakować paczkę. Ustawić `export ZAKWAS_STUDY=RP05`, sprawdzić
`sha256sum --quiet -c rp05/input.sha256`. Użyć tego samego kodu treningowego, bez pilota.
W nocnym przebiegu osobna kopia skryptów leży pod `c/` i stamtąd wywoływane są
`c/budget.py blocks`, `c/train.py`, `c/audit.py` i `c/predict.py`. Wagi adapterów
mają unikalne nazwy, a programy nie działają jednocześnie na tej samej karcie.

## Kontrola wyników

`internal.py` z RP04 sprawdza skróty każdego polecenia wobec odpowiedniego M0. Dla
RP05 dodać `--third`. Na R620 w izolacji wywołać `grade_e05.py`, najpierw `mac` dla
kontroli danych historycznych, potem `0` dla RP04, `1`, `2`, `3` dla RP03 oraz
`c1`, `c2`, `c3` dla RP05. Każdy przebieg używa oznaczonego odpowiednio pliku
`answers-NAZWA.jsonl.gz` poza odczytem historycznym. Wszystkie próby na R620 wykonywać
po kolei z niskim priorytetem. Nie uruchamiać kompilacji bez izolacji. Błąd sędziego
lub niezgodność sumy blokuje interpretację.

Do analizy służy `paired.py` z nazwą badania, plikiem `internal-0.jsonl` z RP04 jako
źródłem bazowego M0, ścieżką wyjściową i trzema plikami ocen nowych uczniów. Dodatkowe
rozbicie daje `domains.py` z nazwą badania, ścieżką wyjściową i trzema plikami ocen.
`training_results.py` czyta plany oraz czasy z katalogu dowodowego danego badania.
`keep.py` weryfikuje zarchiwizowane tensory adapterów bez ich ładowania do modelu.
Po pobraniu wyników sprawdzić sumy i kompletność, a następnie zwolnić GPU i posprzątać
wyłącznie własny katalog roboczy na R620.
