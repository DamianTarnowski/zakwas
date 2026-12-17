# Kontrola 386 publicznych sygnatur MBPP-CS

Na R620 każdą sygnaturę z publicznego zestawu połączyliśmy z jej oryginalnymi
asercjami i ciałem technicznym, które poprawnie się kompiluje dla wszystkich typów
zwracanych. Nie uruchamiamy tej metody. Testujemy kompilację całego pliku bez żadnej
odpowiedzi modelu. Różnice względem zapisu publicznego są te same co w RP01, w tym
jawne sprawdzenie zamiast warunkowego Debug.Assert.

**360 sygnatur z 1117 asercjami skompilowało się.** Pozostałych 26 nie zaliczamy
do błędów modelu ani do sukcesów. Wszyscy otrzymali te same 386 poleceń, a oceniamy
ten sam kompilujący się podzbiór 360. Zgodnie z kartą wynik jest wyłącznie
opisowy. Nie poprawiamy żadnej sygnatury po obejrzeniu odpowiedzi.

| Identyfikator zadania | Pierwszy kod błędu kompilacji |
|---|---|
| mbpp_67_bell_number | CS1021 |
| mbpp_143_find_lists | CS1503 |
| mbpp_230_replace_blank | CS1001 |
| mbpp_240_replace_list | CS1503 |
| mbpp_262_split_two_parts | CS1503 |
| mbpp_265_list_split | CS1503 |
| mbpp_284_check_element | CS1525 |
| mbpp_390_add_string | CS1503 |
| mbpp_398_sum_of_digits | CS1503 |
| mbpp_407_rearrange_bigger | CS1525 |
| mbpp_413_extract_nth_element | CS1503 |
| mbpp_418_Find_Max | CS1503 |
| mbpp_425_count_element_in_list | CS1525 |
| mbpp_431_common_element | CS1503 |
| mbpp_446_count_Occurrence | CS1501 |
| mbpp_457_Find_Min | CS1503 |
| mbpp_563_extract_values | CS1026 |
| mbpp_568_empty_list | CS1031 |
| mbpp_587_list_tuple | CS1501 |
| mbpp_595_min_Swaps | CS1525 |
| mbpp_612_merge | CS1503 |
| mbpp_725_extract_quotation | CS1026 |
| mbpp_726_multiply_elements | CS1503 |
| mbpp_730_consecutive_duplicates | CS1503 |
| mbpp_754_extract_index_list | CS1503 |
| mbpp_778_pack_consecutive_duplicates | CS1503 |

Punktem odniesienia jest [wersja zbioru użyta w RP06](https://huggingface.co/datasets/nuprl/MultiPL-E/tree/28441b6024e71d4a1c1c0f6bf171c935cd5a43f2/mbpp-cs).
Nazwa, sygnatura oraz opis pochodzą z tego samego pola prompt. Zapis pozostał także
tam, gdzie tłumaczenie zawiera literówkę. Nie należy traktować tego testu jako
oficjalnego rankingu producenta modeli.

W drugim audycie znaleziono 95 zadań z porównywaniem kolekcji. 14 ma też problem
z kompilacją, który wykryto wyżej. Pozostałe 81 skompilowało się po zastosowaniu
kontroli [RP08](../RP08-porownanie-kolekcji/wyniki.md).

## Czas kompilacji i izolacja

W kolejnych ocenach `compiler.py` pozwala wielokrotnie użyć lokalnego kompilatora
[Roslyn z przełącznikiem /shared](https://github.com/dotnet/roslyn/blob/main/docs/compilers/Compiler%20Server.md).
Współdzielony jest tylko proces kompilujący w izolacji. Każdy oceniany program trafia
do osobnej, świeżej piaskownicy bez sieci, danych, plików innych programów i uprawnień
administratora. Ta sama wersja SDK .NET 11, flagi języka, reguła zaliczenia, 30 s
na kompilację i 10 s na wykonanie programu. Wyjście kompilacji jest przesyłane jako
dane, bez załadowania programu na hoście.

Pierwsza próba współdzielenia zwróciła błąd środowiska. W prywatnym katalogu /etc
kompilatora brakowało nazwy użytkownika potrzebnej do utworzenia lokalnego połączenia.
Komunikacja z kompilatorem używa teraz wyłącznie wpisu tymczasowego z nazwą compiler,
bez odczytywania kont z hosta. Dwie ukończone próby po poprawce powtórzyły wszystkie
158 decyzji i rodzaje błędów M0 z RP01-X, pięć technicznych kontroli sędziego oraz
12 kontroli kolekcji z RP08. Nie zmieniano wcześniej zebranych ocen.
Dowody w `runs/rp01/compiler-proof.tgz` i `runs/rp01/verify-c.tgz` poza Git.
