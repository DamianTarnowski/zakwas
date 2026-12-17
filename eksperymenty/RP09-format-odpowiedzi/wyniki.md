# RP09. 61 dodatkowych zaliczeń po usunięciu klasy z odpowiedzi 3B

Na 158 oryginalnie nazwanych zadaniach HumanEval-CS model 3B uzyskał **52 zaliczenia
przy ścisłym formacie** i **113 po zdjęciu zewnętrznej klasy** (32,91% i 71,52%).
Wynik zmienił się o +38,61 p.p. bez zmiany algorytmu, nazwy ani sygnatury. Przekroczono
próg 16 odzyskanych zadań. Różnica dotyczy jednego modelu, promptu i sposobu osadzania
odpowiedzi. Nie świadczy o przewadze którejś wielkości modeli w ogólności.

Polecenie wymagało tylko metody. Program sędziego osadza ją w klasie Problem.
Gdy model doda osobną klasę, metoda może znaleźć się w typie zagnieżdżonym, niedostępnym
dla wywołania w teście. To konkretny błąd spełnienia instrukcji. Koszt formatu ma znaczenie
w aplikacji, która może zastosować prostą, deterministyczną zmianę przed kompilacją.

## Wtórne porównanie

W obu kolumnach zastosowano porównanie zawartości kolekcji z [RP08](../RP08-porownanie-kolekcji/wyniki.md).
Wartości dotyczą liczby zadań na 158. Nazwy w pierwszych dwóch wierszach odpowiadają
oryginałom, w dwóch kolejnych wszystkie metody miały nazwę Solve.

| Zestaw i model | Przed | Zmieniono | Zysk | Strata | Po |
|---|---:|---:|---:|---:|---:|
| X, 3B | 52 | 81 | 61 | 0 | 113 |
| X, U1w z puli 6 | 92 | 2 | 1 | 0 | 93 |
| N, 3B | 50 | 88 | 68 | 0 | 118 |
| N, U1w z puli 6 | 88 | 3 | 2 | 0 | 90 |

Pośród 84 tekstów 3B z deklaracją klasy w X reguła rozpoznała 81 jednoznacznych
opakowań. W N odpowiednio 88 z 90. Pozostałe pozostawiono bez zmian. **Żadna z odpowiedzi
U0 ani U1 nie kwalifikowała się do tej zmiany.** Nie wyjaśnia to więc braku przewagi
lepszego nauczyciela w RP01.

Wszystkie 174 dopuszczone przypadki sprawdzono ponownie w piaskownicy. Nie zmieniano
zawartości metody. Reguła z `wrapper.py` jest zachowawczym dopasowaniem tekstu, nie
pełnym parserem C#. Nie obejmuje dowolnych definicji typów, niekompletnych odpowiedzi
ani wszystkich form napisów i komentarzy. Pierwotne i dodatkowe wyniki pozostają
oddzielne.

## Odtworzenie

Po RP08, na tym samym R620, użyć `python3 -B wrapper.py rp01 --workers 6`. Pobrać
i sprawdzić `evidence/wrapper-rp01.jsonl`. Na kontrolerze `impact.py rp01` przyjmuje
katalog ocen z RP08, pobrany plik i nazwę podsumowania. Zweryfikowany wynik w
`runs/rp01/wrapper-impact.json`. [Karta i zastrzeżenia](karta.md).
