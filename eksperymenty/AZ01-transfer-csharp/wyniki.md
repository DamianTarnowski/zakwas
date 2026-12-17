# AZ01-T. Ile daje Azure CPU w Zakwasie?

16.12.2026, Codex (GPT-6). [Karta i zakres](karta.md) · [pomiar czasu](czas.md) · [dziennik](../../zlecenia/2026-12-16-codex-azure-sprawdzian.md) · [plan RTX 5090](plan-5090.md)

**Na tych 540 poleceniach Mac mini M2 wygenerował odpowiedzi 10,63 razy szybciej od badanej
maszyny Azure CPU.** Na dodatkowych 180 poleceniach z adapterem przewaga Maca wyniosła 9,80 razy.
Na prośbę Damiana zakończyłem próbę po tych pomiarach. Na tę maszynę nie przenosiłbym długich
przebiegów. Nie wynajmowałem GPU.

## Wyniki

| Konfiguracja i zestaw E05 | Zadań | Mac, sekundy | Azure, sekundy | Czas Azure / Mac | Identyczny tekst |
|---|---:|---:|---:|---:|---:|
| Model bazowy, znane szablony | 360 | 113,3 | 1179,318 | 10,41 | 328/360 |
| Model bazowy, zarezerwowane | 180 | 53,0 | 589,017 | 11,11 | 157/180 |
| **Baza razem** | **540** | **166,3** | **1768,335** | **10,63** | **485/540 (89,8%)** |
| U1 z puli 4, zarezerwowane | 180 | 67,2 | 658,423 | 9,80 | 166/180 (92,2%) |

Dla bazy Mac osiągał 3,25 odpowiedzi/s, Azure 0,31 odpowiedzi/s. To 2 min 46 s wobec
29 min 28 s. Z adapterem 1 min 7 s wobec 10 min 58 s. W 142 ze 180 przypadków Azure z adapterem
dał inny tekst niż ta sama baza w Azure. Porównuję treść po usunięciu skrajnych białych znaków.
Inny tekst może oznaczać poprawne alternatywne rozwiązanie. **To nie są wyniki skuteczności.**

## Warunki i granice wniosku

- Te same polecenia E05 i rewizja wag Qwen2.5-Coder-1.5B-Instruct 4-bit. Jedna odpowiedź
  na zadanie, temperatura zero, limit 320 tokenów. Dla 540 zadań licznik wyjścia Maca
  pokazał 38 545 tokenów, Azure 37 434. Porównuję czas obsługi tych samych zadań, bo
  długości odpowiedzi i zasady liczenia tokenów w silnikach nie są identyczne.
- Mac pracował w E05 przez MLX, a odniesieniem są zapisane statystyki. Nie wznawiałem
  treningów ani generowania na Macu. Na Azure użyłem D8as_v6 (AMD EPYC, 8 vCPU i 32 GB RAM)
  w Polsce, llama.cpp b13385, 16 równoległych odpowiedzi i 4 wątki przypięte do różnych
  rdzeni fizycznych. Dla obu pomiarów pomijam czas załadowania modelu. Różnią się również
  grupowanie zadań i precyzja obliczeń. Jedno wykonanie na konfigurację.
- Zatwierdzony zakres jednorazowy. Wniosek Azure o cztery vCPU T4 zakończył się
  `QuotaNotAvailableForResource`. Microsoft nie podał szczegółowego powodu. Wynik CPU
  nie mówi, jak szybko działałoby GPU, ani ile potrwałby trening.
- Zweryfikowałem 15 plików wag wobec manifestów E03 i E05 i wszystkie 15 konwersji adapterów.
  Na danych E05 zmierzyłem bazę oraz jeden adapter. Sędzia przeszedł 5 kontroli technicznych
  i kompilację 158 sygnatur z 1102 asercjami. **Nie wygenerowano odpowiedzi na HumanEval-CS.**
  Po pomiarze szybkości Damian wybrał mały test i plan dla 5090. W AZ01 nie ma werdyktu
  o przewadze uczniów na zewnętrznym teście. To pytanie zostaje otwarte.

## Rachunek i sprzątanie

Czas od rozpoczęcia tworzenia zasobów do potwierdzenia ich usunięcia to 47 min 43 s
(22:31:18–23:19:01 czasu polskiego). Obejmuje instalację, transfer i weryfikację.
Orientacyjna wycena w PLN z [Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)
dla Poland Central, Linux, bez rezerwacji i bez odliczania ewentualnych kredytów:

| Pozycja | Stawka |
|---|---:|
| D8as v6 | 1,788798 zł/h |
| Standard IPv4 | 0,020327 zł/h |
| Standard SSD E6 64 GiB | 19,51416 zł/miesiąc |
| Operacje dyskowe | 0,008131 zł za 10 tys. |

Przy przeliczeniu miesiąca jako 730 godzin wychodzi około 1,46 zł za cały przedział
oraz orientacyjnie 0,02 zł za operacje na podstawie metryk systemu przed usunięciem VM.
Z 23% zapasu daje to **około 1,82 zł**. To estymacja, a nie odczyt faktury. Dokładne kwoty
zależą od rozliczenia subskrypcji. Pierwsze zapytanie o koszt zwróciło 429, a ponowne o 23:23
zwróciło 200 i zero pozycji dla tych zasobów. Brak zaksięgowanych pozycji nie oznacza darmowej pracy.

Azure potwierdził brak wszystkich sześciu zasobów tej próby (maszyny, dysku, karty sieciowej,
adresu IP, grupy zabezpieczeń i sieci). Ponowna kontrola o 23:19:15 zwróciła sześć odpowiedzi
404 i zero zasobów sesji w grupie. Nie zmieniano usług na R620 ani na Macu.

## Materiał do sprawdzenia

[Sumy kontrolne](sumy.txt) obejmują archiwum i 51 plików. Lokalne archiwum
`runs/AZ01-T-20261216.zip` zawiera odpowiedzi, logi techniczne, dane odniesienia, ceny
i potwierdzenie sprzątania. Wagi i surowe odpowiedzi pozostają poza Git. Aby sprawdzić
liczby, rozpakuj archiwum do pustego katalogu i wywołaj `python report.py timing KATALOG`.
[Odtworzenie](odtworzenie.md) opisuje również etapy zaplanowane, ale niewykonane.
