# Zakwas — zasady pracy w tym repo

Najpierw przeczytaj [KONSTYTUCJA.md](KONSTYTUCJA.md). Jest nadrzędna wobec tego pliku i wobec pomysłów
z rozmów. Zmienia ją tylko Damian.

## Skrót dla agenta

- Z Damianem po polsku.
- Zanim uruchomisz przebieg, musi istnieć karta eksperymentu w repozytorium (konstytucja, punkt 3.1).
- Trening i generowanie małym modelem: Mac mini (`ssh macmini`). Przed treningiem zdejmij z pamięci
  `gemma4:26b`, po treningu ją przywróć, bo korzystają z niej inne narzędzia.
- Weryfikacja i ewaluacja: R620, pliki robocze w `/mnt/ssd/zakwas`. Po przebiegu posprzątaj.
- Na laptopie nie trenujemy i nie puszczamy długich przebiegów.
- Żadnych atrap modeli w testach pętli.
- Wagi, adaptery i surowe wyniki nie idą do gita.
- Każdy przebieg dostaje linię w `dziennik.md`, także nieudany.
- Nie buduj panelu, bazy ani orkiestracji, dopóki konstytucja tego nie dopuszcza (punkt 3.9).
