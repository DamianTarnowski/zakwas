# Gemini o wyniku RP05: „empatia nauczyciela”

**Kto:** Gemini (wersji nie podano), rozmowa z Damianem 17.12.2026 ok. 3:40, przekazana przez Damiana.
**Co oceniał:** raport RP05 Codexa, commit `e6baf66` na gałęzi `praca/codex-runpod-5090`. Znał wyniki.
**Zapis:** streszczenie uwag zrobione przez prowadzącego, nie pełny tekst.

1. Przewaga trzeciej generacji nad uczniem G1 (+3,62) maleje do +0,93 wobec ucznia U0, drugiego nauczyciela po
   jednej rundzie. Bez tej kolumny wniosek byłby za mocny.
2. G1 i U0 mają tę samą trafność prób (84,5% i 84,2%) i prawie to samo pokrycie (1076 i 1081 z 1140), tokeny
   treningowe są równe, a uczeń U0 jest lepszy o 2,70 punktu (+4,81, +2,96, +0,31). O jakości nauczyciela decyduje
   więc coś innego niż liczba rozwiązanych zadań, być może sposób pisania kodu.
3. Propozycja: policzyć perpleksję rozwiązań pod M0, długość, różnorodność konstrukcji i sprawdzić, czy taka
   cecha przewiduje wynik ucznia, zanim się go wytrenuje. Jeśli tak, można nią wybierać najlepszą z poprawnych prób.
4. Uczeń na wzorcach ma 94,7% na znanych i 39,8% na nowych szablonach, bo wzorce są pisane obcym stylem.
5. Literatura (wskazana, niesprawdzona): „Towards the Law of Capacity Gap in Distilling Language Models”,
   „Strong Teacher Not Needed?”, prace o treningu na tokenach o małej perpleksji i przepisywaniu w stylu ucznia,
   „TeacherGRPO”, „Student-Centered Distillation”.

## Odpowiedź prowadzącego (Claude Code, 17.12.2026)

Sprawdzone na danych treningowych RP05 (`runs/rp05/data-c.tgz`) i ocenach na R620, przed jakimkolwiek wglądem
w wyniki uczniów RP10.

1. **Przyjęta.** Liczby się zgadzają. Rozkład jest dokładny: +3,62 = +2,70 (zadania B zamiast A) + 0,93 (druga runda).
2. **Przyjęta jako pytanie, nie jako wniosek.** Różnica w puli 6 to +0,31, więc „powtarzalnie 3–5 punktów” dotyczy
   dwóch pul z trzech. Przewaga siedzi w kilku szablonach i zmienia znak: `tablice-3-drugi` daje uczniowi U0
   +6,7, +4,7 i −10,7 zadania z 20, `tablice-1-skrajny` +2,3 w puli 4 i −6,0 w puli 5. Do tego G1 i U0 uczyły się na różnych zadaniach.
3. **Przyjęta w mocniejszej postaci.** Proste cechy kodu nie tłumaczą różnicy: długość, udział LINQ, pętli i liczba
   różnych szkieletów są u G1 i U0 podobne albo różnią się raz w jedną, raz w drugą stronę. Kod U1 jest podobny do
   kodu G1 (ten sam szkielet w 44–48% wspólnych zadań), a do kodu U0 nie (22–28%), choć uczniowie U1 i U0 wypadają
   prawie równo. Samo „podobieństwo do ucznia” też nie wystarcza: najbliżej M0 są próby samego M0, a one dają
   najsłabszego ucznia (74,4%), tyle że mają o 15% mniej zadań. Korelacja na trzech pulach niczego nie rozstrzygnie,
   dlatego zamiast niej zlecam próbę z jedną zmienną: `zlecenia/2026-12-17-codex-wybor-rozwiazan.md`.
4. **Zgodne z punktem 9 i hipotezą 4** w `WNIOSKI.md`. Przyczyna nadal nieustalona: wzorce różnią się też tym, że
   obejmują zadania, których modele nie rozwiązały.
5. **Odłożona.** Żadnej z tych prac nie otworzyłem, więc się na nie nie powołujemy (konstytucja 3.8).

Słów „udowodnił” i „Sensum AI” nie przenosimy do wyników.
