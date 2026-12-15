# Zakwas

Domowe laboratorium do badania, czy mały model językowy potrafi ulepszać kolejne wersje siebie i czy ta
zdolność rośnie z generacji na generację.

Nazwa: zakwas to kultura, którą się dokarmia, a każda porcja zaczyna następną. Czasem rośnie, czasem
kwaśnieje, i właśnie to chcemy mierzyć.

- Założenia i zasady: [KONSTYTUCJA.md](KONSTYTUCJA.md)
- Zasady dla agentów: [AGENTS.md](AGENTS.md)
- Przebiegi: [dziennik.md](dziennik.md)
- Eksperymenty: katalog `eksperymenty/`

- Wspólny kod: katalog `zakwas/` (generator zadań, wzorce z kompilatora, sędzia, skrypt modelu)
- Recenzje innych modeli: katalog `recenzje/`

## Stan na 15.12.2026

- **E00 (rozruch) zakończony.** Tor działa na prawdziwych modelach: zadania „co wypisze program” w C#,
  wzorzec z kompilatora na R620, trening i generowanie na Macu mini. Tryb „model podaje sam wynik”
  odpadł: trening na parach program–wynik niczego nie uczy. Szczegóły: `eksperymenty/E00-rozruch/karta.md`.
- **E00b (tryb z rozumowaniem) zakończony.** Model zapisuje tok liczenia i kończy linią `OUTPUT:`.
  Model 1.5B ma wyjściowo 27,8%, ale po jednej rundzie samouczenia nie jest lepszy (25,8%).
  Szczegóły: `eksperymenty/E00b-rozumowanie/karta.md`.
- **E00c (krzywa uczenia) zakończony.** Przy 25, 50, 100 i 200 krokach treningu wynik zostaje w pasie
  18–29%, więc to nie przeuczenie. W tym ustawieniu (model 1.5B, 372 własne poprawne rozumowania, LoRA)
  runda samouczenia nie daje przyrostu. Szczegóły: `eksperymenty/E00c-krzywa/karta.md`.
- **Dalszy kierunek czeka na decyzję Damiana** (większa pula danych, inny model, inny format odpowiedzi
  albo zamknięcie pytania wynikiem negatywnym).
- **E1** (czy uczeń jest lepszym nauczycielem) ma gotowy szkic karty i skryptów w
  `eksperymenty/E01-uczen-nauczyciel/`, ale nie ruszy, dopóki pierwsza generacja nie będzie lepsza
  od modelu wyjściowego.

## Jak to działa

1. `zakwas/generator.py` losuje programy z nazwanych szablonów (część szablonów jest tylko dla testu).
2. `zakwas/wzorzec.py` na R620 kompiluje je i zapisuje, co naprawdę wypisują.
3. `zakwas/model.py` na Macu każe modelowi odpowiadać albo trenuje adapter LoRA; zawsze przez
   `zakwas/bez-gemmy.sh`, który na ten czas zdejmuje z pamięci `gemma4:26b` i potem ją przywraca.
4. `zakwas/sedzia.py` porównuje odpowiedzi ze wzorcem. `zakwas/dane.py` składa dane treningowe
   z poprawnych prób i pilnuje, żeby nie pokrywały się z testem.
