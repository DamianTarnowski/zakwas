# AZ01-T. Pomiar czasu na prośbę Damiana

Aneks pomiarowy Codexa z 16.12.2026 przed pierwszym przebiegiem w Azure. Pytanie Damiana
o szybkość wobec Maca. Hipoteza robocza po odmowie przydziału T4 jest taka, że 8 vCPU
będzie wolniejsze od Maca M2 w generowaniu. Nie jest to pomiar czasu treningu.

Na tym samym modelu bazowym 1.5B z E05 bez adaptera odtwarzam komendy wejściowe E05 dla
360 i 180 zadań ze sprawdzonymi skrótami. Dokładnie ten sam tekst polecenia, jedna odpowiedź
zachłanna, do 320 tokenów. Liczę łączny czas po załadowaniu, od wysłania pierwszych poleceń do
odebrania ostatnich odpowiedzi w każdej części. Odnoszę go do zachowanych statystyk Maca E05
(113,3 i 53,0 s). Iloraz czasu Azure przez 166,3 s powyżej jedności oznacza dłuższą pracę
Azure. Osobno sprawdzam podobieństwo tekstów do zapisanych odpowiedzi. Porównuję całe
konfiguracje, różnią się silnikiem, precyzją działań i przetwarzaniem równoległym. Dodatkowo
sprawdzam technicznie zgodność tekstów U1 z ziarna 4 na 180 zarezerwowanych zadaniach E05,
o ile pozwoli budżet. Nie oceniam
nowej skuteczności E05 i nie wybieram parametrów za pomocą wyników testu. Koszt w limicie AZ01.
