#!/bin/sh
# Pomocnik laptopa dla E05: przenosi pliki między Makiem a R620 i uruchamia etap sędziego na R620.
#   e05-krok.sh start | g1 <S> | ucz <S> | dodatki <S>     (po zakończeniu etapu o tej nazwie na Macu)
set -eu
R="ssh -o ConnectTimeout=20 r620"
M="ssh -o ConnectTimeout=20 macmini"
E=${1:?etap}; S=${2:-}

z_maca() { # <katalog względem dane/e05> <plik sum>
  $M "cd ~/zakwas/dane/e05/$1 && tar cf - $2 \$(cut -c67- $2)" | $R "mkdir -p /mnt/ssd/zakwas/wyniki/E05/$1 && cd /mnt/ssd/zakwas/wyniki/E05/$1 && tar xf - && sha256sum -c $2 | grep -vc ': OK' || true"
}
na_maca() { # <katalog> <plik sum>
  $R "cd /mnt/ssd/zakwas/wyniki/E05/$1 && tar cf - $2 \$(cut -c67- $2)" | $M "mkdir -p ~/zakwas/dane/e05/$1 && cd ~/zakwas/dane/e05/$1 && tar xf - && shasum -a 256 -c $2 | grep -vc ': OK' || true"
}
sedzia() { # <etap R620> <log>
  $R "cd /mnt/ssd/zakwas && mkdir -p wyniki/E05/log && sh kod/e05-r620.sh $1 > wyniki/E05/log/$2 2>&1; echo \"KOD \$?\"; grep -a 'decyzja\|przykładów\|stop\|Traceback\|Error\|BLAD' wyniki/E05/log/$2 | cut -c1-330 | tail -12"
}

case "$E" in
start)
  z_maca . sumy-start.txt
  sedzia po-starcie po-starcie.log
  for Z in 4 5 6; do na_maca "z$Z" sumy-danych-g1.txt; done
  ;;
g1)
  z_maca "z$S" sumy-g1.txt
  # G1.trening.stat.json jest w sumach; dane G1 już są na R620
  sedzia "po-g1 $S" "po-g1-$S.log"
  na_maca "z$S" sumy-danych.txt
  ;;
ucz)
  z_maca "z$S" sumy-ucz.txt
  sedzia "po-uczeniu $S" "po-uczeniu-$S.log"
  ;;
dodatki)
  z_maca "z$S" sumy-dodatki.txt
  sedzia "po-dodatkach $S" "po-dodatkach-$S.log"
  ;;
*) echo "użycie: e05-krok.sh start | g1 <S> | ucz <S> | dodatki <S>"; exit 2 ;;
esac
