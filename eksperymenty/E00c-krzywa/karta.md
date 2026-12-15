# E00c — krzywa uczenia jednej rundy

Karta z 15.12.2026, zapisana przed przebiegiem. Zaprojektował ją Claude (model z chmury), więc to
automatyzacja badań (konstytucja 2.4 i 9.9). Po przebiegu dopisujemy tylko sekcję „Wynik”.

## Po co

W E00b pierwsza generacja po 300 krokach treningu na własnych poprawnych rozumowaniach nie jest lepsza
od modelu wyjściowego: 25,8% wobec 27,8% na 600 zadaniach, zyskane 63 zadania, utracone 75. Strata
treningowa spadła przy tym z 0,41 do 0,07, czyli model prawie zapamiętał 372 przykłady (ok. 6,5
przejścia przez dane). Najtańsze wyjaśnienie braku przyrostu to przeuczenie.

E00c sprawdza tylko to: czy przy mniejszej liczbie kroków ten sam trening daje przyrost.

## Co robimy

- Te same dane co w E00b: 372 przykłady z prób M0 na puli kalibracyjnej
  (`pula-M0.dane.jsonl`, na Macu i na R620 w wynikach E00b). Żadnego nowego losowania prób.
- Jeden trening `Qwen2.5-Coder-1.5B-Instruct-4bit`, ustawienia jak w E00b (LoRA rangi 8, tempo uczenia
  1e-4, wsad 8), 200 kroków, zapis adaptera co 25 kroków.
- Ocena zachłanna punktów 25, 50, 100 i 200 kroków na tych samych 600 zadaniach kalibracyjnych na
  szablonach znanych co w E00b. To ok. 0,5, 1, 2 i 4 przejścia przez dane.
- Punkty odniesienia z E00b: M0 (0 kroków) 27,8% i G1 po 300 krokach 25,8%.

## Zmieniana rzecz

Liczba kroków treningu. Jedna różnica techniczna wobec E00b, niezamierzona jako zmienna: kod ustawia
teraz ziarno przed utworzeniem warstw LoRA (uwaga 3 z recenzji Gemini), więc punkt 300 kroków z E00b
ma inną, losową inicjalizację niż punkty z E00c.

## Budżet

Mac mini ze zdjętą gemmą: do 100 minut (trening ok. 52 minuty, cztery oceny po ok. 8 minut).
Dysk: do 0,4 GB. R620: ocena, sekundy. Chmura: 0 zł.

## Kryterium

Zestawienie liczy `analiza.py` na R620.

- **Przeuczenie tłumaczy brak przyrostu**, jeśli któryś z czterech punktów ma skuteczność wyższą od M0
  o co najmniej 5 punktów procentowych (czyli co najmniej 32,8%) i w porównaniu zadanie po zadaniu
  ma więcej zadań zyskanych niż utraconych z p < 0,05 w dwustronnym teście znaków.
  Wtedy E1 może dostać kartę z tą liczbą przejść przez dane. Punkt wybieramy z czterech na jednym
  zestawie, więc to przesłanka, a nie wynik: potwierdzi ją albo obali dopiero test E1.
- **W przeciwnym razie** zapisujemy, że w tym ustawieniu jedna runda samouczenia nie daje przyrostu
  przy żadnej z badanych liczb kroków. E1 nie rusza, a wybór dalszego kierunku należy do Damiana.

## Czego E00c nie rozstrzyga

Jedno ziarno, jeden zestaw danych, cztery punkty. Nie badamy tempa uczenia, rangi LoRA, większej puli,
większej liczby prób ani innego modelu. Brak przyrostu tutaj nie znaczy, że samouczenie nie działa
w ogóle, tylko że nie działa w tym budżecie.

## Wynik

(dopisujemy po przebiegu)
