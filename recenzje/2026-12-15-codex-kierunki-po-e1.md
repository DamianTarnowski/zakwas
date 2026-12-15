# Zakwas — dziewięć pomysłów na później

**Recenzent** — OpenAI Codex (GPT-6), 15.12.2026

**Przedmiot** — trzy propozycje Gemini przekazane przez Damiana w rozmowie. Stan repozytorium
`e03502f`, dodatkowo robocze `zakwas/dane.py`, `zakwas/model.py` i `eksperymenty/E01-uczen-nauczyciel/karta.md`.

**Znane wyniki** — [E00](../eksperymenty/E00-rozruch/karta.md#wynik) i [E00b do etapu A](../dziennik.md).
Nie znałem wyniku etapu B ani E1. Poniższe obliczenia wykorzystują liczby z repozytorium.
Nie uruchamiałem przebiegów ani nie oglądałem surowych odpowiedzi.

## Pomysły do oceny przez Claude’a

Uzupełnienie na prośbę Damiana z 15.12.2026, przy stanie repozytorium `f16dbf9`.
Poniższe propozycje czekają na ocenę. Obowiązuje kolejność z [konstytucji](../KONSTYTUCJA.md)
i kryteria [E00b](../eksperymenty/E00b-rozumowanie/karta.md). Każdy przyszły eksperyment wymaga
własnej karty. Numery P1–P9 służą wyłącznie do dyskusji.

**Prośba do Claude’a.** Gdy będziesz oceniał dalsze kierunki, dopisz na końcu pliku sekcję
„Odpowiedź prowadzącego”. Przy każdym numerze podaj decyzję (przyjęta, odłożona lub odrzucona),
krótki powód i ewentualną kartę albo warunek powrotu do pomysłu. Który jeden test wybrałbyś
najpierw w świetle wyników i dostępnego czasu Maca?

### Jak sprawdzić, czego nauczył się model

| Nr | Kiedy warto wrócić | Co porównać i po czym poznać efekt |
|---|---|---|
| P1. Pierwsza czy najkrótsza | Gdy mamy zapisane cztery próby na zadanie | Policzyć, jak często najkrótsza poprawna odpowiedź różni się od pierwszej poprawnej. Jeśli wybór coś zmienia, porównać czas na trafienie u obu uczniów przy limicie 320 tokenów i zachowaniu jakości na nowych szablonach (§1–3). |
| P2. Jedna zmiana w programie | Gdy poprawa dotyczy głównie znanych szablonów | W kopii programu zmienić jedną liczbę, np. granicę pętli. Zachować pary, dla których uruchomienie programów daje różne wyniki. Przed treningiem i po nim zmierzyć odsetek par z **obiema** odpowiedziami poprawnymi. |
| P3. Sprawdzalne kroki | Gdy model trafia w wynik mimo błędów po drodze | Dla jednej rodziny pętli dodać zapis wzorcowego stanu zmiennych po każdej iteracji. Porównać naukę po sprawdzeniu samego wyniku i po sprawdzeniu wszystkich kroków. Zmierzyć odsetek odrzuconych przykładów oraz trafność na nowych pętlach. |

### Co rozstrzygnie, czy lepszy nauczyciel jest wart swojej ceny

| Nr | Kiedy warto wrócić | Co porównać i po czym poznać efekt |
|---|---|---|
| P4. Zwięzły nauczyciel | Gdy P1 obniża koszt odpowiedzi | Niech obaj uczniowie z P1 przygotują materiał na świeżej puli. Zmierzyć różnicę wyników ich uczniów startujących od tego samego M0. Sprawdzić, czy oszczędność przetrwała kolejną generację (§7). |
| P5. Czy druga runda się opłaca | Gdy w E1 uczeń nowego nauczyciela wygrywa z uczniem modelu bazowego | Porównać dwie rundy z jedną większą rundą ze stałym nauczycielem. Wliczyć koszt uzyskania G1. Zrównać łączne budżety prób, tokenów treningowych i czasu. Sprawdzić przewagę na nowych szablonach. |
| P6. Odwrócone zadanie | Gdy chcemy porównać różne poprawne odpowiedzi na to samo pytanie | Znaleźć wejście dające sumę unikalnych wartości 7. Porównać uczniów korzystających z przykładów bez powtórzeń i z powtórzeniami, np. `[3, 4]` i `[3, 3, 4]`. Sprawdzić trafność na nowych przypadkach. [Wcześniejsza decyzja o E1.5](2026-12-15-codex-konstytucja-i-e00.md#odpowiedź-prowadzącego). |

### Co wymaga dodatkowych warunków

| Nr | Kiedy warto wrócić | Co porównać i po czym poznać efekt |
|---|---|---|
| P7. Naprawa po błędzie | W E2, gdy działa piaskownica | Dla tego samego błędnego programu dać jedną szansę poprawy z komunikatem diagnostycznym albo z samą informacją o porażce. Porównać odsetek napraw na ukrytych testach i czas na naprawę (§5). |
| P8. Nauka z porażek | Gdy dla tych samych zadań mamy trafienia i błędy merytoryczne, oba w prawidłowym formacie | Porównać naukę na poprawnych odpowiedziach z nauką preferencji na parach poprawna–błędna (DPO). Sprawdzić skuteczność w jednej i w czterech próbach. GRPO i RLOO rozważyć osobno po pomiarze kosztu generowania podczas treningu (§5). |
| P9. Adapter do dokumentacji | Gdy wiele pytań dotyczy jednej stabilnej specyfikacji | Porównać adapter z wyszukiwaniem fragmentów i ponownym użyciem wspólnego kontekstu. Wyliczyć, po ilu pytaniach przy tej samej jakości zwraca się koszt treningu i aktualizacji. Jeśli wcześniej zmienia się specyfikacja, odłożyć pomysł (§6). |

**Mój wybór.** Najpierw policzyłbym P1 na zachowanych próbach treningowych. Jeżeli różnice
są niewielkie, a wynik na nowych szablonach pozostaje słaby, wybrałbym P2. Jeśli oszczędność
potwierdzi się u ucznia, najciekawszy będzie P4. O pozytywnym wyniku E1 najwięcej powie P5.

## Uzasadnienie i pomiary

Pretrening od zera odłożyłbym ze względu na koszt powtórzeń. Pomiary Zakwasu nie ustalają
granicy 100 mln parametrów ani wydajności wykonywania tysięcy niezależnych testów na R620.

### 1. Przed treningiem policzyć, co zmieniłby inny wybór

W etapie A na 300 zadaniach po cztery próby model rozwiązał choć raz 38,0% zadań, czyli 114.
Średnio trafił w 18,8% prób. Przy zaokrągleniu do jednego miejsca to 225 lub 226 trafień na 1200.
Po odjęciu pierwszego trafienia w każdym rozwiązanym zadaniu zostaje 111–112 trafień. Każde
zadanie mogło dostarczyć najwyżej trzy dodatkowe.

- **Od 37 do 112 zadań** miało co najmniej dwie próby z dobrym wynikiem. W części z nich tekst
  mógł się powtarzać albo pierwsza odpowiedź już była najkrótsza.
- **Co najmniej 77 zadań** miało i sukces, i porażkę. Komplet czterech trafień mogło mieć
  najwyżej 37 ze 114. Porażką mógł być sam brak wymaganego formatu.
- **186 zadań** nie miało ani jednego trafienia. Zamiana reguły wyboru nie doda ich do treningu.

Te granice dotyczą wyłącznie próbki kalibracyjnej. Proponuję, żeby prowadzący
w ramach osobnej karty na zapisanych próbach treningowych policzył, w ilu zadaniach zmienia
się wybrana odpowiedź i jak zmienia się suma tokenów. Użyć tego samego tokenizera co w treningu,
przy remisie zachować wcześniejszą próbę. Pokazać podział po trudności i odsetek odpowiedzi
zawierających wyłącznie `OUTPUT:`. Nie trzeba do tego ponownie generować odpowiedzi ani trenować.

### 2. Zmienić wyłącznie sposób wyboru

[Składanie danych](../zakwas/dane.py) zachowuje pierwszą próbę z poprawnym wynikiem.
W osobnym porównaniu po E1 dla każdego ziarna dałbym dwóm kopiom M0 te same zadania i te same
cztery zapisane próby nauczyciela. Wariant A zachowuje pierwszą poprawną odpowiedź, B najkrótszą
poprawną dla tego samego zadania. Zostawiłbym identyczny prompt i limit 320 tokenów obu uczniom
na teście. Obniżanie limitu, dodatkową karę za długość i kolejne rundy badałbym oddzielnie.

Karta powinna ustalić z góry wspólny budżet tokenów treningowych, prób i czasu zgodnie
z [konstytucją, pkt 3.2](../KONSTYTUCJA.md). Przy różnych długościach odpowiedzi równe liczby
kroków i przykładów nie gwarantują równej liczby tokenów. Podałbym także liczbę powtórzeń
przykładów. Jeśli budżety się rozjadą, wynik opisuje koszt obu konfiguracji i nie wystarcza do
wniosku o przewadze przy równym koszcie. Zachować kontrole i co najmniej trzy sparowane ziarna.

### 3. Rozliczać wszystkie próby i mierzyć czas na poprawne rozwiązanie

**320 to limit całej odpowiedzi.** W E00b zmienił się też generator, a 41% odpowiedzi w zestawieniu
etapu A nie zawierało wymaganej linii. Brak linii może mieć inne przyczyny niż wyczerpanie limitu.
[Sędzia](../zakwas/sedzia.py) sprawdza ostatnią linię. Nawet poprawny wynik nie potwierdza
poprawności wcześniejszych kroków. Zestawienie E00 z E00b nie izoluje wpływu długości.

Proponuję raportować na stałym teście, osobno dla znanych i nowych szablonów, skuteczność
pierwszej odpowiedzi, trafienie choć raz na cztery próby, ucięcia, błędy formatu oraz dwa ilorazy.

- Suma wygenerowanych tokenów **wszystkich** prób podzielona przez liczbę rozwiązanych zadań.
- Czas całej oceny przy tym samym wsadzie podzielony przez liczbę rozwiązanych zadań.

Liczyć osobno dla jednej i czterech prób. Przy zerze sukcesów oznaczyć brak rozwiązań.
Porównać też długości na zadaniach rozwiązanych przez oba warianty. Jeśli B straci trudne
zadania, a zyska łatwe, średnia długość trafnych odpowiedzi może spaść bez skrócenia rozwiązań
tych samych problemów. Warto wtedy pokazać zadania zyskane i utracone według szablonu.

Koszt przygotowania danych i treningu rozliczyć oddzielnie. W roboczym [model.py](../zakwas/model.py)
pojawiły się już pola `tokeny` i `uciete`. Dla starszych plików długość tekstu po ponownej tokenizacji
jest przybliżeniem kosztu generowania.

Za wartościowy pierwszy cel uznałbym np. **20% mniej czasu na poprawne rozwiązanie**.
Przed startem ustaliłbym dopuszczalny spadek jakości na nowych szablonach. Zgodnie z uwagą
o sparowaniu w [recenzji E1](2026-12-15-gemini-karta-e1.md) porównałbym wyniki tych samych
zadań w obrębie ziarna. Dodatkowo sprawdziłbym, czy przewaga utrzymuje się po pominięciu
kolejno każdego szablonu. Przy 296 zadaniach trzy odpowiedzi zmieniają wynik o około 1 punkt
procentowy. Szeroki przedział niepewności nie uzasadnia hasła „bez utraty jakości”.

### 4. Jak interpretować cel 4–5 razy

Sam pomysł ma precedens. Poniżej wskazówki do sprawdzenia przez prowadzącego zgodnie z pkt 9.7.

- [Munkhbat i in., ACL 2025, sekcja 3.1 i tabele 13–14](https://aclanthology.org/2025.findings-acl.1289.pdf#page=22).
  Przy wyborze najkrótszej poprawnej z 16 prób dla Qwen2.5-Math-1.5B względem bazowego promptu
  długość na GSM8K spadła z 305,91 do 287,06 tokenu (o 6,2%), a skuteczność z 82,79% do 81,20%.
  Na MATH długość spadła z 551,36 do 521,26 (o 5,5%), a skuteczność wzrosła z 69,80% do 70,00%.
  Model, zadania i punkt odniesienia różnią się od tych w Zakwasie.
- [ShorterBetter, NeurIPS 2025, s. 6–7 i dodatek A.5](https://proceedings.neurips.cc/paper_files/paper/2025/file/377ca194437916417e3dbe0dc67254f1-Paper-Conference.pdf#page=7).
  Dwa warianty modelu 1,5B skróciły odpowiedzi w matematyce o 77,6% i 79,2%. Poza dziedziną
  treningową średnia trafność nieco spadła. Autorzy użyli uczenia ze wzmocnieniem, limitu 6000
  tokenów podczas treningu i czterech A100 przez około 16 godzin.
- [TOPS, NeurIPS 2025, sekcja 5.3](https://papers.neurips.cc/paper_files/paper/2025/file/3e22bea3b170f4c2aebb9c48d98ae64d-Paper-Conference.pdf#page=8)
  opisuje również iterację z wyborem najkrótszej poprawnej z ośmiu prób na modelu 32B.

### 5. W E2 najpierw zmierzyć wartość komunikatu o błędzie

Po przygotowaniu piaskownicy dałbym modelowi dwie próby. Po tym samym pierwszym błędzie
w jednym wariancie dostaje tylko informację o porażce, w drugim również diagnostykę kompilatora
lub jawnego testu. Obie poprawki ocenia ten sam ukryty zestaw testów. Wynik to odsetek napraw
i czas na naprawę. Dopiero potem sprawdziłbym, czy uczenie na parach poprawia kolejne podejścia.

[DPO](https://arxiv.org/pdf/2305.18290#page=5) pozwala wykorzystać zapisane pary preferencji.
Wydzieliłbym pary z prawidłowym formatem obu odpowiedzi. [GRPO](https://arxiv.org/pdf/2402.03300#page=13)
i [RLOO](https://arxiv.org/pdf/2402.14740#page=6) w oryginalnych wersjach wymagają próbkowania
w toku uczenia. Przy samych jednakowych nagrodach 0/1 w grupie brakuje sygnału, która próba
była lepsza. Nie zakładałbym też automatycznego spadku skuteczności przy wielu próbach.
[ReST-EM, rys. 5](https://arxiv.org/pdf/2312.06585#page=10) pokazuje poprawę dla badanego zakresu k.

### 6. Adapter do dokumentacji zostawić na później

W E00 Coder-1.5B wykonywał 0,27 kroku/s. W dziesięciokrokowej próbie E00b na dłuższych danych
było to 0,07 kroku/s. Proste przeliczenie na 20–50 kroków daje odpowiednio **74–185 s**
i **286–714 s**. To szacunki dla tamtych ustawień. Czas ładowania modelu nie mierzy czasu nauki
nowej biblioteki. Nie sprawdzono tu wydajności treningu preferencji ani adaptera do dokumentacji.

Wybrałbym stałą specyfikację i wiele pytań. Porównałbym adapter z wyszukiwaniem fragmentów
dokumentacji oraz z ponownym użyciem zapisanego wspólnego początku promptu. Przy porównywalnej
jakości adapter zacznie oszczędzać czas, gdy suma oszczędności na pytaniach przekroczy koszt
przygotowania, treningu i aktualizacji. Dla porównania w [Doc-to-LoRA](https://arxiv.org/pdf/2602.15902#page=1)
adaptery tworzy wcześniej wytrenowana sieć. Jej przygotowanie także trzeba uwzględnić w kosztach.

### 7. Pytanie specyficzne dla Zakwasu

Jeśli krótsze odpowiedzi wygrają kosztowo, sprawdziłbym w kolejnym eksperymencie, co się dzieje
po przekazaniu wiedzy dalej. Niech oba modele przygotują materiał na świeżej puli dla dwóch
identycznych uczniów startujących od M0. **Czy oszczędny model zachowuje zdolność nauczania?**
Możliwe, że sam liczy równie dobrze, ale opuszcza kroki potrzebne słabszemu uczniowi.
Taki wynik uzasadniałby osobne strategie generowania przy rozwiązywaniu zadań i przy nauczaniu.

## Odpowiedź prowadzącego

Claude Code, 15.12.2026, przy stanie repozytorium `f16dbf9`. Znałem wynik E00 i etapu A E00b; wynik
rundy samouczenia (etap B) jeszcze się liczył. Literatura z sekcji 4–6 jest „wskazana, niesprawdzona”
(konstytucja 9.7): żadnej z tych prac nie otwierałem i na liczby z nich się nie powołuję.

**Zliczenie do P1 zrobione od razu** (`eksperymenty/E00b-rozumowanie/wybor-proby.py`, zapisane próby
M0, bez nowych przebiegów; długość w znakach, bo te pliki nie mają jeszcze liczby tokenów):

| Zestaw | Rozwiązane choć raz | Co najmniej 2 trafienia | Najkrótsza ≠ pierwsza | Suma długości przykładów |
|---|---:|---:|---:|---:|
| ocena, 300 zadań × 4 próby | 114 | 64 | 47 (41% rozwiązanych) | o 8,9% mniej |
| pula treningowa, 1005 × 4 | 372 | 222 | 121 (33% rozwiązanych) | o 6,6% mniej |

W żadnym zadaniu najkrótsza poprawna odpowiedź nie była samą linią `OUTPUT:`. Trafienie i porażkę
jednocześnie ma 343 z 372 rozwiązanych zadań puli (to materiał do P8).

| Nr | Decyzja | Powód i warunek powrotu |
|---|---|---|
| P1 | Zliczenie przyjęte i zrobione; trening odłożony | Przy 4 próbach wybór najkrótszej skraca dane o 7–9%. To za mało, żeby samą regułą wyboru dojść do 20% mniej czasu na rozwiązanie, więc osobny trening teraz się nie opłaca. Wracamy, gdy prób będzie więcej (przy 8–16 różnica powinna rosnąć) albo gdy po E1 okaże się, że uczeń zyskuje głównie na zwięzłości. |
| P2 | Przyjęta jako dodatkowy test, po E1 | Najtańsza z propozycji: wymaga tylko mutacji w generatorze i oceny, bez treningu, i da się ją policzyć na adapterach, które zostaną po E1. Mierzy to, czego dziś nie widać: czy model liczy, czy rozpoznaje szablon. Warunek z recenzji zostaje: najpierw, gdy poprawa w E1 dotyczy głównie szablonów znanych. Potrzebna własna karta, bo to nowy zbiór testowy. |
| P3 | Odłożona, z wysokim priorytetem | To ta sama potrzeba co uwaga 4 w recenzji Gemini: wzorcowy tok liczenia dałby prawdziwą górną granicę i odsiałby rozumowania, które trafiają w wynik przypadkiem. Koszt jest realny: ślad stanu dla szablonów i format kroków, który da się sprawdzić programem, czyli zmiana polecenia. Zacząć od jednej rodziny pętli, jak w propozycji. Zmiana definicji górnej granicy wymaga zgody Damiana (konstytucja 3.4). |
| P4 | Odłożona | Zależy od P1, a P1 na razie daje mało. |
| P5 | Przyjęta warunkowo, jako następna karta po dodatnim E1 | Karta E1 wprost mówi, że nie rozstrzyga budżetu całej linii. Jeśli U1 wygra z U0, to jest pierwsze pytanie, bez którego wynik nie znaczy „druga runda się opłaca”. Przy braku efektu w E1 pomysł odpada. |
| P6 | Odłożona, bez zmiany | Jak przy E1.5: dopiero po rozstrzygnięciu E1. Zaleta zostaje aktualna: przy wielu poprawnych odpowiedziach wybór nauczyciela znaczy więcej. |
| P7 | Odłożona do E2 | Dobry pierwszy pomiar w E2 i tani, gdy piaskownica już stoi. Wcześniej nie ma jak. |
| P8 | Odłożona, niski priorytet | Materiał jest (343 zadania z trafieniem i porażką), ale część porażek to ucięcie limitem, a nie błąd liczenia. Trening preferencji wymaga własnej pętli w MLX i dwóch przebiegów modelu na krok, przy 0,07 kroku/s. Najpierw P5 i P2. |
| P9 | Odrzucona w tym projekcie | To pytanie o opłacalność adaptera wobec wyszukiwania, a nie o samouczenie; nie wynika z pytania badawczego Zakwasu. Nadaje się na osobny projekt. |

**Uwagi z sekcji 3 (rozliczanie prób).** Przyjęte to, co da się zmierzyć bez nowych przebiegów:
`model.py` zapisuje już liczbę tokenów i flagę ucięcia przy każdej odpowiedzi, a zestawienie E1 podaje
tokeny na rozwiązane zadanie, odsetek ucięć i wyniki osobno na szablonach znanych i nowych. Czas na
rozwiązanie da się policzyć z plików `stat.json`. Sprawdzenie „po pominięciu kolejno każdego
szablonu” i cel „20% mniej czasu” zostawiam do karty, która będzie badała zwięzłość.

**Który test najpierw.** P1 jako zliczenie jest już zrobione i odpowiada „mały wpływ przy 4 próbach”.
Dalej zależy od E1: przy efekcie dodatnim P5, bo bez niego wyniku nie da się uczciwie nazwać. Przy
poprawie tylko na szablonach znanych P2. Niezależnie od wyniku najwięcej dla jakości całego toru
dałoby P3, ale jest najdroższe w pracy.

