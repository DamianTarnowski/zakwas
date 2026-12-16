#!/bin/sh
# E05 na R620: ocena odpowiedzi i prób, składanie danych treningowych.
#
#   cd /mnt/ssd/zakwas && sh kod/e05-r620.sh po-starcie          M0 i UG na teście; próby M0 na pulach A; dane G1
#   cd /mnt/ssd/zakwas && sh kod/e05-r620.sh po-g1 <S>           G1 na teście; próby M0 i G1 na puli B; dane U0, U1, U1w, D
#   cd /mnt/ssd/zakwas && sh kod/e05-r620.sh po-uczeniu <S>      U0 i U1 na teście
#   cd /mnt/ssd/zakwas && sh kod/e05-r620.sh po-dodatkach <S>    D i U1w na teście
#
# Odpowiedzi leżą w wyniki/E05 w tym samym układzie co na Macu w dane/e05 (m0, ug<S>, z<ziarno>/...).
# Ocena pliku X.jsonl trafia do X.oceny.jsonl; gotowych ocen nie liczymy drugi raz.

set -eu
cd /mnt/ssd/zakwas
. kod/e05.env
D=dane/e05
W=wyniki/E05
(cd "$D" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy.txt — stop"; exit 1; }
cmp -s kod/e05.env "$D/e05.env" || { echo "kod/e05.env różni się od tego, z którym powstały zadania — stop"; exit 1; }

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
# dane <pula A|B> <ziarno> <nauczyciel M0|G1> <uczeń> [--tylko-z plik]
# Dane ucznia: pierwsza próba nauczyciela, która przeszła ukryte testy (jedno zadanie to jeden przykład).
dane() {
  P="$W/z$2/pula$1-$3.proby"; U=$4; Z=$2; L=$1; shift 4
  python3 kod/dane_kod.py z-prob --pula "$D/z$Z-pula$L.wzorce.jsonl" --odp "$P.jsonl" --oceny "$P.oceny.jsonl" \
    --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt" \
    --out "$W/z$Z/$U.dane.jsonl" --decyzja "$W/z$Z/$U.decyzja.json" \
    --ziarno "$Z" --oczekiwane-proby "$PROBY" --min-przykladow "$MIN_PRZYKLADOW" "$@"
}
# Opisowo (narzędzie z E03b): ile przyjętych prób pada na szerszych wejściach.
szerzej() { # <pula A|B> <ziarno> <nauczyciel>
  P="$W/z$2/pula$1-$3.proby"
  [ -s "$P.szerzej.jsonl" ] || python3 kod/sprawdz.py szerzej --wzorce "$D/z$2-pula$1.wzorce.jsonl" --odp "$P.jsonl" --oceny "$P.oceny.jsonl" \
    --out "$P.szerzej.jsonl" --json "$P.szerzej.podsumowanie.json"
}
ziarno() {
  S=${1:-}
  case "$S" in ''|*[!0-9]*) echo "użycie: e05-r620.sh $ETAP <ziarno>"; exit 2 ;; esac
}

ETAP=${1:-}
case "$ETAP" in
po-starcie)
  (cd "$W" && sha256sum -c sumy-start.txt > /dev/null) || { echo "pliki z Maca nie zgadzają się z sumy-start.txt — stop"; exit 1; }
  ocen_test "$W/m0"
  for S in $ZIARNA_UG; do
    # Adapter UG na Macu musi być tym, którego pomiar treningu leży w wynikach E03.
    grep -q "^$(sha256sum < "wyniki/E03/z$S/UG.trening.stat.json" | cut -d' ' -f1) .*stat\.json\$" "$W/ug$S/adapter.sha256" \
      || { echo "adapter UG ziarna $S na Macu nie jest uczniem UG z wyniki/E03/z$S — stop"; exit 1; }
    ocen_test "$W/ug$S"
  done
  for S in $ZIARNA; do
    if [ -f "$W/z$S/sumy-danych-g1.txt" ]; then
      (cd "$W/z$S" && sha256sum -c sumy-danych-g1.txt > /dev/null) || { echo "ziarno $S: dane G1 nie zgadzają się z sumy-danych-g1.txt — stop"; exit 1; }
      echo "jest: $W/z$S/sumy-danych-g1.txt"; continue
    fi
    ocen "$D/z$S-pulaA.wzorce.jsonl" "$W/z$S/pulaA-M0.proby.jsonl"
    dane A "$S" M0 G1
    szerzej A "$S" M0
    (cd "$W/z$S" && sha256sum G1.dane.jsonl G1.decyzja.json > sumy-danych-g1.txt)
  done
  ;;
po-g1)
  ziarno "${2:-}"
  (cd "$W/z$S" && sha256sum -c sumy-g1.txt > /dev/null) || { echo "ziarno $S: pliki z Maca nie zgadzają się z sumy-g1.txt — stop"; exit 1; }
  # Trening G1 musiał iść na danych złożonych tutaj.
  python3 - "$W/z$S/G1.trening.stat.json" "$W/z$S/G1.dane.jsonl" <<'PY' || { echo "ziarno $S: G1 trenowany na innej liczbie przykładów niż dane z R620 — stop"; exit 1; }
import json, sys
t = json.load(open(sys.argv[1]))
n = sum(1 for l in open(sys.argv[2], encoding="utf-8") if l.strip())
sys.exit(0 if t["przykladow"] == n else f"stat: {t['przykladow']}, dane: {n}")
PY
  ocen_test "$W/z$S/G1"
  if [ -f "$W/z$S/sumy-danych.txt" ]; then
    (cd "$W/z$S" && sha256sum -c sumy-danych.txt > /dev/null) || { echo "ziarno $S: dane uczniów nie zgadzają się z sumy-danych.txt — stop"; exit 1; }
    echo "jest: $W/z$S/sumy-danych.txt"; exit 0
  fi
  ocen "$D/z$S-pulaB.wzorce.jsonl" "$W/z$S/pulaB-M0.proby.jsonl"
  ocen "$D/z$S-pulaB.wzorce.jsonl" "$W/z$S/pulaB-G1.proby.jsonl"
  dane B "$S" M0 U0
  dane B "$S" G1 U1
  # U1w: rozwiązania G1, ale tylko dla zadań, które rozwiązał też M0 (zadania obecne w danych U0).
  dane B "$S" G1 U1w --tylko-z "$W/z$S/U0.dane.jsonl"
  # D: wszystkie sprawdzone próby M0 z pul A i B (dane G1 i dane U0 razem).
  python3 kod/dane_kod.py polacz --dane "$W/z$S/G1.dane.jsonl" --dane "$W/z$S/U0.dane.jsonl" \
    --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt" --out "$W/z$S/D.dane.jsonl"
  szerzej B "$S" M0
  szerzej B "$S" G1
  (cd "$W/z$S" && sha256sum U0.dane.jsonl U1.dane.jsonl U1w.dane.jsonl D.dane.jsonl U0.decyzja.json U1.decyzja.json U1w.decyzja.json > sumy-danych.txt)
  ;;
po-uczeniu)
  ziarno "${2:-}"
  (cd "$W/z$S" && sha256sum -c sumy-ucz.txt > /dev/null) || { echo "ziarno $S: wyniki z Maca nie zgadzają się z sumy-ucz.txt — stop"; exit 1; }
  ocen_test "$W/z$S/U0"
  ocen_test "$W/z$S/U1"
  ;;
po-dodatkach)
  ziarno "${2:-}"
  (cd "$W/z$S" && sha256sum -c sumy-dodatki.txt > /dev/null) || { echo "ziarno $S: wyniki z Maca nie zgadzają się z sumy-dodatki.txt — stop"; exit 1; }
  ocen_test "$W/z$S/D"
  ocen_test "$W/z$S/U1w"
  ;;
*)
  echo "użycie: e05-r620.sh po-starcie | po-g1 <ziarno> | po-uczeniu <ziarno> | po-dodatkach <ziarno>"; exit 2 ;;
esac
