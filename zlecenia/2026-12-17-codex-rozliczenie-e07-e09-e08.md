# Runpod. Rozliczenie E07, E09 i E08

17 grudnia 2026 r., strefa Europe/Warsaw. **Koszt zlecenia wyniósł około 5,90 USD.
Po rozliczeniu salda zostało 3,31 USD.** Nie doładowywałem konta.

| Pozycja | USD |
|---|---:|
| Saldo przed zleceniem | 9,20588793 |
| Saldo po usunięciu karty, odczyt 21:45:30 | 3,30815053 |
| Różnica | 5,89773740 |
| Zapas do limitu kosztu 8 USD | 2,10 |
| Zapas powyżej wymaganej rezerwy 1 USD | 2,31 |

## Szczegóły opłat

Dane z Runpod MCP. Odczyt 21:51:37, przedziały godzinne od 12:00 czasu polskiego.
Do tabeli wchodzą tylko identyfikatory przydziałów tego zlecenia. Każdy po 0,69 USD
za godzinę, jedna karta Community, 60 GB tymczasowego dysku kontenera,
bez trwałych woluminów. Każdy nieudany przydział został usunięty i sprawdzony
przed kolejnym. Nie opłacano dwóch kart jednocześnie.

| Identyfikator poda | Przebieg | Naliczony czas w s | GPU w USD | Dysk w USD | Razem w USD |
|---|---|---:|---:|---:|---:|
| hbdq53yafietxn | Brak DNS rejestru | 35,8 | 0,00686 | 0,00000 | 0,00686 |
| 47fd82s5tu63ph | CUDA nie rozpoczęła pracy | 141,5 | 0,02711 | 0,00000 | 0,02711 |
| pvd05aw7m2lft9 | Brak DNS rejestru | 32,3 | 0,00619 | 0,00000 | 0,00619 |
| awpmjqcmrn4y4r | Brak DNS rejestru | 28,1 | 0,00538 | 0,00000 | 0,00538 |
| 7au6dvy42oszyu | Obliczenia i odbiór | 27242,7 | 5,22152 | 0,06319 | 5,28471 |
| **Razem** | | **27480,3** | **5,26706** | **0,06319** | **5,33025** |

Rozbicie na pozycje jest opóźnione względem salda. W tej tabeli nie ma jeszcze całej końcówki pracy.
Cztery nieudane przydziały kosztowały łącznie 0,04554 USD.
Nie dodajemy tabeli ponownie do różnicy sald.

## Podział według czasu zajęcia działającej maszyny

| Etap | Czas w Polsce | Czas trwania | Przybliżony koszt w USD |
|---|---|---:|---:|
| Przygotowanie, bramki i E07 wraz z próbami startu | 13:20:47–19:45:40 | 6 godz. 24 min 53 s | 4,53 |
| E09 | 19:45:40–21:04:28 | 1 godz. 18 min 48 s | 0,92 |
| E08 | 21:04:28–21:39:15 | 34 min 47 s | 0,40 |
| Ostatnia weryfikacja kopii, logi i zwolnienie | 21:39:15–21:43:38 | 4 min 23 s | 0,05 |

Ten podział przypisuje koszty według czasu. Usługa zwraca jedno rozliczenie
dla całej pracy działającego poda. Do E07 wliczono egzaminy 90 wcześniejszych
adapterów, w tym 30 użytych potem w E09. Nie doliczamy ponownie użytych danych
ani ocen. Początek okna pracy działającej karty nie obejmuje czterech wcześniejszych
nieudanych startów, ich koszt uwzględnia pierwszy wiersz. Prognoza po pierwszej
linii wynosiła około 6,06 USD. Nie mierzono energii zużytej na R620.
Nie używałem Maca ani Azure.

## Odbiór i sprzątanie

- Automatyczne zatrzymanie było ustawione przy tworzeniu na 23:30. Po pobraniu
  i kontroli kopii o 21:43:38 potwierdzono usunięcie poda i pustą listę zasobów
  typu Pod. Ostatni odczyt rozliczenia potwierdza brak własnych podów.
- Kontroler i R620 zawierają zgodne 94 partie odpowiedzi, 31 archiwów wag i 31
  plików metadanych. W `runs/e07` wykonawcy leżą też archiwa 1433 plików z GPU
  i 511 plików sędziego. Sprawdzono skróty, listę etapów i kompletność.
- Kontrola na R620 potwierdziła 391 plików E07, 115 E09, 113 E08 i 17 plików danych.
  Powtórzenie 186 różnych programów z publicznego egzaminu potwierdziło
  159 przekroczeń czasu i 27 nietypowych zakończeń. Odpowiadają one 515 wierszom
  przed ponownym użyciem ocen. Sędzia wewnętrzny potwierdził 32 awarie stosu
  po ponowieniu w osobnych procesach. Nie zmieniano ocen po tych kontrolach.
- Na R620 po sprawdzeniu własności i braku uruchomionych prac usunięto tylko
  `/mnt/ssd/zakwas/tmp/codex-e07-20261217-bc92`. Ponownie sprawdzono brak
  katalogu i obecność trzech tabel wyników o właściwych skrótach. Stare adaptery
  RP10 pozostały w oryginalnym drzewie. Kopie transferowe na laptopie usunięto
  po porównaniu bajtów. Wagi oraz odpowiedzi nie są w Git.

Plik rozliczenia `runs/e07/billing-verified.json` zawiera kwoty i czasy
z usługi. [Dodatkowe sumy sesji](2026-12-17-codex-sumy-e07-e09-e08.txt).
[Wyniki w skrócie](2026-12-17-codex-podsumowanie-e07-e09-e08.md).
