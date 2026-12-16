#!/bin/sh
# E03a na Macu mini: trzy treningi na rozwiązaniach wzorcowych zestawu kalibracyjnego, różne tempo
# uczenia, ocena na zestawie dymnym E03. Uruchamiać przez bez-gemmy.sh:
#
#   nohup kod/bez-gemmy.sh kod/e03a-mac.sh > log/e03a.log 2>&1 &
#
# Odpowiedzi (dane/e03a/lr<tempo>/dym.jsonl) ocenia sędzia na R620.

set -eu
cd "$HOME/zakwas"
. kod/e03.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
E=dane/e03
D=dane/e03a
(cd "$E" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $E nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }

echo "=== E03a, start $(date '+%F %T')"
for TEMPO in 1e-4 3e-5 1e-5; do
  A="adaptery/e03a-lr$TEMPO"; W="$D/lr$TEMPO"
  mkdir -p "$W"
  if [ ! -f "$A/gotowe" ]; then
    $PY kod/dane_kod.py kontrola --dane "$D/kal-UG.dane.jsonl" --test-skroty "$E/test.skroty.txt" --test-szablony "$E/test.szablony-nowe.txt"
    $PY kod/model.py trenuj --polecenie kod --punkty-kontrolne --model "$MODEL" --dane "$D/kal-UG.dane.jsonl" --adapter "$A" \
      --kroki "$KROKI" --wsad "$WSAD" --lr "$TEMPO" --ziarno 0
    cp "$A/stat.json" "$W/trening.stat.json"
    touch "$A/gotowe"
  fi
  if [ ! -s "$W/dym.jsonl" ]; then
    $PY kod/model.py odpowiadaj --polecenie kod --max-tokenow "$MAX_TOKENOW" --model "$MODEL" --adapter "$A" \
      --zadania "$E/dym.zadania.jsonl" --out "$W/dym.jsonl" --proby 1 --temp 0.0 --ziarno 0
  fi
done
echo "=== E03a, koniec $(date '+%F %T')"
