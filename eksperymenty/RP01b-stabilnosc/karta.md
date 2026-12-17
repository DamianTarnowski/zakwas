# RP01b. Zmienność generowania przy temperaturze 0

17.12.2026, Codex (GPT-6), automatyzacja badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
W [RP01](../RP01-5090/karta.md) po obcięciu zewnętrznych spacji dwa pomiary na GPU różnią
się tekstem w 65/540 prób bazy i 21/180 prób ucznia. Widziałem liczbę tokenów na egzaminie
dla M0 i pary z ziarna 4. Nie widziałem żadnego wyniku sprawdzania egzaminu. Przed kolejnym
przebiegiem zapisuję tę osobną próbę stabilności. Pierwsze wyniki RP01 pozostają główne.

Hipoteza opisowa dotyczy różnicy między zmianą tekstu i zmianą wyniku. Na tych samych
158 zadaniach z oryginalnymi nazwami, M0 i wariantach U0, U1 z ziaren 4–6 oraz UG z ziaren 1–3,
powtarzam RP01-X raz od początku z tymi samymi ustawieniami. Zmienia się wyłącznie powtórzenie
generowania. Mierzę procent tekstów identycznych po obcięciu skrajnych białych znaków oraz
procent identycznych decyzji (pełny sukces lub brak sukcesu). Identyczny tekst przejmuje werdykt
tej samej pary zadanie–program, inne odpowiedzi dostają ten sam izolowany test. Bez wyboru lepszej
z dwóch prób, bez łączenia powtórzeń w sześć ziaren.

Uznaję wynik za stabilny na poziomie decyzji, jeżeli w obu powtórzeniach rozstrzygnięcie U1 − U0
według karty RP01 jest takie samo, a średnia różnica przesuwa się o mniej niż 1 p.p.
Podaję też zmiany w każdym wariancie. Brak kompletu oznacza wyłącznie opis. Budżet to 1580
odpowiedzi po maksymalnie 320 tokenów, na tej samej maszynie w granicach nocnej zgody.
Źródła odchyleń nie ustalimy z jednego powtórzenia.

## Wynik

W obu przebiegach brak wykazanej przewagi, ale różnica przesunęła się o 1,48 p.p.
[Próg stabilności nie został spełniony](wyniki.md).
