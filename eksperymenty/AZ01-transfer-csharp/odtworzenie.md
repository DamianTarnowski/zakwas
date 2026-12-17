# Odtworzenie AZ01

Wykonanie wymaga osobnego, zatwierdzonego budżetu i maszyny. Ten katalog nie tworzy usług
w chmurze. Przebieg AZ01 korzysta z istniejących wag MLX. Nie trenuje nowych modeli.
Pliki z odpowiedziami i adapterami są poza Git.

## Materiał

1. W osobnym katalogu roboczym umieść skrypty z tego katalogu. Zainstaluj PyArrow na maszynie
   przygotowującej publiczne zadania i wywołaj `python prepare.py .`. Skrypt pobiera przypięty
   parquet i sprawdza jego SHA-256. W `questions.json` są tylko nazwa, identyfikator, sygnatura
   i treść z polecenia. Asercje z `checks.json` czyta wyłącznie sędzia. Zbiór ma 158 zadań.
2. Odtwórz ścieżki `adaptery/e05-z{4,5,6}/{U0,U1,G1,D}` oraz `adaptery/e03-z{1,2,3}/UG`.
   W każdym katalogu umieść pliki `adapters.safetensors` i `adapter_config.json`. Zweryfikuj
   skróty wag z `sumy.txt` odpowiednich eksperymentów. W `adapters.sha256` zapisz skróty
   i ścieżki względne 30 plików zgodnie z formatem `sha256sum`.
3. Dla pomiaru czasu umieść w `e05/` oba pliki `test-*.zadania.jsonl` z danych E05.
   Oryginalne wyniki i pomiary czasu z Maca pozostają lokalnie, poza maszyną generującą.
   Do raportu czasu służą `e05/test-{znane,nowe}.jsonl` i `e05/test-{znane,nowe}.jsonl.stat.json`.
   Dodatkowym odniesieniem jest `e05/U1-z4.test-nowe.jsonl`.

## Wykonanie na tymczasowej maszynie Linux

W AZ01-T zakończyły się próby techniczne oraz etap `time`. Etapów `core`, `more`
i `compare` nie uruchamiano. Po pomiarze uzupełniłem lokalny `report.py` o liczby zgodnych
tekstów adaptera. Wersja przesłana do VM w spisie skrótów kodu odpowiada rewizji `35c3129`.

Przebieg wykonano na Ubuntu 24.04 x86-64, D8as_v6 (4 rdzenie fizyczne, 8 vCPU), 32 GB RAM,
dysk 64 GiB. Katalog roboczy był dostępny wyłącznie dla użytkownika badania. Maszyna bez tożsamości
zarządzanej, w odrębnej sieci, z SSH na klucz ograniczonym do adresu stacji roboczej. W skryptach
`taskset` zakłada pary wątków 0/1, 2/3, 4/5, 6/7. Na innym sprzęcie należy to sprawdzić przez
`lscpu -e=CPU,SOCKET,CORE`.

- `bash setup.sh` przygotowuje środowisko, wagi i próby techniczne. W pierwszym wykonaniu
  przygotowanie bazy było równoległe z transferem adapterów. Dziennik w zleceniu opisuje
  kolejność i korektę limitu pliku tymczasowego. W repozytorium pozostaje poprawiona wersja.
- `bash measure.sh time` mierzy M0 na 540 poleceniach E05 i uruchamia dodatkową kontrolę U1.
- `bash measure.sh core` wykonuje podstawowe porównanie. `bash measure.sh more` dodaje D i G1.
  `bash measure.sh compare` uruchamia osobny model 3B. Każdy etap tylko w ramach budżetu.
- Zgromadź `evidence/` na stacji roboczej wraz z `questions.json` i katalogiem `e05/`.
  Do ponownego zsumowania wyników wystarczy Python bez wag, VM i bibliotek modelu.
  Użyj `python report.py timing KATALOG` oraz `python report.py exam KATALOG`.
- Po zweryfikowaniu transferu usuń wyłącznie własne zasoby, w tym dysk i adres IP.
  Kod analizy nie uruchamia wygenerowanego kodu C#.

## Co dokładnie jest porównywane

Model bazowy ma te same wagi MLX o skrócie z konfiguracji Maca. Kod rozpakowuje po osiem
4-bitowych wartości na liczbę 32-bitową od najmłodszych bitów
([format MLX](https://ml-explore.github.io/mlx/build/html/python/_autosummary/mlx.core.quantize.html)).
Dla [Q4_1](https://github.com/ggml-org/llama.cpp/blob/b13385/gguf-py/gguf/quants.py)
grupa 64 przechodzi w dwie grupy po 32 z tą samą skalą i przesunięciem FP16.
Skrypt sprawdza rekonstrukcję kodów i parametrów każdego bloku, próbki po odtworzeniu wartości
oraz wymiary zapisanego modelu. Macierze adaptera są transponowane i zapisywane w FP32.
Dla rangi 8 ustawienie alpha 160 daje mnożnik 20 zgodny z
[implementacją MLX-LM](https://github.com/ml-explore/mlx-lm/blob/v0.32.2/mlx_lm/tuner/lora.py).
Skrypt porównuje zawartość zapisanych adapterów z oryginałami. To nie zapewnia identyczności
działań zmiennoprzecinkowych między silnikami.

Odpowiedzi są generowane zachłannie przez lokalny serwer llama.cpp dostępny na pętli zwrotnej
maszyny Azure. Sędzia wstawia treść odpowiedzi do klasy Problem. Każda kompilacja i wykonanie
odbywają się w oddzielnym środowisku bubblewrap bez dostępu do sieci i katalogu z modelami.
Asercje są wykonywane jawnie niezależnie od trybu kompilacji. Osobna próba po zmianie nazwy
metody w błędach kompilacji nie wpływa na główny wynik. Ograniczenia składni, odmowa
niedozwolonych operacji i budżet 320 tokenów mogą obniżać skuteczność. Publiczny test
mógł trafić do pretreningu Qwena. Wnioski dotyczą tego formatu pytań i tego zestawu.
