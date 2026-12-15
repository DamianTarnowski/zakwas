#!/bin/sh
# E00c na Macu mini: jeden trening na danych z E00b z zapisem punktów pośrednich i ocena wybranych punktów.
# Uruchamiać przez bez-gemmy.sh. Kroki z gotowym wynikiem są pomijane, więc przebieg można wznowić.

set -eu
cd "$HOME/zakwas"
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
M=mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit
DANE=dane/e00b/Qwen2.5-Coder-1.5B-Instruct-4bit/pula-M0.dane.jsonl
ZNANE=dane/kal2-ocena.dla-maca.jsonl
KROKI=200
PUNKTY="25 50 100 200"
K=dane/e00c
A=adaptery/e00c-G1
mkdir -p "$K"
echo "=== E00c start $(date '+%F %T')"

if [ ! -f "$A/gotowe" ]; then
  $PY kod/model.py trenuj --polecenie rozumowanie --punkty-kontrolne --model "$M" --dane "$DANE" --adapter "$A" \
    --kroki "$KROKI" --wsad 8 --lr 1e-4 --ziarno 0 --zapisuj-co 25
  cp "$A/stat.json" "$K/trening.stat.json"
  touch "$A/gotowe"
fi

for P in $PUNKTY; do
  if [ -s "$K/k$P-znane.jsonl" ]; then echo "jest: $K/k$P-znane.jsonl"; continue; fi
  # Punkt pośredni jako osobny katalog adaptera (mlx-lm wczytuje adapters.safetensors i adapter_config.json).
  mkdir -p "$A-k$P"
  cp "$A/adapter_config.json" "$A-k$P/"
  cp "$A/$(printf '%07d' "$P")_adapters.safetensors" "$A-k$P/adapters.safetensors"
  $PY kod/model.py odpowiadaj --polecenie rozumowanie --model "$M" --adapter "$A-k$P" --zadania "$ZNANE" --out "$K/k$P-znane.jsonl"
done
echo "=== E00c koniec $(date '+%F %T')"
