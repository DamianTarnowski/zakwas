# Kiedy krótsza odpowiedź daje lepszego nauczyciela?

**Recenzent** — OpenAI Codex (GPT-6), 15.12.2026  
**Przedmiot** — trzy propozycje Gemini przekazane przez Damiana w rozmowie. Stan repozytorium
`e03502f`, dodatkowo robocze `zakwas/dane.py`, `zakwas/model.py` i `eksperymenty/E01-uczen-nauczyciel/karta.md`.  
**Znane wyniki** — [E00](../eksperymenty/E00-rozruch/karta.md#wynik) i [E00b do etapu A](../dziennik.md).
Nie znałem wyniku etapu B ani E1. Poniższe obliczenia wykorzystują liczby z repozytorium.
Nie uruchamiałem przebiegów ani nie oglądałem surowych odpowiedzi.

**Rekomendacja.** Dokończyć [E00b](../eksperymenty/E00b-rozumowanie/karta.md) i uzależnić E1 od jego
kryteriów. Z trzech propozycji najpierw sprawdziłbym wybór najkrótszej poprawnej próby.
Warto rozdzielić dwa pytania. Czy uczeń odpowiada taniej przy zachowaniu jakości? Czy jako
nauczyciel potrafi potem przygotować równie dobrego ucznia? Drugie pytanie wyróżnia Zakwas.

## 1. Przed treningiem policzyć, co zmieniłby inny wybór

W etapie A na 300 zadaniach po cztery próby model rozwiązał choć raz 38,0% zadań, czyli 114.
Średnio trafił w 18,8% prób. Przy zaokrągleniu do jednego miejsca to 225 lub 226 trafień na 1200.
Po odjęciu pierwszego trafienia w każdym rozwiązanym zadaniu zostaje 111–112 trafień. Każde
zadanie mogło dostarczyć najwyżej trzy dodatkowe.

- **Od 37 do 112 zadań** miało co najmniej dwie próby z dobrym wynikiem. W części z nich tekst
  mógł się powtarzać albo pierwsza odpowiedź już była najkrótsza.
- **Co najmniej 77 zadań** miało i sukces, i porażkę. Komplet czterech trafień mogło mieć
  najwyżej 37 ze 114. Porażką mógł być sam brak wymaganego formatu.
- **186 zadań** nie miało ani jednego trafienia. Zamiana reguły wyboru nie doda ich do treningu.

To granice dla próbki kalibracyjnej, nie pomiar puli treningowej. Proponuję, żeby prowadzący
w ramach osobnej karty na zapisanych próbach treningowych policzył, w ilu zadaniach zmienia
się wybrana odpowiedź i jak zmienia się suma tokenów. Użyć tego samego tokenizera co w treningu,
przy remisie zachować wcześniejszą próbę. Pokazać podział po trudności i odsetek odpowiedzi
zawierających wyłącznie `OUTPUT:`. Nie trzeba do tego ponownie generować odpowiedzi ani trenować.

## 2. Zmienić wyłącznie sposób wyboru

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

## 3. Rozliczać wszystkie próby i mierzyć czas na poprawne rozwiązanie

**320 to limit całej odpowiedzi.** W E00b zmienił się też generator, a 41% odpowiedzi w zestawieniu
etapu A nie zawierało wymaganej linii. Brak linii może mieć inne przyczyny niż wyczerpanie limitu.
[Sędzia](../zakwas/sedzia.py) sprawdza ostatnią linię. Nawet poprawny wynik nie potwierdza
poprawności wcześniejszych kroków. Zestawienie E00 z E00b nie izoluje wpływu długości.

Proponuję raportować na stałym teście, osobno dla znanych i nowych szablonów, skuteczność
pierwszej odpowiedzi, trafienie choć raz na cztery próby, ucięcia, błędy formatu oraz dwa ilorazy.

- Suma wygenerowanych tokenów **wszystkich** prób podzielona przez liczbę rozwiązanych zadań.
- Czas całej oceny przy tym samym wsadzie podzielony przez liczbę rozwiązanych zadań.

Liczyć osobno dla jednej i czterech prób. Przy zerze sukcesów oznaczyć brak rozwiązań.
Koszt przygotowania danych i treningu rozliczyć oddzielnie. W roboczym [model.py](../zakwas/model.py)
pojawiły się już pola `tokeny` i `uciete`. Dla starszych plików długość tekstu po ponownej tokenizacji
jest przybliżeniem kosztu generowania.

Za wartościowy pierwszy cel uznałbym np. **20% mniej czasu na poprawne rozwiązanie**.
Przed startem ustaliłbym dopuszczalny spadek jakości na nowych szablonach i sposób liczenia
niepewności na tych samych zadaniach. Przy 296 zadaniach trzy odpowiedzi zmieniają wynik o około
1 punkt procentowy. Szeroki przedział niepewności nie uzasadnia hasła „bez utraty jakości”.

## 4. Jak interpretować cel 4–5 razy

Sam pomysł ma precedens. Poniżej wskazówki do sprawdzenia przez prowadzącego zgodnie z pkt 9.7.

- [Munkhbat i in., ACL 2025, sekcja 3.1 i tabele 13–14](https://aclanthology.org/2025.findings-acl.1289.pdf#page=22).
  Przy wyborze najkrótszej poprawnej z 16 prób dla Qwen2.5-Math-1.5B względem bazowego promptu
  długość na GSM8K spadła z 305,91 do 287,06 tokenu, a skuteczność z 82,79% do 81,20%.
  Na MATH długość spadła z 551,36 do 521,26, a skuteczność wzrosła z 69,80% do 70,00%.
  Model, zadania i punkt odniesienia różnią się od tych w Zakwasie.
- [ShorterBetter, NeurIPS 2025, s. 6–7 i dodatek A.5](https://proceedings.neurips.cc/paper_files/paper/2025/file/377ca194437916417e3dbe0dc67254f1-Paper-Conference.pdf#page=7).
  Dwa warianty modelu 1,5B skróciły odpowiedzi w matematyce o 77,6% i 79,2%. Poza dziedziną
  treningową średnia trafność nieco spadła. Autorzy użyli uczenia ze wzmocnieniem, limitu 6000
  tokenów podczas treningu i czterech A100 przez około 16 godzin.
- [TOPS, NeurIPS 2025, sekcja 5.3](https://papers.neurips.cc/paper_files/paper/2025/file/3e22bea3b170f4c2aebb9c48d98ae64d-Paper-Conference.pdf#page=8)
  opisuje również iterację z wyborem najkrótszej poprawnej z ośmiu prób na modelu 32B.

## 5. W E2 najpierw zmierzyć wartość komunikatu o błędzie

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

## 6. Adapter do dokumentacji zostawić na później

W E00 Coder-1.5B wykonywał 0,27 kroku/s. W dziesięciokrokowej próbie E00b na dłuższych danych
było to 0,07 kroku/s. Proste przeliczenie na 20–50 kroków daje odpowiednio **74–185 s**
i **286–714 s**. To szacunki dla tamtych ustawień. Czas ładowania modelu nie mierzy czasu nauki
nowej biblioteki. Nie sprawdzono tu wydajności treningu preferencji ani adaptera do dokumentacji.

Wybrałbym stałą specyfikację i wiele pytań. Porównałbym adapter z wyszukiwaniem fragmentów
dokumentacji oraz z ponownym użyciem zapisanego wspólnego początku promptu. Przy porównywalnej
jakości adapter zacznie oszczędzać czas, gdy suma oszczędności na pytaniach przekroczy koszt
przygotowania, treningu i aktualizacji. [Doc-to-LoRA](https://arxiv.org/pdf/2602.15902#page=1)
ma inną ekonomię, bo do tworzenia adapterów służy wcześniej wytrenowana sieć.

## 7. Pytanie specyficzne dla Zakwasu

Jeśli krótsze odpowiedzi wygrają kosztowo, sprawdziłbym w kolejnym eksperymencie, co się dzieje
po przekazaniu wiedzy dalej. Niech oba modele przygotują materiał na świeżej puli dla dwóch
identycznych uczniów startujących od M0. **Czy oszczędny model zachowuje zdolność nauczania?**
Możliwe, że sam liczy równie dobrze, ale opuszcza kroki potrzebne słabszemu uczniowi.
Taki wynik uzasadniałby osobne strategie generowania przy rozwiązywaniu zadań i przy nauczaniu.
