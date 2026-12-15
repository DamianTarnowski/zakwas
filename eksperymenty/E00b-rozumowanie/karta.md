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

(dopisujemy po przebiegach)
