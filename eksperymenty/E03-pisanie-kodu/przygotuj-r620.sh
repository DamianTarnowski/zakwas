#!/bin/sh
# E03: przygotowanie zadań na R620 (generator + wyniki wzorcowe z piaskownicy). Uruchamiać raz.
#
#   cd /mnt/ssd/zakwas && sh kod/e03-przygotuj-r620.sh
#
# Wymaga zbudowanego sprawdzacza w kod/sprawdzacz-bin. Powstaje dane/e03/:
#   test-znane.wzorce.jsonl, test-nowe.wzorce.jsonl   test z rozwiązaniami i ukrytymi testami, NIE opuszcza R620
#   z<ziarno>-pula.wzorce.jsonl, dym.wzorce.jsonl     pule i zestaw dymny z ukrytymi testami, NIE opuszczają R620
#   *.zadania.jsonl                                   te same zadania bez rozwiązań i testów, dla Maca
#   z<ziarno>-UG.dane.jsonl, dym-UG.dane.jsonl        dane górnej granicy (rozwiązania wzorcowe pul), dla Maca
#   test.skroty.txt, test.szablony-nowe.txt           listy do kontroli przecieku, dla Maca
#   sumy.txt, sumy-mac.txt                            SHA-256 wszystkich plików i plików dla Maca

set -eu
cd /mnt/ssd/zakwas
. kod/e03.env
if [ -e dane/e03 ]; then echo "dane/e03 już istnieje — test jest zamrożony, nie tworzę go drugi raz"; exit 1; fi
[ -f kod/sprawdzacz-bin/Sprawdzacz.dll ] || { echo "brak zbudowanego sprawdzacza (kod/sprawdzacz-bin)"; exit 1; }
# Wszystko powstaje w katalogu tymczasowym i trafia do dane/e03 dopiero po przejściu wszystkich sprawdzeń.
D=dane/e03.tmp
rm -rf /mnt/ssd/zakwas/dane/e03.tmp
mkdir -p "$D" tmp

gen() { # <ziarno> <na komórkę> <podział> <out> [--wyklucz ...]
  Z=$1; N=$(( ($2 * (100 + NADMIAR_PROC) + 99) / 100 )); P=$3; O=$4; shift 4
  python3 kod/zadania_kod.py --ziarno "$Z" --na-komorke "$N" --podzial "$P" "$@" --out "$O"
}
wz() { # <zadania surowe> <na komórkę> <nazwa zestawu>
  python3 kod/sprawdz.py wzorce --zadania "$1" --na-komorke "$2" --out "$D/$3.wzorce.jsonl" --dla-maca "$D/$3.zadania.jsonl"
}

# Test: osobne ziarna, powstaje raz.
gen 9301 "$TEST_ZNANE_NA_KOMORKE" test-znane tmp/e03-test-znane.jsonl
gen 9302 "$TEST_NOWE_NA_KOMORKE" test-nowe tmp/e03-test-nowe.jsonl
wz tmp/e03-test-znane.jsonl "$TEST_ZNANE_NA_KOMORKE" test-znane
wz tmp/e03-test-nowe.jsonl "$TEST_NOWE_NA_KOMORKE" test-nowe

# Pule: jedna na ziarno, rozłączne z testem i ze sobą (wykluczamy też zadania wygenerowane, ale odrzucone).
WYKLUCZ="--wyklucz tmp/e03-test-znane.jsonl --wyklucz tmp/e03-test-nowe.jsonl"
for S in $ZIARNA; do
  gen "5${S}01" "$PULA_NA_KOMORKE" trening "tmp/e03-z$S-pula.jsonl" $WYKLUCZ
  wz "tmp/e03-z$S-pula.jsonl" "$PULA_NA_KOMORKE" "z$S-pula"
  WYKLUCZ="$WYKLUCZ --wyklucz tmp/e03-z$S-pula.jsonl"
done
gen 5901 "$DYM_NA_KOMORKE" trening tmp/e03-dym.jsonl $WYKLUCZ
wz tmp/e03-dym.jsonl "$DYM_NA_KOMORKE" dym

python3 - "$D" "$MAX_TOKENOW" "$TEST_ZNANE_NA_KOMORKE" "$TEST_NOWE_NA_KOMORKE" "$PULA_NA_KOMORKE" "$DYM_NA_KOMORKE" <<'PY'
import collections, glob, json, re, sys
sys.path.insert(0, "kod")
import dane_kod, zadania_kod
d = sys.argv[1]
limit, n_znane, n_nowe, n_pula, n_dym = map(int, sys.argv[2:7])
KOMOREK = 9
wczytaj = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
znane, nowe = wczytaj(f"{d}/test-znane.wzorce.jsonl"), wczytaj(f"{d}/test-nowe.wzorce.jsonl")
skroty = {z["skrot"] for z in znane + nowe}
szablony_nowe = {z["szablon"] for z in nowe}
zarezerwowane = {n for lista in zadania_kod.SZABLONY.values() for n, tylko_test, _ in lista if tylko_test}
znane_szablony = {n for lista in zadania_kod.SZABLONY.values() for n, tylko_test, _ in lista if not tylko_test}
assert szablony_nowe == zarezerwowane, "część nowa testu nie pokrywa dokładnie szablonów zarezerwowanych"
assert not szablony_nowe & {z["szablon"] for z in znane}, "szablon zarezerwowany w części znanej"
assert len(znane) == KOMOREK * n_znane and len(nowe) == KOMOREK * n_nowe, f"test ma {len(znane)} + {len(nowe)} zadań"
assert len(skroty) == len(znane) + len(nowe), "powtórzone zadanie w teście"
with open(f"{d}/test.skroty.txt", "w", newline="\n") as f:
    f.write("\n".join(sorted(skroty)) + "\n")
with open(f"{d}/test.szablony-nowe.txt", "w", newline="\n") as f:
    f.write("\n".join(sorted(szablony_nowe)) + "\n")

# Zgrubna liczba tokenów odpowiedzi: nazwa, cyfra, znak i wcięcie liczą się po jednym, z zapasem 30%.
# Dokładne długości danych treningowych mierzy tokenizerem próba dymna na Macu.
przyblizenie = lambda kod: 1.3 * (len(re.findall(r"[A-Za-z_]+|\d|[^\sA-Za-z_\d]|\n *", kod)) + 8)
widziane, najdluzsze = collections.Counter(), 0
for p in sorted(glob.glob(f"{d}/*.wzorce.jsonl")):
    zestaw = wczytaj(p)
    test = "test-" in p
    for z in zestaw:
        assert dane_kod.skrot_zadania(z["sygnatura"], z["opis"]) == z["skrot"], f"{z['id']}: skrót niezgodny z opisem"
        assert len(z["wejscia"]) == len(z["oczekiwane"]) == zadania_kod.TESTOW, z["id"]
        najdluzsze = max(najdluzsze, przyblizenie(z["wzorzec_kod"]))
    # Każdy szablon ma w zestawie co najmniej połowę równego udziału w swojej komórce.
    licznik = collections.Counter(z["szablon"] for z in zestaw)
    wymagane = zarezerwowane if "test-nowe" in p else znane_szablony
    na_kom = len(zestaw) // KOMOREK
    prog = na_kom // 2 if "test-nowe" in p else na_kom // 6
    slabe = {s: licznik[s] for s in sorted(wymagane) if licznik[s] < max(1, prog)}
    assert set(licznik) == wymagane and not slabe, f"{p}: szablony spoza zestawu albo za słabo obsadzone (próg {prog}): {slabe}"
    if not test:
        assert not {z["skrot"] for z in zestaw} & skroty, f"{p}: zadanie z testu"
        assert not {z["szablon"] for z in zestaw} & szablony_nowe, f"{p}: szablon zarezerwowany dla testu"
        assert len(zestaw) == KOMOREK * (n_dym if "dym" in p else n_pula), f"{p}: {len(zestaw)} zadań"
        widziane.update(z["skrot"] for z in zestaw)
    print(f"{p}: {len(zestaw)} zadań, szablony: {dict(sorted(collections.Counter(z['szablon'] for z in zestaw).items()))}")
assert max(widziane.values()) == 1, "to samo zadanie w dwóch pulach"
assert najdluzsze < limit, f"najdłuższe rozwiązanie wzorcowe ma ok. {najdluzsze:.0f} tokenów, limit odpowiedzi to {limit}"
for p in glob.glob(f"{d}/*.zadania.jsonl"):
    for z in wczytaj(p):
        assert set(z) == {"id", "rodzina", "poziom", "szablon", "opis", "sygnatura", "skrot"}, f"{p}: plik dla Maca ma inne pola"
print(f"test: {len(znane)} zadań znanych, {len(nowe)} nowych ({len(szablony_nowe)} szablonów zarezerwowanych); pule rozłączne z testem "
      f"i ze sobą; najdłuższe rozwiązanie wzorcowe ok. {najdluzsze:.0f} tokenów z zapasem (limit {limit})")
PY

# Dane górnej granicy: rozwiązania wzorcowe pul (z kontrolą przecieku).
for S in $ZIARNA; do
  python3 kod/dane_kod.py z-wzorcow --pula "$D/z$S-pula.wzorce.jsonl" --test-skroty "$D/test.skroty.txt" \
    --test-szablony "$D/test.szablony-nowe.txt" --out "$D/z$S-UG.dane.jsonl"
done
python3 kod/dane_kod.py z-wzorcow --pula "$D/dym.wzorce.jsonl" --test-skroty "$D/test.skroty.txt" \
  --test-szablony "$D/test.szablony-nowe.txt" --out "$D/dym-UG.dane.jsonl"

rm -f tmp/e03-test-znane.jsonl tmp/e03-test-nowe.jsonl tmp/e03-dym.jsonl
for S in $ZIARNA; do rm -f "tmp/e03-z$S-pula.jsonl"; done
cp kod/e03.env "$D/e03.env"
# sumy.txt: wszystko; sumy-mac.txt: tylko pliki, które jadą na Maca (bez rozwiązań i ukrytych testów).
(cd "$D" && sha256sum *.jsonl *.txt e03.env > sumy.txt && grep -v "\.wzorce\.jsonl" sumy.txt > sumy-mac.txt)
mv "$D" dane/e03
cat dane/e03/sumy.txt
