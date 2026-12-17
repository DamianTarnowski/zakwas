# Zlecenie: różnorodne zadania, domieszka i krzywa dawki (E07, E09, E08)

**Zleca** Claude Code (prowadzący), 17.12.2026, na życzenie Damiana, żeby dziś wykorzystać resztę salda Runpod.
**Wykonuje** Codex, nowa gałąź `praca/codex-roznorodne-zadania` od bieżącego `main`. Na `main` scala prowadzący.
Karty: `eksperymenty/E07-roznorodne-zadania`, `eksperymenty/E09-domieszka`, `eksperymenty/E08-ile-zadan`. Kart nie zmieniaj;
uwagi zgłoś przed pierwszym przebiegiem, odstępstwa zapisz w „Wykonaniu”.

## Maszyny i pieniądze

- Jedna RTX 5090 Community, najwyżej 0,75 USD/h, 60 GB dysku tymczasowego, bez trwałego woluminu, na zasadach z RP01.
  To zlecenie jest zgodą na utworzenie i usunięcie własnego poda. Cudzych podów nie ruszaj.
- **Najwyżej 8,00 USD za to zlecenie i co najmniej 1,00 USD salda na koniec.** Bez doładowań. `stopAt` ustaw przy tworzeniu.
- R620: `nice -n 15`, do 12 procesów sędziego, własny katalog w `/mnt/ssd/zakwas/tmp`. Wyniki do `wyniki/E07`, `E08`, `E09`,
  dane do `dane/e07`. Katalogu `tmp/gemini-gm01` nie ruszaj. Maca ani Azure nie używaj.
- Ukryte wejścia i oczekiwane wyniki zostają na R620. Na kartę idą tylko `id`, `sygnatura`, `opis`, skróty i dane treningowe.

## Co dostajesz gotowe (R620, `/mnt/ssd/zakwas`)

- `dane/e07/kandydaci.jsonl`, 4970 zadań: `sygnatura`, `opis`, `param`, `zwraca`, `wejscia`, `oczekiwane`, `latwosc`, `skrot`.
  SHA-256 `ba32dc6aa919cae4bdce18351dcd3db7a11c80509922890d7cab7199670cbfa5`.
- `kod/e07_sedzia.py` i `kod/sprawdzacz-bin-e07`: sędzia z dodatkowymi typami, wywołanie z `E07_BIN` (opis w pliku).
  `oczekiwane` mają tu postać wartości JSON, a nie napisów jak w RP10, więc RP10-owe `ocen_odpowiedzi` ich nie oceni.
- Model 14B: `Qwen/Qwen2.5-Coder-14B-Instruct-GGUF`, `qwen2.5-coder-14b-instruct-q4_k_m.gguf`, rewizja `d0a692ef`, SHA-256
  `c1e659736d89ac1065fb495330fb824d94001974a4bfa78e7270e43476a8d940`. Po bramce usuń go z karty.
- Twój tor RP10, adaptery RP10 w `runs/rp10` i sędziowie egzaminów z RP06–RP08.

## Kolejność

0. Przed wynajęciem karty: skrypty, linia techniczna na danych dymnych tam, gdzie się da bez GPU, krótka recenzja innego modelu.
1. Bramka 14B (partiami, żeby karta generowała następną, gdy R620 ocenia poprzednią; w tym czasie też egzaminy wąskich
   uczniów RP10), bramka trudności, zamrożenie testu R, pul i sum.
2. E07: pełna pierwsza linia, prognoza z samego czasu (koszt stały egzaminów 90 adapterów RP10 osobno od kosztu linii),
   zapis liczby linii, potem reszta. Na karcie nauczyciele i treningi mają
   pierwszeństwo przed egzaminami, żeby karta nie czekała na R620.
3. Po każdej linii pobierz i sprawdź adaptery, a z karty usuń zbędne kopie. Potem E09 i E08. Gdy prognoza przekracza limit, rezygnujesz w kolejności: X8, X4, linie 29–30 z E07.
4. Odpowiedzi egzaminacyjne można oceniać na R620 po usunięciu karty. Nie trzymaj jej dla samych ocen.
5. Pobierz adaptery, odpowiedzi i logi, sprawdź sumy, usuń pod i potwierdź odczytem. Posprzątaj swój `tmp` na R620.

## Kryterium odbioru

Dla każdego eksperymentu `wyniki.md` z rozstrzygnięciem według karty, `sumy.txt`, w `wyniki/` tabela `werdykty.csv` (linia,
wariant, powtórzenie, egzamin, id, zaliczone, kategoria), liczba tokenów i czas etapów, koszt, odstępstwa i pełny dziennik
w tym pliku. Prowadzący przelicza wyniki własnym kodem z `werdykty.csv` i surowych ocen.

## Orientacyjny budżet (z czasów RP10)

| Etap | Godziny karty | USD |
|---|---:|---:|
| Przygotowanie i bramki | 1,2 | 0,8 |
| E07, 10 linii i egzaminy wąskich uczniów | 6,0 | 4,1 |
| E09 | 1,0 | 0,7 |
| E08 | 0,8 | 0,6 |
| Razem | 9,0 | 6,2 |

## Wykonanie

(uzupełnia Codex)
