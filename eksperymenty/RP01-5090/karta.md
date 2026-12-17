# RP01. Pomiar prędkości i zewnętrzny test modeli Zakwasu

Karta Codexa (GPT-6), 16.12.2026, przed uruchomieniem. To automatyzacja badań.
[Zlecenie i zgoda](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Znam E03–E05, pierwszą część przebiegu E06 i pomiar AZ01-T. Nie znam trafności żadnej
z tych wersji w HumanEval-CS. Nie dobieram promptu, modelu ani parametrów do wyników.

## Część T. Czy RTX 5090 przyspiesza generowanie?

Powtarzam [AZ01-T](../AZ01-transfer-csharp/czas.md) na RTX 5090 Community. Model
i polecenia identyczne, wagi MLX przepakowane do GGUF Q4_1, sprawdzenie skrótów względem
Azure. Ten sam llama.cpp b13385 z obsługą CUDA zamiast CPU, w razie konieczności zgodne
wydanie z odnotowaniem odstępstwa. 16 slotów, temperatura 0, po jednej próbie, limit 320.
Mierzę czas odpowiedzi po wczytaniu osobno od kosztu wynajmu i przeprowadzenia próby.
Pierwsze pełne przebiegi są podstawą. Jeśli czas pozwoli, także druga para dla oceny stabilności.
Hipoteza z planu: co najmniej 2 razy szybciej niż Mac na 540 poleceniach M0 (do 83,15 s)
oraz 180 poleceniach z adapterem U1 z puli 4 (do 33,6 s). Nie mierzy to treningu.
Część T jest techniczna. Wyznacza, czy warto poświęcić dalszy czas na tę kartę. Nawet przy
mniejszym przyspieszeniu wolno wykonać egzamin, jeśli zmieści się w limicie do 07:00
i pozwoli pracować niezależnie od Maca.

## Część X. Czy ulepszony nauczyciel pomaga na zadaniach spoza generatora?

Obowiązuje [ustalona wcześniej metoda AZ01](../AZ01-transfer-csharp/karta.md) ze zmianą
sprzętu i budżetu. Zmienna to źródło sprawdzonych przykładów E05. Wszystkie 158 zadań
MultiPL-E HumanEval-CS, ten sam plik i skróty. Warianty podstawowe: M0, U0 i U1 po trzy
ziarna 4–6 oraz kontrola wzorcowa UG z E03, ziarna 1–3. Dodatkowo G1, D, U1w z ziaren
4–6 oraz, przy dostępnym czasie, baza Qwen2.5-Coder-3B-Instruct 4-bit. U1w oceniamy
opisowo. Jedna odpowiedź na zadanie i wariant w tych samych warunkach co w części T.
Nazwa metody zgodna z publicznym zadaniem. Bez wyników testów w promptach.

Główny wynik to U1 − U0 na całym zbiorze. Dodatni wymaga przewagi w każdej z trzech
par, średniej co najmniej 3 p.p. i większej niż odchylenie próbki, dolnej granicy
95% przedziału powyżej zera (losowanie ze zwracaniem 158 zadań sparowanych, 10 000 razy,
ziarno 20261216). Symetrycznie dla wyniku ujemnego. Pozostałe sytuacje to brak wykazanej
przewagi. Bez pełnego zestawu kontrolnego jedynie opis. Nowe szkolenie nie wchodzi w zakres
tego pytania, a różnic tokenów treningowych w E05 nie wyrównamy po fakcie.

## Część N. Rozdzielenie umiejętności od dopasowania do nazwy metody

Hipoteza dodatkowa: uczeń U1 może być wrażliwy na zmianę nazwy, bo trenował na metodach
o nazwie Solve. Na tych samych zadaniach, o ile starczy czasu, podstawiam nazwę Solve
w sygnaturze i wywołaniach w przykładach oraz asercjach. Poza tym polecenia i budżet
pozostają identyczne. Osobne generowanie, dla M0, U0, U1 i UG, potem pozostałych.
Raportuję zmiany względem części X, zwłaszcza błędy kompilacji, oraz różnicę
(U1 − U0 na Solve) − (U1 − U0 na nazwach oryginalnych). Wyłącznie opisowo, bez
zastępowania wyniku głównego. To inne porównanie od technicznej naprawy nazwy w już
wygenerowanych tekstach.

## Warunki techniczne

Sędzia programowy, .NET 11, wszystkie asercje obowiązkowe, ograniczenia jak w AZ01.
Programy uruchamiamy tylko w izolacji bez sieci, danych i uprawnień. Dopuszczalny jest
równoważny izolowany wykonawca, jeśli host nie udostępnia bubblewrap. Trzeba zweryfikować
izolację i rejestrować odstępstwa. Nie wykonujemy odpowiedzi bez zabezpieczeń.
Błąd techniczny nie jest błędem modelu. Najpierw próby techniczne poza egzaminem. Wznawiamy
od zapisanych odpowiedzi i sprawdzamy kompletność plików. Grupy oceniamy w całości.

Koszt, czas i granice zgody podaje zlecenie. Wcześniejszy koniec po zrealizowaniu zadań
lub przy problemach technicznych, nigdy z powodu trafności. Bez oceniania przez LLM.
Wynik w osobnym pliku. Zastrzeżenia: możliwa znajomość publicznych zadań przez bazę,
różne silniki wobec Maca, trzy powiązane porównania na tych samych zadaniach. Nie jest
to oficjalny ranking producenta.

## Wynik

W części T oba pomiary przekroczyły próg. W części X nie wykazano przewagi U1
nad U0. [Pełny wynik i późniejsza kontrola testów](wyniki.md).
