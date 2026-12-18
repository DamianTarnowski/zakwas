# Konstytucja projektu Zakwas

Wersja 3 z 18.12.2026. Zmiany tylko za zgodą Damiana, z datą i powodem w sekcji „Historia zmian”.

## 1. Po co to jest

Zakwas to domowe laboratorium do badania, czy mały model językowy potrafi ulepszać kolejne wersje siebie
i czy ta zdolność rośnie z generacji na generację.

Pytanie badawcze: **czy przy stałym, równym budżecie obliczeniowym model po jednej rundzie samouczenia jest
lepszym nauczycielem dla następnej generacji niż model wyjściowy?**

To hobby badawcze. Nie produkt i nie plan zarobku. Jeśli coś z tego kiedyś wyrośnie, dobrze,
ale żadna decyzja w projekcie nie zakłada, że wyrośnie.

Wyniki publikujemy: repozytorium jest jawne, razem z wynikami negatywnymi, recenzjami i historią.

## 2. Założenia trzeźwości

1. **Nie zakładamy wzrostu wykładniczego.** Oczekiwany wynik to przyrost w pierwszej generacji i plateau
   w następnych. Każdy inny wynik wymaga powtórzenia, zanim w niego uwierzymy.
2. **Wynik „nie działa” jest wynikiem.** Zapisujemy go tak samo starannie jak dodatni i nie ukrywamy.
3. **Wiedza przychodzi z weryfikatora, a nie z „samo”.** Model nie tworzy informacji z niczego. Przyrost
   bierze się ze środowiska, które mówi, co jest poprawne. Dlatego najwięcej pracy idzie w zadania i testy.
4. **Słowa mają znaczenie.**
   - „Samodoskonalenie” piszemy tylko wtedy, gdy ulepszony model sam staje się tym, który ulepsza następny.
   - Gdy eksperymenty projektuje duży model z chmury, a mały jest obiektem, to jest „automatyzacja badań”.
   - Gdy uczymy mały model od większego, to jest „destylacja”.
5. **Mały model nie jest badaczem.** Rolę „naukowca” może pełnić duży model, ale wtedy uczciwie to nazywamy
   (punkt 4) i nie liczymy jako dowodu na rekurencję.

## 3. Zasady metody (twarde)

1. **Karta przed uruchomieniem.** Każdy eksperyment ma kartę z hipotezą, jedną zmienianą rzeczą, budżetem
   i kryterium rozstrzygnięcia („uznamy efekt, jeśli…”). Karta trafia do repozytorium przed pierwszym
   przebiegiem. Po przebiegu dopisujemy wynik, karty nie przerabiamy.
2. **Równy budżet.** Porównywane warianty dostają tyle samo: tokenów treningowych, wygenerowanych prób
   i czasu. Wariant, który dostał więcej, niczego nie dowodzi.
3. **Zamrożony zbiór testowy.** Zadania testowe powstają raz, z osobnego ziarna losowego, i nigdy nie trafiają
   do treningu ani do promptów. Przed każdym treningiem automatycznie sprawdzamy, czy dane treningowe nie
   pokrywają się z testem.
4. **Grupy kontrolne są obowiązkowe:** model wyjściowy, wariant ze stałym nauczycielem i górna granica
   (trening na odpowiedziach wzorcowych). Bez nich przyrostu nie da się zinterpretować.
5. **Co najmniej trzy ziarna losowe.** Raportujemy średnią i rozrzut. Różnica mniejsza niż rozrzut między
   ziarnami to brak efektu.
6. **Sędzią jest program, a nie model.** Poprawność rozstrzyga kompilator, testy albo generator odpowiedzi.
   Model językowy nie ocenia wyników, z których liczymy metryki.
7. **Bez atrap modeli.** Pętli z modelem nie uznajemy za sprawdzoną, dopóki nie przeszła na prawdziwym modelu.
8. **Literatura tylko ze źródła.** Na pracę powołujemy się po otwarciu jej tekstu. Lista rzeczy
   niesprawdzonych jest w sekcji 8.
9. **Najpierw eksperyment, potem infrastruktura.** Panel, baza genealogiczna i orkiestracja powstają dopiero
   wtedy, gdy brak ich realnie spowalnia badania. Do tego czasu wystarczą pliki i skrypty.

## 4. Miary

- **Skuteczność:** odsetek rozwiązanych zadań z zamrożonego zbioru testowego.
- **Zdolność nauczyciela:** wynik ucznia startującego od modelu wyjściowego, gdy danych dostarcza
  nauczyciel z generacji *n*.
- **Przyspieszenie:** zmiana zdolności nauczyciela między generacją *n* a *n+1*. To jest właściwa miara
  projektu i ta, po której spodziewamy się zera.
- **Koszt:** czas ściany i, gdy będzie pomiar, energia. Wynik podajemy też w przeliczeniu na godzinę.

## 5. Sprzęt i role (stan sprawdzony 15.12.2026)

- **Mac mini M2, 24 GB** — jedyne miejsce treningu (MLX, QLoRA) i generowania przez mały model. Uwagi:
  w pamięci stale siedzi `gemma4:26b` (16 GB), więc na czas treningu trzeba ją zdjąć i potem przywrócić;
  wolnego dysku jest ok. 22 GB; systemowy Python to 3.9, więc potrzebne własne środowisko.
- **R620** — weryfikacja i ewaluacja (40 wątków, `dotnet build` i `dotnet test` równolegle), przechowywanie
  wyników. Procesory mają AVX, ale nie AVX2, więc do treningu i szybkiej inferencji się nie nadają.
  Pliki robocze w `/mnt/ssd/zakwas` (NVMe ma 83% zajętości). Sesja sprząta po sobie.
- **Laptop** — tylko edycja i sterowanie. Karta RTX 3060 ma 6 GB i nie jest używana do treningu.
- **Modele z chmury** — wolno ich używać do pisania kodu, generowania zadań i projektowania eksperymentów,
  z zastrzeżeniem z punktu 2.4. Koszt ponad kilka dolarów na przebieg wymaga zgody.

## 6. Kolejność prac

1. **E1 — czy uczeń jest lepszym nauczycielem.** Jeden mały model, zadania z C# sprawdzane programowo,
   warianty: wyjściowy, po jednej rundzie, druga runda ze stałym nauczycielem, druga runda z ulepszonym
   nauczycielem, górna granica. Trzy ziarna. Rozmiar modelu i dokładny budżet ustala karta E1.
2. **E2 — trudniejsze środowisko.** Zadania, w których model pisze kod, a sprawdzają go ukryte testy na R620.
   Wchodzi dopiero po E1, bo wymaga piaskownicy do uruchamiania cudzego kodu.
3. **Dalsze kierunki** wybieramy po wynikach E1 i E2.

Świadomie odłożone, bez terminu: populacje i ewolucja modeli (wchodzą, gdy pełny cykl jednego osobnika trwa
minuty, a nie godziny), porównanie polskiego z angielskim, sztuczny język dla modeli, pamięć parametryczna
na dysku, uczenie w czasie wykonywania zadania.

## 7. Porządek w repozytorium

- `eksperymenty/E01-nazwa/` — karta (`karta.md`), konfiguracja, kod przebiegu, `wyniki.md`.
- `zakwas/` — wspólny kod (generator zadań, weryfikator, pętla treningu), gdy powtórzy się w dwóch
  eksperymentach. Wcześniej kod żyje w katalogu eksperymentu.
- `dziennik.md` — jedna linia na przebieg: data, eksperyment, co wyszło, gdzie leżą dane.
- `recenzje/` — oceny od innych modeli razem z odpowiedzią prowadzącego (sekcja 9).
- `zlecenia/` — zakres i odbiór pracy zleconej innemu modelowi (sekcja 9).
- `README.md`, `REPORT.md`, `docs/` — warstwa angielska dla czytelnika z zewnątrz. Streszcza zapis polski
  i niczego do niego nie dodaje. Przy rozbieżności obowiązuje zapis polski (karty, `WNIOSKI.md`). Dotychczasowy
  polski opis stanu jest w `README.pl.md`.
- Wagi, adaptery i surowe wyniki nie trafiają do gita. Leżą na Macu i R620, a w repozytorium zostaje
  ścieżka i suma kontrolna.

## 8. Skąd pomysły i co jest niesprawdzone

Punkt wyjścia: rozmowa Damiana z GPT z 15.12.2026 oraz krytyczna ocena tej rozmowy przez Claude.
Opinie Gemini i Codexa z 15.12.2026 leżą w `recenzje/`.

Niesprawdzone u źródła (nie wolno się na nie powoływać, dopóki ktoś nie otworzy pracy): metaanaliza
samodoskonalenia z 9.12.2026, SELFWRITE, CoRed, SPROUT, tabela NanoGPT z karty GPT-6.3 Astra, MAI Base 2,
architektury Qwen4 i DeepSeek V4.1, praca o spójności między językami z EMNLP 2026.

Paczka `WalkonRSI.zip` od GPT nie jest częścią projektu. Można z niej wziąć pomysł na układ wariantów,
ale pętla z modelem była tam sprawdzona tylko na atrapach.

## 9. Recenzje i praca innych modeli

Nad projektem pracuje kilka modeli (Claude, Codex, Gemini i kolejne). Żeby nie robić bałaganu:

1. **Jeden prowadzący.** W danej chwili jeden agent prowadzi projekt: zmienia karty, kod i dziennik,
   uruchamia przebiegi i zajmuje maszyny. Kto prowadzi, zapisuje `AGENTS.md`. Zmienia to Damian.
2. **Recenzent tylko czyta.** Model w roli recenzenta nie zmienia żadnego pliku poza własną recenzją
   i niczego nie uruchamia na Macu ani na R620.
3. **Jedno miejsce i jeden kształt.** Recenzja to jeden plik `recenzje/RRRR-MM-DD-model-temat.md`.
   Na górze: kto (model i wersja), data, co oceniał (commit albo lista plików, jeśli stan nie był
   zapisany) i czy znał już wyniki. Uwagi są ponumerowane; każda mówi, czego dotyczy i co proponuje.
4. **Każda recenzja dostaje odpowiedź.** Prowadzący sprawdza każdą uwagę w kodzie albo w danych
   i dopisuje na końcu tego samego pliku sekcję „Odpowiedź prowadzącego”: przyjęta, odrzucona albo
   odłożona, z powodem i miejscem, w które trafiła. Uwag nie przepisujemy na ślepo. Spór rozstrzyga
   Damian.
5. **Recenzja nie zmienia karty po starcie.** Uwagi do karty zbieramy przed pierwszym przebiegiem.
   Późniejsze idą do następnej karty albo do „Odstępstw” w wyniku. Punkt 3.1 obowiązuje bez wyjątków.
6. **Opinia to nie dowód.** Ocena innego modelu nie jest wynikiem ani powtórzeniem eksperymentu.
   Liczby pochodzą wyłącznie od sędziego-programu (3.6). Ocen w rodzaju „9/10” nie przenosimy
   do wyników.
7. **Literatura z recenzji jest wskazówką.** Praca podana przez recenzenta jest „wskazana,
   niesprawdzona”, dopóki prowadzący albo Damian jej nie otworzy i nie zapisze w sekcji 8, co w niej
   znalazł (3.8).
8. **Inny model jako wykonawca.** Damian albo prowadzący może zlecić innemu modelowi kawałek pracy.
   Zlecenie to plik `zlecenia/RRRR-MM-DD-model-temat.md` z zakresem i kryterium odbioru. Wykonawca
   pracuje na gałęzi `praca/model-temat`, nie zmienia kart, konstytucji ani dziennika, a na końcu
   dopisuje do zlecenia, co zrobił i jak to sprawdził. Na `main` scala prowadzący po przejrzeniu.
   Przebieg na maszynach wykonawca uruchamia tylko wtedy, gdy zlecenie mówi to wprost, i z tą samą
   blokadą maszyn co wszyscy.
9. **Uczciwe nazwy dotyczą też ról.** Karta mówi, kto zaprojektował eksperyment. Jeśli projektował
   go model z chmury, obowiązuje nazewnictwo z punktu 2.4.
10. **Podpis.** Każdy commit agenta ma dopisek `Co-Authored-By` z nazwą modelu.

## Historia zmian

- 15.12.2026 — wersja 1.
- 15.12.2026 — wersja 2, na polecenie Damiana: sekcja 9 o recenzjach i pracy innych modeli oraz
  katalogi `recenzje/` i `zlecenia/` w sekcji 7. Powód: opinie Gemini i Codexa trafiły do repozytorium
  bez ustalonego miejsca, kształtu i trybu odpowiedzi.
- 18.12.2026 — wersja 3, na polecenie Damiana („konstytucję można zmienić, że publikujemy”): w sekcji 1
  wypada „nie publikacja” i wchodzi zdanie o jawnym repozytorium; w sekcji 7 warstwa angielska. Powód: Damian
  zdecydował o upublicznieniu repozytorium, żeby wyniki nie leżały na dysku.
