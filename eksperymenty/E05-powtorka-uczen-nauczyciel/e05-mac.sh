#!/bin/sh
# E05 na Macu mini. Uruchamiać przez bez-gemmy.sh (i z-ponawianiem.sh). Parametry są w kod/e05.env.
#
#   kod/e05-mac.sh start            M0 i adaptery UG z E03 na nowym teście; próby M0 na pulach A wszystkich ziaren
#   kod/e05-mac.sh g1 <ziarno>      trening G1 (uczeń M0 na puli A), G1 na teście, próby M0 i G1 na puli B
#   kod/e05-mac.sh ucz <ziarno>     treningi U0 i U1 oraz ich odpowiedzi na teście (część 1 karty)
#   kod/e05-mac.sh dodatki <ziarno> treningi D i U1w oraz ich odpowiedzi na teście (część 2 karty)
#
# Mac nie ma rozwiązań ani ukrytych testów: odpowiedzi ocenia sędzia na R620, a pliki danych treningowych
# (dane/e05/z<ziarno>/*.dane.jsonl z sumami) składa R620 i przenosi je laptop; etap bez nich nie ruszy.
# Każdy etap pomija pracę, której wynik już istnieje, więc przerwany przebieg można wznowić.
#
# Oznaczenia (wszyscy uczniowie startują od M0, ten sam wsad i ziarno):
#   G1   uczeń na sprawdzonych próbach M0 z puli A (to samo co SW w E03), nauczyciel następnej rundy
#   U0   uczeń na sprawdzonych próbach M0 z puli B (stały nauczyciel)
#   U1   uczeń na sprawdzonych próbach G1 z puli B (ulepszony nauczyciel)
#   U1w  jak U1, ale tylko zadania, które rozwiązał też M0 (te same zadania co U0, inny autor rozwiązań)
#   D    uczeń na sprawdzonych próbach M0 z pul A i B razem, dwa razy więcej kroków (równy budżet całej linii)
#   UG   adaptery górnej granicy z E03 (rozwiązania wzorcowe pul A z E03), tylko oceniane na nowym teście

set -eu
cd "$HOME/zakwas"
. kod/e05.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
D=dane/e05

(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
cmp -s kod/e05.env "$D/e05.env" || { echo "kod/e05.env różni się od tego, z którym powstały zadania — stop"; exit 1; }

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

# moze <katalog ziarna> <uczeń>   (decyzja z R620: czy danych jest dość, żeby trenować)
moze() {
  $PY -c "import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))['trenuj_SW'] else 1)" "$1/$2.decyzja.json" \
    || { echo "$2 ma mniej niż $MIN_PRZYKLADOW przykładów — według karty tego ziarna nie trenujemy"; exit 1; }
}

ziarno() {
  S=${1:-}
  case "$S" in ''|*[!0-9]*) echo "użycie: e05-mac.sh $ETAP <ziarno>"; exit 2 ;; esac
  W="$D/z$S"; A="adaptery/e05-z$S"
}

ETAP=${1:-}
case "$ETAP" in
start)
  echo "=== start: M0 i UG na teście, próby M0 na pulach A, start $(date '+%F %T')"
  test_modelu "$D/m0" -
  for S in $ZIARNA_UG; do
    G="adaptery/e03-z$S/UG"
    [ -f "$G/gotowe" ] || { echo "brak gotowego adaptera UG z E03 ($G) — stop"; exit 1; }
    # UG z E03 musi mieć ten sam przepis treningu co uczniowie E05.
    $PY - "$G/stat.json" "$MODEL" "$KROKI" "$WSAD" "$LR" "$S" <<'PY' || { echo "adapter UG ($G) ma inne parametry treningu niż e05.env — stop"; exit 1; }
import json, sys
t = json.load(open(sys.argv[1]))
model, kroki, wsad, lr, ziarno = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])
ma = (t["model"], t["kroki"], t["wsad"], t["lr"], t["ziarno"], t["polecenie"])
sys.exit(0 if ma == (model, kroki, wsad, lr, ziarno, "kod") else f"stat.json: {ma}")
PY
    mkdir -p "$D/ug$S"
    [ -f "$D/ug$S/adapter.sha256" ] || shasum -a 256 "$G/adapters.safetensors" "$G/stat.json" > "$D/ug$S/adapter.sha256"
    shasum -a 256 -c "$D/ug$S/adapter.sha256" > /dev/null || { echo "adapter UG ($G) zmienił się od pierwszego uruchomienia — stop"; exit 1; }
    test_modelu "$D/ug$S" "$G"
  done
  for S in $ZIARNA; do
    mkdir -p "$D/z$S"
    odp "$D/z$S-pulaA.zadania.jsonl" "$D/z$S/pulaA-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}1"
  done
  PLIKI="m0/test-znane.jsonl m0/test-nowe.jsonl"
  for S in $ZIARNA_UG; do PLIKI="$PLIKI ug$S/test-znane.jsonl ug$S/test-nowe.jsonl ug$S/adapter.sha256"; done
  for S in $ZIARNA; do PLIKI="$PLIKI z$S/pulaA-M0.proby.jsonl"; done
  (cd "$D" && shasum -a 256 $PLIKI > sumy-start.txt)
  echo "=== start, koniec $(date '+%F %T')"
  ;;
g1)
  ziarno "${2:-}"
  (cd "$W" && shasum -a 256 -c sumy-danych-g1.txt > /dev/null) || { echo "brak danych G1 z R620 dla ziarna $S albo sumy się nie zgadzają — stop"; exit 1; }
  moze "$W" G1
  mkdir -p "$A"
  echo "=== g1, ziarno $S, start $(date '+%F %T')"
  trenuj "$W/G1.dane.jsonl" "$A/G1" "$S" "$KROKI" "$W/G1.trening.stat.json"
  test_modelu "$W/G1" "$A/G1"
  # Obaj nauczyciele: ta sama pula B, ta sama liczba prób, ta sama temperatura i to samo ziarno losowania.
  odp "$D/z$S-pulaB.zadania.jsonl" "$W/pulaB-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}2"
  odp "$D/z$S-pulaB.zadania.jsonl" "$W/pulaB-G1.proby.jsonl" "$A/G1" "$PROBY" "$TEMP" "${S}2"
  (cd "$W" && shasum -a 256 G1/test-znane.jsonl G1/test-nowe.jsonl G1.trening.stat.json pulaB-M0.proby.jsonl pulaB-G1.proby.jsonl > sumy-g1.txt)
  echo "=== g1, ziarno $S, koniec $(date '+%F %T')"
  ;;
ucz)
  ziarno "${2:-}"
  (cd "$W" && shasum -a 256 -c sumy-danych.txt > /dev/null) || { echo "brak danych uczniów z R620 dla ziarna $S albo sumy się nie zgadzają — stop"; exit 1; }
  moze "$W" U0; moze "$W" U1
  echo "=== ucz, ziarno $S, start $(date '+%F %T')"
  for U in U0 U1; do
    trenuj "$W/$U.dane.jsonl" "$A/$U" "$S" "$KROKI" "$W/$U.trening.stat.json"
  done
  for U in U0 U1; do
    test_modelu "$W/$U" "$A/$U"
  done
  (cd "$W" && shasum -a 256 U0/test-znane.jsonl U0/test-nowe.jsonl U1/test-znane.jsonl U1/test-nowe.jsonl \
    U0.trening.stat.json U1.trening.stat.json > sumy-ucz.txt)
  echo "=== ucz, ziarno $S, koniec $(date '+%F %T')"
  ;;
dodatki)
  ziarno "${2:-}"
  (cd "$W" && shasum -a 256 -c sumy-danych.txt > /dev/null) || { echo "brak danych uczniów z R620 dla ziarna $S albo sumy się nie zgadzają — stop"; exit 1; }
  moze "$W" U1w
  echo "=== dodatki, ziarno $S, start $(date '+%F %T')"
  trenuj "$W/D.dane.jsonl" "$A/D" "$S" "$KROKI_D" "$W/D.trening.stat.json"
  test_modelu "$W/D" "$A/D"
  trenuj "$W/U1w.dane.jsonl" "$A/U1w" "$S" "$KROKI" "$W/U1w.trening.stat.json"
  test_modelu "$W/U1w" "$A/U1w"
  (cd "$W" && shasum -a 256 D/test-znane.jsonl D/test-nowe.jsonl U1w/test-znane.jsonl U1w/test-nowe.jsonl \
    D.trening.stat.json U1w.trening.stat.json > sumy-dodatki.txt)
  echo "=== dodatki, ziarno $S, koniec $(date '+%F %T')"
  ;;
*)
  echo "użycie: e05-mac.sh start | g1 <ziarno> | ucz <ziarno> | dodatki <ziarno>"; exit 2 ;;
esac
