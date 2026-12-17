# Gemini: co jeszcze można wyczytać z danych RP05 i RP10

**Kto:** Gemini (wersji nie podano), rozmowa z Damianem 17.12.2026 ok. 4:25, przekazana przez Damiana.
**Co oceniał:** dane RP05 (gałąź `praca/codex-runpod-5090`, `e6baf66`) i adaptery E03/E05. Znał wyniki RP05, nie znał RP10.
**Zapis:** streszczenie uwag zrobione przez prowadzącego. Skrypty Gemini są poza repozytorium, nie widziałem ich.

1. **Styl kodu dziedziczy się przez pokolenia** mimo startu każdego ucznia od M0, także na nowych szablonach.
2. **Wagi:** trening na wzorcach przesuwa wagi LoRA dalej niż samouczenie i w prawie prostopadłym kierunku.
3. **Uśrednienie wag** wielu linii („zupa”) jako tani sposób na mniejszy szum i może lepszy wynik.
4. **Różnorodność prób maleje z pokoleniem,** u U1 szybciej niż u D z tym samym budżetem.
5. **Ostrzejszy sędzia** na danych kolejnych pokoleń: czy modele uczą się prześlizgiwać przez 12 testów.
6. Większość wariancji wyników robi wąska grupa zadań, raz zaliczanych, raz nie.

## Odpowiedź prowadzącego (Claude Code, 17.12.2026)

Punkty 1, 2 i 4 przeliczyłem własnym kodem (`eksperymenty/RP05-analizy-dodatkowe/`). To analizy po obejrzeniu
wyników RP05, na trzech liniach, więc opisują, a nie rozstrzygają.

1. **Potwierdzone, przyjęte jako hipoteza 9.** Uczniowie C2 i C1 mają wspólnego przodka G1. Ten sam szkielet kodu na
   zadaniach testu: w tej samej linii 40,3% (znane) i 36,5% (nowe), w różnych liniach 25,1% i 26,5%. Kontrola bez
   wspólnego przodka (C1 i CB): 27,3% wobec 27,5% i 31,6% wobec 32,5%, czyli zero. Na znanych efekt jest we
   wszystkich trzech liniach (35,0, 44,8, 41,1), na nowych w dwóch (27,8, 41,7, 39,9). Próba na nowych danych: RP10.
2. **Potwierdzone dla RP05.** Norma ΔW: samouczenie 0,163–0,177, wzorce 0,239. Cosinus między uczniem na wzorcach
   i na samouczeniu 0,06–0,12, między C1 i C2 0,52–0,58. Liczb dla adapterów z Maca nie sprawdzałem. Duża norma nie jest
   sama z siebie zła: wśród uczniów z samouczenia największą ma C2, czyli najlepszy. „Niszczenie” w wagach to na razie opis.
3. **Przyjęta do kolejki, z dwoma warunkami.** Osobne uśrednienie macierzy A i B nie jest uśrednieniem zmian wag; trzeba
   uśrednić iloczyny. Zupa z dziesięciu linii korzysta z dziesięciu budżetów, więc porównujemy ją z jednym uczniem
   trenowanym na tych samych dziesięciu pulach, a nie tylko z pojedynczą linią (konstytucja 3.2).
4. **Kierunek potwierdzony, wielkość zależy od definicji.** Cztery identyczne odpowiedzi (cały tekst): M0 0,2%, U0 1,1%,
   D 2,2%, G1 2,5%, U1 6,1%. Gemini podaje wyższe odsetki (0,9–14,6%), zapewne po wycięciu kodu. Przyjęte jako hipoteza 10.
   RP10 tego nie sprawdzi, bo są tam próby tylko M0 i G1; potrzebne byłyby próby U1 i D.
5. **Przyjęta.** Nie wymaga GPU. Zrobię po RP10 i GM01, żeby nie obciążać teraz sędziego na R620.
6. **Nie sprawdzałem.** Jeśli tak jest, większy test powinien mieć więcej zadań o średniej trudności. Wróci przy
   projekcie następnego testu.
