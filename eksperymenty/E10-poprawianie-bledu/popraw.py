"""E10: czy model wyjściowy poprawia własny błąd po komunikacie sędziego (R620, bez modelu).

    popraw.py przygotuj WYJ        wybiera zadania i pisze N.jsonl, B.jsonl, K.jsonl (dla model.py, tryb „kod”)
    popraw.py licz WYJ             ocenia WYJ/{N,B,K}.odp.jsonl i liczy rozstrzygnięcie z karty

Zadanie wchodzi, gdy M0 nie rozwiązał go w żadnej z 4 prób w linii o najniższym numerze (wyniki/E07/base21…30).
Zmienne E07_BIN i E07_KOD jak w e07_sedzia.py.
"""
import gzip
import json
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get("E07_KOD", "/mnt/ssd/zakwas/kod"))
import e07_sedzia as sedzia
from e07_sedzia import sprawdz

E07 = "/mnt/ssd/zakwas/wyniki/E07"
KANDYDACI = "/mnt/ssd/zakwas/dane/e07/kandydaci.jsonl"
RAMIONA = ("N", "B", "K")
PROB = 4


def skrot(x, n=300):
    s = json.dumps(x, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + "..."


def komunikat(w, z):
    """To, co sędzia naprawdę wie o błędzie: jeden błąd kompilacji albo jeden nieprzechodzący test (najkrótszy)."""
    if w["werdykt"] == "kompilacja":
        return "It does not compile. First compiler error: " + w["szczegol"][:300]
    if w["werdykt"] != "ok":
        return {"sygnatura": "It does not contain a method with the required signature.",
                "czas": "It exceeds the time limit.",
                "niedozwolone": "It uses a class or API that is not allowed."}.get(w["werdykt"], "It crashes when executed.")
    zle = [(len(json.dumps(we)), i) for i, (we, a, b) in enumerate(zip(z["wejscia"], w["wyniki"], z["oczekiwane"], strict=True))
           if not sedzia.zgodny(a, b, z["zwraca"])]
    i = min(zle)[1]
    wynik = w["wyniki"][i]
    co = "throws " + wynik[1:300] if wynik.startswith("!") and wynik != "!null" else "returns " + wynik.lstrip("=!")[:300]
    return (f"It compiles but fails a test. For the arguments {skrot(z['wejscia'][i])[1:-1]} it {co}, "
            f"but the correct result is {skrot(z['oczekiwane'][i])}.")


def przygotuj(wyj):
    zad = {z["id"]: z for z in sprawdz.wczytaj(KANDYDACI)}
    bledne = {}
    widziane = set()
    for linia in range(21, 31):
        oceny, tu = {}, {}
        for o in sprawdz.wczytaj(f"{E07}/base{linia}/int.jsonl"):
            oceny.setdefault(o["id"], {})[int(o["proba"])] = o["dobrze"]
        with gzip.open(f"{E07}/base{linia}/answers.json.gz", "rt", encoding="utf-8") as f:
            wiersze = next(v for v in json.load(f).values() if isinstance(v, list) and v and "tekst" in v[0])
        for r in wiersze:
            if int(r["proba"]) == 0:
                tu[r["id"]] = r["tekst"]
        for i, p in oceny.items():
            assert len(p) == PROB, (linia, i, p)
            if i not in widziane and not any(p.values()):
                bledne[i] = tu[i]
        widziane |= oceny.keys()
    ids = sorted(bledne)
    prace = [sprawdz.praca(i, sprawdz.wytnij_kod(bledne[i]), zad[i]) for i in ids]
    wyn = sprawdz.uruchom(prace, 12)
    pliki = {r: [] for r in RAMIONA}
    for i in ids:
        z, kod = zad[i], sprawdz.wytnij_kod(bledne[i]).strip()
        prosba = f"{z['opis']}\n\nA previous attempt was:\n\n```csharp\n{kod}\n```\n\nThis attempt is wrong. "
        opis = {"N": z["opis"], "B": prosba + "Write a corrected method.",
                "K": prosba + komunikat(wyn[i], z) + " Write a corrected method."}
        for r in RAMIONA:
            pliki[r].append({"id": i, "sygnatura": z["sygnatura"], "opis": opis[r]})
    os.makedirs(wyj, exist_ok=True)
    for r, v in pliki.items():
        sprawdz.zapisz(v, f"{wyj}/{r}.jsonl")
    print("zadań", len(widziane), "nierozwiązanych w 4 próbach", len(ids))


def licz(wyj):
    zad = {z["id"]: z for z in sprawdz.wczytaj(KANDYDACI)}
    ids = [z["id"] for z in sprawdz.wczytaj(f"{wyj}/N.jsonl")]
    ok = {}
    for r in RAMIONA:
        odp = sprawdz.wczytaj(f"{wyj}/{r}.odp.jsonl")
        assert sorted((o["id"], o["proba"]) for o in odp) == sorted((i, p) for i in ids for p in range(PROB)), r
        oc = sedzia.ocen(zad, odp)
        sprawdz.zapisz([{k: v for k, v in o.items() if k != "tekst"} | {"dobrze": d, "kategoria": k2}
                        for o, (d, k2, _) in zip(odp, oc)], f"{wyj}/{r}.oceny.jsonl")
        ok[r] = {i: [False] * PROB for i in ids}
        for o, (d, _, _) in zip(odp, oc):
            ok[r][o["id"]][o["proba"]] = d
        print(r, "zadań z co najmniej jedną dobrą:", sum(any(v) for v in ok[r].values()), "/", len(ids),
              "| dobrych prób:", sum(map(sum, ok[r].values())), "| po pierwszej próbie:", sum(v[0] for v in ok[r].values()),
              "| uciętych:", sum(o["uciete"] for o in odp), "| tokenów:", sum(o["tokeny"] for o in odp))
    for a, b in (("K", "N"), ("K", "B"), ("B", "N")):
        d = [any(ok[a][i]) - any(ok[b][i]) for i in ids]
        plus, minus = d.count(1), d.count(-1)
        n, k = plus + minus, min(plus, minus)
        p = min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)
        los = random.Random(20261217)
        bs = sorted(100 * sum(los.choices(d, k=len(d))) / len(d) for _ in range(10000))
        print(f"{a}-{b}: {100 * sum(d) / len(d):+.2f} p.p. [{bs[249]:+.2f}; {bs[9749]:+.2f}], tylko {a} {plus}, tylko {b} {minus}, McNemar p={p:.4g}")


if __name__ == "__main__":
    {"przygotuj": przygotuj, "licz": licz}[sys.argv[1]](sys.argv[2])
