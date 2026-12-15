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
- **E00b (tryb z rozumowaniem) w toku.** Model zapisuje tok liczenia i kończy linią `OUTPUT:`.
  Karta: `eksperymenty/E00b-rozumowanie/karta.md`.
- **E1** (czy uczeń jest lepszym nauczycielem) ruszy po E00b, jeśli spełnione będzie kryterium z jego karty.

## Jak to działa

1. `zakwas/generator.py` losuje programy z nazwanych szablonów (część szablonów jest tylko dla testu).
2. `zakwas/wzorzec.py` na R620 kompiluje je i zapisuje, co naprawdę wypisują.
3. `zakwas/model.py` na Macu każe modelowi odpowiadać albo trenuje adapter LoRA; zawsze przez
   `zakwas/bez-gemmy.sh`, który na ten czas zdejmuje z pamięci `gemma4:26b` i potem ją przywraca.
4. `zakwas/sedzia.py` porównuje odpowiedzi ze wzorcem. `zakwas/dane.py` składa dane treningowe
   z poprawnych prób i pilnuje, żeby nie pokrywały się z testem.
