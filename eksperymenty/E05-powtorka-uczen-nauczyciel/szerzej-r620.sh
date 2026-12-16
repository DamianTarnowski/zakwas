#!/bin/sh
# E05, kontrola poza kartą: odpowiedzi uczniów przyjęte przez 12 testów sprawdzone na szerszych wejściach.
set -eu
cd /mnt/ssd/zakwas
mkdir -p wyniki/E05/szerzej
for S in 4 5 6; do for U in U0 U1 D U1w; do for C in znane nowe; do
  O="wyniki/E05/szerzej/z$S-$U-test-$C.szerzej"
  [ -s "$O.jsonl" ] || python3 kod/sprawdz.py szerzej --wzorce "dane/e05/test-$C.wzorce.jsonl" --odp "wyniki/E05/z$S/$U/test-$C.jsonl" \
    --oceny "wyniki/E05/z$S/$U/test-$C.oceny.jsonl" --out "$O.jsonl" --json "$O.podsumowanie.json"
done; done; done
python3 kod/e05-szerzej.py --json wyniki/E05/szerzej/zestawienie.json > wyniki/E05/szerzej/zestawienie.txt 2>&1
echo "KONIEC $?"
