#!/bin/sh
# E06 na Macu mini: powtórzenia treningu uczniów E05 na tych samych danych, z innym ziarnem treningu.
#
#   kod/e06-mac.sh <ziarno puli 4|5|6> <powtórzenie 1|2>
#   kod/e06-mac.sh <ziarno puli 4|5|6> w
#
# Powtórzenie 1 albo 2: trenuje U0, U1 i D na danych E05 (dane/e05/z<ziarno>/{U0,U1,D}.dane.jsonl, sumy
# z R620) z ziarnem treningu 100 * ziarno + powtórzenie i odpowiada każdym na test E05.
# „w”: trenuje U0w (rozwiązania M0 tylko dla zadań obecnych w danych U1w; dane z R620 w
# dane/e06/z<ziarno>/U0w.dane.jsonl) z ziarnem treningu równym ziarnu puli, jak uczniowie E05.
# Uruchamiać przez z-ponawianiem.sh (a ten przez bez-gemmy.sh). Pomija pracę, której wynik już istnieje.

set -eu
cd "$HOME/zakwas"
. kod/e05.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
D=dane/e05
S=${1:-}; R=${2:-}
case "$S" in 4|5|6) ;; *) echo "użycie: e06-mac.sh <ziarno 4|5|6> <powtórzenie 1|2>"; exit 2 ;; esac
case "$R" in 1|2|w) ;; *) echo "użycie: e06-mac.sh <ziarno 4|5|6> <powtórzenie 1|2 albo w>"; exit 2 ;; esac

(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
cmp -s kod/e05.env "$D/e05.env" || { echo "kod/e05.env różni się od tego, z którym powstały zadania — stop"; exit 1; }
W="$D/z$S"
(cd "$W" && shasum -a 256 -c sumy-danych.txt > /dev/null) || { echo "dane uczniów E05 dla ziarna $S nie zgadzają się z sumy-danych.txt — stop"; exit 1; }

if [ "$R" = w ]; then
  ZT=$S
  O="dane/e06/z$S/w"
  A="adaptery/e06-z$S-w"
  DANE="dane/e06/z$S"
  (cd "$DANE" && shasum -a 256 -c sumy-danych-u0w.txt > /dev/null) || { echo "brak danych U0w z R620 dla ziarna $S albo sumy się nie zgadzają — stop"; exit 1; }
else
  ZT=$((100 * S + R))
  O="dane/e06/z$S/r$R"
  A="adaptery/e06-z$S-r$R"
  DANE="$W"
fi
mkdir -p "$O" "$A"

# odp <zadania> <out> <adapter>   (zachłannie, jedna odpowiedź)
odp() {
  if [ -s "$2" ]; then echo "jest: $2"; return 0; fi
  $PY kod/model.py odpowiadaj --polecenie kod --max-tokenow "$MAX_TOKENOW" --model "$MODEL" --adapter "$3" \
    --zadania "$1" --out "$2" --proby 1 --temp 0.0 --ziarno 0
}
# uczen <nazwa> <kroki>   (kontrola przecieku, trening, odpowiedzi na test)
uczen() {
  if [ ! -f "$A/$1/gotowe" ]; then
    $PY kod/dane_kod.py kontrola --dane "$DANE/$1.dane.jsonl" --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt"
    $PY kod/model.py trenuj --polecenie kod --punkty-kontrolne --model "$MODEL" --dane "$DANE/$1.dane.jsonl" --adapter "$A/$1" \
      --kroki "$2" --wsad "$WSAD" --lr "$LR" --ziarno "$ZT"
    cp "$A/$1/stat.json" "$O/$1.trening.stat.json"
    touch "$A/$1/gotowe"
  else
    echo "jest: $A/$1"
  fi
  mkdir -p "$O/$1"
  odp "$D/test-znane.zadania.jsonl" "$O/$1/test-znane.jsonl" "$A/$1"
  odp "$D/test-nowe.zadania.jsonl" "$O/$1/test-nowe.jsonl" "$A/$1"
}

echo "=== e06, ziarno $S, powtórzenie $R (ziarno treningu $ZT), start $(date '+%F %T')"
if [ "$R" = w ]; then
  uczen U0w "$KROKI"
  (cd "$O" && shasum -a 256 U0w/test-znane.jsonl U0w/test-nowe.jsonl U0w.trening.stat.json > sumy.txt)
else
  uczen U0 "$KROKI"
  uczen U1 "$KROKI"
  uczen D "$KROKI_D"
  (cd "$O" && shasum -a 256 U0/test-znane.jsonl U0/test-nowe.jsonl U1/test-znane.jsonl U1/test-nowe.jsonl D/test-znane.jsonl D/test-nowe.jsonl \
    U0.trening.stat.json U1.trening.stat.json D.trening.stat.json > sumy.txt)
fi
echo "=== e06, ziarno $S, powtórzenie $R, koniec $(date '+%F %T')"
