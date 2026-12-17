# RP04. Przewaga gotowych uczniów E05 przeżyła zmianę silnika

**Na Macu +6,11 p.p., na RTX 5090 +5,68 p.p.** Różnica pomiędzy uczniem G1 i uczniem M0
zmieniła się o −0,43 p.p. Przesunięcia w poszczególnych pulach nie przekroczyły
0,56 p.p. [Kryterium RP04](karta.md) zostało spełnione dla tych gotowych adapterów,
na tym sprawdzianie. To kontrola przeniesienia wag między silnikami. Losowość ponownego
treningu to osobne źródło rozrzutu.

| Różnica | Mac 4 | Mac 5 | Mac 6 | GPU 4 | GPU 5 | GPU 6 | Średnia Mac | Średnia GPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| U1 − U0 | +5,19 | +5,74 | +7,41 | +4,81 | +5,37 | +6,85 | +6,11 | +5,68 |
| U1 − D | +7,22 | −1,30 | +3,15 | +6,85 | −1,85 | +2,04 | +3,02 | +2,35 |
| U1 − G1 | +8,15 | +0,37 | +6,30 | +7,78 | +0,56 | +5,56 | +4,94 | +4,63 |

Wartości w punktach procentowych. U1 uczył się na rozwiązaniach G1, U0 na rozwiązaniach
modelu bazowego M0, a D w jednym dłuższym treningu na dwóch pulach. Odchylenie trzech
różnic U1 − U0 na GPU wynosi 1,05 p.p. W kontroli budżetu względem D znak nadal zmienia
się z pulą. Nie daje to rozstrzygnięcia na korzyść dwóch rund.

## Jaka część tekstów i decyzji się zgadza

1. Na zapisanych tekstach z Maca odtworzono **10 260 z 10 260** pierwotnych decyzji
   E05. Ocenę powtórzył ten sam skrypt z R620 w izolowanych procesach. To oddzielna
   kontrola działania sędziego.
2. Przy ponownym generowaniu na GPU tekst po usunięciu skrajnych białych znaków był
   taki sam w **9612 z 10 260** przypadków (93,68%). Zgodność ocen wyniosła **10 133
   z 10 260** (98,76%). W 66 przypadkach GPU uzyskało dodatkowe zaliczenie, w 61 je
   straciło. Porównanie pojedynczej odpowiedzi zależy od środowiska nawet przy temperaturze 0.
3. Dwa pomiary na tej samej karcie w RP01-T dały w M0 475 identycznych tekstów na 540
   i 526 identycznych ocen. Drugi przebieg zyskał 8 i stracił 6 zadań. W U1 z puli 4
   na nowych szablonach 159 identycznych tekstów na 180 i 174 zgodne oceny. Trzy zadania
   zamieniły się z trzech innych, obie serie skończyły z wynikiem 139 na 180.

## Wyniki poszczególnych modeli

Liczby zaliczeń na 540. W kolumnach z trzema liczbami zachowano kolejność pul 4, 5, 6 dla
E05 i 1, 2, 3 dla wzorców UG z E03. W U1w nauczycielem był G1, ale tylko na zadaniach
rozwiązanych także przez M0.

| Model | Mac | GPU |
|---|---:|---:|
| M0 | 326 | 318 |
| U0 | 440 / 410 / 403 | 441 / 412 / 405 |
| U1 | 468 / 441 / 443 | 467 / 441 / 442 |
| G1 | 424 / 439 / 409 | 425 / 438 / 412 |
| D | 429 / 448 / 426 | 430 / 451 / 431 |
| U1w | 433 / 444 / 437 | 429 / 443 / 438 |
| UG | 433 / 429 / 459 | 430 / 432 / 461 |

Dla M0 wynik na GPU wyniósł 58,89% wobec 60,37% na Macu. Dlatego w RP03 i RP05 za
odniesienie służy wyłącznie M0 z tej samej karty. Wynik nie wyjaśnia, ile zmienia
format wag, a ile wielkość partii, biblioteka lub zaokrąglenia.

## Kontrola i odtworzenie

Zgodność wag, adapterów i sposobu wywoływania opisano w [RP01](../RP01-5090/odtworzenie.md).
`cross.py` zachowuje trzy wcześniej zmierzone serie RP01-T i uzupełnia 9540 brakujących
odpowiedzi. Na GPU pełne 19 × 540 zajęło po wczytaniu 572,25 s. Licznik zarejestrował
793 319 tokenów i 6 osiągnięć limitu. Te czasy zawierają pomiary RP01-T, więc nie należy
ich dodawać drugi raz. Odrębne 720 odpowiedzi służy wyłącznie do sprawdzenia powtarzalności.

`internal.py` wymaga zgodności identyfikatorów i skrótów tokenów z bazą. R620 sprawdza
oryginalne sumy E05, odtwarza oceny tekstów historycznych, następnie ocenia GPU przez
`grade_e05.py`. Wskaźniki liczy polecenie z katalogu repozytorium.

```text
python eksperymenty/RP04-zgodnosc-silnikow/agreement.py runs/rp01/internal-mac.jsonl runs/rp01/internal-0.jsonl runs/rp01/cross1/evidence runs/rp01/agreement.json
```

Ten test nie używa zewnętrznych asercji z wadą wykrytą w RP08.
