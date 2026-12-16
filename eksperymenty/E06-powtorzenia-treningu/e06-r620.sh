#!/bin/sh
# E06 na R620: dane U0w i ocena odpowiedzi powtórzonych uczniów na teście E05.
#
#   cd /mnt/ssd/zakwas && sh kod/e06-r620.sh dane-u0w                    dane U0w dla ziaren 4, 5, 6
#   cd /mnt/ssd/zakwas && sh kod/e06-r620.sh <ziarno puli> <1|2|w>       ocena odpowiedzi z Maca
#
# Odpowiedzi leżą w wyniki/E06/z<ziarno>/r<powtórzenie>/{U0,U1,D} albo w wyniki/E06/z<ziarno>/w/U0w
# (z Maca: dane/e06/...).

set -eu
cd /mnt/ssd/zakwas
. kod/e05.env
D=dane/e05
(cd "$D" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy.txt — stop"; exit 1; }

if [ "${1:-}" = dane-u0w ]; then
  for S in $ZIARNA; do
    W="wyniki/E06/z$S"
    mkdir -p "$W"
    (cd "wyniki/E05/z$S" && sha256sum -c sumy-danych.txt > /dev/null) || { echo "dane uczniów E05 ziarna $S zmieniły się — stop"; exit 1; }
    # U0w: przykłady U0 (rozwiązania M0) tylko dla zadań, które są też w danych U1w.
    python3 - "wyniki/E05/z$S/U0.dane.jsonl" "wyniki/E05/z$S/U1w.dane.jsonl" "$W/U0w.dane.jsonl" <<'PY'
import json, sys
u0 = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
w = {json.loads(l)["id"] for l in open(sys.argv[2], encoding="utf-8") if l.strip()}
zost = [d for d in u0 if d["id"] in w]
assert {d["id"] for d in zost} == w and len(zost) == len(w), "dane U1w mają zadania, których nie ma w danych U0"
with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
    for d in zost:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
print(f"{len(zost)} przykładów z {len(u0)} -> {sys.argv[3]}")
PY
    python3 kod/dane_kod.py kontrola --dane "$W/U0w.dane.jsonl" --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt"
    (cd "$W" && sha256sum U0w.dane.jsonl > sumy-danych-u0w.txt)
  done
  exit 0
fi

S=${1:?ziarno}; R=${2:?powtórzenie}
if [ "$R" = w ]; then
  W="wyniki/E06/z$S/w"; UCZNIOWIE="U0w"; ZT=$S
else
  W="wyniki/E06/z$S/r$R"; UCZNIOWIE="U0 U1 D"; ZT=$((100 * S + R))
fi
(cd "$W" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki z Maca nie zgadzają się z sumy.txt — stop"; exit 1; }
(cd "wyniki/E05/z$S" && sha256sum -c sumy-danych.txt > /dev/null) || { echo "dane uczniów E05 ziarna $S zmieniły się — stop"; exit 1; }

# Trening musiał iść na właściwych danych, z ziarnem treningu i przepisem z karty.
for U in $UCZNIOWIE; do
  if [ "$U" = D ]; then K=$KROKI_D; else K=$KROKI; fi
  if [ "$U" = U0w ]; then DANE="wyniki/E06/z$S/U0w.dane.jsonl"; else DANE="wyniki/E05/z$S/$U.dane.jsonl"; fi
  python3 - "$W/$U.trening.stat.json" "$DANE" "$ZT" "$K" "$WSAD" "$LR" <<'PY' || { echo "$U: trening niezgodny z kartą — stop"; exit 1; }
import json, sys
t = json.load(open(sys.argv[1]))
n = sum(1 for l in open(sys.argv[2], encoding="utf-8") if l.strip())
chce = (n, int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]))
ma = (t["przykladow"], t["ziarno"], t["kroki"], t["wsad"], t["lr"])
sys.exit(0 if ma == chce else f"stat: {ma}, karta: {chce}")
PY
  for C in znane nowe; do
    O="$W/$U/test-$C.oceny.jsonl"
    if [ -s "$O" ]; then echo "jest: $O"; continue; fi
    echo "--- $W/$U/test-$C.jsonl"
    python3 kod/sprawdz.py ocen --wzorce "$D/test-$C.wzorce.jsonl" --odp "$W/$U/test-$C.jsonl" --out "$O.tmp" --json "$W/$U/test-$C.podsumowanie.json"
    mv "$O.tmp" "$O"
  done
done
