#!/bin/sh
# E03 na R620: ocena odpowiedzi przyniesionych z Maca i składanie danych samouczenia.
#
#   cd /mnt/ssd/zakwas && sh kod/e03-r620.sh dym              ocena próby dymnej (wyniki/E03/dym)
#   cd /mnt/ssd/zakwas && sh kod/e03-r620.sh po-probach       ocena M0 na teście i prób M0 na pulach;
#                                                             dane SW i BW oraz decyzja.json dla każdego ziarna
#   cd /mnt/ssd/zakwas && sh kod/e03-r620.sh po-uczeniu <S>   ocena uczniów ziarna S na teście
#
# Odpowiedzi leżą w wyniki/E03 w tym samym układzie co na Macu w dane/e03 (m0/, z<ziarno>/...). Ocena
# pliku X.jsonl trafia do X.oceny.jsonl; gotowych ocen nie liczymy drugi raz.

set -eu
cd /mnt/ssd/zakwas
. kod/e03.env
D=dane/e03
W=wyniki/E03
(cd "$D" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy.txt — stop"; exit 1; }
cmp -s kod/e03.env "$D/e03.env" || { echo "kod/e03.env różni się od tego, z którym powstały zadania — stop"; exit 1; }

ocen() { # <wzorce> <odpowiedzi>
  O="${2%.jsonl}.oceny.jsonl"
  if [ -s "$O" ]; then echo "jest: $O"; return 0; fi
  echo "--- $2"
  python3 kod/sprawdz.py ocen --wzorce "$1" --odp "$2" --out "$O" --json "${2%.jsonl}.podsumowanie.json"
}
ocen_test() { # <katalog z odpowiedziami na test>
  ocen "$D/test-znane.wzorce.jsonl" "$1/test-znane.jsonl"
  ocen "$D/test-nowe.wzorce.jsonl" "$1/test-nowe.jsonl"
}

case "${1:-}" in
dym)
  for P in M0.odp M0.proby UG.odp; do ocen "$D/dym.wzorce.jsonl" "$W/dym/$P.jsonl"; done
  ;;
po-probach)
  ocen_test "$W/m0"
  for S in $ZIARNA; do
    ocen "$D/z$S-pula.wzorce.jsonl" "$W/z$S/pula-M0.proby.jsonl"
    python3 kod/dane_kod.py z-prob --pula "$D/z$S-pula.wzorce.jsonl" --odp "$W/z$S/pula-M0.proby.jsonl" \
      --oceny "$W/z$S/pula-M0.proby.oceny.jsonl" --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt" \
      --out "$W/z$S/SW.dane.jsonl" --bez-filtra "$W/z$S/BW.dane.jsonl" --decyzja "$W/z$S/decyzja.json" \
      --ziarno "$S" --oczekiwane-proby "$PROBY" --min-przykladow "$MIN_PRZYKLADOW"
    (cd "$W/z$S" && sha256sum SW.dane.jsonl BW.dane.jsonl decyzja.json > sumy-danych.txt)
  done
  ;;
po-uczeniu)
  S=${2:-}
  case "$S" in ''|*[!0-9]*) echo "użycie: e03-r620.sh po-uczeniu <ziarno>"; exit 2 ;; esac
  for U in SW BW UG; do
    if [ -d "$W/z$S/$U" ]; then ocen_test "$W/z$S/$U"; fi
  done
  ;;
*)
  echo "użycie: e03-r620.sh dym | po-probach | po-uczeniu <ziarno>"; exit 2 ;;
esac
