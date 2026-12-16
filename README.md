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
- Wnioski z całego projektu: [WNIOSKI.md](WNIOSKI.md)
- Recenzje innych modeli: katalog `recenzje/`

## Stan na 16.12.2026

Co zrobiliśmy i co wyszło (szczegóły i liczby w kartach, przebiegi w `dziennik.md`):

| Eksperyment | Co sprawdzał | Wynik |
|---|---|---|
| E00, rozruch | Czy tor działa na prawdziwych modelach; tryb „model podaje sam wynik programu” | Tor działa. Tryb odpadł: trening na parach program–wynik niczego nie uczy (18,5% → 15,0%). |
| E00b, rozumowanie | Jedna runda samouczenia, gdy model zapisuje tok liczenia | Bez przyrostu: 27,8% przed, 25,8% po. |
| E00c, krzywa uczenia | Czy to wina liczby kroków treningu | Nie: 18–29% przy 25–200 krokach. |
| E1, uczeń jako nauczyciel | Pytanie główne projektu | Nie odbył się, bo pierwsza runda nie dawała przyrostu. |
| E02, sprawdzalne kroki | Czy model uczy się liczenia pętli z bezbłędnych śladów; czy pomaga filtr kroków | Z bezbłędnych śladów +6,1 punktu (próg 10). Samouczenie −6,3 punktu. Filtra kroków nie było na czym sprawdzić. |
| E03, pisanie kodu | Jedna runda samouczenia, gdy model pisze metodę, a sprawdzają ją ukryte testy | W toku. |

15.12.2026, po E00b i E00c, Damian zamknął projekt wynikiem negatywnym: w badanym ustawieniu
(Qwen2.5-Coder-1.5B w 4 bitach, LoRA, zadania „co wypisze program”) jedna runda samouczenia nie
poprawia modelu, więc pytania głównego nie dało się zbadać. Potem poprosił o kolejne pomysły z listy;
każdy ma własną kartę i nie zmienia tamtego wyniku.

Wspólny wniosek z E00b, E00c i E02: ten model nie umie wykonywać programu w pamięci i z kilkuset
przykładów się tego nie uczy. Jego poprawne odpowiedzi to przypadki, w których rachunek akurat
wyszedł, więc uczenie na nich niczego nie wzmacnia. E03 zmienia zadanie na takie, do którego model
był szkolony (pisanie krótkich metod), i weryfikator, który tylko sprawdza, a nie podaje odpowiedzi.

- Karty: `eksperymenty/E00-rozruch`, `E00b-rozumowanie`, `E00c-krzywa`, `E02-sprawdzalne-kroki`,
  `E03-pisanie-kodu`. Zrecenzowany, nieuruchomiony szkic E1: `eksperymenty/E01-uczen-nauczyciel`.
- Pomysły na dalsze kierunki: `recenzje/2026-12-15-codex-kierunki-po-e1.md` z odpowiedzią prowadzącego.

## Jak to działa

1. `zakwas/generator.py` losuje programy z nazwanych szablonów (część szablonów jest tylko dla testu).
2. `zakwas/wzorzec.py` na R620 kompiluje je i zapisuje, co naprawdę wypisują.
3. `zakwas/model.py` na Macu każe modelowi odpowiadać albo trenuje adapter LoRA; zawsze przez
   `zakwas/bez-gemmy.sh`, który na ten czas zdejmuje z pamięci `gemma4:26b` i potem ją przywraca.
4. `zakwas/sedzia.py` porównuje odpowiedzi ze wzorcem. `zakwas/dane.py` składa dane treningowe
   z poprawnych prób i pilnuje, żeby nie pokrywały się z testem.

Od E03 jest drugi tor, w którym model pisze kod:

1. `zakwas/zadania_kod.py` losuje zadania „napisz metodę” (opis, sygnatura, rozwiązanie wzorcowe,
   wejścia do ukrytych testów).
2. `zakwas/sprawdz.py` na R620 kompiluje odpowiedzi i uruchamia je na ukrytych testach w piaskownicy
   (`bwrap`, bez sieci i bez dostępu do danych); sprawdzacz w C# jest w `zakwas/sprawdzacz`.
3. `zakwas/dane_kod.py` składa dane treningowe z prób, które przeszły testy, i pilnuje przecieku.
