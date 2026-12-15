#!/bin/sh
# E00 na Macu mini. Dla każdego kandydata: ocena wyjściowa (zachłannie), 4 losowane próby,
# trening próbny na wzorcach, ocena po treningu. Uruchamiać przez bez-gemmy.sh.
#
#   KROKI=300 OCENA=dane/kal-ocena.zadania.jsonl TRENING=dane/kal-trening.dane.jsonl WYNIKI=dane/e00 \
#     ./kod/e00-mac.sh <model> [<model> ...]

cd "$HOME/zakwas" || exit 1
export HF_HOME="$HOME/zakwas/hf"
export HF_HUB_OFFLINE=1
PY=venv/bin/python
KROKI=${KROKI:-300}
OCENA=${OCENA:-dane/kal-ocena.zadania.jsonl}
TRENING=${TRENING:-dane/kal-trening.dane.jsonl}
WYNIKI=${WYNIKI:-dane/e00}

for M in "$@"; do
  S=$(basename "$M")
  K="$WYNIKI/$S"
  A="adaptery/$(basename "$WYNIKI")-$S-wzorce"
  mkdir -p "$K"
  echo "=== $M $(date '+%F %T')"
  (
    set -e
    $PY kod/model.py odpowiadaj --model "$M" --zadania "$OCENA" --out "$K/wyjsciowy.jsonl"
    $PY kod/model.py odpowiadaj --model "$M" --zadania "$OCENA" --out "$K/wyjsciowy-4proby.jsonl" --proby 4 --temp 0.8 --ziarno 1
    $PY kod/model.py trenuj --model "$M" --dane "$TRENING" --adapter "$A" --kroki "$KROKI" --wsad 8
    $PY kod/model.py odpowiadaj --model "$M" --adapter "$A" --zadania "$OCENA" --out "$K/po-wzorcach.jsonl"
  ) || echo "=== NIEUDANE: $M"
done
echo "=== koniec $(date '+%F %T')"
