# E10. Czy model poprawia własny błąd po komunikacie sędziego

17.12.2026. Projekt i wykonanie: Claude Code (prowadzący). Automatyzacja badań. Próba pilotażowa, samo generowanie, bez treningu.
Znam wyniki E07 (przeliczone z surowych ocen, jeszcze niescalone). Wyników E09 i E08 nie znam.

## Po co

W E07 po jednej rundzie samouczenia nauczyciel G1 częściej trafia za pierwszym razem (3374 wobec 3062 na 4500 przypadków), ale
w czterech próbach rozwiązuje prawie tyle samo zadań co M0 (3962 wobec 3892). Uczniowie obu dostają więc podobny materiał.
Jeśli komunikat o błędzie pozwala rozwiązać zadania, których zwykłe losowanie nie rozwiązuje, nauczyciel miałby czego nowego uczyć.

**Pytanie.** Czy przy tej samej liczbie nowych prób M0 rozwiąże więcej zadań, gdy zobaczy swój błędny kod i komunikat sędziego, niż
gdy po prostu spróbuje jeszcze raz? Spodziewam się małego efektu, 3–8 punktów: model 1,5B może powtarzać ten sam błąd.

## Zadania i warianty

Wszystkie 337 z 2568 zadań z pul E07, których M0 nie rozwiązał w żadnej z 4 prób w linii o najniższym numerze. Zadań testu R
tu nie ma. Pliki przygotował `popraw.py`, leżą w `/mnt/ssd/zakwas/wyniki/E10`.

| Wariant | Co widzi M0 | SHA-256 pliku |
|---|---|---|
| N | samo zadanie, jak w E07 | `fe705403…909c` |
| B | zadanie, swój pierwszy błędny kod i zdanie, że jest błędny | `76bb35eb…8184` |
| K | jak B oraz komunikat: pierwszy błąd kompilacji albo jeden nieprzechodzący test z poprawnym wynikiem | `90acc13a…ddd7` |

Każdy wariant: 4 próby na zadanie, temperatura 0,8, limit 320 tokenów, ziarno 10, Mac mini (MLX), razem 4044 odpowiedzi, szacunkowo
do godziny. Ocenia `e07_sedzia.py` na wszystkich testach zadania, więc kod wpisujący na sztywno pokazany wynik nie przejdzie
pozostałych (co najmniej 7).

## Rozstrzygnięcie (nie zmieniać po starcie)

Miara: odsetek zadań z co najmniej jednym dobrym rozwiązaniem w 4 próbach. Para to zadanie.

1. **Główne: K − N.** „Komunikat pomaga”: co najmniej +5 punktów, dokładny test McNemara p < 0,05 i 95% przedział z losowania zadań
   powyżej zera. „Nie ma efektu wartego dalszej pracy”: górny koniec przedziału poniżej +5. Inaczej „nie rozstrzygnięto”.
2. Drugorzędnie: K − B (czy liczy się treść komunikatu) i B − N (czy wystarczy zobaczyć stary kod).
3. Opisowo: osobno błędy kompilacji i złe wyniki, pierwsza próba, tokeny wejścia i odpowiedzi.

Gdy komunikat pomaga, następny krok to karta z nauczycielem, który poprawia błędy, i porównaniem uczniów przy równym budżecie.

## Ograniczenia znane z góry

- Część z 337 zadań może mieć niejasny opis. Wtedy pokazany wynik testu dopowiada treść zadania, a nie uczy poprawiania.
- K i B czytają dłuższe polecenie, więc budżet jest równy w próbach, a nie w tokenach wejścia.
- Błędny kod pochodzi z llama.cpp na 5090, a nowe próby z MLX na Macu. Dotyczy to tak samo wszystkich wariantów.
- To zadania trudne dla M0, więc wynik nie mówi o zadaniach, które M0 i tak rozwiązuje.

## Wynik

(po przebiegu)
