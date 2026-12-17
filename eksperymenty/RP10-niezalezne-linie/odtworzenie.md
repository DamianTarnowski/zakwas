# RP10. Od danych do niezależnego przeliczenia

Najprostsza weryfikacja wyniku nie wymaga GPU. Prowadzący przygotował na main
własny skrypt `kontrola-prowadzacego.py` w commicie `5afd9af`. Jego wejściem jest
`/mnt/ssd/zakwas/wyniki/RP10/werdykty.csv` z R620. Na serwerze należy sprawdzić
`sha256sum -c sumy.txt` osobno w katalogach danych i wyników. Po pobraniu wyłącznie
tabeli i zweryfikowaniu jej sumy można uruchomić kontrolę na kopii lokalnej.

```text
python kontrola-prowadzacego.py werdykty.csv
python decide.py werdykty.csv 20 wynik.json
```

Skrypt wykonawcy korzysta ze statystyki t z SciPy. Wersja prowadzącego korzysta
z tablicy wartości krytycznych. Dwa programy policzono według tej samej
[karty](karta.md). Ostatni argument liczbowy to numer ostatniej objętej linii.
W CSV dla M0 mamy jednorazową linię 0. Treningi z jednym powtórzeniem mają numer
powtórzenia 0. Trzy osobne treningi U0, U1 i D mają numery 1–3. Obie części testu
liczymy oddzielnie. Ich udziały w wyniku głównym to odpowiednio 2/3 i 1/3.

## Ponowienie całego przebiegu

To instrukcja dla wykonawcy działającego na podstawie osobnego zlecenia. Skrypty
nie wypożyczają maszyn i nie zarządzają kontem dostawcy. Nie używać istniejących
katalogów z wynikami jako celu nowego przebiegu. Nocny przebieg ma własne nazwy
i znaczniki właściciela, a archiwalne polecenia sprawdzają ich zgodność.

1. Przygotować oddzielne miejsca robocze i aktualne limity wynajmu. Na GPU potrzebne
   są środowiska RP01 i RP03 z tymi samymi wagami, tokenizerem i serwerem CUDA. Na
   R620 potrzebny jest działający sędzia E05 w odizolowanych procesach, skrypty E05
   w `kod` oraz historyczne dane E03–E05. Kod generujący i kod sędziego są rozdzielone.
2. `stage.py KATALOG` na kontrolerze tworzy dwa archiwa źródeł. Przesłać każde tylko do
   właściwego miejsca, sprawdzić SHA-256 przed rozpakowaniem oraz
   `sha256sum -c ten/manifest.sha256` po nim. Na GPU dowiązania
   `ten/convert.py`, `ten/generate.py` wskazują odpowiednio na te pliki z katalogu
   roboczego RP01. Ścieżki w sterowniku opisują konkretną sesję. Przy innym dostawcy
   lub koncie wymagają dostosowania i ponownej weryfikacji.
3. Na kontrolerze ustawić tylko identyfikator swojego sprawdzonego poda w `ZK_POD`,
   docelowy login i adres serwera w `ZK_JUDGE` oraz czas graniczny z przesunięciem
   strefy w `ZK_CUTOFF`. Plik połączenia z podanego przez dostawcę adresu SSH i zaufany
   klucz hosta pozostają lokalne. Do wystartowania potrzeba już działającego
   połączenia z obiema maszynami. Skrypty nie przekazują klucza prywatnego.
4. Najpierw próba techniczna `controller.py 0 --workers 2` z danymi dymnymi, bez
   zaliczania ich do pomiaru. Następnie na R620 `python3 -B ten/corpus.py freeze --workers 2`.
   Weryfikacja rozłączności i skrótów testu poprzedza jakąkolwiek linię. Dla pierwszej
   `python3 -B ten/corpus.py pool 11 --workers 2`. Polecenia na R620 mają niski priorytet,
   np. `nice -n 15`, a łączny limit procesów weryfikujących ustala zlecenie.
5. Na kontrolerze `controller.py 11 --workers 8` wykonuje całą linię. `timing.py` czyta
   metadane techniczne i pliki potwierdzeń, bez otwierania werdyktów uczniów.
   Dopiero po prognozie i zapisaniu liczby linii w zleceniu oraz `target.txt` wolno
   rozpocząć resztę. R620 przygotowuje pozostałe pule i liczy overlap przez `corpus.py`.
6. Grupy 12–14, 15–17 i 18–20 są uruchamiane po kolei z kontrolera, np.
   `group.py 12 13 14 --workers 8`. W danej chwili pracuje jedno zadanie na GPU i
   jedno na CPU. Podczas oceny pierwszej linii grupy następna może generować. Każdy
   model otrzymuje własne dane według numeru linii. Różnice względem sterownika pojedynczej
   linii dotyczą tylko kolejności operacji na różnych liniach. Przed kolejną grupą
   wymagana jest weryfikacja kompletności poprzednich linii.
7. Kontroler uruchamia ograniczone etapy `infer.py`, `learn.py` na GPU oraz `mark.py`
   na R620. Pliki pytań dla nauczycieli nie zawierają sprawdzeń ani odpowiedzi wzorcowych.
   Wagi G1 powstają przed udostępnieniem materiału W. Pakiet pytań egzaminu jest osobny
   i dociera na GPU po treningach. Żaden wygenerowany program nie jest wykonywany na GPU
   ani na kontrolerze. Kod zakończenia i liczba rekordów mogą być sprawdzane bez otwierania
   werdyktów. Niezerowy kod kończy próbę do wyjaśnienia. Przed wznowieniem sprawdzić stan
   procesów, odłożyć log i kod nieudanego kroku i wrócić do tej samej linii, bez wymiany
   ziarna lub zastępowania ukończonego wyniku.
8. `archive.py` weryfikuje sumy i komplet 392 tensorów w każdym adapterze, ziarna,
   budżety i skróty początkowych parametrów. Archiwa `runs/rp10/L*-adapters.tar`
   pozostają poza Git. `server_logs.py` pozwala dodatkowo potwierdzić komplet dzienników
   serwera generacji. Po wykonaniu i kontroli wszystkich linii `ten/deliver.py 20` na
   R620 zbiera werdykty, metadane etapów i sumy obu katalogów. Przed zamknięciem
   maszyny zweryfikować kopie odpowiedzi, logów i wszystkich adapterów. Po pobraniu
   sprawdzić opłaty i usunąć tylko własne pliki tymczasowe. Nie ruszać danych i wyników
   RP10 na R620.
