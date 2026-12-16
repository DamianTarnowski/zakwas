#!/bin/sh
# E05: nowy test i nowe pule na R620. Uruchamiać raz.
#
#   cd /mnt/ssd/zakwas && sh kod/e05-przygotuj-r620.sh
#
# Powstaje dane/e05/:
#   test-znane.wzorce.jsonl, test-nowe.wzorce.jsonl   nowy test z rozwiązaniami i ukrytymi testami, NIE opuszcza R620
#   z<ziarno>-pulaA.wzorce.jsonl, z<ziarno>-pulaB.wzorce.jsonl   pule z ukrytymi testami, NIE opuszczają R620
#   *.zadania.jsonl                                   te same zadania bez rozwiązań i testów, dla Maca
#   test.skroty.txt, test.szablony-nowe.txt           listy do kontroli przecieku, dla Maca
#   sumy.txt, sumy-mac.txt                            SHA-256 wszystkich plików i plików dla Maca
# Test jest rozłączny z każdym zadaniem E03, E03a i E04 (testy, pule, zestaw dymny i kalibracyjny).
# Pule są rozłączne z nowym testem, z testem E03 i ze sobą. W szablonach z listy MALE mogą się pokrywać
# z dawnymi pulami: mają po 190–380 różnych zadań (tablice-1-suma 192, tablice-1-licz 193,
# napisy-2-slowa-licz 208), z czego ponad 120 zużyły E03, E03a i E04, a sześć nowych pul potrzebuje około
# 100 wybranych zadań na szablon (przy szablonie tablice-3-rekordy ponad 200, bo połowa odpada przy
# liczeniu wzorców). W pozostałych szablonach pule są rozłączne także z dawnymi zestawami.

set -eu
cd /mnt/ssd/zakwas
. kod/e05.env
if [ -e dane/e05 ]; then echo "dane/e05 już istnieje — test jest zamrożony, nie tworzę go drugi raz"; exit 1; fi
[ -f kod/sprawdzacz-bin/Sprawdzacz.dll ] || { echo "brak zbudowanego sprawdzacza (kod/sprawdzacz-bin)"; exit 1; }
for K in e03 e03a e04; do
  (cd "dane/$K" && sha256sum -c sumy.txt > /dev/null) || { echo "pliki w dane/$K nie zgadzają się z sumy.txt — stop"; exit 1; }
done
D=dane/e05.tmp
rm -rf /mnt/ssd/zakwas/dane/e05.tmp
mkdir -p "$D" tmp

gen() { # <ziarno> <na komórkę> <podział> <out> [--wyklucz ...]
  Z=$1; N=$(( ($2 * (100 + NADMIAR_PROC) + 99) / 100 )); P=$3; O=$4; shift 4
  python3 kod/zadania_kod.py --ziarno "$Z" --na-komorke "$N" --podzial "$P" "$@" --out "$O"
}
wz() { # <zadania surowe> <na komórkę> <nazwa zestawu>
  python3 kod/sprawdz.py wzorce --zadania "$1" --na-komorke "$2" --out "$D/$3.wzorce.jsonl" --dla-maca "$D/$3.zadania.jsonl"
}

# Wszystko, co już było zadaniem w E03, E03a i E04.
WYKLUCZ=""
for P in dane/e03/*.wzorce.jsonl dane/e03a/kal.wzorce.jsonl dane/e04/*.wzorce.jsonl; do WYKLUCZ="$WYKLUCZ --wyklucz $P"; done

# Nowy test: osobne ziarna, powstaje raz.
gen 9501 "$TEST_ZNANE_NA_KOMORKE" test-znane tmp/e05-test-znane.jsonl $WYKLUCZ
gen 9502 "$TEST_NOWE_NA_KOMORKE" test-nowe tmp/e05-test-nowe.jsonl $WYKLUCZ
wz tmp/e05-test-znane.jsonl "$TEST_ZNANE_NA_KOMORKE" test-znane
wz tmp/e05-test-nowe.jsonl "$TEST_NOWE_NA_KOMORKE" test-nowe
WYKLUCZ="$WYKLUCZ --wyklucz tmp/e05-test-znane.jsonl --wyklucz tmp/e05-test-nowe.jsonl"

# Pule A i B: po jednej na ziarno, rozłączne z nowym testem (także z zadaniami wygenerowanymi dla testu,
# ale do niego niewybranymi), z testem E03 i ze sobą. Z wcześniejszych pul E05 wykluczamy zadania wybrane,
# a nie wszystkie wygenerowane, żeby nie zużywać małych szablonów dwa razy szybciej. Dawne zadania
# (E03, E03a, E04) wykluczamy we wszystkich szablonach poza listą MALE.
MALE="liczby-1-cyfry liczby-2-budowa liczby-3-pary-cyfr napisy-2-slowa-licz tablice-1-suma tablice-1-licz tablice-2-pary tablice-3-rekordy"
python3 - tmp/e05-dawne-duze.jsonl $MALE <<'PY'
import glob, json, sys
male = set(sys.argv[2:])
n = 0
with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    for p in sorted(glob.glob("dane/e03/*.wzorce.jsonl")) + ["dane/e03a/kal.wzorce.jsonl"] + sorted(glob.glob("dane/e04/*.wzorce.jsonl")):
        for l in open(p, encoding="utf-8"):
            z = json.loads(l)
            if z["szablon"] not in male:
                f.write(json.dumps({"id": z["id"], "szablon": z["szablon"], "skrot": z["skrot"]}) + "\n")
                n += 1
print(f"dawne zadania spoza małych szablonów: {n}")
PY
WYKLUCZ="--wyklucz tmp/e05-dawne-duze.jsonl --wyklucz dane/e03/test-znane.wzorce.jsonl --wyklucz dane/e03/test-nowe.wzorce.jsonl --wyklucz tmp/e05-test-znane.jsonl --wyklucz tmp/e05-test-nowe.jsonl"
for S in $ZIARNA; do
  for L in A B; do
    if [ "$L" = A ]; then Z="7${S}01"; else Z="8${S}01"; fi
    gen "$Z" "$PULA_NA_KOMORKE" trening "tmp/e05-z$S-pula$L.jsonl" $WYKLUCZ
    wz "tmp/e05-z$S-pula$L.jsonl" "$PULA_NA_KOMORKE" "z$S-pula$L"
    WYKLUCZ="$WYKLUCZ --wyklucz $D/z$S-pula$L.wzorce.jsonl"
  done
done

MALE="$MALE" python3 - "$D" "$MAX_TOKENOW" "$TEST_ZNANE_NA_KOMORKE" "$TEST_NOWE_NA_KOMORKE" "$PULA_NA_KOMORKE" $ZIARNA <<'PY'
import collections, glob, json, os, re, sys
sys.path.insert(0, "kod")
import dane_kod, zadania_kod
d = sys.argv[1]
limit, n_znane, n_nowe, n_pula = map(int, sys.argv[2:6])
ziarna = sys.argv[6:]
male = set(os.environ["MALE"].split())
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

# Zadania wcześniejszych eksperymentów: nic z nich nie może się powtórzyć w teście; w pulach nie może
# się powtórzyć nic z testu E03 (pule mogą się pokrywać z dawnymi pulami, patrz nagłówek).
dawne, dawny_test = {}, set()
for p in sorted(glob.glob("dane/e03/*.wzorce.jsonl")) + ["dane/e03a/kal.wzorce.jsonl"] + sorted(glob.glob("dane/e04/*.wzorce.jsonl")):
    for z in wczytaj(p):
        dawne[z["skrot"]] = p
        if "/test-" in p:
            dawny_test.add(z["skrot"])

przyblizenie = lambda kod: 1.3 * (len(re.findall(r"[A-Za-z_]+|\d|[^\sA-Za-z_\d]|\n *", kod)) + 8)
widziane, najdluzsze = collections.Counter(), 0
pliki = sorted(glob.glob(f"{d}/*.wzorce.jsonl"))
oczekiwane = sorted([f"{d}/test-znane.wzorce.jsonl", f"{d}/test-nowe.wzorce.jsonl"] + [f"{d}/z{s}-pula{l}.wzorce.jsonl" for s in ziarna for l in "AB"])
assert pliki == oczekiwane, pliki
for p in pliki:
    zestaw = wczytaj(p)
    test = "test-" in p
    for z in zestaw:
        assert dane_kod.skrot_zadania(z["sygnatura"], z["opis"]) == z["skrot"], f"{z['id']}: skrót niezgodny z opisem"
        assert len(z["wejscia"]) == len(z["oczekiwane"]) == zadania_kod.TESTOW, z["id"]
        assert z["skrot"] not in (dawne if test or z["szablon"] not in male else dawny_test), f"{z['id']}: zadanie było już w {dawne[z['skrot']]}"
        najdluzsze = max(najdluzsze, przyblizenie(z["wzorzec_kod"]))
    licznik = collections.Counter(z["szablon"] for z in zestaw)
    wymagane = zarezerwowane if "test-nowe" in p else znane_szablony
    na_kom = len(zestaw) // KOMOREK
    prog = na_kom // 2 if "test-nowe" in p else na_kom // 6
    slabe = {s: licznik[s] for s in sorted(wymagane) if licznik[s] < max(1, prog)}
    assert set(licznik) == wymagane and not slabe, f"{p}: szablony spoza zestawu albo za słabo obsadzone (próg {prog}): {slabe}"
    if not test:
        assert not {z["skrot"] for z in zestaw} & skroty, f"{p}: zadanie z testu"
        assert not {z["szablon"] for z in zestaw} & szablony_nowe, f"{p}: szablon zarezerwowany dla testu"
        assert len(zestaw) == KOMOREK * n_pula, f"{p}: {len(zestaw)} zadań"
        widziane.update(z["skrot"] for z in zestaw)
    stare = sum(z["skrot"] in dawne for z in zestaw)
    print(f"{p}: {len(zestaw)} zadań, w tym {stare} obecnych w zestawach E03, E03a albo E04; szablony: {dict(sorted(licznik.items()))}")
assert len(widziane) == 2 * len(ziarna) * KOMOREK * n_pula and max(widziane.values()) == 1, "to samo zadanie w dwóch pulach"
assert najdluzsze < limit, f"najdłuższe rozwiązanie wzorcowe ma ok. {najdluzsze:.0f} tokenów, limit odpowiedzi to {limit}"
# Szablon napisy-1-co-k: ukryte testy muszą sięgać trzeciego wybieranego znaku (luka znaleziona po E04).
for z in nowe:
    if z["szablon"] == "napisy-1-co-k":
        j, jk = map(int, re.search(r"indices (\d+), (\d+)", z["opis"]).groups())
        assert max(len(w[0]) for w in z["wejscia"]) > j + 2 * (jk - j), f"{z['id']}: za krótkie napisy w ukrytych testach"
for p in glob.glob(f"{d}/*.zadania.jsonl"):
    for z in wczytaj(p):
        assert set(z) == {"id", "rodzina", "poziom", "szablon", "opis", "sygnatura", "skrot"}, f"{p}: plik dla Maca ma inne pola"
print(f"test: {len(znane)} zadań znanych, {len(nowe)} nowych ({len(szablony_nowe)} szablonów zarezerwowanych); pule rozłączne z testem, "
      f"z testem E03 i ze sobą; test rozłączny z zadaniami E03, E03a, E04; najdłuższe rozwiązanie wzorcowe ok. {najdluzsze:.0f} tokenów z zapasem (limit {limit})")
PY

# Górna granica: adaptery UG z E03 były trenowane na rozwiązaniach wzorcowych pul A z E03. Ich dane nie mogą
# pokrywać się z nowym testem (ta sama kontrola co przed treningiem).
for S in $ZIARNA_UG; do
  python3 kod/dane_kod.py kontrola --dane "dane/e03/z$S-UG.dane.jsonl" --test-skroty "$D/test.skroty.txt" --test-szablony "$D/test.szablony-nowe.txt"
done

rm -f tmp/e05-test-znane.jsonl tmp/e05-test-nowe.jsonl tmp/e05-dawne-duze.jsonl
for S in $ZIARNA; do rm -f "tmp/e05-z$S-pulaA.jsonl" "tmp/e05-z$S-pulaB.jsonl"; done
cp kod/e05.env "$D/e05.env"
(cd "$D" && sha256sum *.jsonl *.txt e05.env > sumy.txt && grep -v "\.wzorce\.jsonl" sumy.txt > sumy-mac.txt)
mv "$D" dane/e05
cat dane/e05/sumy.txt
