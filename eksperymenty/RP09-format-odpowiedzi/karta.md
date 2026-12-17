# RP09. Ile kosztuje zwrócenie całej klasy zamiast metody?

17.12.2026, Codex (GPT-6), automatyzacja badań. [Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Kontrola diagnostyczna po obejrzeniu wyników RP01 i kodu wybranych odpowiedzi. Znam
liczbę dodatkowych deklaracji klas, nie znam trafności po ich zdjęciu. Nieprzeznaczona
do oceny spełnienia instrukcji o formacie ani do podmiany głównego wyniku.

W RP01-X baza Qwen 3B dodała klasę w 84 ze 158 odpowiedzi. Wśród odpowiedzi wariantów
1,5B takie przypadki były rzadkie. Hipoteza opisowa dotyczy straty co najmniej 10 p.p.
na samym opakowaniu odpowiedzi 3B na tym zestawie. Stwierdzam taki koszt, jeśli podczas
ponownej oceny przyrost netto dla 3B wyniesie co najmniej 16 zadań na 158. Wynik mniejszy
to mniejszy zaobserwowany koszt. Nie wyciągam wniosku o ogólnej przewadze architektury.

Zmienia się wyłącznie ekstrakcja odpowiedzi. Dla każdej odpowiedzi wszystkich wariantów
w RP01-X, RP01-N, RP01b i w miarę czasu RP06 stosuję tę samą, zachowawczą regułę.
Po pierwotnym wycięciu kodu i dyrektyw using dopuszczam usunięcie nagłówka i pary klamer
jednej zewnętrznej klasy bez klasy bazowej, typu generycznego czy przestrzeni nazw.
Poza nią mogą być tylko białe znaki. Wykluczam niejednoznaczne braki klamer, kolejne
deklaracje typów i przypadki z niedozwolonymi elementami. Nie zmieniam wnętrza klasy,
nazw metod, typów, treści instrukcji, słów static lub public, ani testów.
Nie wybieram oryginału lub poprawki zależnie od skuteczności.

Odniesienie to RP08 z porównaniem zawartości kolekcji. Zachowujemy wszystkie odpowiedzi
i oceny sprzed kontroli. Sędzia pozostaje izolowany na R620, identyczne warunki dla wszystkich
wariantów. Bez świeżych odpowiedzi modelu. Dla każdego wariantu raportujemy liczbę zmienionych
odpowiedzi, zyski i straty. Dodatkowe wyniki (Solve, MBPP) wyłącznie opisowo. Ta diagnoza
odróżnia zgodność ze ścisłym poleceniem od pytania, czy algorytm da się uruchomić po prostej
zmianie opakowania. Nie ocenia pełnego kodu dowolnej klasy ani poprawek dokonanych przez człowieka.

## Wynik

W X dla 3B przybyło 61 zaliczeń wobec progu 16. [Tabela i interpretacja](wyniki.md).
