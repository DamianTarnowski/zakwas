# RP04. Czy zmiana silnika zmienia wniosek z E05?

Karta Codexa, GPT-6, 17.12.2026, automatyzacja badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Znam wyniki E05 na Macu i czasy oraz liczbę zgodnych tekstów z RP01-T, bez ocen tych
odpowiedzi na GPU. Znam liczby tokenów części sprawdzianu RP01, bez ocen. Nie dobieram
wariantów, parametrów ani przebiegu według trafności na GPU.

## Pytanie

Czy zamiana MLX na Macu na llama.cpp na GPU pozwala odtworzyć wynik gotowych modeli
w rozdzielczości potrzebnej Zakwasowi? Zmieniamy środowisko generowania, w tym sprzęt,
biblioteki, format danych, wielkość partii i sposób przetwarzania. Nie rozdzielimy
wpływu każdego elementu. Nie trenujemy nowych modeli w tym porównaniu.

Hipoteza użytkowa dla U1 − U0 na całym teście E05. Wspierają ją dodatnie różnice na GPU
we wszystkich trzech pulach, średnia na GPU co najmniej 3 p.p. i większa niż odchylenie
próbki trzech różnic, przesunięcie średniej względem Maca mniejsze niż 1,5 p.p. oraz
przesunięcie żadnej z trzech różnic nie większe niż 3 p.p. w wartości bezwzględnej.
Poza tymi warunkami nie przyjmuję wymienności silników nawet na potrzeby tego porównania.
Próg 1,5 to połowa minimalnego efektu 3 p.p. w E05. To diagnostyka inżynierska, nie test
formalnej równoważności statystycznej.

## Dane i procedura

- Te same 540 zadań (360 znanych i 180 z nowych szablonów) i wszystkie 19 wariantów,
  M0, U0, U1, G1, U1w, D z pul 4–6 oraz UG z pul 1–3. Identyczne oryginalne wagi i adaptery
  z E05, przekonwertowane i sprawdzone jak w RP01. Pierwsze kompletne odpowiedzi M0 i U1-z4
  na nowych szablonach oraz M0 na znanych pochodzą z RP01-T. Resztę generujemy raz, tymi samymi
  parametrami. Dodatkowy koszt to 9540 odpowiedzi po maksymalnie 320 tokenów. Bez drugiej
  próby na zagadkę, nawet jeśli na GPU wynik różni się od Maca.
- Tak jak w RP03 oceniamy na R620 tym samym skryptem E05, przy 12 ukrytych wejściach.
  Sprawdzamy historyczne sumy, identyfikatory oraz odtwarzalność historycznych werdyktów
  na tekstach z Maca. Błąd techniczny wymaga sprawdzenia. Używamy tylko kompletnego
  zestawu do wniosku głównego.
- Raportujemy zgodność tekstów po obcięciu brzegowych białych znaków oraz zgodność
  werdyktów. Osobno liczymy przesunięcia w p.p., zyski i straty i czas generowania.
  Dodatkowo opisowo U1 − D, U1 − G1 i różnice między pierwszą i drugą serią RP01-T.
  Te porównania nie zmieniają rozstrzygnięć E05.
- Ten sam limit czasu i kosztów co w zleceniu. Kończymy tylko ze względu na stan techniczny,
  czas albo koszt, bez zaglądania do oceny w celu wyboru wariantu.

## Wynik

Kryterium spełnione dla gotowych adapterów E05. [Pełna tabela i ograniczenia](wyniki.md).
