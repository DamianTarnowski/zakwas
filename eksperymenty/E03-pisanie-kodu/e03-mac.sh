#!/bin/sh
# E03 na Macu mini. Uruchamiać przez bez-gemmy.sh. Parametry przebiegu są w kod/e03.env.
#
#   kod/e03-mac.sh dym            próba dymna na zestawie dym (tor, tempo, długości)
#   kod/e03-mac.sh proby          M0 na teście (zachłannie) i próby M0 na pulach wszystkich ziaren
#   kod/e03-mac.sh ucz <ziarno>   treningi SW, BW i UG oraz odpowiedzi uczniów na teście
#   kod/e03-mac.sh ucz <ziarno> tylko-UG   sam UG (po regule stopu z karty: kontrola środowiska w dalszych ziarnach)
#
# Mac nie ma rozwiązań testu ani ukrytych testów: odpowiedzi ocenia sędzia na R620. Dane SW i BW
# (dane/e03/z<ziarno>/{SW,BW}.dane.jsonl, decyzja.json, sumy-danych.txt) składa R620 z prób M0
# i przenosi je laptop; etap „ucz” bez nich nie ruszy. Każdy etap pomija pracę, której wynik już
# istnieje, więc przerwany przebieg można wznowić.
#
# Oznaczenia: SW uczeń na własnych próbach M0, które przeszły ukryte testy; BW uczeń na własnych
# próbach M0 bez sprawdzania (tyle samo przykładów); UG uczeń na rozwiązaniach wzorcowych (górna
# granica). Wszyscy startują od M0 i mają tyle samo kroków.

set -eu
cd "$HOME/zakwas"
. kod/e03.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
D=dane/e03

(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
cmp -s kod/e03.env "$D/e03.env" || { echo "kod/e03.env różni się od tego, z którym powstały zadania — stop"; exit 1; }
# Reguła z karty (Budżet): krótszy trening włącza plik-znacznik założony przed etapem „ucz”, nie zmiana e03.env.
if [ -f "$D/krotszy-trening" ]; then KROKI=$KROKI_AWARYJNE; echo "krótszy trening: $KROKI kroków"; fi
# Tempo uczenia z kalibracji E03a (eksperymenty/E03a-tempo-uczenia): plik założony przed pierwszym treningiem.
# e03.env zostaje bez zmian, bo jest objęty sumami kontrolnymi zamrożonych zadań.
if [ -f "$D/tempo-uczenia" ]; then LR=$(cat "$D/tempo-uczenia"); echo "tempo uczenia z kalibracji E03a: $LR"; fi

# odp <zadania> <out> <adapter albo -> <proby> <temp> <ziarno>
odp() {
  if [ -s "$2" ]; then echo "jest: $2"; return 0; fi
  if [ "$3" = "-" ]; then AD=""; else AD="--adapter $3"; fi
  $PY kod/model.py odpowiadaj --polecenie kod --max-tokenow "$MAX_TOKENOW" --model "$MODEL" $AD \
    --zadania "$1" --out "$2" --proby "$4" --temp "$5" --ziarno "$6"
}

# test_modelu <katalog wyników> <adapter albo ->   (zachłannie, szablony znane i nowe)
test_modelu() {
  mkdir -p "$1"
  odp "$D/test-znane.zadania.jsonl" "$1/test-znane.jsonl" "$2" 1 0.0 0
  odp "$D/test-nowe.zadania.jsonl" "$1/test-nowe.jsonl" "$2" 1 0.0 0
}

# trenuj <dane> <adapter> <ziarno> <kroki> <plik na pomiar>   (przed treningiem kontrola przecieku)
trenuj() {
  if [ -f "$2/gotowe" ]; then echo "jest: $2"; return 0; fi
  $PY kod/dane_kod.py kontrola --dane "$1" --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt"
  $PY kod/model.py trenuj --polecenie kod --punkty-kontrolne --model "$MODEL" --dane "$1" --adapter "$2" \
    --kroki "$4" --wsad "$WSAD" --lr "$LR" --ziarno "$3"
  cp "$2/stat.json" "$5"
  touch "$2/gotowe"
}

case "${1:-}" in
dym)
  W="$D/dym"; A="adaptery/e03-dym"
  mkdir -p "$W"
  echo "=== próba dymna, start $(date '+%F %T')"
  for S in $ZIARNA; do
    $PY kod/model.py dlugosci --model "$MODEL" --dane "$D/z$S-UG.dane.jsonl" --polecenie kod --max-tokenow "$MAX_TOKENOW"
  done
  odp "$D/dym.zadania.jsonl" "$W/M0.odp.jsonl" - 1 0.0 0
  odp "$D/dym.zadania.jsonl" "$W/M0.proby.jsonl" - 2 "$TEMP" 1
  trenuj "$D/dym-UG.dane.jsonl" "$A" 0 10 "$W/UG.trening.stat.json"
  odp "$D/dym.zadania.jsonl" "$W/UG.odp.jsonl" "$A" 1 0.0 0
  echo "=== próba dymna, koniec $(date '+%F %T')"
  ;;
proby)
  echo "=== M0 na teście i próby na pulach, start $(date '+%F %T')"
  test_modelu "$D/m0" -
  for S in $ZIARNA; do
    mkdir -p "$D/z$S"
    odp "$D/z$S-pula.zadania.jsonl" "$D/z$S/pula-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}1"
  done
  echo "=== M0 na teście i próby na pulach, koniec $(date '+%F %T')"
  ;;
ucz)
  S=${2:-}
  case "$S" in ''|*[!0-9]*) echo "użycie: e03-mac.sh ucz <ziarno>"; exit 2 ;; esac
  TYLKO=${3:-}
  case "$TYLKO" in ''|tylko-UG) ;; *) echo "użycie: e03-mac.sh ucz <ziarno> [tylko-UG]"; exit 2 ;; esac
  W="$D/z$S"; A="adaptery/e03-z$S"
  (cd "$W" && shasum -a 256 -c sumy-danych.txt > /dev/null) || { echo "brak danych SW i BW z R620 dla ziarna $S albo sumy się nie zgadzają — stop"; exit 1; }
  czy() { $PY -c "import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))[sys.argv[2]] else 1)" "$W/decyzja.json" "$1"; }
  mkdir -p "$A"
  echo "=== ziarno $S $TYLKO, start $(date '+%F %T')"
  # Uczniowie: ten sam model wyjściowy, te same kroki, wsad i ziarno; różni ich tylko źródło danych.
  WARIANTY=""
  if [ -z "$TYLKO" ] && czy trenuj_SW; then
    trenuj "$W/SW.dane.jsonl" "$A/SW" "$S" "$KROKI" "$W/SW.trening.stat.json"
    trenuj "$W/BW.dane.jsonl" "$A/BW" "$S" "$KROKI" "$W/BW.trening.stat.json"
    WARIANTY="SW BW"
  fi
  trenuj "$D/z$S-UG.dane.jsonl" "$A/UG" "$S" "$KROKI" "$W/UG.trening.stat.json"
  for U in $WARIANTY UG; do
    test_modelu "$W/$U" "$A/$U"
  done
  echo "=== ziarno $S, koniec $(date '+%F %T')"
  ;;
*)
  echo "użycie: e03-mac.sh dym | proby | ucz <ziarno> [tylko-UG]"; exit 2 ;;
esac
