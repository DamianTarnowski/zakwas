#!/bin/sh
# E02: przygotowanie zadań na R620 (generator + wzorce i ślady z kompilatora). Uruchamiać raz.
#
#   cd /mnt/ssd/zakwas && sh kod/e02-przygotuj-r620.sh
#
# Powstaje dane/e02/:
#   test-znane.wzorce.jsonl, test-nowe.wzorce.jsonl   wzorce i ślady testu, NIE opuszczają R620
#   test-znane.zadania.jsonl, test-nowe.zadania.jsonl te same zadania bez wzorca i śladu, dla Maca
#   test.skroty.txt, test.szablony-nowe.txt           listy do kontroli przecieku, dla Maca
#   z<ziarno>-pula.wzorce.jsonl                       pule treningowe ze wzorcami i śladami, dla Maca
#   dym.wzorce.jsonl                                  mały zestaw do próby dymnej, dla Maca
#   sumy.txt, sumy-mac.txt                            SHA-256 wszystkich plików i plików dla Maca
#
# Tylko rodzina z e02.env (pętle); liczby zadań na poziom też stamtąd.

set -eu
cd /mnt/ssd/zakwas
. kod/e02.env
if [ -e dane/e02 ]; then echo "dane/e02 już istnieje — test jest zamrożony, nie tworzę go drugi raz"; exit 1; fi
# Wszystko powstaje w katalogu tymczasowym i trafia do dane/e02 dopiero po przejściu wszystkich sprawdzeń.
D=dane/e02.tmp
rm -rf /mnt/ssd/zakwas/dane/e02.tmp
mkdir -p "$D" tmp

gen() { # <ziarno> <na komórkę> <podział> <out> [--wyklucz ...]
  Z=$1; N=$2; P=$3; O=$4; shift 4
  python3 kod/generator.py --wersja "$WERSJA_GENERATORA" --ziarno "$Z" --na-komorke "$N" --podzial "$P" --rodziny "$RODZINA" "$@" --out "$O"
}
wzorce() { # <zadania> <wzorce> [<bez wzorca>]
  if [ -n "${3:-}" ]; then
    python3 kod/wzorzec.py --slad --zadania "$1" --out "$2" --roboczy "tmp/wz-$$" --bez-wzorca "$3"
  else
    python3 kod/wzorzec.py --slad --zadania "$1" --out "$2" --roboczy "tmp/wz-$$"
  fi
}

# Test: osobne ziarna, powstaje raz.
gen 9101 "$TEST_ZNANE_NA_KOMORKE" test-znane tmp/e02-test-znane.jsonl
gen 9102 "$TEST_NOWE_NA_KOMORKE" test-nowe tmp/e02-test-nowe.jsonl
wzorce tmp/e02-test-znane.jsonl "$D/test-znane.wzorce.jsonl" "$D/test-znane.zadania.jsonl"
wzorce tmp/e02-test-nowe.jsonl "$D/test-nowe.wzorce.jsonl" "$D/test-nowe.zadania.jsonl"

# Pule treningowe: jedna na ziarno, rozłączne z testem i ze sobą. Zestaw dymny też rozłączny ze wszystkim.
WYKLUCZ="--wyklucz tmp/e02-test-znane.jsonl --wyklucz tmp/e02-test-nowe.jsonl"
for S in $ZIARNA; do
  gen "4${S}01" "$PULA_NA_KOMORKE" trening "tmp/e02-z$S-pula.jsonl" $WYKLUCZ
  wzorce "tmp/e02-z$S-pula.jsonl" "$D/z$S-pula.wzorce.jsonl"
  WYKLUCZ="$WYKLUCZ --wyklucz tmp/e02-z$S-pula.jsonl"
done
gen 4901 "$DYM_NA_KOMORKE" trening tmp/e02-dym.jsonl $WYKLUCZ
wzorce tmp/e02-dym.jsonl "$D/dym.wzorce.jsonl"

python3 - "$D" "$MAX_TOKENOW" "$TEST_ZNANE_NA_KOMORKE" "$TEST_NOWE_NA_KOMORKE" "$PULA_NA_KOMORKE" "$DYM_NA_KOMORKE" <<'PY'
import collections, glob, json, sys
d = sys.argv[1]
limit, n_znane, n_nowe, n_pula, n_dym = map(int, sys.argv[2:7])
wczytaj = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
znane, nowe = wczytaj(f"{d}/test-znane.wzorce.jsonl"), wczytaj(f"{d}/test-nowe.wzorce.jsonl")
skroty = {z["skrot"] for z in znane + nowe}
szablony_nowe = {z["szablon"] for z in nowe}
assert not szablony_nowe & {z["szablon"] for z in znane}, "szablon testowy w części znanej"
with open(f"{d}/test.skroty.txt", "w", newline="\n") as f:
    f.write("\n".join(sorted(skroty)) + "\n")
with open(f"{d}/test.szablony-nowe.txt", "w", newline="\n") as f:
    f.write("\n".join(sorted(szablony_nowe)) + "\n")
widziane = collections.Counter()
for p in sorted(glob.glob(f"{d}/z*-pula.wzorce.jsonl")) + [f"{d}/dym.wzorce.jsonl"]:
    pula = wczytaj(p)
    assert not {z["skrot"] for z in pula} & skroty, f"{p}: zadanie z testu"
    assert not {z["szablon"] for z in pula} & szablony_nowe, f"{p}: szablon zarezerwowany dla testu"
    widziane.update(z["skrot"] for z in pula)
    assert len(pula) == 3 * (n_dym if "dym" in p else n_pula), f"{p}: {len(pula)} zadań po odrzuceniach"
    print(f"{p}: {len(pula)} zadań, szablony: {dict(sorted(collections.Counter(z['szablon'] for z in pula).items()))}")
assert max(widziane.values()) == 1, "to samo zadanie w dwóch pulach"
for p in (f"{d}/test-znane.zadania.jsonl", f"{d}/test-nowe.zadania.jsonl"):
    zadania = wczytaj(p)
    assert all("wzorzec" not in z and "slad" not in z for z in zadania), f"{p}: plik dla Maca zawiera wzorce albo ślady"
    assert all(z.get("zmienne") for z in zadania), f"{p}: brak zmiennych śladu"
assert len(znane) == 3 * n_znane and len(nowe) == 3 * n_nowe, f"test ma {len(znane)} + {len(nowe)} zadań po odrzuceniach"
assert not {z["id"] for z in znane} & {z["id"] for z in nowe}, "to samo id w obu częściach testu"
print(f"test-znane, szablony: {dict(sorted(collections.Counter(z['szablon'] for z in znane).items()))}")
print(f"test-nowe, szablony: {dict(sorted(collections.Counter(z['szablon'] for z in nowe).items()))}")
# Każdy token to co najmniej jeden znak, więc odpowiedź krótsza w znakach niż limit tokenów na pewno się mieści.
najdluzsza = 0
for p in glob.glob(f"{d}/*.wzorce.jsonl"):
    for z in wczytaj(p):
        assert z["slad"] and all("=" in linia for linia in z["slad"]), z["id"]
        najdluzsza = max(najdluzsza, len("\n".join([*z["slad"], "OUTPUT: " + z["wzorzec"]])) + 1)
assert najdluzsza < limit, f"najdłuższa odpowiedź wzorcowa ma {najdluzsza} znaków, limit odpowiedzi to {limit} tokenów"
print(f"najdłuższa odpowiedź wzorcowa: {najdluzsza} znaków (limit odpowiedzi {limit} tokenów)")
dl = sorted(len(z["slad"]) for z in znane + nowe)
print(f"test: {len(znane)} zadań znanych, {len(nowe)} nowych, {len(szablony_nowe)} szablonów tylko testowych; "
      f"ślad ma od {dl[0]} do {dl[-1]} linii (mediana {dl[len(dl) // 2]}); pule rozłączne z testem i ze sobą")
PY

rm -f tmp/e02-test-znane.jsonl tmp/e02-test-nowe.jsonl tmp/e02-dym.jsonl
for S in $ZIARNA; do rm -f "tmp/e02-z$S-pula.jsonl"; done
cp kod/e02.env "$D/e02.env"
# sumy.txt: wszystko; sumy-mac.txt: tylko pliki, które jadą na Maca (bez wzorców testu).
(cd "$D" && sha256sum *.jsonl *.txt e02.env > sumy.txt && grep -v "test-.*\.wzorce\.jsonl" sumy.txt > sumy-mac.txt)
mv "$D" dane/e02
cat dane/e02/sumy.txt
