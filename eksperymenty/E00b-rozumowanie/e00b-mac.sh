#!/bin/sh
# E00b na Macu mini (tryb z rozumowaniem). Uruchamiać przez bez-gemmy.sh.
#
#   kod/e00b-mac.sh a <model> [<model> ...]   etap A: ocena wyjściowa kandydatów
#   kod/e00b-mac.sh b <model>                 etap B: runda samouczenia
#   kod/e00b-mac.sh uw <model>                grupa kontrolna: trening na odpowiedziach wzorcowych
#
# ZNANE_PROBY wskazuje zadania do losowanych prób (domyślnie te same co ZNANE; mniejszy plik skraca przebieg).
#
# Każdy krok pomija pracę, której wynik już istnieje, więc przerwany przebieg można wznowić.

cd "$HOME/zakwas" || exit 1
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
KROKI=${KROKI:-300}
PROBY=4
TEMP=0.8
# Zmienne E, ZNANE, NOWE i PULA można podmienić tylko na potrzeby próby dymnej (mały wycinek plików).
E=${E:-e00b}
ZNANE=${ZNANE:-dane/kal2-ocena.dla-maca.jsonl}
NOWE=${NOWE:-dane/kal2-nowe.dla-maca.jsonl}
PULA=${PULA:-dane/kal2-trening.wzorce.jsonl}
ZNANE_PROBY=${ZNANE_PROBY:-$ZNANE}
set -e

# odp <model> <adapter albo -> <zadania> <out> <proby> <temp> <ziarno>
odp() {
  if [ -s "$4" ]; then echo "jest: $4"; return 0; fi
  if [ "$2" = "-" ]; then AD=""; else AD="--adapter $2"; fi
  $PY kod/model.py odpowiadaj --polecenie rozumowanie --model "$1" $AD --zadania "$3" --out "$4" --proby "$5" --temp "$6" --ziarno "$7"
}

# ocena <model> <adapter albo -> <katalog i przedrostek>
ocena() {
  odp "$1" "$2" "$ZNANE" "$3-znane.jsonl" 1 0.0 0
  odp "$1" "$2" "$NOWE" "$3-nowe.jsonl" 1 0.0 0
  odp "$1" "$2" "$ZNANE_PROBY" "$3-znane-proby.jsonl" "$PROBY" "$TEMP" 1
}

# trenuj <model> <dane> <adapter>
trenuj() {
  if [ -f "$3/gotowe" ]; then echo "jest: $3"; return 0; fi
  $PY kod/model.py trenuj --polecenie rozumowanie --punkty-kontrolne --model "$1" --dane "$2" --adapter "$3" --kroki "$KROKI" --wsad 8
  touch "$3/gotowe"
}

ETAP=$1; shift
case "$ETAP" in
a)
  for M in "$@"; do
    K="dane/$E/$(basename "$M")"; mkdir -p "$K"
    echo "=== etap A: $M $(date '+%F %T')"
    ocena "$M" - "$K/wyjsciowy"
  done
  ;;
b)
  M=$1
  S=$(basename "$M"); K="dane/$E/$S"; A="adaptery/$E-$S"
  mkdir -p "$K"
  echo "=== etap B: $M $(date '+%F %T')"
  odp "$M" - "$PULA" "$K/pula-M0.proby.jsonl" "$PROBY" "$TEMP" 11
  $PY kod/dane.py z-prob --tryb rozumowanie --wzorce "$PULA" --odp "$K/pula-M0.proby.jsonl" \
    --test-skroty dane/kal2-test.skroty.txt --test-szablony dane/kal2-test.szablony-nowe.txt \
    --out "$K/pula-M0.dane.jsonl" --trafienia "$K/pula-M0.trafienia.json"
  trenuj "$M" "$K/pula-M0.dane.jsonl" "$A-G1"
  ocena "$M" "$A-G1" "$K/G1"
  ;;
uw)
  M=$1
  S=$(basename "$M"); K="dane/$E/$S"; A="adaptery/$E-$S"
  mkdir -p "$K"
  echo "=== grupa kontrolna na wzorcach: $M $(date '+%F %T')"
  $PY kod/dane.py z-wzorcow --tryb rozumowanie --wzorce "$PULA" \
    --test-skroty dane/kal2-test.skroty.txt --test-szablony dane/kal2-test.szablony-nowe.txt \
    --out "$K/pula-wzorce.dane.jsonl"
  trenuj "$M" "$K/pula-wzorce.dane.jsonl" "$A-UW"
  odp "$M" "$A-UW" "$ZNANE" "$K/UW-znane.jsonl" 1 0.0 0
  odp "$M" "$A-UW" "$NOWE" "$K/UW-nowe.jsonl" 1 0.0 0
  ;;
*)
  echo "użycie: e00b-mac.sh a <model>... | b <model> | uw <model>"; exit 2
  ;;
esac
echo "=== koniec etapu $ETAP $(date '+%F %T')"
