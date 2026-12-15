#!/bin/sh
# E02 na Macu mini. Uruchamiać przez bez-gemmy.sh. Parametry przebiegu są w kod/e02.env.
#
#   kod/e02-mac.sh dym        próba dymna na zestawie dym (tor, tempo, długości)
#   kod/e02-mac.sh m0         model wyjściowy na teście: w trybie „kroki” (m0) i „rozumowanie” (m0r)
#   kod/e02-mac.sh <ziarno>   jedno ziarno: próby M0 na puli, dane, treningi UG, SW, SK i ich oceny
#
# Każdy etap pomija pracę, której wynik już istnieje, więc przerwany przebieg można wznowić.
# Oznaczenia: UG uczeń na śladach wzorcowych z kompilatora (górna granica); SW uczeń na własnych próbach
# M0 z poprawnym wynikiem; SK uczeń na własnych próbach M0 z poprawnym wynikiem i poprawnym śladem.
# Wszyscy startują od M0. Test na Macu nie ma wzorców ani śladów: odpowiedzi ocenia sędzia na R620.

set -eu
cd "$HOME/zakwas"
. kod/e02.env
export HF_HOME="$HOME/zakwas/hf" HF_HUB_OFFLINE=1
PY=venv/bin/python
D=dane/e02

(cd "$D" && shasum -a 256 -c sumy-mac.txt > /dev/null) || { echo "pliki w $D nie zgadzają się z sumy-mac.txt — stop"; exit 1; }
cmp -s kod/e02.env "$D/e02.env" || { echo "kod/e02.env różni się od tego, z którym powstały zadania — stop"; exit 1; }
# Reguła z karty (Budżet): krótszy trening włącza plik-znacznik założony przed ziarnem 1, nie zmiana e02.env.
if [ -f "$D/krotszy-trening" ]; then KROKI=$KROKI_AWARYJNE; echo "krótszy trening: $KROKI kroków"; fi

# odp <zadania> <out> <adapter albo -> <proby> <temp> <ziarno> [<polecenie> <limit>]
odp() {
  if [ -s "$2" ]; then echo "jest: $2"; return 0; fi
  if [ "$3" = "-" ]; then AD=""; else AD="--adapter $3"; fi
  $PY kod/model.py odpowiadaj --polecenie "${7:-kroki}" --max-tokenow "${8:-$MAX_TOKENOW}" --model "$MODEL" $AD \
    --zadania "$1" --out "$2" --proby "$4" --temp "$5" --ziarno "$6"
}

# test_modelu <katalog wyników> <adapter albo -> [<polecenie> <limit>]   (zachłannie, szablony znane i nowe)
test_modelu() {
  mkdir -p "$1"
  odp "$D/test-znane.zadania.jsonl" "$1/test-znane.jsonl" "$2" 1 0.0 0 "${3:-kroki}" "${4:-$MAX_TOKENOW}"
  odp "$D/test-nowe.zadania.jsonl" "$1/test-nowe.jsonl" "$2" 1 0.0 0 "${3:-kroki}" "${4:-$MAX_TOKENOW}"
}

# trenuj <dane> <adapter> <ziarno> <kroki> [<plik na pomiar>]
trenuj() {
  if [ -f "$2/gotowe" ]; then echo "jest: $2"; return 0; fi
  $PY kod/model.py trenuj --polecenie kroki --punkty-kontrolne --model "$MODEL" --dane "$1" --adapter "$2" \
    --kroki "$4" --wsad "$WSAD" --lr "$LR" --ziarno "$3"
  if [ -n "${5:-}" ]; then cp "$2/stat.json" "$5"; fi
  touch "$2/gotowe"
}

# dane_z_prob <pula> <próby> <filtr> <out> <trafienia>   (z kontrolą przecieku; przy naruszeniu skrypt staje)
dane_z_prob() {
  $PY kod/dane.py z-prob --tryb kroki --filtr "$3" --wzorce "$1" --odp "$2" --test-skroty "$D/test.skroty.txt" \
    --test-szablony "$D/test.szablony-nowe.txt" --out "$4" --trafienia "$5" --oczekiwane-proby "$PROBY"
}

dane_z_wzorcow() { # <pula> <out>
  $PY kod/dane.py z-wzorcow --tryb kroki --wzorce "$1" --test-skroty "$D/test.skroty.txt" \
    --test-szablony "$D/test.szablony-nowe.txt" --out "$2"
}

# decyzja <katalog>: które warianty samouczenia trenujemy (reguły z karty), zapis w <katalog>/decyzja.json
decyzja() {
  $PY - "$1" "$MIN_PRZYKLADOW" "$PROG_ROZNICY_SK" <<'PY'
import json, sys
w, minimum, prog = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
wczytaj = lambda p: {d["id"]: d["odpowiedz"] for d in map(json.loads, open(p, encoding="utf-8"))}
sw, sk = wczytaj(f"{w}/SW.dane.jsonl"), wczytaj(f"{w}/SK.dane.jsonl")
rozne = sum(1 for i, o in sw.items() if sk.get(i) != o)
udzial = round(100 * rozne / len(sw), 1) if sw else None
decyzja = {
    "sw_przykladow": len(sw), "sk_przykladow": len(sk), "sw_zmienione_przez_filtr_krokow": rozne,
    "udzial_zmienionych_proc": udzial,
    "trenuj_SW": len(sw) >= minimum,
    "trenuj_SK": len(sw) >= minimum and len(sk) >= minimum and udzial >= prog,
}
json.dump(decyzja, open(f"{w}/decyzja.json", "w", encoding="utf-8"), indent=1)
print("decyzja:", json.dumps(decyzja))
PY
}
# czy <katalog> <klucz>
czy() { $PY -c "import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))[sys.argv[2]] else 1)" "$1/decyzja.json" "$2"; }

case "${1:-}" in
dym)
  W="$D/dym"; A="adaptery/e02-dym"; P="$D/dym.wzorce.jsonl"
  mkdir -p "$W"
  echo "=== próba dymna, start $(date '+%F %T')"
  for S in $ZIARNA; do
    dane_z_wzorcow "$D/z$S-pula.wzorce.jsonl" "$W/dlugosci-z$S.dane.jsonl"
    $PY kod/model.py dlugosci --model "$MODEL" --dane "$W/dlugosci-z$S.dane.jsonl" --polecenie kroki --max-tokenow "$MAX_TOKENOW"
    rm -f "$W/dlugosci-z$S.dane.jsonl"
  done
  odp "$P" "$W/M0.proby.jsonl" - 2 "$TEMP" 1
  $PY kod/dane.py z-prob --tryb kroki --filtr wynik --wzorce "$P" --odp "$W/M0.proby.jsonl" --test-skroty "$D/test.skroty.txt" \
    --test-szablony "$D/test.szablony-nowe.txt" --out "$W/SW.dane.jsonl" --trafienia "$W/SW.trafienia.json" --oczekiwane-proby 2
  $PY kod/dane.py z-prob --tryb kroki --filtr kroki --wzorce "$P" --odp "$W/M0.proby.jsonl" --test-skroty "$D/test.skroty.txt" \
    --test-szablony "$D/test.szablony-nowe.txt" --out "$W/SK.dane.jsonl" --trafienia "$W/SK.trafienia.json" --oczekiwane-proby 2
  dane_z_wzorcow "$P" "$W/UG.dane.jsonl"
  decyzja "$W"
  if czy "$W" trenuj_SW; then echo "dym: SW byłby trenowany"; else echo "dym: SW byłby pominięty"; fi
  trenuj "$W/UG.dane.jsonl" "$A" 0 10 "$W/UG.trening.stat.json"
  odp "$P" "$W/UG.odp.jsonl" "$A" 1 0.0 0
  odp "$P" "$W/M0r.odp.jsonl" - 1 0.0 0 rozumowanie "$MAX_TOKENOW_ROZUMOWANIE"
  echo "=== próba dymna, koniec $(date '+%F %T')"
  exit 0
  ;;
m0)
  echo "=== M0 na teście, start $(date '+%F %T')"
  test_modelu "$D/m0" -
  test_modelu "$D/m0r" - rozumowanie "$MAX_TOKENOW_ROZUMOWANIE"
  echo "=== M0 na teście, koniec $(date '+%F %T')"
  exit 0
  ;;
esac

S=${1:-}
case "$S" in ''|*[!0-9]*) echo "użycie: e02-mac.sh dym | m0 | <ziarno>"; exit 2 ;; esac
W="$D/z$S"
A="adaptery/e02-z$S"
P="$D/z$S-pula.wzorce.jsonl"
[ -s "$P" ] || { echo "brak puli dla ziarna $S"; exit 1; }
mkdir -p "$W" "$A"
echo "=== ziarno $S, start $(date '+%F %T')"

# M0 losuje na puli; z tych samych prób powstają dane SW (filtr: wynik) i SK (filtr: wynik i ślad).
odp "$P" "$W/pula-M0.proby.jsonl" - "$PROBY" "$TEMP" "${S}1"
dane_z_prob "$P" "$W/pula-M0.proby.jsonl" wynik "$W/SW.dane.jsonl" "$W/SW.trafienia.json"
dane_z_prob "$P" "$W/pula-M0.proby.jsonl" kroki "$W/SK.dane.jsonl" "$W/SK.trafienia.json"
dane_z_wzorcow "$P" "$W/UG.dane.jsonl"

# Które warianty samouczenia trenujemy (reguły z karty): za mało przykładów albo dane SK prawie równe SW = pomijamy.
decyzja "$W"

# Uczniowie: ten sam model wyjściowy, te same kroki, wsad i ziarno; różni ich tylko źródło danych.
WARIANTY="UG"
trenuj "$W/UG.dane.jsonl" "$A/UG" "$S" "$KROKI" "$W/UG.trening.stat.json"
if czy "$W" trenuj_SW; then trenuj "$W/SW.dane.jsonl" "$A/SW" "$S" "$KROKI" "$W/SW.trening.stat.json"; WARIANTY="$WARIANTY SW"; fi
if czy "$W" trenuj_SK; then trenuj "$W/SK.dane.jsonl" "$A/SK" "$S" "$KROKI" "$W/SK.trening.stat.json"; WARIANTY="$WARIANTY SK"; fi

for U in $WARIANTY; do
  test_modelu "$W/$U" "$A/$U"
done
echo "=== ziarno $S, koniec $(date '+%F %T')"
