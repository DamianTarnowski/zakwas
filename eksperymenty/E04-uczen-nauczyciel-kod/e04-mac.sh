#!/bin/sh
# E04 na Macu mini. Uruchamiać przez bez-gemmy.sh. Parametry przebiegu są w kod/e04.env.
#
#   kod/e04-mac.sh proby          próby obu nauczycieli (M0 i G1) na pulach B wszystkich ziaren
#   kod/e04-mac.sh ucz <ziarno>   treningi U0 i U1 oraz ich odpowiedzi na teście
#
# G1 ziarna S to adapter ucznia SW z E03 (adaptery/e03-z<S>/SW): uczeń M0 na puli A z danymi od M0.
# Test jest zamrożonym testem E03 (dane/e03). Mac nie ma rozwiązań ani ukrytych testów: próby ocenia
# sędzia na R620, a dane U0 i U1 (dane/e04/z<ziarno>/{U0,U1}.dane.jsonl, sumy-danych.txt) składa R620
# i przenosi je laptop; etap „ucz” bez nich nie ruszy. Każdy etap pomija pracę, której wynik już istnieje.
#
# Oznaczenia: U0 uczeń na sprawdzonych próbach M0 (stały nauczyciel), U1 uczeń na sprawdzonych próbach
# G1 (ulepszony nauczyciel). Obaj startują od M0, mają tę samą pulę B, te same kroki, wsad i ziarno.

set -eu
cd "$HOME/zakwas"
. kod/e04.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
T=dane/e03
D=dane/e04

(cd "$T" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $T nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
cmp -s kod/e04.env "$D/e04.env" || { echo "kod/e04.env różni się od tego, z którym powstały pule B — stop"; exit 1; }

# odp <zadania> <out> <adapter albo -> <proby> <temp> <ziarno>
odp() {
  if [ -s "$2" ]; then echo "jest: $2"; return 0; fi
  if [ "$3" = "-" ]; then AD=""; else AD="--adapter $3"; fi
  $PY kod/model.py odpowiadaj --polecenie kod --max-tokenow "$MAX_TOKENOW" --model "$MODEL" $AD \
    --zadania "$1" --out "$2" --proby "$4" --temp "$5" --ziarno "$6"
}

# test_modelu <katalog wyników> <adapter>   (zachłannie, szablony znane i nowe)
test_modelu() {
  mkdir -p "$1"
  odp "$T/test-znane.zadania.jsonl" "$1/test-znane.jsonl" "$2" 1 0.0 0
  odp "$T/test-nowe.zadania.jsonl" "$1/test-nowe.jsonl" "$2" 1 0.0 0
}

# trenuj <dane> <adapter> <ziarno> <plik na pomiar>   (przed treningiem kontrola przecieku)
trenuj() {
  if [ -f "$2/gotowe" ]; then echo "jest: $2"; return 0; fi
  $PY kod/dane_kod.py kontrola --dane "$1" --test-skroty "$T/test.skroty.txt" --test-szablony "$T/test.szablony-nowe.txt"
  $PY kod/model.py trenuj --polecenie kod --punkty-kontrolne --model "$MODEL" --dane "$1" --adapter "$2" \
    --kroki "$KROKI" --wsad "$WSAD" --lr "$LR" --ziarno "$3"
  cp "$2/stat.json" "$4"
  touch "$2/gotowe"
}

case "${1:-}" in
proby)
  echo "=== próby nauczycieli na pulach B, start $(date '+%F %T')"
  for S in $ZIARNA; do
    G="adaptery/e03-z$S/SW"
    [ -f "$G/gotowe" ] || { echo "brak gotowego adaptera G1 ($G) — stop"; exit 1; }
    # G1 musi być uczniem SW z E03 tego ziarna, trenowanym tak samo jak U0 i U1.
    $PY - "$G/stat.json" "$MODEL" "$KROKI" "$WSAD" "$LR" "$S" <<'PY' || { echo "adapter G1 ($G) ma inne parametry treningu niż e04.env — stop"; exit 1; }
import json, sys
t = json.load(open(sys.argv[1]))
model, kroki, wsad, lr, ziarno = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])
ma = (t["model"], t["kroki"], t["wsad"], t["lr"], t["ziarno"], t["polecenie"])
sys.exit(0 if ma == (model, kroki, wsad, lr, ziarno, "kod") else f"stat.json: {ma}")
PY
    mkdir -p "$D/z$S"
    # Suma adaptera powstaje raz, przed próbami; przy wznowieniu adapter musi być ten sam.
    if [ -f "$D/z$S/G1.adapter.sha256" ]; then
      shasum -a 256 -c "$D/z$S/G1.adapter.sha256" > /dev/null || { echo "adapter G1 ($G) zmienił się od pierwszego uruchomienia — stop"; exit 1; }
    else
      shasum -a 256 "$G/adapters.safetensors" "$G/adapter_config.json" "$G/stat.json" > "$D/z$S/G1.adapter.sha256"
    fi
    # Obaj nauczyciele: ta sama pula, ta sama liczba prób, ta sama temperatura i to samo ziarno losowania.
    odp "$D/z$S-pulaB.zadania.jsonl" "$D/z$S/pulaB-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}2"
    odp "$D/z$S-pulaB.zadania.jsonl" "$D/z$S/pulaB-G1.proby.jsonl" "$G" "$PROBY" "$TEMP" "${S}2"
    (cd "$D/z$S" && shasum -a 256 pulaB-M0.proby.jsonl pulaB-G1.proby.jsonl G1.adapter.sha256 > sumy-prob.txt)
  done
  echo "=== próby nauczycieli na pulach B, koniec $(date '+%F %T')"
  ;;
ucz)
  S=${2:-}
  case "$S" in ''|*[!0-9]*) echo "użycie: e04-mac.sh ucz <ziarno>"; exit 2 ;; esac
  W="$D/z$S"; A="adaptery/e04-z$S"
  (cd "$W" && shasum -a 256 -c sumy-danych.txt > /dev/null) || { echo "brak danych U0 i U1 z R620 dla ziarna $S albo sumy się nie zgadzają — stop"; exit 1; }
  for U in U0 U1; do
    $PY -c "import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))['trenuj_SW'] else 1)" "$W/$U.decyzja.json" \
      || { echo "$U ma mniej niż $MIN_PRZYKLADOW przykładów — według karty ziarna nie trenujemy"; exit 1; }
  done
  mkdir -p "$A"
  echo "=== ziarno $S, start $(date '+%F %T')"
  for U in U0 U1; do
    trenuj "$W/$U.dane.jsonl" "$A/$U" "$S" "$W/$U.trening.stat.json"
  done
  for U in U0 U1; do
    test_modelu "$W/$U" "$A/$U"
  done
  (cd "$W" && shasum -a 256 U0/test-znane.jsonl U0/test-nowe.jsonl U1/test-znane.jsonl U1/test-nowe.jsonl \
    U0.trening.stat.json U1.trening.stat.json > sumy-wynikow.txt)
  echo "=== ziarno $S, koniec $(date '+%F %T')"
  ;;
*)
  echo "użycie: e04-mac.sh proby | ucz <ziarno>"; exit 2 ;;
esac
