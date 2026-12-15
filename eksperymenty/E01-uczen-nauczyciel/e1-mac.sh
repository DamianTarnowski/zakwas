#!/bin/sh
# E1 na Macu mini. Uruchamiać przez bez-gemmy.sh. Parametry przebiegu są w kod/e1.env.
#
#   kod/e1-mac.sh m0          ocena modelu wyjściowego na teście (raz)
#   kod/e1-mac.sh <ziarno>    pełna ścieżka jednego ziarna: G1, U0, U1, UW i ich oceny na teście
#
# Każdy etap pomija pracę, której wynik już istnieje, więc przerwany przebieg można wznowić.
# Oznaczenia: M0 model wyjściowy; G1 uczeń M0 na puli A (dane od M0); U0 i U1 uczniowie na puli B
# z danymi od M0 i od G1; UW uczeń na odpowiedziach wzorcowych puli B. Wszyscy uczniowie startują od M0.
# Test na Macu nie ma wzorców: odpowiedzi ocenia sędzia na R620.

set -eu
cd "$HOME/zakwas"
. kod/e1.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
D=dane/e1

# Pliki z R620 muszą być dokładnie te, które tam powstały, a parametry te same, z którymi powstały zadania.
# Dzięki temu wyniki w dane/e1 i adaptery zawsze należą do jednego zestawu parametrów.
(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
cmp -s kod/e1.env "$D/e1.env" || { echo "kod/e1.env różni się od tego, z którym powstały zadania — stop"; exit 1; }

# odp <zadania> <out> <adapter albo -> <proby> <temp> <ziarno>
odp() {
  if [ -s "$2" ]; then echo "jest: $2"; return 0; fi
  if [ "$3" = "-" ]; then AD=""; else AD="--adapter $3"; fi
  $PY kod/model.py odpowiadaj --polecenie "$POLECENIE" --max-tokenow "$MAX_TOKENOW" --model "$MODEL" $AD \
    --zadania "$1" --out "$2" --proby "$4" --temp "$5" --ziarno "$6"
}

# test_modelu <katalog wyników> <adapter albo ->   (ocena zachłanna, osobno szablony znane i nowe)
test_modelu() {
  mkdir -p "$1"
  odp "$D/test-znane.zadania.jsonl" "$1/test-znane.jsonl" "$2" 1 0.0 0
  odp "$D/test-nowe.zadania.jsonl" "$1/test-nowe.jsonl" "$2" 1 0.0 0
}

# trenuj <dane> <nazwa ucznia> <ziarno>   (adapter w $A/<nazwa>, pomiar treningu także w $W)
trenuj() {
  if [ -f "$A/$2/gotowe" ]; then echo "jest: $A/$2"; return 0; fi
  $PY kod/model.py trenuj --polecenie "$POLECENIE" --punkty-kontrolne --model "$MODEL" --dane "$1" --adapter "$A/$2" \
    --kroki "$KROKI" --wsad "$WSAD" --lr "$LR" --ziarno "$3"
  cp "$A/$2/stat.json" "$W/$2.trening.stat.json"
  touch "$A/$2/gotowe"
}

# dane_z_prob <pula> <próby> <out> <trafienia>   (z kontrolą przecieku; przy naruszeniu skrypt staje)
dane_z_prob() {
  $PY kod/dane.py z-prob --tryb "$POLECENIE" --wzorce "$1" --odp "$2" --test-skroty "$D/test.skroty.txt" \
    --test-szablony "$D/test.szablony-nowe.txt" --out "$3" --trafienia "$4" --oczekiwane-proby "$PROBY"
}

if [ "${1:-}" = "m0" ]; then
  echo "=== M0 na teście, start $(date '+%F %T')"
  test_modelu "$D/m0" -
  echo "=== M0 na teście, koniec $(date '+%F %T')"
  exit 0
fi

S=${1:-}
case "$S" in ''|*[!0-9]*) echo "użycie: e1-mac.sh m0 | <ziarno>"; exit 2 ;; esac
W="$D/z$S"
A="adaptery/e1-z$S"
PA="$D/z$S-pulaA.wzorce.jsonl"
PB="$D/z$S-pulaB.wzorce.jsonl"
[ -s "$PA" ] && [ -s "$PB" ] || { echo "brak pul dla ziarna $S"; exit 1; }
mkdir -p "$W" "$A"
echo "=== ziarno $S, start $(date '+%F %T')"

# Runda 1: M0 losuje na puli A, G1 uczy się na tym, co M0 rozwiązał.
odp "$PA" "$W/A-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}1"
dane_z_prob "$PA" "$W/A-M0.proby.jsonl" "$W/A-M0.dane.jsonl" "$W/A-M0.trafienia.json"
trenuj "$W/A-M0.dane.jsonl" G1 "$S"

# Runda 2: na świeżej puli B losują obaj nauczyciele, M0 i G1, tyle samo prób.
odp "$PB" "$W/B-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}2"
odp "$PB" "$W/B-G1.proby.jsonl" "$A/G1" "$PROBY" "$TEMP" "${S}3"
dane_z_prob "$PB" "$W/B-M0.proby.jsonl" "$W/B-M0.dane.jsonl" "$W/B-M0.trafienia.json"
dane_z_prob "$PB" "$W/B-G1.proby.jsonl" "$W/B-G1.dane.jsonl" "$W/B-G1.trafienia.json"
$PY kod/dane.py z-wzorcow --tryb "$POLECENIE" --wzorce "$PB" --test-skroty "$D/test.skroty.txt" \
  --test-szablony "$D/test.szablony-nowe.txt" --out "$W/B-wzorce.dane.jsonl"

# Uczniowie: ten sam model wyjściowy, te same kroki, wsad i ziarno; różni ich tylko źródło danych.
trenuj "$W/B-M0.dane.jsonl" U0 "$S"
trenuj "$W/B-G1.dane.jsonl" U1 "$S"
trenuj "$W/B-wzorce.dane.jsonl" UW "$S"

for U in G1 U0 U1 UW; do
  test_modelu "$W/$U" "$A/$U"
done
echo "=== ziarno $S, koniec $(date '+%F %T')"
