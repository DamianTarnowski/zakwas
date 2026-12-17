# Dziennik przebiegów

Jedna linia na przebieg: data, eksperyment, co wyszło, gdzie leżą dane. Nieudane też.

- 15.12.2026 — założenie repozytorium i konstytucji; przebiegów jeszcze nie było.
- 15.12.2026 — E00, próba dymna (3 modele, 20 zadań, 10 kroków): tor przeszedł na Qwen2.5-Coder-1.5B;
  Qwen3.5-0.8B i Qwen3.5-2B kończą trening brakiem pamięci GPU. Log: R620 `/mnt/ssd/zakwas/wyniki/E00/dym.log`.
- 15.12.2026 — E00, sonda Qwen3.5-0.8B (wsad 1, 2, 4): 1 krok/s i 4,7 GB; 0,33 kroku/s i 9 GB; brak
  pamięci. Model odpada. Wynik tylko w karcie E00.
- 15.12.2026 — E00, przebieg główny (4 modele, 600 zadań, trening próbny 300 kroków): żaden kandydat nie
  spełnia kryterium; Coder-1.5B 18,5% → 15,0% po treningu na wzorcach. Niepełne: 4 próby Qwen3-0.6B (brak
  pamięci), Qwen3-1.7B zatrzymany po ocenie wyjściowej. E1 w trybie „sam wynik” nie rusza. Dane: R620
  `/mnt/ssd/zakwas/wyniki/E00` (odpowiedzi, `e00.log`), adaptery: Mac `~/zakwas/adaptery/e00-*`.
- 15.12.2026 — E00b, próba dymna (Coder-1.5B, 120 zadań puli, 10 kroków): tor w trybie z rozumowaniem
  przeszedł w całości; 46% prób nie dochodzi do linii OUTPUT w limicie 320 tokenów; trening na długich
  przykładach 0,07 kroku/s. Dane próby usunięte, log: Mac `~/zakwas/log/e00b-dym.log`.
- 15.12.2026 — E00b, etap A, Coder-0.5B: 0,0% na szablonach znanych i nowych, bo model nie kończy linią
  OUTPUT (przy łagodnym odczycie 1,7%). Odpada. Dane: R620 `/mnt/ssd/zakwas/wyniki/E00b/Qwen2.5-Coder-0.5B-Instruct-4bit`.
- 15.12.2026 — E00b, etap A, Coder-1.5B: 27,8% na szablonach znanych, 14,2% na nowych; w 4 losowanych
  próbach (300 zadań) średnio 18,8%, choć raz 38,0%; 41% odpowiedzi bez linii OUTPUT. Spełnia warunek 1,
  idzie do etapu B. Dane: R620 `/mnt/ssd/zakwas/wyniki/E00b/Qwen2.5-Coder-1.5B-Instruct-4bit`.
- 15.12.2026 — E00b, etap B, Coder-1.5B, jedna runda samouczenia (372 przykłady z 1005 zadań, 300 kroków):
  G1 25,8% wobec 27,8% M0 na szablonach znanych, 9,8% wobec 14,2% na nowych; zyskane 63, utracone 75
  z 600. Warunek +5 punktów niespełniony, E1 nie rusza. Grupa kontrolna na wzorcach niezmierzona.
  Dane: R620 `/mnt/ssd/zakwas/wyniki/E00b`, adapter: Mac `~/zakwas/adaptery/e00b-Qwen2.5-Coder-1.5B-Instruct-4bit-G1`.
- 15.12.2026 — E00c, krzywa uczenia jednej rundy (te same 372 przykłady, punkty 25/50/100/200 kroków):
  18,3% / 26,2% / 23,8% / 28,8% wobec 27,8% M0; żaden punkt nie daje +5 punktów, przeuczenie nie tłumaczy
  braku przyrostu. E1 nie rusza. Dane: R620 `/mnt/ssd/zakwas/wyniki/E00c`, adapter z punktami pośrednimi:
  Mac `~/zakwas/adaptery/e00c-G1`.
- 15.12.2026 — Decyzja Damiana: projekt zamknięty wynikiem negatywnym po E00b i E00c. E1 się nie odbył.
  Na Macu zostają modele, adaptery i dane w `~/zakwas`, na R620 `/mnt/ssd/zakwas/{kod,dane,wyniki}`.
- 15.12.2026 — E02, przygotowanie zadań na R620 (test 300 + 150, trzy pule po 450, ślady z kompilatora,
  nic nie odrzucone) i próba dymna na Macu (24 zadania, 3 minuty): tor przeszedł. M0 w zapisie śladu
  prawie nie trzyma formatu (1 trafienie na 48 prób, 37 uciętych limitem), więc SW i SK mogą nie mieć
  danych. Trening 0,11 kroku/s, czyli 120 kroków w ok. 18 minut; krótszy trening niepotrzebny.
  Dane: R620 `/mnt/ssd/zakwas/dane/e02` (sumy w `sumy.txt` tamże), Mac `~/zakwas/dane/e02/dym`.

- 15.12.2026 — E02, M0 na teście (450 zadań, 9 minut): w zapisie śladu 1,1% (98% odpowiedzi uciętych
  limitem 240 tokenów, model pisze prozę zamiast śladu), w trybie rozumowania 15,8% (21,7% znane, 4,0%
  nowe). Punkt odniesienia: tryb rozumowania. Dane: R620 `/mnt/ssd/zakwas/wyniki/E02/{m0,m0r}`.
- 15.12.2026 — E02, ziarno 1 (67 minut): próby M0 na puli 450 zadań dają 40 przykładów z dobrym wynikiem
  i 3 z dobrym śladem, więc SW trenowany (równo na progu 40), SK nie. UG (ślady wzorcowe) 21,1% wyniku
  i 18,9% śladu, czyli +5,3 punktu nad odniesieniem; SW 6,4% (−9,3 punktu). Reguła stopu niespełniona
  (UG ≥ +5), liczymy ziarna 2 i 3. Dane: R620 `/mnt/ssd/zakwas/wyniki/E02/z1`, adaptery: Mac
  `~/zakwas/adaptery/e02-z1`.
- 15.12.2026 — E02, ziarno 2 (65 minut): SW 48 przykładów, SK 0. UG 20,2% (+4,4 punktu nad
  odniesieniem), SW 11,3% (−4,4). Dane: R620 `/mnt/ssd/zakwas/wyniki/E02/z2`, adaptery: Mac
  `~/zakwas/adaptery/e02-z2`.
- 15.12.2026 — E02, ziarno 3, pierwsze podejście: przerwane po ok. 20 minutach restartem Maca i R620
  (zanik zasilania ok. 16:50), w trakcie prób M0. Nic z niego nie weszło do wyniku. Log: R620
  `/mnt/ssd/zakwas/wyniki/E02/e02-z23.log`.
- 15.12.2026 — E02, ziarno 3 od początku (67 minut): SW 42 przykłady, SK 2. UG 24,4% (+8,7), SW 10,7%
  (−5,1). Dane: R620 `/mnt/ssd/zakwas/wyniki/E02/z3`, adaptery: Mac `~/zakwas/adaptery/e02-z3`.
- 15.12.2026 — E02, zestawienie z trzech ziaren: nauka ze śladów wzorcowych +6,1 punktu (próg 10,
  przedział [+2,9; +9,3]) — brak efektu w rozumieniu karty; runda samouczenia w zapisie śladu −6,3
  punktu; wariant z filtrem kroków nietrenowany (0–3 przykłady). Zestawienie: R620
  `/mnt/ssd/zakwas/wyniki/E02/zestawienie.json`, sumy w `eksperymenty/E02-sprawdzalne-kroki/sumy.txt`.
- 16.12.2026 — E03, przygotowanie zadań na R620 (40 sekund): test 360 zadań na szablonach znanych
  i 180 na zarezerwowanych, trzy pule po 450, zestaw dymny 90. Wygenerowano dwa razy tyle; odpadały
  zadania z mniej niż 3 różnymi wynikami (najczęściej `napisy-3-czestosc`, w puli ziarna 2 zostało
  z niego 9 zadań zamiast 16–17). Dane: R620 `/mnt/ssd/zakwas/dane/e03`, sumy w `dane/e03/sumy.txt`.
- 16.12.2026 — E03, próba dymna (4 minuty na Macu): M0 na zestawie dymnym 50 z 90 (55,6%), w dwóch
  próbach z temperaturą 0,8 choć raz 61,1%. Tempo: 3 odpowiedzi na sekundę, trening 0,12 kroku na
  sekundę (120 kroków to około 17 minut). Rozwiązania wzorcowe mają najwyżej 149 tokenów (limit 320).
  Adapter po 10 krokach na rozwiązaniach wzorcowych: 12 z 90, 67 odpowiedzi się nie kompiluje
  (składnia z Javy, dopisany `Main`, 32 odpowiedzi ucięte limitem). Stąd kalibracja tempa uczenia
  E03a przed właściwym przebiegiem. Dane: R620 `/mnt/ssd/zakwas/wyniki/E03/dym`.
- 16.12.2026 — E03a, kalibracja tempa uczenia (50 minut na Macu): uczeń na rozwiązaniach wzorcowych
  zestawu kalibracyjnego, ocena na zestawie dymnym E03 (90 zadań, M0 ma 50). Tempo 1e-4: 61 zadań
  i 24 odpowiedzi, które się nie kompilują; 3e-5: 85; 1e-5: 89. Według reguły z karty E03 idzie
  z tempem 1e-5. Dane: R620 `/mnt/ssd/zakwas/wyniki/E03a`, adaptery: Mac `~/zakwas/adaptery/e03a-lr*`,
  sumy w `eksperymenty/E03a-tempo-uczenia/sumy.txt`.
- 16.12.2026 — E03, M0 na teście i próby M0 na pulach (32 minuty na Macu): M0 rozwiązuje 63,1% testu
  (341 z 540; szablony znane 67,8%, zarezerwowane 53,9%), w pasmie 15–80% z karty. Pule: pojedyncza
  próba 54,6%, 55,1% i 53,9%; choć raz w 4 próbach 78,7%, 80,4% i 79,3%. Dane samouczenia: SW 354,
  362 i 357 przykładów, BW tyle samo (poprawnych 200, 194 i 186). Dane: R620
  `/mnt/ssd/zakwas/wyniki/E03/m0` i `z1`–`z3`.
- 16.12.2026 — E03b, część 1 na R620 (45 sekund): przyjęte próby M0 na pulach sprawdzone na szerszych
  wejściach (29–600 na zadanie). Błędnie przyjętych 8 z 982, 11 z 991 i 6 z 971 prób; wśród przykładów
  samouczenia SW 5 z 354, 3 z 362 i 4 z 357 (1,4%, 0,8%, 1,1%; próg z karty 2%). Dane: R620
  `/mnt/ssd/zakwas/wyniki/E03b`.
- 16.12.2026 — E03, ziarno 1 (58 minut na Macu, tempo uczenia 1e-5 z E03a, 120 kroków na wariant):
  SW 79,3% (428 z 540), BW 65,9%, UG 79,8% wobec M0 63,1%. Różnice: SW − M0 +16,1 punktu, SW − BW
  +13,3, UG − M0 +16,7. Na szablonach zarezerwowanych: SW 63,3%, BW 56,7%, UG 42,8% wobec M0 53,9%
  (UG na szablonach znanych 98,3%). Reguła stopu nie zadziałała (SW − M0 > 0), ziarna 2 i 3 idą
  w całości. Treningi: SW 184 tys. tokenów, BW 185 tys., UG 192 tys.; po 16 minut. Dane: R620
  `/mnt/ssd/zakwas/wyniki/E03/z1`, adaptery: Mac `~/zakwas/adaptery/e03-z1`.
- 16.12.2026 — E03, ziarna 2 i 3, pierwsza próba nieudana (6 i 2 minuty na Macu): oba treningi SW
  przerwane błędem „[METAL] Insufficient Memory”. O 3:55 narzędzie z R620, a o 3:57 coś z laptopa
  wysłało żądanie do Ollamy na Macu; Ollama wczytała gemmę (16 GB) w trakcie treningu. `bez-gemmy.sh`
  wyłącza tylko agenta, który gemmę odświeża, a przed cudzym żądaniem nie broni. Żadnych wyników z tych
  prób nie ma (adaptery bez znacznika `gotowe`). Od 4:09 ziarna idą przez nowy `zakwas/z-ponawianiem.sh`:
  czeka 3 minuty ciszy w logu Ollamy i ponawia przerwany etap. Logi: Mac
  `~/zakwas/log/e03-z{2,3}.proba1-brak-pamieci.log`.
- 16.12.2026 — E03, ziarno 2 (58 minut na Macu, druga próba, bez ponowień; 4:09–5:07): SW 79,1%
  (427 z 540), BW 53,1% (287), UG 81,9% (442) wobec M0 63,1%. Różnice: SW − M0 +15,9 punktu, SW − BW
  +25,9, UG − M0 +18,7. Na szablonach zarezerwowanych: SW 61,1%, BW 46,7%, UG 50,6% wobec M0 53,9%
  (UG na szablonach znanych 97,5%). Uczeń bez weryfikatora wypadł o 10 punktów gorzej niż model
  wyjściowy. Treningi: SW 184 tys. tokenów, BW 187 tys., UG 192 tys.; po 16–17 minut. E03b, część 2
  dla ziarna 2 (R620): błędnie przyjętych SW 5 z 427, BW 2 z 287, UG 13 z 442 (wszystkie 13 na
  szablonach zarezerwowanych). Dane: R620 `/mnt/ssd/zakwas/wyniki/E03/z2` i `wyniki/E03b`, adaptery:
  Mac `~/zakwas/adaptery/e03-z2`.
- 16.12.2026 — E03, ziarno 3 (59 minut na Macu w dwóch podejściach; 5:07–5:58 i 6:03–6:10): SW 78,7%
  (425 z 540), BW 59,6% (322), UG 82,8% (447) wobec M0 63,1%. O 5:57 żądanie z R620 znów wczytało gemmę
  i przebieg padł na braku pamięci, już po trzech treningach, w trakcie odpowiedzi SW na szablony
  zarezerwowane; `z-ponawianiem.sh` odczekał i dokończył same odpowiedzi na test. Treningi: SW 186 tys.
  tokenów, BW 186 tys., UG 193 tys.; po 16 minut. Dane: R620 `/mnt/ssd/zakwas/wyniki/E03/z3`,
  adaptery: Mac `~/zakwas/adaptery/e03-z3`.
- 16.12.2026 — E03, zestawienie z trzech ziaren: samouczenie z weryfikatorem +15,9 punktu ponad model
  wyjściowy (próg 5; na szablonach zarezerwowanych +11,3) — efekt z przeniesieniem. Weryfikator wobec
  braku weryfikatora +19,4 (próg 3) — efekt. Rozwiązania wzorcowe +18,3 (próg 5) — efekt, bez
  przeniesienia (na zarezerwowanych −3,3). Czas Maca łącznie ok. 3 godzin 40 minut. Zestawienie: R620
  `/mnt/ssd/zakwas/wyniki/E03/zestawienie.json`, sumy w `eksperymenty/E03-pisanie-kodu/sumy.txt`.
- 16.12.2026 — E03b, część 2 i zestawienie (R620, kilka minut): przy sędzim z szerszymi wejściami
  M0 62,6% zamiast 63,1%, SW 78,0–78,9%, BW 52,8–65,7%, UG 77,4–81,3%; różnice SW − M0 +15,7, SW − BW
  +19,0, UG − M0 +16,8, rozstrzygnięcia E03 bez zmian. UG ma na szablonach zarezerwowanych 8–13 odpowiedzi
  przyjętych błędnie na ziarno. Zestawienie: R620 `/mnt/ssd/zakwas/wyniki/E03b/zestawienie.json`, sumy
  w `eksperymenty/E03b-szersze-testy/sumy.txt`.
- 16.12.2026 — E04, przygotowanie na R620 (ok. minuty): trzy pule B po 450 zadań (ziarna generatora
  6101, 6201, 6301), rozłączne z testem, pulami A, zestawem dymnym i kalibracyjnym. Dane: R620
  `/mnt/ssd/zakwas/dane/e04`, sumy w `dane/e04/sumy.txt`.
- 16.12.2026 — E04, próby nauczycieli na Macu (6:16–7:48, cztery podejścia): trzy razy przebieg padł
  na braku pamięci, bo żądanie z R620 wczytało gemmę (6:28, 7:02, 7:23); `z-ponawianiem.sh` czekał
  i wznawiał, gotowe pliki prób nie były liczone drugi raz. Wynik: po 1800 prób M0 i G1 na każdej
  puli B. Ocena na R620 (`e04-r620.sh po-probach`, kilka minut): pojedyncza próba M0 54,2 / 55,2 /
  55,2%, G1 80,2 / 83,0 / 86,1%; zadania rozwiązane choć raz, czyli przykłady: U0 360 / 362 / 365,
  U1 415 / 421 / 425. Odpowiedzi przyjęte przez 12 testów, a błędne na szerszych wejściach: M0 1,9 /
  0,9 / 1,6%, G1 0,4 / 0,5 / 0,8% przyjętych prób. Dane: R620 `/mnt/ssd/zakwas/wyniki/E04/z{1,2,3}`.
- 16.12.2026 — E04, ziarno 1 (Mac 8:49–9:28, bez przerw; treningi U0 i U1 po 16 min): na teście E03
  U0 78,3% (znane 86,1 / nowe 62,8), U1 79,3% (90,6 / 56,7); dla porównania M0 63,1%, G1 79,3%.
  U1 − U0 = +0,9 p.p., na szablonach zarezerwowanych −6,1. Tokeny treningu: U0 189 tys., U1 187 tys.
  Dane: R620 `/mnt/ssd/zakwas/wyniki/E04/z1`, adaptery Mac `~/zakwas/adaptery/e04-z1/{U0,U1}`.
- 16.12.2026 — E04, ziarno 2 (Mac 9:28–10:07, bez przerw; treningi po 16 min): U0 77,0% (znane
  87,2 / nowe 56,7), U1 80,6% (90,0 / 61,7); G1 79,1%. U1 − U0 = +3,5 p.p., na szablonach
  zarezerwowanych +5,0. Tokeny treningu: U0 188 tys., U1 190 tys. Dane: R620
  `/mnt/ssd/zakwas/wyniki/E04/z2`, adaptery Mac `~/zakwas/adaptery/e04-z2/{U0,U1}`.
- 16.12.2026 — E04, ziarno 3 (Mac 10:07–10:47, bez przerw; treningi 16 i 17 min): U0 78,3% (znane
  86,1 / nowe 62,8), U1 85,7% (90,8 / 75,6); G1 78,7%. U1 − U0 = +7,4 p.p., na szablonach
  zarezerwowanych +12,8. Tokeny treningu: U0 188 tys., U1 197 tys. Dane: R620
  `/mnt/ssd/zakwas/wyniki/E04/z3`, adaptery Mac `~/zakwas/adaptery/e04-z3/{U0,U1}`.
- 16.12.2026 — E04, zestawienie trzech ziaren (R620, `e04-analiza.py`): U1 − U0 = +0,9 / +3,5 / +7,4,
  średnio +4,0 (próg 3), odchylenie 3,3, przedział [+1,9; +6,0]; na szablonach zarezerwowanych +3,9,
  przedział [−0,9; +8,7]. Rozstrzygnięcie: efekt dodatni bez potwierdzonego przeniesienia. Czas Maca
  w E04: około 3,5 h z 4. Pliki: `wyniki/E04/zestawienie.{json,txt}`, `opis.txt`, sumy w karcie.
- 16.12.2026 — E04, kontrola poza kartą (R620, kilkanaście minut): odpowiedzi U0 i U1 na teście
  sprawdzone ostrzejszym sędzią z E03b. Uczniowie tracą 0,2–1,0 p.p.; U1 − U0 = +1,1 / +3,1 / +7,6,
  średnio +4,0. Na szablonach znanych +4,4 / +2,8 / +4,7 (sędzia z karty), na zarezerwowanych
  −6,1 / +5,0 / +12,8. Pliki: `wyniki/E04/szerzej/`.
- 16.12.2026 — E05, przygotowanie danych na R620 (`e05-przygotuj-r620.sh`). Pierwsze podejście stanęło
  na generatorze („za mało różnych zadań: tablice poziom 1”): pełna rozłączność pul z zadaniami E03, E03a
  i E04 jest niemożliwa, bo osiem szablonów ma po 190–380 różnych zadań. Karta poprawiona przed
  przebiegiem modelu: w tych ośmiu szablonach pule mogą powtarzać dawne zadania (88–113 z 450 na pulę),
  w pozostałych 19 są rozłączne. Test (360 + 180 zadań, ziarna 9501 i 9502) powstał za pierwszym razem
  i ma te same sumy po obu podejściach; 0 zadań wspólnych z E03, E03a, E04; kontrola przecieku danych UG
  z E03 wobec nowego testu: 0 wspólnych. Dane: `/mnt/ssd/zakwas/dane/e05` (sumy w `sumy.txt`).
- 16.12.2026 — E05, test programu `analiza.py` i nowych trybów `dane_kod.py` (`polacz`, `--tylko-z`) na
  plikach E03 i E04 podstawionych pod warianty E05 (bez modelu; to nie wynik): kod 0, rozstrzygnięcia
  pytań 0 i 1 zgodne z E03 i E04, stary tryb `z-prob` daje pliki identyczne z E04. Recenzja Gemini przed
  startem: `recenzje/2026-12-16-gemini-karta-e05.md` (5 z 9 uwag przyjętych, poprawki w karcie i analizie).
- 16.12.2026 — E05, etap `start` (Mac 11:18–12:00, jedno podejście): M0 na nowym teście 60,4% (znane
  63,9%, nowe 53,3%); adaptery UG z E03 na nowym teście 80,2 / 79,4 / 85,0% (nowe 41,7 / 43,9 / 60,6%).
  Próby M0 na pulach A (4 na zadanie, temp. 0,8): pojedyncza próba 55,4 / 54,6 / 54,3%, zadania
  rozwiązane choć raz 80,7 / 78,9 / 79,6%; dane G1: 363 / 355 / 358 przykładów. Wyniki:
  `/mnt/ssd/zakwas/wyniki/E05/{m0,ug1,ug2,ug3,z4,z5,z6}`, log `wyniki/E05/log/po-starcie.log`.
- 16.12.2026 — E05, etap `g1`, ziarno 4 (Mac 12:06–12:47, jedno podejście; trening 16 min): G1 78,5%
  (znane 83,6%, nowe 68,3%) wobec M0 60,4%. Próby na puli B: pojedyncza próba M0 55,1%, G1 81,7%;
  rozwiązane choć raz M0 80,2%, G1 92,2%; obaj 355, tylko M0 6, tylko G1 60. Dane: U0 361, U1 415,
  U1w 355, D 724 przykłady. Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z4`, adapter Mac `~/zakwas/adaptery/e05-z4/G1`.
- 16.12.2026 — E05, etap `g1`, ziarno 5 (Mac 12:47–14:09, pięć podejść). Cztery przerwania błędem
  „[METAL] … Insufficient Memory” (12:54, 13:09, 13:17, 13:44) po żądaniach `/api/chat` z R620 do gemmy;
  trzy razy padł trening G1 (zaczynał od nowa z tym samym ziarnem), raz losowanie prób. Cudze żądania
  dostawały przy tym błąd 500. Wołającym jest prawdopodobnie SecondBrain (konfiguracja na R620 wskazuje
  na Ollamę na Macu; niepotwierdzone). Wynik: G1 81,3% (znane 89,7%, nowe 64,4%); próby na puli B:
  pojedyncza próba M0 55,4%, G1 85,4%; rozwiązane choć raz 360 i 422; obaj 355, tylko M0 5, tylko G1 67.
  Dane: U0 360, U1 422, U1w 355, D 715. Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z5`, adapter Mac
  `~/zakwas/adaptery/e05-z5/G1`.
- 16.12.2026 — E05, etap `g1`, ziarno 6 (Mac 14:09–14:51, jedno podejście; trening 16 min): G1 75,7%
  (znane 83,9%, nowe 59,4%). Próby na puli B: pojedyncza próba M0 53,3%, G1 82,3%; rozwiązane choć raz
  365 i 418; obaj 356, tylko M0 9, tylko G1 62. Dane: U0 365, U1 418, U1w 356, D 723. G1 − M0 w trzech
  ziarnach: +18,1 / +20,9 / +15,3 (rozstrzygnięcie pytania 0 poda `analiza.py` po komplecie części 1).
  Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z6`, adapter Mac `~/zakwas/adaptery/e05-z6/G1`.
- 16.12.2026 — E05, etap `ucz`, ziarno 4 (Mac 14:51–15:31, jedno podejście; treningi po 16 min): U0 81,5%
  (znane 90,0%, nowe 64,4%), U1 86,7% (znane 91,1%, nowe 77,8%). U1 − U0 = +5,2 (znane +1,1, nowe +13,4).
  Tokeny odpowiedzi zliczone w treningu: U0 68,8 tys., U1 72,7 tys. (+5,6%, ponad próg 5% z karty).
  Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z4`, adaptery Mac `~/zakwas/adaptery/e05-z4/{U0,U1}`.
- 16.12.2026 — E05, etap `ucz`, ziarno 5 (Mac 15:31–16:10, jedno podejście): U0 75,9% (znane 86,4%,
  nowe 55,0%), U1 81,7% (znane 90,3%, nowe 64,4%). U1 − U0 = +5,7 (znane +3,9, nowe +9,4). Tokeny
  odpowiedzi w treningu U1 wobec U0: +4,3%. Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z5`, adaptery Mac
  `~/zakwas/adaptery/e05-z5/{U0,U1}`.
- 16.12.2026 — E05, etap `ucz`, ziarno 6 (Mac 16:10–16:50, jedno podejście): U0 74,6% (znane 81,9%,
  nowe 60,0%), U1 82,0% (znane 88,6%, nowe 68,9%). U1 − U0 = +7,4 (znane +6,7, nowe +8,9). Tokeny
  odpowiedzi w treningu U1 wobec U0: +6,9% (ponad próg 5%). Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z6`,
  adaptery Mac `~/zakwas/adaptery/e05-z6/{U0,U1}`.
- 16.12.2026 — E05, część 1, zestawienie (`e05-analiza.py`, kod 0; `wyniki/E05/zestawienie-czesc1.{txt,json}`).
  Pytanie 0: G1 − M0 = +18,1 / +20,9 / +15,4, średnia +18,1 (próg 5), przedział [+14,7; +21,7], na
  zarezerwowanych +10,7 — powtórzony. Pytanie 1a: U1 − U0 = +5,2 / +5,7 / +7,4, średnia +6,1 (próg 3),
  odchylenie 1,2, przedział [+4,2; +8,0], na zarezerwowanych +10,6 [+6,3; +14,8], przedział z losowania
  szablonów [+2,5; +9,9]. Pytanie 1b (szablony znane): +1,1 / +3,9 / +6,7, średnia +3,9, przedział po
  zadaniach [+2,0; +5,8], po szablonach [+0,4; +8,0]. Rozstrzygnięcie pytania 1: powtórzony na całym
  teście i na szablonach znanych. Zastrzeżenie z karty: tokeny odpowiedzi w treningu U1 wobec U0 +5,6%,
  +4,3%, +6,9% (dwa ziarna ponad 5%). Czas Maca części 1: 11:18–16:50 (5 h 32 min z przerwaniami
  w ziarnie 5; limit 6,5 h). Część 2 (D, U1w) ruszyła 16:50.
- 16.12.2026 — E05, etap `dodatki`, ziarno 4 (Mac 16:50–17:50, jedno podejście; trening D 34 min, U1w
  17 min): D 79,4% (znane 86,9%, nowe 64,4%), U1w 80,2% (znane 86,7%, nowe 67,2%). U1 − D = +7,2,
  U1w − U0 = −1,3, U1 − U1w = +6,5, D − U0 = −2,0. Tokeny odpowiedzi: G1 + U1 wobec D +1,9%, U1w wobec U0
  +0,6%; U1w ma 98,3% zadań U0. Wyniki: `/mnt/ssd/zakwas/wyniki/E05/z4`, adaptery Mac
  `~/zakwas/adaptery/e05-z4/{D,U1w}`.
- 16.12.2026 — E05, etap `dodatki`, ziarno 5 (Mac 17:50–18:52, jedno podejście): D 83,0% (znane 90,6%,
  nowe 67,8%), U1w 82,2% (znane 86,4%, nowe 73,9%). U1 − D = −1,3, U1w − U0 = +6,3, U1 − U1w = −0,6,
  D − U0 = +7,0. Znaki odwrotne niż w ziarnie 4 (tam +7,2, −1,3, +6,5, −2,0), więc pytania 2 i 3 nie
  spełnią warunku „ten sam znak w każdym ziarnie” bez względu na ziarno 6. Wyniki:
  `/mnt/ssd/zakwas/wyniki/E05/z5`, adaptery Mac `~/zakwas/adaptery/e05-z5/{D,U1w}`.
- 16.12.2026 — E05, etap `dodatki`, ziarno 6 (Mac 18:52–19:53, jedno podejście): D 78,9% (znane 83,6%,
  nowe 69,4%), U1w 80,9% (znane 84,2%, nowe 74,4%). U1 − D = +3,1, U1w − U0 = +6,3. Wyniki:
  `/mnt/ssd/zakwas/wyniki/E05/z6`, adaptery Mac `~/zakwas/adaptery/e05-z6/{D,U1w}`. Po etapie gemma
  wczytana, blokady brak.
- 16.12.2026 — E05, zestawienie końcowe (`e05-analiza.py`, kod 0; `wyniki/E05/zestawienie.{txt,json}`).
  Pytanie 0 powtórzone (+18,1). Pytanie 1: wynik E04 powtórzony na całym teście i na szablonach znanych
  (U1 − U0 = +5,2 / +5,7 / +7,4, średnia +6,1). Pytanie 2 (U1 − D = +7,2 / −1,3 / +3,1, średnia +3,0,
  odchylenie 4,3): nie wykazano różnicy. Pytanie 3 (U1w − U0 = −1,3 / +6,3 / +6,3, średnia +3,8,
  odchylenie 4,4): nie wykazano różnicy. Czas Maca części 2: 16:50–19:53 (3 h 03 min, limit 3,5 h);
  razem E05 8 h 35 min. Wynik w karcie, wnioski w `WNIOSKI.md` (punkty 13–16, zasady 20–22).
- 16.12.2026 — E05, kontrola poza kartą (R620, `szerzej-r620.sh` i `szerzej.py`, kod 0, 0 błędów
  narzędzia): odpowiedzi U0, U1, D i U1w przyjęte przez 12 testów sprawdzone ostrzejszym sędzią z E03b.
  Uczniowie tracą 0,0–1,7 p.p. (najmniej U1 i U1w, najwięcej D i U0). U1 − U0 = +5,6 / +6,7 / +8,0,
  U1 − D = +8,0 / −0,2 / +4,1, U1w − U0 = −1,1 / +7,0 / +7,2; rozstrzygnięcia bez zmian. Pliki:
  `wyniki/E05/szerzej/`. Sprzątanie: `tmp/` na R620 puste, na Macu usunięty adapter próbny `e03-dym`;
  sumy w `eksperymenty/E05-powtorka-uczen-nauczyciel/sumy.txt`.
- 16.12.2026 — E06, przygotowanie (bez modelu). Karta w commicie `998c043`, przed nią recenzja Gemini
  (`recenzje/2026-12-16-gemini-karta-e06.md`, 9 uwag, 7 przyjętych) i opinia Codexa po E05 z odpowiedzią.
  Test programu `e06-analiza.py` na ocenach E05 podstawionych pod powtórzenia (dwa razy, przed i po
  poprawkach): kod 0, niepełny komplet zatrzymuje rozstrzygnięcia; pliki testowe usunięte. R620:
  `e06-r620.sh dane-u0w` (kod 0): U0w 355 / 355 / 356 przykładów, 0 wspólnych z testem; dane na Macu,
  sumy zgodne.
- 16.12.2026 — odczyt na R620 (bez modelu) do uwagi 5 Codexa po E05: przykłady G1 w danych U1, które
  odpadają na szerszych wejściach. Zadania wspólne z U0: 8 z 1066 (2 / 4 / 2). Zadania rozwiązane tylko
  przez G1: 7 ze 189 (1 / 0 / 6). Tych siedem to dwa szablony poziomu 3: `tablice-3-rekordy` (3 razy;
  porównanie tylko z poprzednim elementem zamiast ze wszystkimi wcześniejszymi) i `napisy-3-slowo-max`
  (4 razy, wszystkie w ziarnie 6; remis rozstrzygany przez pierwsze wystąpienie słowa albo słownik, błąd
  wychodzi dopiero przy powtórzonych słowach). Do wyniku E06 i do planu trudniejszych wejść.
- 16.12.2026 — E06, start nocnego przebiegu na Macu (`e06-noc.sh`, 20:41): dziewięć etapów po kolei
  (powtórzenie 1 dla ziaren 4, 5, 6, potem powtórzenie 2, potem U0w), każdy przez `z-ponawianiem.sh 6`.
- 16.12.2026 — E06, ziarno puli 4, powtórzenie 1 (ziarno treningu 401; Mac 20:41–21:57, jedno podejście;
  ocena na R620 kod 0): U0 81,3% (znane 85,8%, zarezerwowane 72,2%), U1 83,3% (90,3 / 69,4), D 83,5%
  (88,3 / 73,9). W E05 na tych samych danych: 81,5 / 86,7 / 79,4. Podgląd, bez rozstrzygnięć. Wyniki:
  `/mnt/ssd/zakwas/wyniki/E06/z4/r1`, adaptery Mac `~/zakwas/adaptery/e06-z4-r1`.
- 16.12.2026 — E06, ziarno puli 5, powtórzenie 1 (ziarno treningu 501; Mac 21:57–23:16, jedno podejście;
  ocena na R620 kod 0): U0 78,1% (znane 85,3%, zarezerwowane 63,9%), U1 78,9% (89,4 / 57,8), D 84,3%
  (90,0 / 72,8). W E05 na tych samych danych: 75,9 / 81,7 / 83,0. Podgląd, bez rozstrzygnięć. Wyniki:
  `/mnt/ssd/zakwas/wyniki/E06/z5/r1`, adaptery Mac `~/zakwas/adaptery/e06-z5-r1`.
- 17.12.2026 — E06, ziarno puli 6, powtórzenie 1 (ziarno treningu 601; Mac 23:16–00:38, jedno podejście;
  ocena na R620 kod 0): U0 80,2% (84,4 / 71,7), U1 79,8% (88,9 / 61,7), D 79,8% (85,6 / 68,3). W E05 na tych
  samych danych: 74,6 / 82,0 / 78,9. Podgląd, bez rozstrzygnięć. Wyniki: `/mnt/ssd/zakwas/wyniki/E06/z6/r1`,
  adaptery Mac `~/zakwas/adaptery/e06-z6-r1`.
- 17.12.2026 — zlecenie dla Codexa: dziesięć niezależnych linii na wynajętej RTX 5090
  (`zlecenia/2026-12-17-codex-niezalezne-linie.md`). Jego wcześniejsze prace tej nocy (AZ01, RP01–RP09) są na
  gałęzi `praca/codex-runpod-5090`, jeszcze nieprzejrzane i niescalone.
- 17.12.2026 — przeliczenie RP03 i RP04 Codexa z surowych ocen na R620, własnym kodem prowadzącego (ok. 2:00): liczby
  się zgadzają. RP04: te same adaptery E05 na 5090 dają U1 − U0 = +5,68 (Mac +6,11), zgodnych 10 133 z 10 260
  werdyktów; jego sędzia odtworzył moje oceny E05 bez różnic (porównałem 8640, bez UG). RP03 (trzy pule E05, po trzy
  treningi, równe tokeny): przy dwóch próbach nauczyciela uczeń G1 − uczeń M0 = +5,53 (+1,7, +8,0, +7,0), przy czterech
  +3,02 (+1,8, +2,1, +5,2); na znanych +7,4 i +5,6, na zarezerwowanych +1,9 i −2,2. Scalenie po przejrzeniu gałęzi.
- 17.12.2026 — RP10: przeczytana karta i skrypty Codexa przed startem, bez znalezionych błędów; reguły zgodne ze
  zleceniem. Przed powstaniem wyników napisany niezależny program kontrolny
  (`eksperymenty/RP10-niezalezne-linie/kontrola-prowadzacego.py`), zgodny z programem Codexa na losowych danych.
- 17.12.2026 — przeliczenie RP05 Codexa (trzecia generacja, trzy linie E05, po trzy treningi) z surowych ocen, własnym
  kodem: liczby się zgadzają. Uczniowie M0 74,36, G1 77,94, U0 80,64, D 79,59, U1 81,56, wzorców 76,42. Główne U1 − G1
  +3,62 spełnia kryterium karty, ale +2,70 z tego daje sama zamiana puli A na B (U0 − G1), a druga runda +0,93
  (U1 − U0, jedna pula na minusie). Przyspieszenia nie widać. Opinia Gemini z odpowiedzią:
  `recenzje/2026-12-17-gemini-wynik-rp05.md`; z niej hipoteza 8 i zlecenie RP11.
- 17.12.2026 — analizy dodatkowe RP05 z pomysłów Gemini (różnorodność prób, normy wag, dziedziczenie stylu), przeliczone
  na laptopie i R620 bez GPU: `eksperymenty/RP05-analizy-dodatkowe/`, opis w `recenzje/2026-12-17-gemini-co-jeszcze-zbadac.md`.
  Z nich hipotezy 9 i 10; hipoteza 9 ma przewidywanie dla RP10 zapisane przed otwarciem wyników.
- 17.12.2026 — Gemini prowadzi z bezpośredniego zlecenia Damiana GM01 (gałąź `praca/gemini-gm01`, własna karta Runpod):
  czy uczniom na wzorcach szkodzi obcy styl, czy zadania ponad siły modelu (hipoteza 4), oraz pierwsza próba DPO. Karta
  przeczytana, zapisana przed przebiegiem; wyników jeszcze nie ma.
- 17.12.2026 — E06, ziarno puli 4, powtórzenie 2 (ziarno treningu 402; Mac 0:38–1:55, jedno podejście; ocena kod 0):
  U0 78,7% (znane 86,1%, zarezerwowane 63,9%), U1 81,7% (90,6 / 63,9), D 83,0% (87,2 / 74,4).
- 17.12.2026 — E06, ziarno puli 5, powtórzenie 2 (ziarno treningu 502; Mac 1:55–3:16, jedno podejście; ocena kod 0):
  U0 77,6% (85,0 / 62,8), U1 78,9% (88,9 / 58,9), D 83,7% (88,3 / 74,4).
- 17.12.2026 — E06, ziarno puli 6, powtórzenie 2 (ziarno treningu 602; Mac 3:16–4:39, jedno podejście; ocena kod 0):
  U0 79,1% (84,2 / 68,9), U1 79,6% (88,3 / 62,2), D 79,4% (83,3 / 71,7). Wyniki `/mnt/ssd/zakwas/wyniki/E06/z<S>/r2`,
  adaptery Mac `~/zakwas/adaptery/e06-z<S>-r2`.
- 17.12.2026 — **E06, rozstrzygnięcia (komplet dla pytań 1 i 2):** U1 − U0 = +1,2 (+2,5 / +1,0 / +0,1, próg 3),
  „nieutrzymany”; U1 − D = −1,9 (−0,7 / −5,1 / +0,1), „nie wykazano różnicy”. Trafienia przeliczone drugą drogą; 34
  przekroczenia czasu ocenione ponownie na R620, bez zmiany werdyktu. Trwają etapy U0w (opisowe).
- 17.12.2026 — E06, etapy U0w dla ziaren 4, 5, 6 (Mac 4:39–5:39, po jednym podejściu; oceny kod 0): U0w 80,7 / 78,9 / 77,8%.
  U1w − U0w średnio +2,0, U0w − U0 +1,8, opisowo. **E06 zakończony**, 8 h 58 min Maca. Gemma wróciła, blokady nie ma,
  `tmp/` na R620 bez naszych plików.
- 17.12.2026 — **RP10 Codexa (dziesięć linii), werdykty gotowe 6:36, przeliczone `kontrola-prowadzacego.py`** (sumy
  plików zgodne, CSV zgodny z surowymi ocenami, 59 940 wierszy). U1 − U0: całość +2,61 [+1,31; +3,91], „nie rozstrzygnięto;
  mały dodatni efekt, poniżej progu”; znane +5,06 „przewaga”; zarezerwowane −2,30 „nie rozstrzygnięto”. U1 − D: +0,71
  [−0,43; +1,85], „efekt co najmniej 3 punktów wykluczony”. Odstępstwo: o 4:35 Codex pokazał Damianowi na jego pytanie wyniki
  pierwszych czterech linii, już po zapisaniu celu dziesięciu. Hipoteza 9 (styl) sprawdzona `styl-prowadzacego.py`: 10 z 10
  linii na znanych i na zarezerwowanych. Raport Codexa i scalenie gałęzi: po jego zakończeniu.
- 17.12.2026 — **RP11 Codexa (wybór rozwiązań, hipoteza 8), komplet dziesięciu linii, werdykty gotowe 7:51**, przeliczone
  `eksperymenty/RP11-wybor-rozwiazan/kontrola-prowadzacego.py` (reguły z RP10; program napisany po powstaniu pliku, przed
  otwarciem). 48 600 werdyktów zgodnych z surowymi ocenami, 133 sumy plików zgodne, wybory N, O, L odtworzone z zapisanych
  NLL dla wszystkich 3573 zadań. N − O: całość +0,55 [−1,46; +2,56], „efekt co najmniej 3 punktów wykluczony”; znane +1,04
  i zarezerwowane −0,43, „nie rozstrzygnięto”. N − L: −0,23 [−1,86; +1,39], „efekt co najmniej 3 punktów wykluczony”.
  Hipoteza 8 niepotwierdzona. Raport Codexa i scalenie gałęzi: po jego zakończeniu.
- 17.12.2026 — scalone na `main` gałęzie Codexa `praca/codex-azure-sprawdzian` (AZ01) i `praca/codex-runpod-5090` do `771c6e3`
  (RP01–RP05, RP08–RP11, karty RP06 i RP07). Przejrzane: raporty i karty, brak sekretów i zmian w cudzych plikach, w dwóch
  zleceniach wzięta wersja Codexa z dopisanym „Wykonaniem”. HumanEval (RP01, RP01b, RP08) przeliczony własnym kodem
  z surowych ocen, bez różnic; RP03, RP04, RP05, RP10 i RP11 przeliczone wcześniej; RP02 i RP09 tylko przeczytane.
  Przebiegi Codexa, także nieudane, są w sekcjach „Wykonanie” i „Dziennik” w `zlecenia/`.
- 17.12.2026 — scalone RP06 i RP07 Codexa (do `d5cc5e2`), oba przeliczone własnym kodem z surowych ocen, bez różnic. MBPP
  (360 zadań): model wyjściowy 57,8%, U0 57,2%, U1 55,2%. HumanEval, uczniowie RP03 i RP05: od +3,0 do +6,7 wobec modelu
  wyjściowego, S2 − B2 +1,13 i C2 − C1 +1,69, „nie rozstrzygnięto”. Punkt 24 wniosków, napisany godzinę wcześniej
  („zysk nie przenosi się”), był za mocny i został poprawiony. Codex usunął swoją kartę o 8:18 i potwierdził to odczytem.
- 17.12.2026 — E07, przygotowanie bez modelu (R620): z AceCode-87K (87 149 zadań, MIT) 4970 kandydatów w C#, w
  `/mnt/ssd/zakwas/dane/e07`, SHA-256 `ba32dc6a…bfa5`. Sprawdzacz z siedmioma nowymi typami (`kod/sprawdzacz-bin-e07`): 2340 starych
  odpowiedzi RP10, 0 różnic w werdyktach. Próba toru na wcześniejszej wersji listy: Gemini 4 Neon rozwiązał 41 z 45 zadań.
  Pierwsza wersja odsiewu łączyła powtórki łańcuszkiem i skleiła 3770 zadań w jedną grupę; poprawiona. Karty E07, E08, E09
  i zlecenie dla Codexa zapisane przed pierwszym przebiegiem, recenzja w `recenzje/2026-12-17-gemini-karty-e07-e09.md`.
  Scalony końcowy raport Codexa z nocy (`52e303b`); pary z sortowaniem (112 i 2) odtworzone jego skryptem.
- 17.12.2026 — E07, E09 i E08 na wynajętej RTX 5090 (Codex, 13:20–21:43): 183 treningi, 358 718 odpowiedzi, 5,90 USD, saldo po
  usunięciu karty 3,31 USD. Cztery wcześniejsze przydziały maszyny nieudane (0,05 USD). Wszystkie trzy główne różnice E07
  poniżej progu (+0,46, +0,46, −0,14), E08 +0,84, E09 −1,13 „nie rozstrzygnięto”, hipoteza zapominania bez poparcia. Prowadzący
  odtworzył średnie i rozstrzygnięcia własnym kodem z surowych ocen R620 (`wyniki/E07`, `E08`, `E09`), bez różnic.
- 17.12.2026 — E10 przygotowane (karta, 337 zadań, pliki na Macu i R620), nieuruchomione: czeka na zgodę Damiana na zajęcie Maca.
- 17/18.12.2026 — E10 (Mac mini 23:06–0:24, R620): 4044 odpowiedzi M0 na 337 zadaniach, których wcześniej nie rozwiązał.
  Sześć podejść padło z brakiem pamięci GPU (B przy porcji 64 cztery razy, K przy porcji 32 dwa razy); porcje po 32 zadania
  przechodziły osobno, w zapisie pamięci skoki do 16 GB w jednej porcji. Ostatecznie B porcja 32, K porcja 16. Wynik: z komunikatem
  sędziego 87 zadań, bez podpowiedzi 115, z samym błędnym kodem 55; K − N −8,31 [−14,54; −2,37]. Gemma przywrócona, pliki robocze usunięte.
