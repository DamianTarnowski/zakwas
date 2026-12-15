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
  # Uwaga: w pierwszym przebiegu (15.12.2026) kroki były w podpowłoce z „set -e” po lewej stronie „||”,
  # gdzie „set -e” nie działa, więc błąd jednego kroku nie przerywał następnych. Teraz każdy krok
  # jest sprawdzany osobno i pomijany, gdy jego wynik już istnieje (KROK=nazwa ogranicza do jednego).
  krok() { # <nazwa> <plik wyniku> <polecenie...>
    nazwa=$1; wynik=$2; shift 2
    if [ -n "$KROK" ] && [ "$KROK" != "$nazwa" ]; then return 0; fi
    if [ -s "$wynik" ] && [ -z "$KROK" ]; then echo "jest: $wynik"; return 0; fi
    "$@" || { echo "=== NIEUDANE: $M krok $nazwa"; return 1; }
  }
  krok wyjsciowy "$K/wyjsciowy.jsonl" $PY kod/model.py odpowiadaj --model "$M" --zadania "$OCENA" --out "$K/wyjsciowy.jsonl" &&
  krok proby "$K/wyjsciowy-4proby.jsonl" $PY kod/model.py odpowiadaj --model "$M" --zadania "$OCENA" --out "$K/wyjsciowy-4proby.jsonl" --proby 4 --temp 0.8 --ziarno 1 &&
  krok trening "$A/adapters.safetensors" $PY kod/model.py trenuj --model "$M" --dane "$TRENING" --adapter "$A" --kroki "$KROKI" --wsad 8 &&
  krok po "$K/po-wzorcach.jsonl" $PY kod/model.py odpowiadaj --model "$M" --adapter "$A" --zadania "$OCENA" --out "$K/po-wzorcach.jsonl" &&
  krok po-proby "$K/po-wzorcach-4proby.jsonl" $PY kod/model.py odpowiadaj --model "$M" --adapter "$A" --zadania "$OCENA" --out "$K/po-wzorcach-4proby.jsonl" --proby 4 --temp 0.8 --ziarno 2
done
echo "=== koniec $(date '+%F %T')"
