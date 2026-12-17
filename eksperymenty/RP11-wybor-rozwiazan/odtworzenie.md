# Jak sprawdzić wynik RP11

Do sprawdzenia hipotezy nie trzeba powtarzać treningów. Wystarczą kopie
`wyniki/RP11/werdykty.csv`, `wyniki/RP11/stages.json` i `wyniki/RP10/werdykty.csv`
z R620, a do potwierdzenia pochodzenia danych również pakiety na kontrolerze. Zachować
oddzielne katalogi `runs/rp10` i `runs/rp11`. Dla potwierdzenia stanu na R620 uruchomić
`sha256sum --quiet -c sumy.txt` w katalogach `dane/rp11` i `wyniki/RP11`. W repozytorium
wykonawcy poniższe polecenia sprawdzają wybór i wynik.

```text
python eksperymenty/RP11-wybor-rozwiazan/analysis.py runs/rp11 20
python eksperymenty/RP11-wybor-rozwiazan/audit.py runs/rp11 20
```

Pierwszy skrypt weryfikuje pełną siatkę dziesięciu linii, trzech wariantów i trzech
powtórzeń, po 540 zadań każde. Dla każdego wariantu to 16 200 odpowiedzi. Wynik globalny
jest ważony tak samo jak w RP10. Do obliczeń potrzebna jest funkcja `decision` z
`../RP10-niezalezne-linie/decide.py` i SciPy. Drugi skrypt nie uruchamia modelu ani
przechowywanego kodu. Weryfikuje wybrane indeksy, rzeczywiste krotności i liczbę tokenów
w każdym treningu, sumy plików oraz różnice punktowe drugą metodą. Dodatkowy
`timeout_bounds.py` jako argument przyjmuje katalog wyników na R620.

## Odtworzenie eksperymentu

1. Wymaga działającego środowiska [RP10](../RP10-niezalezne-linie/odtworzenie.md),
   także pytań B i testu z każdej linii, oryginalnego M0 bez treningu, sposobu
   przygotowywania promptów i dokładnych skrótów danych. Źródła przypięte do wersji
   `155fec9` z karty. Nie zmieniać pierwotnych katalogów danych ani wyników.
2. `stage.py runs/rp11` tworzy paczki źródeł dla sędziego i GPU. Każda zawiera osobny
   katalog `eleven`. Po weryfikacji paczek każde środowisko sprawdza jeszcze
   `eleven/manifest.sha256`. Obok muszą być identyczne pliki `ten` co w RP10.
3. Na R620 z własnego katalogu roboczego `nice -n 15 python3 -B eleven/prepare.py`.
   Sprawdzane są pierwotne pliki źródłowe RP10 i ich sumy. Wygenerowane
   `rp11/choices.jsonl.gz` zawiera identyfikatory, skróty zadań i numery prób
   z zaakceptowanym kodem. Nie zawiera danych ukrytych. Zgodność potwierdzić po
   przesłaniu na kontroler i na GPU. Paczkę przechować poza repozytorium.
4. Na GPU z katalogu RP01 w środowisku treningowym
   `train-env/bin/python -B eleven/likelihood.py SHA256`. M0 jest odczytywany przez
   procedurę RP10 i natychmiast pozbawiany warstw LoRA. Nie trenujemy go.
   Wymagamy wyłączonych gradientów i trybu ewaluacji. Dla części odpowiedzi sprawdzamy
   zgodność przesunięcia etykiet i wartości straty z bezpośrednim rachunkiem logsumexp.
   Wyniki z rozbiciem na próby trafiają do `choices.jsonl` w każdym zestawie.
5. Ustalić liczebność na podstawie budżetu i danych technicznych, przed odczytem ocen.
   Przebieg nocny wykonał `run.py 11 20`, z tymi samymi ustawieniami sterownika co RP10
   i katalogiem `runs/rp11`. Skrypt uruchamia kolejno dopasowanie, generowanie i pakowanie
   w `students.py`. Podczas następnej linii można ocenić i pobrać poprzednią. Nie
   uruchamiać jednocześnie dwóch sterowników na tych samych maszynach. Limit czasu
   i kosztów oraz osobne uprawnienia do zasobów są wymagane niezależnie od tych skryptów.
6. R620 wykonuje `verify.py` przy użyciu piaskownicy E05 z maksymalnie ośmioma
   równoległymi procesami. Wymaga oryginalnej treści poleceń, całego zbioru kandydatów,
   wyników rankingów i sum plików zawierających liczby tokenów oraz odpowiedzi.
   Po zakończeniu pełnej serii `nice -n 15 python3 -B eleven/verify.py deliver 20`
   sprawdza liczbę linii i zestaw identyfikatorów oraz tworzy wyniki i sumy.
7. Kontroler potwierdza każdy z dziewięciu adapterów linii dla wariantów N, O i L.
   Plik `Lxx-selected.tar` zawiera oryginalne wagi, konfigurację, harmonogramy, wybory
   i metadane. `Lxx-picked.json.gz` zachowuje m.in. odpowiedzi testowe i numery przyjętych
   prób, a `Lxx-training.json` zestawienie parametrów i przebieg straty. Nie kopiować
   archiwów do Git. Po rozliczeniu zamknąć zasoby tymczasowe zgodnie ze zleceniem.

Losowanie L jest równomierne po przyjętych próbach, a kolejność zadań jest ustalona.
Kolejna sesja CUDA może jednak zmienić pojedyncze odpowiedzi zachłanne, jak pokazało
RP01b. Weryfikacja dokumentacyjna korzysta z zachowanych plików pierwszego wykonania.
