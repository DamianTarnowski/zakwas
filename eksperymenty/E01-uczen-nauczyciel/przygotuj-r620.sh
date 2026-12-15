#!/bin/sh
# E1: przygotowanie zadań na R620 (generator + wzorce z kompilatora). Uruchamiać raz, przed przebiegiem.
#
#   cd /mnt/ssd/zakwas && sh kod/e1-przygotuj-r620.sh
#
# Powstaje dane/e1/:
#   test-znane.wzorce.jsonl, test-nowe.wzorce.jsonl   wzorce testu, NIE opuszczają R620
#   test-znane.zadania.jsonl, test-nowe.zadania.jsonl te same zadania bez wzorca, dla Maca
#   test.skroty.txt, test.szablony-nowe.txt           listy do kontroli przecieku, dla Maca
#   z<ziarno>-pulaA.wzorce.jsonl, z<ziarno>-pulaB.wzorce.jsonl   pule treningowe ze wzorcami, dla Maca
#   sumy.txt, sumy-mac.txt                            SHA-256 wszystkich plików i plików dla Maca
#
# Liczby zadań na komórkę (rodzina × poziom, komórek jest 15) biorą się z e1.env.

set -eu
cd /mnt/ssd/zakwas
. kod/e1.env
if [ -e dane/e1 ]; then echo "dane/e1 już istnieje — test jest zamrożony, nie tworzę go drugi raz"; exit 1; fi
# Wszystko powstaje w katalogu tymczasowym i trafia do dane/e1 dopiero po przejściu wszystkich sprawdzeń.
D=dane/e1.tmp
rm -rf "$D"
mkdir -p "$D" tmp

wzorce() { # <zadania> <wzorce> [<bez wzorca>]
  if [ -n "${3:-}" ]; then
    python3 kod/wzorzec.py --zadania "$1" --out "$2" --roboczy "tmp/wz-$$" --bez-wzorca "$3"
  else
    python3 kod/wzorzec.py --zadania "$1" --out "$2" --roboczy "tmp/wz-$$"
  fi
}

# Zadania kalibracyjne z E00 i E00b nie wchodzą ani do testu, ani do pul.
KAL=""
for f in dane/kal*.wzorce.jsonl; do KAL="$KAL --wyklucz $f"; done

# Test: osobne ziarna, powstaje raz.
python3 kod/generator.py --ziarno 9001 --na-komorke "$TEST_ZNANE_NA_KOMORKE" --podzial test-znane $KAL --out "tmp/test-znane.jsonl"
python3 kod/generator.py --ziarno 9002 --na-komorke "$TEST_NOWE_NA_KOMORKE" --podzial test-nowe $KAL --out "tmp/test-nowe.jsonl"
wzorce tmp/test-znane.jsonl "$D/test-znane.wzorce.jsonl" "$D/test-znane.zadania.jsonl"
wzorce tmp/test-nowe.jsonl "$D/test-nowe.wzorce.jsonl" "$D/test-nowe.zadania.jsonl"

# Pule treningowe: dla każdego ziarna dwie rozłączne pule, rozłączne także z testem i z pulami innych ziaren.
WYKLUCZ="$KAL --wyklucz tmp/test-znane.jsonl --wyklucz tmp/test-nowe.jsonl"
for S in $ZIARNA; do
  for P in A B; do
    if [ "$P" = "A" ]; then Z="2${S}01"; else Z="2${S}02"; fi
    python3 kod/generator.py --ziarno "$Z" --na-komorke "$PULA_NA_KOMORKE" --podzial trening $WYKLUCZ --out "tmp/z$S-pula$P.jsonl"
    wzorce "tmp/z$S-pula$P.jsonl" "$D/z$S-pula$P.wzorce.jsonl"
    WYKLUCZ="$WYKLUCZ --wyklucz tmp/z$S-pula$P.jsonl"
  done
done

python3 - "$D" <<'EOF'
import collections, glob, json, sys
d = sys.argv[1]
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
for p in sorted(glob.glob(f"{d}/z*-pula?.wzorce.jsonl")):
    pula = wczytaj(p)
    assert not {z["skrot"] for z in pula} & skroty, f"{p}: zadanie z testu"
    assert not {z["szablon"] for z in pula} & szablony_nowe, f"{p}: szablon zarezerwowany dla testu"
    widziane.update(z["skrot"] for z in pula)
    print(f"{p}: {len(pula)} zadań")
assert max(widziane.values()) == 1, "to samo zadanie w dwóch pulach"
kal = set()
for p in glob.glob("dane/kal*.wzorce.jsonl"):
    kal.update(z["skrot"] for z in wczytaj(p))
assert not kal & (skroty | set(widziane)), "zadanie kalibracyjne w teście albo w puli"
for p in (f"{d}/test-znane.zadania.jsonl", f"{d}/test-nowe.zadania.jsonl"):
    assert all("wzorzec" not in z for z in wczytaj(p)), f"{p}: plik dla Maca zawiera wzorce"
print(f"test: {len(znane)} zadań znanych, {len(nowe)} nowych, {len(szablony_nowe)} szablonów tylko testowych; pule rozłączne z testem i ze sobą")
EOF

rm -f tmp/test-znane.jsonl tmp/test-nowe.jsonl tmp/z*-pula?.jsonl
cp kod/e1.env "$D/e1.env"
# sumy.txt: wszystko; sumy-mac.txt: tylko pliki, które jadą na Maca (bez wzorców testu).
(cd "$D" && sha256sum *.jsonl *.txt e1.env > sumy.txt && grep -v "test-.*\.wzorce\.jsonl" sumy.txt > sumy-mac.txt)
mv "$D" dane/e1
cat dane/e1/sumy.txt
