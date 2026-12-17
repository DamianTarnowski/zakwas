# Koszt i odbiór nocnej sesji GPU

17.12.2026. **Około 5,66 USD za zasoby wykonawcy**, łącznie z dyskiem i czterema
nieudanymi startami. To szacunek końcowy, osobno od zestawienia już zaksięgowanych opłat.
W szczegółach widać opóźnienie. Do rozliczenia używam pięciu identyfikatorów tej sesji.
Saldo jest wspólne z innym przebiegiem, więc różnica sald nie jest miarą kosztu Zakwasu.

## Rozliczenie według Runpod

Odczyt MCP z godziny 08:51:30 czasu polskiego. Początek okna 16.12.2026, 22:00 UTC,
godzinne przedziały. Dane z list-billing, list-pod-billing dla każdego z pięciu podów,
get-balance i list-pods. Własne przydziały są zamknięte. Poniższe sumy są w USD.

| Pozycja | Pięć własnych podów | Całe konto w tym oknie |
|---|---:|---:|
| GPU podów | 5,34931 | 6,47564 |
| Dyski podów | 0,03229 | 0,04444 |
| CPU podów | 0 | 0 |
| Serverless | 0 | 0 |
| Publiczne API modeli | 0 | 0 |
| Woluminy sieciowe i pozostałe przechowywanie | 0 | 0 |
| Klastry | 0 | 0 |
| **Razem zaksięgowane** | **5,38160** | **6,52008** |

Najwięcej kosztował własny pod RTX 5090 op40ns7fnx2xn8. W chwili odczytu Runpod
przypisał mu 5,31554 USD i wykazał 27 567 s. W rozliczeniu pozostałych
czterech nieudanych startów łącznie 0,06607 USD. Pozostałe
zasoby na koncie odpowiadają za 1,13848 USD już ujęte w zestawieniu.
Odczytane saldo 9,21 USD. Nie stosuję do niego ponownie odjęcia tych kwot.

## Jak powstał szacunek końcowy

Właściwy pod przydzielono 17.12 o 00:15:17, usunięcie potwierdzono o 08:18:27 czasu
polskiego. Około 8 godz. 3 min aktywności, czyli 8,052 godz. przy stawce 0,69 USD/h
odczytanej z rekordu poda. To około 5,56 USD za GPU. Dysk tymczasowy 30 GB kosztował
w wykazanym czasie około 0,0042 USD/h, co daje szacunkowo 0,034 USD za całe działanie.
Plus 0,066 USD przypisane już do startów bez działającej maszyny. Razem z niezaokrąglonych
składników około 5,66 USD. Nie dodawać tej kwoty do tabeli. Są to dwa widoki tej samej sesji.

Limit 16 USD opłacony przez Damiana. Bez doładowań, zmiany planu, stałego woluminu
lub wynajmu innej karty przez Codexa. Drugi agent korzystał z konta niezależnie.
Wcześniejszy pomiar CPU w [AZ01](../eksperymenty/AZ01-transfer-csharp/wyniki.md)
miał oddzielny koszt szacowany na 1,82 zł z zapasem. Po zmianie decyzji przez Damiana
Azure nie było ponownie wykorzystywane do obliczeń. Zużycia energii R620 nie mierzono.

## Co zostało po sesji

- Zero aktywnych lub zatrzymanych podów tego wykonawcy. Pozostały pod innego
  przebiegu nie był modyfikowany. O 08:39 Runpod pokazał na nim stan EXITED, tylko
  dysk tymczasowy i brak trwałych montowań. Zarejestrowany publiczny klucz SSH Zakwasu
  pozostał na koncie. Klucz prywatny nie opuszczał laptopa.
- W katalogu roboczym wykonawcy poza Git zachowano 289 zestawów wag, pośród nich
  287 treningów badawczych oraz dwa techniczne. Potwierdzono archiwum 642 plików
  dzienników z GPU i kopie danych sędziego. Usunięto kopie transferowe po weryfikacji.
- Zachowano oryginały w R620 w katalogach danych i wyników RP10 oraz RP11. Powtórnie
  potwierdzono wszystkie cztery listy kontrolne (łącznie 546 plików). Po zatrzymaniu
  własnych procesów usunięto tylko wydzielony katalog tymczasowy.
- Zapis API w pliku `runs/rp01/billing-verified.json`, dane sprzętu w
  `runs/rp01/hardware.json`. Zestawienie i raporty mają ścieżki względem
  `C:\Users\hdtdt\source\repos\zakwas-runpod`. Po scaleniu gałęzi Git nie przenosi
  danych z ignorowanego katalogu `runs`. Nie usuwać tego drzewa z jedyną kopią wag.
