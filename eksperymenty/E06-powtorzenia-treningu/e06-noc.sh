#!/bin/sh
# E06 na Macu mini: cały przebieg po kolei (dziewięć etapów), każdy przez z-ponawianiem.sh.
#
#   cd ~/zakwas && nohup kod/e06-noc.sh > log/e06-noc.log 2>&1 &
#
# Kolejność z karty: powtórzenie 1 dla ziaren 4, 5, 6, potem powtórzenie 2, potem U0w. Etap, który
# wyczerpie próby, nie zatrzymuje następnych (są niezależne); jego kod zostaje w logu.
cd "$HOME/zakwas" || exit 1
mkdir -p log
for R in 1 2 w; do
  for S in 4 5 6; do
    echo "[e06-noc] $(date '+%F %T') etap $S $R start"
    kod/z-ponawianiem.sh 6 kod/e06-mac.sh "$S" "$R" > "log/e06-z$S-$R.log" 2>&1
    echo "[e06-noc] $(date '+%F %T') etap $S $R kod $?"
  done
done
echo "[e06-noc] $(date '+%F %T') KONIEC"
