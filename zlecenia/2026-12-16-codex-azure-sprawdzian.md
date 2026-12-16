# AZ01. Niezależny sprawdzian Zakwasu na Azure

**Zlecił** Damian w rozmowie z 16.12.2026. **Wykonawca** Codex (GPT-6).
Gałąź `praca/codex-azure-sprawdzian`, punkt wyjścia `d2cc9d0`. Na main scala Claude Code.

## Zakres i zgoda

Damian zlecił uzupełniające badanie obok E06 w Azure za około 10 zł, dopuszczając do 20 zł, jeśli
wyższy koszt da wyraźnie bardziej użyteczny wynik. W tej samej rozmowie wyraził jednorazową zgodę
na własną kartę, dziennik w zleceniu, Azure oraz odczyt wyłącznie potrzebnych plików Zakwasu z Maca
i R620. Na tych maszynach nie prowadzę obliczeń ani zapisów i nie zmieniam niczego w przebiegu E06.
Nie zmieniam konstytucji, głównego dziennika ani cudzych kart.

## Kryterium odbioru

Przed pierwszym przebiegiem zapisać osobną kartę. Na niezależnych zadaniach C# porównać prawdziwe
modele z E05 z automatycznym sędzią. Przekazać wyniki, ograniczenia i procedurę odtworzenia,
łącznie z budżetem i informacją o sprzątaniu. Odpowiedzi i wagi pozostają poza Git.
W razie przeszkód udokumentować próby i uzyskany zakres danych. Nie uruchamiać modelu na laptopie.

## Dziennik (czas polski)

- 16.12.2026, 22:08–22:11. Osobne drzewo robocze. Odczyt nazw adapterów i konfiguracji bazy,
  sprawdzenie uprawnień, cen i limitów Compute w Polsce. Wniosek o 4 vCPU rodziny T4,
  dotychczas bez tworzenia płatnej maszyny. Zbiór zewnętrzny wybrany przed oceną modeli.
- 16.12, 22:12. Microsoft odrzucił wniosek T4 (`QuotaNotAvailableForResource`). Szczegółowej
  przyczyny nie podano. Wybrany D8as_v6, 8 vCPU i 32 GB RAM, Polska Centralna. Zbiory i 15
  adapterów odczytane przez SSH z katalogów Zakwasu. Skróty wszystkich wag zgodne z E03/E05.
- 16.12, 22:16–22:19. Karta przed przebiegiem w `39e753c`, aneks pomiaru czasu w `64cbf54`.
  Podział 158 poleceń i 1102 sprawdzeń. Druga opinia o kodzie od Gemini 4 Neon Extra
  (gemini-4-neon-xhigh), uwagi o tokenizatorze, selekcji metod, izolacji i poprawności
  konwersji zweryfikowane przed egzaminem. Kod w `1d4172f`.
- 16.12, 22:31–22:36. Płatny przebieg na Azure. Konwersja bazy MLX do Q4_1 i 16 zadań
  technicznych M0 bez egzaminu. Nieudana próba sędziego na własnym sprawdzeniu technicznym.
  Roslyn kończył się kodem 134 przy limicie pliku 4096 bloków. Zmiana w piaskownicy na
  131072 bloki. Po niej 5 kontroli środowiska oraz 158 kompilacji samych sygnatur z testami
  przeszło. Żadna odpowiedź egzaminacyjna nie powstała przed poprawką.
- 16.12, 22:36–22:37. Sprawdzone sumy po transferze i wszystkie 15 konwersji adapterów.
  Próba na 16 prostych poleceniach poza egzaminem, M0 i U1 z puli 4. Wybrano 4 fizyczne
  rdzenie, 16 równoległych odpowiedzi i wspólny bufor uwagi po technicznym porównaniu czasu
  26,6 s z 28,6 s. To zmiana kilku parametrów wykonania naraz. Nie badano wpływu każdego z nich.
- 16.12, 22:37. Start AZ01-T. Czas na Macu odczytany ze statystyk z E05, bez ponawiania na Macu.
