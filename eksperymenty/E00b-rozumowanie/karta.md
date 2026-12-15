# E00b — kalibracja trybu z rozumowaniem

Karta z 15.12.2026, zapisana przed pierwszym przebiegiem. Zaprojektował ją Claude (model z chmury)
po wyniku E00, więc w nazewnictwie konstytucji to automatyzacja badań (punkty 2.4 i 9.9).
Po przebiegach dopisujemy tylko sekcję „Wynik”.

## Po co

E00 pokazał, że trening na gołych parach program–wynik niczego nie uczy, a najlepszemu kandydatowi
szkodzi. E00b sprawdza inny tryb odpowiedzi na tych samych zadaniach: model zapisuje krótko tok
liczenia i kończy linią `OUTPUT: <wynik>`. Uczeń uczy się wtedy na całych zweryfikowanych
rozumowaniach nauczyciela, więc nauczyciel dostarcza treść, a nie tylko wybór zadań.

Tak jak E00, ta karta nie odpowiada na pytanie badawcze. Ma rozstrzygnąć, czy i z jakim budżetem
E1 może ruszyć.

## Środowisko

- Zadania z generatora w wersji 2 (`zakwas/generator.py`): 93 nazwane szablony, w tym 20 tylko do testu,
  bez zadań, których odpowiedź da się zgadnąć z 2–3 możliwości.
- Zestawy (ziarna 1100–1102, już wygenerowane i skompilowane na R620): 600 zadań oceny na szablonach
  znanych, 296 na szablonach nowych, 1005 zadań treningowych. Żadne z nich nie wejdzie do E1.
- Polecenie: to samo co w E00, z prośbą o krótkie rozpisanie kroków i ostatnią linię
  `OUTPUT: <wynik>` (dokładny tekst w `zakwas/model.py`, tryb `rozumowanie`). Limit 320 tokenów odpowiedzi.
- Sędzia: ostatnia niepusta linia musi zaczynać się od `OUTPUT:`, a to, co po niej, musi być identyczne
  ze wzorcem z kompilatora. Brak takiej linii, także przez ucięcie limitem, to błąd.
- Dane od nauczyciela: dla każdego zadania rozwiązanego choć raz w 4 losowanych próbach (temperatura 0,8)
  bierzemy pełny tekst pierwszej poprawnej próby. Jedno zadanie to jeden przykład.

## Co mierzymy

Etap A, dwa modele (`Qwen2.5-Coder-0.5B-Instruct-4bit`, `Qwen2.5-Coder-1.5B-Instruct-4bit`):

1. skuteczność wyjściowa zachłannie na szablonach znanych i nowych, odsetek zadań rozwiązanych choć raz
   w 4 próbach, odsetek odpowiedzi w formacie;
2. długość odpowiedzi w tokenach i tempo (odpowiedzi na sekundę).

Etap B, jeden model wybrany regułą z sekcji „Kryterium”:

3. jedna runda samouczenia: 4 próby na 1005 zadaniach treningowych, trening 300 kroków po 8 przykładów
   na własnych poprawnych rozumowaniach, ponowna ocena jak w punkcie 1;
4. grupa kontrolna z konstytucji 3.4: trening tym samym budżetem na odpowiedziach wzorcowych
   (sama linia `OUTPUT:` bez toku liczenia) i ocena zachłanna;
5. czas treningu i szczyt pamięci przy prawdziwej długości przykładów.

## Zmieniana rzecz

Wobec E00 zmienia się tryb odpowiedzi (i generator zadań na wersję 2, co wynika z przyjętych recenzji).
Ustawienia treningu zostają jak w E00: LoRA rangi 8 na wszystkich warstwach, tempo uczenia 1e-4,
300 kroków po 8 przykładów. Dochodzi liczenie gradientu z punktami kontrolnymi, bo przykłady są
kilka razy dłuższe; to zmienia pamięć i czas, nie wynik uczenia.

## Budżet

- Mac mini ze zdjętą gemmą: łącznie do 3 godzin. Jeśli etap A pokaże, że etap B nie zmieści się
  w tym czasie, losowane próby po treningu liczymy na 300 zadaniach zamiast 600 i zapisujemy to
  jako odstępstwo.
- Dysk na Macu: do 8 GB w `~/zakwas`. R620: tylko ocena. Chmura: 0 zł.

## Kryterium

Wybór modelu do etapu B: skuteczność wyjściowa na 600 zadaniach znanych między 15% a 60%. Jeśli
spełniają to oba modele, idzie mniejszy (jest ponad dwa razy szybszy). Jeśli żaden, etap B nie rusza.

E1 może ruszyć w tym trybie, jeśli wybrany model spełnia wszystkie trzy warunki:

1. skuteczność wyjściowa na szablonach znanych między 15% a 60%;
2. po jednej rundzie samouczenia skuteczność na szablonach znanych rośnie o co najmniej 5 punktów
   procentowych (bez tego pytanie o lepszego nauczyciela nie ma sensu, bo uczeń nie jest lepszy);
3. z zmierzonego tempa wynika, że cały E1 (trzy ziarna) zmieści się w 12 godzinach pracy Maca.

Jeśli warunek 2 nie jest spełniony, zapisujemy to jako wynik i E1 nie rusza bez nowej karty.
Wynik grupy kontrolnej (punkt 4) nie jest warunkiem; ma powiedzieć, czy „trening na wzorcach”
jest w tym trybie w ogóle górną granicą.

## Czego E00b nie rozstrzyga

Jedno ziarno, jeden przebieg, bez porównania nauczycieli. Przyrost po jednej rundzie zmierzony tutaj
jest przesłanką do uruchomienia E1, a nie wynikiem o samouczeniu.

## Wynik

Dopisane 15.12.2026. Kod przebiegów: commity `bc0a63d` i `aaa18b5`. Surowe odpowiedzi i logi: R620
`/mnt/ssd/zakwas/wyniki/E00b`, sumy kontrolne w `sumy.txt`. Zestawienie liczy `analiza.py`.

### Rozstrzygnięcie

**Warunek 2 nie jest spełniony: jedna runda samouczenia nie poprawia modelu. E1 nie rusza.**

| Model | Szablony znane (600) | Szablony nowe (296) | Bez linii `OUTPUT:` | 4 próby: średnio | 4 próby: choć raz |
|---|---:|---:|---:|---:|---:|
| Coder-0.5B, wyjściowy | 0,0% | 0,0% | 100% | 0,0% | 0,0% |
| Coder-1.5B, wyjściowy (M0) | 27,8% | 14,2% | 40,7% | 18,8% | 38,0% |
| Coder-1.5B po rundzie samouczenia (G1) | 25,8% | 9,8% | 29,0% | 24,4% | 37,3% |

Ocena zachłanna; losowane próby na 300 z 600 zadań, temperatura 0,8.

- Warunek 1 (15–60% wyjściowo): Coder-1.5B spełnia (27,8%). Coder-0.5B odpada, bo ani razu nie kończy
  linią `OUTPUT:`; przy łagodnym odczycie miałby 1,7%.
- Warunek 2 (co najmniej +5 punktów po rundzie): G1 ma −2,0 punktu na szablonach znanych i −4,4 na
  nowych. Zadanie po zadaniu: 63 zyskane, 75 utraconych z 600, czyli szum wokół zera.
- Warunek 3 (czas E1) nie był już rozstrzygany.

### Co się zmieniło po treningu, a co nie

- G1 częściej dochodzi do linii `OUTPUT:` (71% odpowiedzi zamiast 59%), ale wśród odpowiedzi z tą
  linią trafia rzadziej: 36% zamiast 47%. Odpowiedzi nie są krótsze (mediana 827 znaków przed i po).
- Przy losowaniu z temperaturą G1 trafia częściej w pojedynczej próbie (24,4% wobec 18,8%), ale odsetek
  zadań rozwiązanych choć raz się nie zmienia (37,3% wobec 38,0%). Trening wyostrzył rozkład odpowiedzi
  wokół tego, co model już umiał, i nie dodał nowych rozwiązań.
- Na szablonach, z których w danych treningowych było co najmniej 5 przykładów, M0 ma 54,4%, a G1 51,4%.
  Nawet tam, gdzie model uczył się na własnych poprawnych rozumowaniach, nie liczy lepiej.
- Typowe błędy G1 to arytmetyka w poprawnie rozpisanym toku, np. „12 − 7 − 2 = 9”.
- Strata treningowa spadła z 0,41 do 0,07 przy ok. 6,5 przejścia przez 372 przykłady. To wygląda na
  zapamiętanie danych; czy przeuczenie tłumaczy brak przyrostu, sprawdza E00c.

### Dane od nauczyciela

M0 w 4 próbach rozwiązał choć raz 372 z 1005 zadań puli (37,0%): 189 z poziomu 1, 102 z poziomu 2,
81 z poziomu 3. Kontrola przecieku przeszła (0 wspólnych z zestawami oceny). Przykład ma średnio
336 tokenów, z czego 220 to odpowiedź.

### Tempo i pamięć (Mac mini M2, gemma zdjęta)

| Krok | Tempo | Uwagi |
|---|---:|---|
| Odpowiedzi Coder-1.5B, wyjściowy | 1,38–1,44 na sekundę | wsad 32; prawie każdy wsad idzie do limitu 320 tokenów |
| Odpowiedzi Coder-1.5B z adapterem | 1,27–1,31 na sekundę | |
| Odpowiedzi Coder-0.5B | 3,3–3,5 na sekundę | |
| Trening na rozumowaniach | 0,064 kroku na sekundę | 300 kroków w 78 minut, szczyt pamięci 4,7 GB z punktami kontrolnymi gradientu |

### Odstępstwa od karty

1. **Budżet czasu przekroczony:** 205 minut Maca zamiast 180 (próba dymna 11, etap A 41, etap B 154).
   Trening na długich przykładach jest cztery razy wolniejszy niż w E00.
2. **Grupa kontrolna na wzorcach (punkt 4) niezmierzona.** Zabrakło na nią czasu; skrypt ma dla niej
   osobny krok `uw`. E00 pokazał już, że trening na samych wynikach nie uczy.
3. **Losowane próby na 300 zadaniach zamiast 600**, przed treningiem i po nim (karta dopuszczała to
   tylko po treningu). Wybrane co drugie zadanie, po 20 na komórkę.
4. **Limit 320 tokenów ucina dużą część odpowiedzi** (41% u M0). Karta tego nie przewidziała; limit
   został, bo wyznacza czas przebiegu.
5. **Inicjalizacja LoRA bez ustawionego ziarna** (błąd znaleziony w recenzji Gemini po starcie
   przebiegów): trening G1 nie jest powtarzalny co do bitu. Poprawione w kodzie po E00b.
6. **Dodatkowe zestawienie poza kartą:** `wybor-proby.py` (pierwsza czy najkrótsza poprawna próba),
   na potrzeby recenzji Codexa.

### Co dalej

E00c: ten sam trening z zapisem punktów pośrednich (25, 50, 100, 200 kroków), żeby sprawdzić, czy
przyczyną jest przeuczenie. Jeśli nie, samouczenie w tym ustawieniu nie daje przyrostu i trzeba
zmienić coś większego niż liczba kroków.
