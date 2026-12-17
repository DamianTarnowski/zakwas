#!/bin/sh
# E10 na Macu mini: M0, 4 próby na zadanie w wariantach N, B, K. Uruchamiać przez z-ponawianiem.sh (zdejmuje i przywraca gemmę).
set -eu
cd "$HOME/zakwas"
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
D=dane/e10
(cd "$D" && shasum -a 256 -c sumy.txt)
for r in N B K; do
  [ -s "$D/$r.odp.jsonl" ] && continue
  venv/bin/python kod/model.py odpowiadaj --polecenie kod --max-tokenow 320 --model mlx-community/Qwen2.5-Coder-1.5B-Instruct-4bit \
    --zadania "$D/$r.jsonl" --out "$D/$r.odp.jsonl" --proby 4 --temp 0.8 --ziarno 10
done
