#!/bin/sh
# E03a: zestaw kalibracyjny na R620 (po przygotowaniu zadań E03).
#
#   cd /mnt/ssd/zakwas && sh kod/e03a-przygotuj-r620.sh
#
# Powstaje dane/e03a/: kal.wzorce.jsonl (zostaje na R620), kal-UG.dane.jsonl (dla Maca), sumy.txt, sumy-mac.txt.

set -eu
cd /mnt/ssd/zakwas
. kod/e03.env
E=dane/e03
if [ -e dane/e03a ]; then echo "dane/e03a już istnieje"; exit 1; fi
(cd "$E" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $E nie zgadzają się z sumy.txt — stop"; exit 1; }
D=dane/e03a.tmp
rm -rf /mnt/ssd/zakwas/dane/e03a.tmp
mkdir -p "$D" tmp
WYKLUCZ=""
for P in "$E"/*.wzorce.jsonl; do WYKLUCZ="$WYKLUCZ --wyklucz $P"; done
python3 kod/zadania_kod.py --ziarno 5801 --na-komorke $(( PULA_NA_KOMORKE * 2 )) --podzial trening $WYKLUCZ --out tmp/e03a-kal.jsonl
python3 kod/sprawdz.py wzorce --zadania tmp/e03a-kal.jsonl --na-komorke "$PULA_NA_KOMORKE" --out "$D/kal.wzorce.jsonl"
python3 - "$D" "$E" <<'PY'
import glob, json, sys
d, e = sys.argv[1:3]
kal = [json.loads(l) for l in open(f"{d}/kal.wzorce.jsonl", encoding="utf-8")]
skroty = {z["skrot"] for z in kal}
assert len(skroty) == len(kal) == 450, len(kal)
for p in sorted(glob.glob(f"{e}/*.wzorce.jsonl")):
    inne = {json.loads(l)["skrot"] for l in open(p, encoding="utf-8")}
    assert not skroty & inne, f"zestaw kalibracyjny pokrywa się z {p}"
print("zestaw kalibracyjny: 450 zadań, rozłączny z testem, pulami i zestawem dymnym E03")
PY
python3 kod/dane_kod.py z-wzorcow --pula "$D/kal.wzorce.jsonl" --test-skroty "$E/test.skroty.txt" \
  --test-szablony "$E/test.szablony-nowe.txt" --out "$D/kal-UG.dane.jsonl"
rm -f tmp/e03a-kal.jsonl
(cd "$D" && sha256sum *.jsonl > sumy.txt && grep -v "\.wzorce\.jsonl" sumy.txt > sumy-mac.txt)
mv "$D" dane/e03a
cat dane/e03a/sumy.txt
