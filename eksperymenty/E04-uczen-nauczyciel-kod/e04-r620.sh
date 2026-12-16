#!/bin/sh
# E04 na R620: ocena prób nauczycieli, składanie danych U0 i U1, ocena uczniów na teście E03.
#
#   cd /mnt/ssd/zakwas && sh kod/e04-r620.sh po-probach       ocena prób M0 i G1 na pulach B; dane U0 i U1
#   cd /mnt/ssd/zakwas && sh kod/e04-r620.sh po-uczeniu <S>   ocena U0 i U1 ziarna S na teście
#
# Odpowiedzi leżą w wyniki/E04 w tym samym układzie co na Macu w dane/e04 (z<ziarno>/...). Ocena pliku
# X.jsonl trafia do X.oceny.jsonl; gotowych ocen nie liczymy drugi raz.

set -eu
cd /mnt/ssd/zakwas
. kod/e04.env
T=dane/e03
D=dane/e04
W=wyniki/E04
(cd "$T" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $T nie zgadzają się z sumy.txt — stop"; exit 1; }
(cd "$D" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy.txt — stop"; exit 1; }
cmp -s kod/e04.env "$D/e04.env" || { echo "kod/e04.env różni się od tego, z którym powstały pule B — stop"; exit 1; }

ocen() { # <wzorce> <odpowiedzi>
  O="${2%.jsonl}.oceny.jsonl"
  if [ -s "$O" ]; then echo "jest: $O"; return 0; fi
  echo "--- $2"
  python3 kod/sprawdz.py ocen --wzorce "$1" --odp "$2" --out "$O" --json "${2%.jsonl}.podsumowanie.json"
}

case "${1:-}" in
po-probach)
  for S in $ZIARNA; do
    (cd "$W/z$S" && sha256sum -c sumy-prob.txt > /dev/null) || { echo "ziarno $S: próby z Maca nie zgadzają się z sumy-prob.txt — stop"; exit 1; }
    # G1 to uczeń SW z E03: pomiar treningu zapisany przy adapterze na Macu musi być tym, który leży w wynikach E03.
    grep -q "^$(sha256sum < "wyniki/E03/z$S/SW.trening.stat.json" | cut -d' ' -f1) .*stat\.json\$" "$W/z$S/G1.adapter.sha256" \
      || { echo "ziarno $S: adapter G1 na Macu nie jest uczniem SW z wyniki/E03/z$S — stop"; exit 1; }
    if [ -f "$W/z$S/sumy-danych.txt" ]; then
      (cd "$W/z$S" && sha256sum -c sumy-danych.txt > /dev/null) || { echo "ziarno $S: dane uczniów nie zgadzają się z sumy-danych.txt — stop"; exit 1; }
      echo "jest: $W/z$S/sumy-danych.txt"; continue
    fi
    for N in M0 G1; do
      if [ "$N" = M0 ]; then U=U0; else U=U1; fi
      P="$W/z$S/pulaB-$N.proby"
      ocen "$D/z$S-pulaB.wzorce.jsonl" "$P.jsonl"
      # Dane ucznia: pierwsza próba nauczyciela, która przeszła ukryte testy (jedno zadanie to jeden przykład).
      python3 kod/dane_kod.py z-prob --pula "$D/z$S-pulaB.wzorce.jsonl" --odp "$P.jsonl" --oceny "$P.oceny.jsonl" \
        --test-skroty "$T/test.skroty.txt" --test-szablony "$T/test.szablony-nowe.txt" \
        --out "$W/z$S/$U.dane.jsonl" --decyzja "$W/z$S/$U.decyzja.json" \
        --ziarno "$S" --oczekiwane-proby "$PROBY" --min-przykladow "$MIN_PRZYKLADOW"
      # Opisowo (narzędzie z E03b): ile przyjętych prób pada na szerszych wejściach.
      python3 kod/sprawdz.py szerzej --wzorce "$D/z$S-pulaB.wzorce.jsonl" --odp "$P.jsonl" --oceny "$P.oceny.jsonl" \
        --out "$P.szerzej.jsonl" --json "$P.szerzej.podsumowanie.json"
    done
    (cd "$W/z$S" && sha256sum U0.dane.jsonl U1.dane.jsonl U0.decyzja.json U1.decyzja.json > sumy-danych.txt)
  done
  ;;
po-uczeniu)
  S=${2:-}
  case "$S" in ''|*[!0-9]*) echo "użycie: e04-r620.sh po-uczeniu <ziarno>"; exit 2 ;; esac
  (cd "$W/z$S" && sha256sum -c sumy-wynikow.txt > /dev/null) || { echo "ziarno $S: wyniki z Maca nie zgadzają się z sumy-wynikow.txt — stop"; exit 1; }
  for U in U0 U1; do
    ocen "$T/test-znane.wzorce.jsonl" "$W/z$S/$U/test-znane.jsonl"
    ocen "$T/test-nowe.wzorce.jsonl" "$W/z$S/$U/test-nowe.jsonl"
  done
  ;;
*)
  echo "użycie: e04-r620.sh po-probach | po-uczeniu <ziarno>"; exit 2 ;;
esac
