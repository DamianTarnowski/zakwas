#!/bin/sh
# E04: pule B na R620 (po zakończeniu E03). Uruchamiać raz.
#
#   cd /mnt/ssd/zakwas && sh kod/e04-przygotuj-r620.sh
#
# Test jest zamrożonym testem E03 (dane/e03) i tu nie powstaje. Powstaje dane/e04/:
#   z<ziarno>-pulaB.wzorce.jsonl    pula B z rozwiązaniami i ukrytymi testami, NIE opuszcza R620
#   z<ziarno>-pulaB.zadania.jsonl   te same zadania bez rozwiązań i testów, dla Maca
#   sumy.txt, sumy-mac.txt          SHA-256 wszystkich plików i plików dla Maca

set -eu
cd /mnt/ssd/zakwas
. kod/e04.env
E=dane/e03
if [ -e dane/e04 ]; then echo "dane/e04 już istnieje — pule B powstają raz"; exit 1; fi
[ -f kod/sprawdzacz-bin/Sprawdzacz.dll ] || { echo "brak zbudowanego sprawdzacza (kod/sprawdzacz-bin)"; exit 1; }
(cd "$E" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w $E nie zgadzają się z sumy.txt — stop"; exit 1; }
(cd dane/e03a && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w dane/e03a nie zgadzają się z sumy.txt — stop"; exit 1; }
D=dane/e04.tmp
rm -rf /mnt/ssd/zakwas/dane/e04.tmp
mkdir -p "$D" tmp

# Pule B: rozłączne z testem, z pulami A i zestawem dymnym E03, z zestawem kalibracyjnym E03a i ze sobą.
# Jak w E03 wykluczamy też zadania wygenerowane dla wcześniejszej puli B, ale do niej niewybrane.
WYKLUCZ="--wyklucz dane/e03a/kal.wzorce.jsonl"
for P in "$E"/*.wzorce.jsonl; do WYKLUCZ="$WYKLUCZ --wyklucz $P"; done
N=$(( (PULA_NA_KOMORKE * (100 + NADMIAR_PROC) + 99) / 100 ))
for S in $ZIARNA; do
  python3 kod/zadania_kod.py --ziarno "6${S}01" --na-komorke "$N" --podzial trening $WYKLUCZ --out "tmp/e04-z$S-pulaB.jsonl"
  python3 kod/sprawdz.py wzorce --zadania "tmp/e04-z$S-pulaB.jsonl" --na-komorke "$PULA_NA_KOMORKE" \
    --out "$D/z$S-pulaB.wzorce.jsonl" --dla-maca "$D/z$S-pulaB.zadania.jsonl"
  WYKLUCZ="$WYKLUCZ --wyklucz tmp/e04-z$S-pulaB.jsonl"
done

python3 - "$D" "$E" "$PULA_NA_KOMORKE" $ZIARNA <<'PY'
import collections, glob, json, sys
sys.path.insert(0, "kod")
import dane_kod, zadania_kod
d, e, n_pula, ziarna = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
KOMOREK = 9
wczytaj = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
zarezerwowane = {n for lista in zadania_kod.SZABLONY.values() for n, tylko_test, _ in lista if tylko_test}
znane = {n for lista in zadania_kod.SZABLONY.values() for n, tylko_test, _ in lista if not tylko_test}
obce = {}
for p in sorted(glob.glob(f"{e}/*.wzorce.jsonl")) + ["dane/e03a/kal.wzorce.jsonl"]:
    for z in wczytaj(p):
        obce[z["skrot"]] = p
test_skroty = {l.strip() for l in open(f"{e}/test.skroty.txt", encoding="utf-8") if l.strip()}
assert test_skroty <= set(obce), "lista skrótów testu nie zawiera się we wzorcach E03"
widziane = collections.Counter()
pliki = sorted(glob.glob(f"{d}/*.wzorce.jsonl"))
assert pliki == [f"{d}/z{s}-pulaB.wzorce.jsonl" for s in sorted(ziarna)], pliki
for p in pliki:
    pula = wczytaj(p)
    assert len(pula) == KOMOREK * n_pula, f"{p}: {len(pula)} zadań"
    for z in pula:
        assert dane_kod.skrot_zadania(z["sygnatura"], z["opis"]) == z["skrot"], f"{z['id']}: skrót niezgodny z opisem"
        assert len(z["wejscia"]) == len(z["oczekiwane"]) == zadania_kod.TESTOW, z["id"]
        assert z["skrot"] not in obce, f"{z['id']}: zadanie jest już w {obce[z['skrot']]}"
        assert z["szablon"] not in zarezerwowane, f"{z['id']}: szablon zarezerwowany dla testu"
    licznik = collections.Counter(z["szablon"] for z in pula)
    slabe = {s: licznik[s] for s in sorted(znane) if licznik[s] < max(1, n_pula // 6)}
    assert set(licznik) == znane and not slabe, f"{p}: szablony spoza zestawu albo za słabo obsadzone: {slabe}"
    widziane.update(z["skrot"] for z in pula)
    print(f"{p}: {len(pula)} zadań, szablony: {dict(sorted(licznik.items()))}")
assert len(widziane) == len(ziarna) * KOMOREK * n_pula and max(widziane.values()) == 1, "to samo zadanie w dwóch pulach B"
for p in glob.glob(f"{d}/*.zadania.jsonl"):
    for z in wczytaj(p):
        assert set(z) == {"id", "rodzina", "poziom", "szablon", "opis", "sygnatura", "skrot"}, f"{p}: plik dla Maca ma inne pola"
print("pule B: rozłączne z testem, pulami A, zestawem dymnym i kalibracyjnym oraz ze sobą; bez szablonów zarezerwowanych")
PY

for S in $ZIARNA; do rm -f "tmp/e04-z$S-pulaB.jsonl"; done
cp kod/e04.env "$D/e04.env"
(cd "$D" && sha256sum *.jsonl e04.env > sumy.txt && grep -v "\.wzorce\.jsonl" sumy.txt > sumy-mac.txt)
mv "$D" dane/e04
cat dane/e04/sumy.txt
