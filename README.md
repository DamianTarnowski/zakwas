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

## Stan na 15.12.2026: zamknięte wynikiem negatywnym

Decyzja Damiana z 15.12.2026. W badanym ustawieniu (Qwen2.5-Coder-1.5B w 4 bitach, LoRA, 372 własne
poprawne rozumowania z puli 1005 zadań, do 300 kroków treningu) jedna runda samouczenia nie poprawia
modelu: 27,8% przed, 18–29% po, zależnie od liczby kroków. Skoro pierwsza generacja nie jest lepsza
od modelu wyjściowego, pytania głównego (czy uczeń jest lepszym nauczycielem) nie dało się tu zbadać
i E1 się nie odbył.

Czego ten wynik nie mówi: nie sprawdziliśmy większej puli danych, większego modelu, innego formatu
odpowiedzi ani tego, czy uczeń uczy się z rozumowań mocniejszego nauczyciela. Brak przyrostu dotyczy
tego budżetu, a nie samouczenia w ogóle. Kod, karty i dane zostają, więc projekt można wznowić nową kartą.

- **E00 (rozruch) zakończony.** Tor działa na prawdziwych modelach: zadania „co wypisze program” w C#,
  wzorzec z kompilatora na R620, trening i generowanie na Macu mini. Tryb „model podaje sam wynik”
  odpadł: trening na parach program–wynik niczego nie uczy. Szczegóły: `eksperymenty/E00-rozruch/karta.md`.
- **E00b (tryb z rozumowaniem) zakończony.** Model zapisuje tok liczenia i kończy linią `OUTPUT:`.
  Model 1.5B ma wyjściowo 27,8%, ale po jednej rundzie samouczenia nie jest lepszy (25,8%).
  Szczegóły: `eksperymenty/E00b-rozumowanie/karta.md`.
- **E00c (krzywa uczenia) zakończony.** Przy 25, 50, 100 i 200 krokach treningu wynik zostaje w pasie
  18–29%, więc to nie przeuczenie. W tym ustawieniu (model 1.5B, 372 własne poprawne rozumowania, LoRA)
  runda samouczenia nie daje przyrostu. Szczegóły: `eksperymenty/E00c-krzywa/karta.md`.
- **E1** (czy uczeń jest lepszym nauczycielem) nie odbył się. Zrecenzowany szkic karty i skryptów
  zostaje w `eksperymenty/E01-uczen-nauczyciel/` na wypadek wznowienia.
- Pomysły na dalsze kierunki: `recenzje/2026-12-15-codex-kierunki-po-e1.md` z odpowiedzią prowadzącego.
- **E02 (sprawdzalne kroki) zakończony**, wybrany przez Damiana jako następny pomysł po zamknięciu: model
  zapisuje stan zmiennych po każdym obiegu pętli, a zapis wzorcowy liczy kompilator. Z bezbłędnych
  śladów model 1.5B uczy się mało: +6,1 punktu ponad model wyjściowy (21,9% wobec 15,8%, próg 10),
  prawie cały zysk na zadaniach najtrudniejszych, bez potwierdzonego przeniesienia na nowe szablony.
  Runda samouczenia w tym zapisie pogarsza model o 6,3 punktu, a wariantu ze sprawdzaniem kroków nie
  było z czego trenować (0–3 przykłady na 450 zadań). Karta: `eksperymenty/E02-sprawdzalne-kroki/karta.md`.

## Jak to działa

1. `zakwas/generator.py` losuje programy z nazwanych szablonów (część szablonów jest tylko dla testu).
2. `zakwas/wzorzec.py` na R620 kompiluje je i zapisuje, co naprawdę wypisują.
3. `zakwas/model.py` na Macu każe modelowi odpowiadać albo trenuje adapter LoRA; zawsze przez
   `zakwas/bez-gemmy.sh`, który na ten czas zdejmuje z pamięci `gemma4:26b` i potem ją przywraca.
4. `zakwas/sedzia.py` porównuje odpowiedzi ze wzorcem. `zakwas/dane.py` składa dane treningowe
   z poprawnych prób i pilnuje, żeby nie pokrywały się z testem.
