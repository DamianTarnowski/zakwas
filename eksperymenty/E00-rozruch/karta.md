# E00 — rozruch i kalibracja

Karta z 15.12.2026, zapisana przed pierwszym przebiegiem. Po przebiegach dopisujemy tylko sekcję „Wynik”.

## Po co

E00 nie odpowiada na pytanie badawcze. Ma dać liczby, bez których karta E1 byłaby zgadywaniem, i sprawdzić
cały tor na prawdziwym modelu (konstytucja 3.7): zadania → odpowiedzi modelu → sędzia → trening → ocena.

## Środowisko zadań: „co wypisze program”

- Zadanie to krótki program w C#, który kończy się jednym `Console.WriteLine`. Model ma podać dokładnie
  to, co program wypisze, bez wyjaśnień.
- Programy składa generator z szablonów i ziarna losowego. Rodziny: arytmetyka całkowita, pętle, napisy,
  kolekcje i LINQ, warunki i `switch`. Każda rodzina ma trzy poziomy trudności (liczba kroków).
- Odpowiedź wzorcową daje prawdziwy kompilator: programy są kompilowane i uruchamiane na R620
  (.NET 11). To nasz własny, wygenerowany kod, więc piaskownica nie jest potrzebna. Zadanie, które rzuca
  wyjątek albo wypisuje coś niejednoznacznego (pusty napis, więcej niż jedna linia), odpada.
- Sędzia to program: porównuje odpowiedź modelu ze wzorcem po obcięciu białych znaków i ewentualnego
  bloku kodu. Żadnego modelu w roli sędziego.
- Polecenie dla modelu jest po angielsku (małe modele są w nim pewniejsze). Porównanie z polskim jest
  w konstytucji odłożone.

Zadania kalibracyjne powstają z ziaren 1000–1999. Ziarna zbioru treningowego i testowego E1 będą inne
i w E00 nie powstaje ani jedno zadanie testowe E1.

## Co mierzymy

1. **Czy tor działa** od początku do końca na prawdziwym modelu, z przesyłaniem plików Mac ↔ R620.
2. **Tempo** dla każdego kandydata: odpowiedzi na sekundę (zachłannie i z losowaniem), tokeny treningowe
   na sekundę, szczyt pamięci, czas wczytania.
3. **Trudność:** skuteczność modelu wyjściowego w podziale na rodzinę i poziom, zachłannie, na 600
   zadaniach kalibracyjnych. Dodatkowo odsetek zadań rozwiązanych choć raz w 4 losowanych próbach.
4. **Czy jest czego się uczyć:** krótki trening na odpowiedziach wzorcowych (osobne 1000 zadań
   kalibracyjnych) i ponowna ocena na tych samych 600 zadaniach.
5. **Zgodność formatu:** czy tekst, na którym model się uczy, jest znak w znak taki sam jak ten, który
   dostaje przy odpowiadaniu.

## Zmieniana rzecz

Model. Kandydaci (4 bity, MLX): `mlx-community/Qwen3.5-0.8B-4bit`,
`mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit`, `mlx-community/Qwen3.5-2B-4bit`.
Zadania, polecenie, ustawienia treningu i losowania są dla wszystkich takie same.

Jeśli żaden kandydat nie spełni kryterium, wolno w ramach E00 zmienić mieszankę poziomów trudności
i powtórzyć pomiar. Każde takie powtórzenie dostaje linię w dzienniku.

## Budżet

- Mac mini: łącznie do 3 godzin ze zdjętą `gemma4:26b`. Na ten czas wyłączamy agenta `com.ollama.warm-26b`
  (inaczej po 5 minutach wczyta gemmę z powrotem) i po przebiegu go włączamy; skrypt robi to także wtedy,
  gdy przebieg się wywróci.
- Dysk na Macu: do 8 GB w `~/zakwas` (środowisko, modele, adaptery).
- R620: `/mnt/ssd/zakwas`, kilka minut kompilacji.
- Chmura: 0 zł.
- Trening próbny: 300 kroków, 8 przykładów na krok, LoRA na wszystkich warstwach, strata liczona tylko
  na odpowiedzi.

## Kryterium wyboru do E1

Do E1 idzie kandydat, który spełnia wszystkie trzy warunki, a przy remisie mniejszy:

1. skuteczność wyjściowa na wybranej mieszance zadań między 15% a 50% (jest miejsce w obie strony);
2. po treningu próbnym na wzorcach przyrost co najmniej 15 punktów procentowych na 600 zadaniach
   kalibracyjnych (środowisko da się wyuczyć w tym budżecie);
3. pełny cykl jednego wariantu E1 (losowanie prób, trening, ocena) mieści się w 30 minutach.

Jeśli żaden kandydat ani żadna mieszanka tego nie spełni, E1 w tym kształcie nie rusza i wracamy do
projektu środowiska. To też jest wynik.

## Czego E00 nie rozstrzyga

Nie ma tu grup kontrolnych ani trzech ziaren, więc liczby z E00 nie są dowodem na nic poza wykonalnością.
Nie wolno ich cytować jako wyniku o samouczeniu.

## Wynik

Dopisane 15.12.2026 po przebiegach. Kod przebiegu: commit `ad6b0b4` (z jedną zmianą w trakcie, patrz
odstępstwa). Surowe odpowiedzi i logi: R620 `/mnt/ssd/zakwas/wyniki/E00`, zadania i wzorce:
`/mnt/ssd/zakwas/dane/kal-*.jsonl`. Zestawienie liczy `analiza.py`.

### Rozstrzygnięcie

**Żaden kandydat nie spełnia kryterium, więc E1 w trybie „sam wynik, bez rozumowania” nie rusza.**
Wracamy do projektu środowiska.

| Model (4 bity) | Wyjściowo | Choć raz w 4 próbach | Po treningu na wzorcach | Zmiana |
|---|---:|---:|---:|---:|
| Qwen2.5-Coder-0.5B | 5,3% | 13,5% | 9,2% | +3,9 |
| Qwen3-0.6B | 0,0% | brak pomiaru | 12,7% | +12,7 |
| Qwen2.5-Coder-1.5B | 18,5% | 30,5% | 15,0% | −3,5 |
| Qwen3-1.7B | 2,5% | brak pomiaru | nie trenowany | — |

600 zadań kalibracyjnych, ocena zachłanna, sędzia z karty. Trening: 300 kroków po 8 przykładów na 1005
zadaniach ze wzorcami.

- Warunek 1 (15–50% wyjściowo) spełnia tylko Coder-1.5B.
- Warunek 2 (co najmniej +15 punktów po treningu na wzorcach) nie jest spełniony przez nikogo.
  Coder-1.5B po treningu jest **gorszy** niż przed nim, choć strata treningowa spadła z 2,33 do 0,69.
  Najbardziej stracił tam, gdzie wcześniej umiał najwięcej (napisy poziom 1: 62,5% → 37,5%, kolekcje
  poziom 1: 40% → 22,5%).
- Warunek 3 (cykl do 30 minut) Coder-1.5B spełniałby tylko przy mniejszej puli: sam trening próbny
  trwał 18 minut.

Odczyt: w tym budżecie model nie uczy się liczyć wyniku programu „w głowie” z samych par program–wynik.
Uczy się raczej rozkładu wiarygodnych odpowiedzi, a przy okazji psuje to, co umiał. Nie sprawdzaliśmy
innych ustawień treningu (tempo uczenia, liczba kroków, liczba warstw LoRA), więc to zdanie dotyczy
tylko ustawień z karty.

### Trudność bez zadań do zgadnięcia

Recenzja Gemini słusznie wskazała zadania o 2–3 możliwych odpowiedziach (64 z 600). Bez nich:

| Model | Wyjściowo | Choć raz w 4 próbach | Po treningu |
|---|---:|---:|---:|
| Qwen2.5-Coder-0.5B | 3,0% | 10,4% | 4,9% |
| Qwen3-0.6B | 0,0% | — | 9,5% |
| Qwen2.5-Coder-1.5B | 13,1% | 24,1% | 11,2% |

Na takich zadaniach nawet Coder-1.5B wypada poniżej progu 15%.

### Format

- Modele Coder odpowiadają samym wynikiem (98,7% i 99,7% odpowiedzi w formacie).
- Qwen3-0.6B w 98,7% odpowiedzi dopisuje zdanie wstępu i blok kodu. Przy łagodnym odczycie (treść
  ostatniego bloku) miałby wyjściowo 10,0% zamiast 0,0%. Zasady sędziego nie zmieniamy po fakcie;
  to tylko wyjaśnienie zera.
- Qwen3-1.7B odpowiada krótko, ale błędnie (2,5%); część odpowiedzi ciągnie dalej wyjaśnienie.
- Zgodność formatu treningu z formatem odpowiadania: prompt jest tym samym tekstem z konstrukcji,
  a znacznik końca (`<|im_end|>`, 151645) sprawdzony na czterech tokenizerach.

### Tempo i pamięć (Mac mini M2, gemma zdjęta)

| Model | Odpowiedzi/s (wsad 32) | Trening, kroki/s (wsad 8) | 300 kroków | Szczyt pamięci w treningu |
|---|---:|---:|---:|---:|
| Qwen2.5-Coder-0.5B | 21–24 (12,6 z adapterem) | 0,61 | 8 min | 5,3 GB |
| Qwen3-0.6B | 7,1 (11,6 z adapterem) | 0,62 | 8 min | 5,4 GB |
| Qwen2.5-Coder-1.5B | 8,0 (6,6 z adapterem) | 0,27 | 18 min | 8,5 GB |
| Qwen3-1.7B | 4,6 | — | — | — |

Przykład treningowy ma średnio 100–117 tokenów, z czego odpowiedź to ok. 3. Wczytanie modelu trwa
poniżej sekundy. Zdjęcie i przywrócenie gemmy przez `bez-gemmy.sh` zadziałało za każdym razem.

### Odstępstwa od karty

1. **Kandydaci.** Oba modele Qwen3.5 z karty odpadły przed pomiarem: ich warstwy z rekurencją w trybie
   treningu liczą się w mlx-lm 0.32.2 krok po kroku i przy wsadzie 4 brakuje pamięci GPU (wsad 1:
   1 krok/s i 4,7 GB; wsad 2: 0,33 kroku/s i 9 GB). Zastąpiły je Qwen2.5-Coder-0.5B, Qwen3-0.6B
   i Qwen3-1.7B.
2. **Błąd w skrypcie.** Kroki jednego modelu szły w podpowłoce, w której `set -e` nie działa, więc po
   nieudanym kroku ruszały następne. Dotknęło to Qwen3-0.6B: jego 4 losowane próby przerwał brak
   pamięci GPU (porcja 256 promptów przy szerokiej pamięci podręcznej), a trening i ocena poszły dalej.
   Tego pomiaru nie powtarzaliśmy, bo wynik wyjściowy 0% i tak wykluczał model.
3. **Zmiana kodu w trakcie.** Od treningu Coder-1.5B działał poprawiony `model.py` (porcja 64, zwalnianie
   bufora, zapis przez plik tymczasowy). Nie zmienia to promptów ani treningu.
4. **Qwen3-1.7B** ma tylko ocenę wyjściową. Przebieg zatrzymałem ręcznie, gdy wynik Coder-1.5B
   przesądził rozstrzygnięcie, żeby nie zajmować Maca przez kolejne 40 minut.
5. **Losowane próby po treningu** (propozycja z recenzji) nie zostały zmierzone z tego samego powodu.
6. **Dodatkowe zestawienia** spoza karty: wyniki bez zadań o małej dziedzinie odpowiedzi i łagodny
   odczyt formatu.

### Zużyty budżet

Mac ze zdjętą gemmą: ok. 55 minut z 3 godzin (próba dymna, sonda Qwen3.5, przebieg główny 07:27–08:18).
Dysk na Macu: 5,5 GB. R620: 1 MB wyników. Chmura: 0 zł.

### Co dalej

Środowisko zostaje (programy, kompilator jako źródło wzorca, sędzia). Zmienić trzeba tryb odpowiedzi:
model powinien móc zapisać tok liczenia i dopiero potem podać wynik. Wtedy uczy się na własnych
zweryfikowanych rozumowaniach, a nie na gołych wynikach. To wymaga nowej kalibracji z osobną kartą
(E00b). Generator w wersji 2 (`zakwas/generator.py`: nazwane szablony, szablony tylko do testu, brak
zadań do zgadnięcia) jest gotowy i sprawdzony kompilatorem.
