# RP07. Kontrola zewnętrzna uczniów po wyrównaniu tokenów

17.12.2026, Codex (GPT-6), automatyzacja badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Znam wcześniejsze wyniki do E05, część E06, wydajność RP01-T, RP02, czasy i przebiegi
straty RP03. Nie sprawdzałem jeszcze ocen z RP01-X, RP03, RP04, RP05 ani RP06.
Zapisuję dodatkową analizę przed uzyskaniem tych wyników, żeby nie wybierać modeli po wyniku.

## Pytanie i zakres

Czy różnice między nauczycielami po wyrównaniu tokenów ich uczniów widać także na
publicznych zadaniach C#? Kontrola na wszystkich 158 zadaniach z oryginalnymi nazwami
metod z [RP01-X](../RP01-5090/karta.md). Dokładnie ten sam plik, format, generowanie
zachłanne do 320 tokenów i ten sam programowy sędzia na R620. Nie dobieramy uczniów ani
punktu zapisu. Powtarzamy tu badanie przenoszenia z Zakwasu na zadania z innego źródła.
Ten sam zbiór co w RP01 nie daje niezależnej próby statystycznej.

- Wszystkie 39 modeli RP03 i, w miarę czasu, wszystkie 48 z RP05. Dla każdej serii oddzielnie
  jedno generowanie na model i zadanie. M0 bez treningu to pierwsze odpowiedzi z RP01-X.
  Wzorce W i CW oraz stali nauczyciele B2, B4 i C0 są obowiązkowi w odpowiednich seriach.
  Pierwszeństwo mają dokończenie głównych testów RP03, RP04 i RP05 oraz drugiego egzaminu
  RP06. Bez kompletnej serii tylko opis jej braków. Bez dodatkowych treningów, maksymalnie
  13 746 odpowiedzi na już opłacanej karcie. Termin i budżet pozostają bez zmian.
- Zmienna to źródło sprawdzonych przykładów przy tym samym budżecie tokenów nowych uczniów.
  Główne porównania przenoszenia to S2 − B2 z RP03 oraz C2 − C1 z RP05. Oba bez
  zakładania kierunku efektu. Wtórnie S2 − S4, S4 − B4, C1 − C0 i C2 − CD oraz poziom
  wobec M0, W i CW. Raportować niezależnie od kierunku, nie wybierać między RP01, RP06
  i tym sprawdzianem na podstawie skuteczności.
- Dla każdej puli i zadania bierzemy średnią z jej trzech uczniów (W oraz CW po jednym).
  Kryterium opisowe jak w RP01. Żeby mówić o przewadze, muszą wystąpić dodatnie różnice
  w każdej puli, średnia co najmniej 3 p.p. i większa niż rozrzut (odchylenie próbki
  trzech różnic) oraz dodatnia dolna granica 95% przedziału w 10 000 sparowanych
  losowaniach 158 zadań ze zwracaniem, ziarno 20261216. Analogicznie przy wyniku
  odwrotnym. W innych sytuacjach brak wykazanej przewagi. Nie mnożymy liczby niezależnych
  pul przez powtórzenia i nie łączymy egzaminów.
- Kontrola jakości. Wymagamy identycznych skrótów poleceń względem M0 z RP01. Identyczny
  tekst odpowiedzi na identyczne zadanie może przejąć ocenę z pamięci sędziego, również
  z RP01-X. Przy rozbieżności lub awarii sprawdzamy przyczynę, nie zaliczamy jej jako
  błędu modelu. Różnice względem wyników wewnętrznych omawiamy opisowo. Nadal obowiązują
  ograniczenia RP01 i RP05, w tym możliwa znajomość testu przez model wyjściowy.

## Wynik

Wykonano obie pełne serie dla 87 modeli. Dodatkowa przewaga ulepszonego nauczyciela
nad wcześniejszym nauczycielem w obu głównych porównaniach pozostaje nierozstrzygnięta.
[Raport](wyniki.md).
