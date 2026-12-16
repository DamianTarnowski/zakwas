# RP02. Ile podejść potrzebuje nauczyciel, żeby dostarczyć sprawdzony przykład?

Karta analizy wtórnej z 17.12.2026, Codex (GPT-6), automatyzacja badań.
[Zlecenie](../../zlecenia/2026-12-16-codex-runpod-5090.md).
Znam ogólne wyniki E04 i E05, w tym przewagę G1 przy czterech próbach. Przed zapisem
karty nie liczyłem wyniku przy dwóch próbach, z kosztem tokenów i z kontrolą pierwszego
zaakceptowanego przykładu na szerszym zestawie wejść. Wynik będzie opisem zapisanych prób.
Nie jest to nowy niezależny trening, dowód na jakość ucznia ani test przyspieszenia pokoleń.

## Pytanie

Czy na pulach B z E05 G1 z limitem dwóch prób na zadanie dostarcza więcej przykładów,
które przechodzą także szersze testy, niż M0 z limitem czterech? To praktyczne pytanie
o ograniczenie kosztu generowania po uzyskaniu G1. Zmieniamy limit prób przy ustalonym
nauczycielu. Raportujemy całą tabelę dla M0 i G1 przy tych samych limitach 1, 2, 3 i 4.
Porównanie różnych limitów jest wyłącznie miarą oszczędności przy danym pokryciu.

## Pomiar zapisany przed analizą

- Wyłącznie rzeczywiste próby, obie oceny programowe i identyfikatory szablonów danej
  puli. Sprawdzić sumy, zbiory kluczy, cztery numery prób na każde z 450 zadań, szersze
  oceny wszystkich przyjętych prób. Ziarna 4, 5 i 6 z E05. Powtórzyć oddzielnie na
  ziarnach 1, 2 i 3 z E04. Nie łączyć pul w jeden test niezależnych obserwacji.
- Dla limitu k bierzemy pierwsze k prób w kolejności numerów. Liczymy pierwszą, która
  przeszła 12 testów, tak jak podczas budowy danych treningowych. Jeżeli ten właśnie
  przykład odpadł na szerszych wejściach, tracimy punkt. Nie szukamy wtedy lepszego.
  Wynik to liczba zadań z przykładem, który przeszedł obie kontrole, podzielona przez 450.
- Hipotezę o przewadze przy połowie prób uznajemy za wspartą w E05 przy dodatniej różnicy
  G1(2) − M0(4) w każdym ziarnie, średniej co najmniej 3 p.p. i większej niż odchylenie
  standardowe próbki trzech różnic. Wymagam też utrzymania dodatniej średniej po usunięciu
  każdego pojedynczego szablonu oraz po uśrednieniu po wszystkich 24 porządkach czterech
  prób na zadanie. Wynik przeciwny według reguły symetrycznej, pozostałe nierozstrzygnięte.
  Powtórzenie w E04 wymaga tych samych warunków w E04. Pomiędzy eksperymentami mogą być
  powtórzenia zadań. Nie jest to statystyczny przedział dla przyszłych nauczycieli.
- Zyski i straty liczone parami na tych samych zadaniach. Opisowo pokazujemy liczbę prób
  i wygenerowanych tokenów dla stałego limitu oraz dla zakończenia po pierwszym przyjęciu
  przez 12 testów. Ta druga reguła to rachunek na zapisanych tekstach. W prawdziwym
  przebiegu zmiana grupowania i losowania może zmienić odpowiedzi. Porównujemy też
  odsetek błędnie przyjętych przykładów i marginalny zysk z kolejnych prób.
- Zliczamy długości wyjść zapisane przez MLX, bez końcowego znacznika. Nie są to sekundy,
  energia, koszt promptów, kompilacji, przygotowania G1 ani całego treningu. Komplet
  wariantów ze stałym i ulepszonym nauczycielem pochodzi z E04 i E05. W tej analizie nie
  ma nowych uczniów i nie mierzymy ich względem górnej granicy UG.
- Budżet to odczyt wyłącznie potrzebnych plików z Zakwasu na R620 i krótka agregacja
  protokołów. Zero nowych wywołań modelu i zero nowych ocen kodu. Jeśli brakuje danych,
  raportujemy niekompletność, bez zastępowania brakujących obserwacji.

## Wynik

W obu zestawach spełniono kryterium przewagi przy dwóch próbach G1 wobec czterech M0.
[Pełne wyniki, ograniczenia i procedura odtworzenia](wyniki.md).
