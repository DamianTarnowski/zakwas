#!/bin/sh
# Pomocnik laptopa dla E06: przenosi pliki między Makiem a R620 i uruchamia sędziego na R620.
#   krok-laptop.sh dane-u0w        (przed przebiegiem: dane U0w z R620 na Maca)
#   krok-laptop.sh <S> <1|2|w>     (po zakończeniu e06-mac.sh <S> <R> na Macu)
# Kończy się kodem różnym od zera, gdy nie zgadzają się sumy albo etap na R620 się nie udał.
set -eu
R="ssh -o ConnectTimeout=20 r620"
M="ssh -o ConnectTimeout=20 macmini"
S=${1:?ziarno albo dane-u0w}

if [ "$S" = dane-u0w ]; then
  $R "cd /mnt/ssd/zakwas && mkdir -p wyniki/E06/log && sh kod/e06-r620.sh dane-u0w > wyniki/E06/log/dane-u0w.log 2>&1; rc=\$?; cut -c1-200 wyniki/E06/log/dane-u0w.log; echo \"KOD \$rc\"; exit \$rc"
  for Z in 4 5 6; do
    $R "cd /mnt/ssd/zakwas/wyniki/E06/z$Z && tar cf - sumy-danych-u0w.txt U0w.dane.jsonl" | $M "mkdir -p ~/zakwas/dane/e06/z$Z && cd ~/zakwas/dane/e06/z$Z && tar xf - && shasum -a 256 -c sumy-danych-u0w.txt > /dev/null && echo 'sumy z$Z zgodne'"
  done
  exit 0
fi

P=${2:?powtórzenie}
if [ "$P" = w ]; then K=w; else K="r$P"; fi
$M "cd ~/zakwas/dane/e06/z$S/$K && tar cf - sumy.txt \$(cut -c67- sumy.txt)" | $R "mkdir -p /mnt/ssd/zakwas/wyniki/E06/z$S/$K && cd /mnt/ssd/zakwas/wyniki/E06/z$S/$K && tar xf - && sha256sum -c sumy.txt > /dev/null && echo 'sumy zgodne'"
$R "cd /mnt/ssd/zakwas && mkdir -p wyniki/E06/log && sh kod/e06-r620.sh $S $P > wyniki/E06/log/ocena-z$S-$K.log 2>&1; rc=\$?; grep -a 'dobrze\|stop\|niezgodny\|Traceback\|Error\|BLAD' wyniki/E06/log/ocena-z$S-$K.log | cut -c1-250 | tail -12; echo \"KOD \$rc\"; exit \$rc"
