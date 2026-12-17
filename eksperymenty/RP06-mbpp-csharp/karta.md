# RP06. Drugi sprawdzian C# poza generatorem, MBPP

17.12.2026. Codex (GPT-6), automatyzacja badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Przed zapisem znam wyniki E03–E05, fragment E06, liczby RP01-T, RP02, czasy treningu RP03,
format zbioru i pierwsze przykładowe zadanie MBPP. Sędzia RP01 pracuje, ale nie otwierałem
jego ocen. Nie widziałem trafności RP01, RP03, RP04 ani RP05. Dodatkowy test ustalam teraz,
żeby wybór nie zależał od wyniku pierwszego.

## Pytanie i porównania

Czy uczeń na danych G1 lepiej rozwiązuje krótkie zadania innego publicznego zestawu niż
uczeń na danych M0? Hipoteza dodatnia dla U1 − U0. Zmienna to źródło sprawdzonych
rozwiązań w E05. Ten sam zamrożony zestaw 19 modeli i dodatkowa baza 3B co w RP01-X.
Nie szkolimy i nie zmieniamy żadnego modelu według wyników egzaminu. Źródło i format
zadań są inne niż w RP01, zatem porównań obu testów nie łączymy w jedną statystykę.

- Wszystkie 386 zadań [MultiPL-E, MBPP C#](https://huggingface.co/datasets/nuprl/MultiPL-E/tree/28441b6024e71d4a1c1c0f6bf171c935cd5a43f2/mbpp-cs).
  SHA-256 pliku parquet `92de984507738af72bcfb7be97382f1f5679e6417d6b719ad0aed381b677641f`.
  Bez poprawiania opisu, literówek tłumaczenia ani nazwy. Ten sam podział na sygnaturę,
  opis i asercje co w AZ01. Ukryte asercje poza promptem. Techniczna kompilacja wszystkich
  sygnatur przed oceną. Jeśli błędy samej translacji uniemożliwiają kompilację, raportujemy
  identyfikatory i jedynie opis części działającej. Nie dobieramy podzbioru po trafności.
- Dla M0, U0, U1 z pul 4–6, UG 1–3, G1, D, U1w 4–6 oraz 3B po jednej zachłannej odpowiedzi
  na zadanie (łącznie 7720, do 320 tokenów każda). Ten sam przebieg CUDA, ten sam szablon
  i warunki co w RP01-X. Wszystkie asercje obowiązkowe. Izolacja i sędzia z RP01 na R620,
  bez uruchamiania wygenerowanego kodu na GPU lub laptopie. Identyczny tekst na tym samym
  zadaniu można ocenić raz. Usterki środowiska nie są błędami ucznia.
- Główne porównanie wymaga kompletu kontroli M0, UG, U0 i U1. Przewaga przy dodatniej
  różnicy w każdej z trzech pul, średniej co najmniej 3 p.p. i większej niż odchylenie
  standardowe próbki trzech różnic, z dolną granicą 95% przedziału powyżej zera. Losujemy
  386 zadań parami ze zwracaniem 10 000 razy, ziarno 20261216 jak w RP01. Symetryczna
  reguła dla wyniku ujemnego. Reszta nierozstrzygnięta. Dodatkowo opisowo względem M0,
  G1, D, UG, U1w oraz 3B. Pokazujemy rodzaje błędów i przyrosty w poszczególnych pulach.
- Ograniczenia. W 358 zadaniach są tylko trzy asercje. Możliwe błędy tłumaczenia, zadania
  o podobnej treści i wcześniejsza znajomość przez bazę. W E05 U1 dostał więcej tokenów
  odpowiedzi. Wynik to jeden pomiar przenoszenia umiejętności, bez oceny całkowitego
  kosztu linii. Bez wyboru najlepszego z egzaminów. Wspólny termin i koszty ze zlecenia.
  Wcześniejszy koniec jedynie z powodu czasu, kosztów lub stanu technicznego.

## Wynik

386 poleceń, 360 sprawdzalnych. Po uwzględnieniu porównywania zawartości kolekcji
U1 − U0 −2,04 p.p. [Wynik tylko opisowy i ograniczenia](wyniki.md).
