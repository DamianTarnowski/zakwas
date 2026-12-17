#!/usr/bin/env python3
"""E07: kandydaci na różnorodne zadania C# z publicznego zbioru AceCode-87K (Python, licencja MIT).

    przygotuj.py KATALOG_PARQUET KATALOG_WYJSCIA --egzaminy questions.json mbpp-questions.json \
        --testy-egzaminow humaneval.parquet mbpp.parquet --szablony-nowe test-nowe.zadania.jsonl

Nie uruchamia żadnego cudzego kodu: asercje czyta jako dane (ast.literal_eval). Reguły są stałe i nie
zależą od wyników naszych modeli. Wynik: kandydaci.jsonl (z ukrytymi wejściami i oczekiwanymi wynikami)
i raport.json. Uruchamiać na R620.
"""
import argparse
import ast
import collections
import glob
import hashlib
import json
import math
import pathlib
import random
import re
import warnings

import pyarrow.parquet as pq

warnings.filterwarnings("ignore")
TYPY = {"int", "long", "bool", "string", "double", "int[]", "long[]", "double[]", "bool[]", "string[]", "int[][]", "string[][]"}
WYKLUCZONE = re.compile(
    r"python|lambda|\bnone\b|\bnull\b|dictionar|\bdict\b|tuple|\bset of\b|\bclass(es)?\b|valueerror|typeerror|\brais(e|es|ing)\b|exception|"
    r"\bimport\b|\blibrar|decorator|generator|\byield|\bregex|regular expression|numpy|pandas|\bprint|\bdef\b|\bself\b|\bfile\b|random|"
    r"\bjson\b|datetime|\bapi\b|floating[- ]point precision|\bany type\b|in[- ]place|\*args|\*\*kwargs|optional|default", re.I)
# Błąd znany z RP10 (druga największa różna wartość). Domieszka w E09 ma go nie uczyć wprost.
DRUGI = re.compile(r"\b(second|2nd|third|3rd|k-?th|kth|n-?th)[- ](\S+ ){0,3}(largest|smallest|highest|lowest|biggest|greatest|max\w*|min\w*)|"
                   r"\b(two|three|k|n|top) (\w+ )?(largest|smallest|highest|lowest)|runner[- ]up", re.I)
NIE_PARAMETR = {"True", "False", "None", "Solve", "str", "list", "dict", "set", "tuple", "float", "List"}
ZAREZERWOWANE = set("abstract as base bool break byte case catch char checked class const continue decimal default delegate do double else enum "
                    "event explicit extern false finally fixed float for foreach goto if implicit in int interface internal is lock long "
                    "namespace new null object operator out override params private protected public readonly ref return sbyte sealed short "
                    "sizeof stackalloc static string struct switch this throw true try typeof uint ulong unchecked unsafe ushort using "
                    "virtual void volatile while".split())


def typ(v):
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int" if -2**31 <= v < 2**31 else "long" if -2**63 <= v < 2**63 else None
    if isinstance(v, float):
        return "double" if math.isfinite(v) and abs(v) < 1e15 else None
    if isinstance(v, str):
        return "string" if v.isascii() and v.isprintable() else None
    if isinstance(v, list):
        s = {typ(x) for x in v}
        u = None if None in s else wspolny(s)
        return None if u is None else u + "[]"
    return None


def wspolny(s):
    """Jeden typ C# dla zbioru typów; „?” oznacza pustą listę, której typ ustalą inne testy."""
    s = set(s) - {"?"} or {"?"}
    if len(s) == 1:
        return next(iter(s))
    if s <= {"int", "long"}:
        return "long"
    if s <= {"int", "long", "double"}:
        return "double"
    if all(x.endswith("[]") for x in s):
        u = wspolny({x[:-2] for x in s})
        return None if u is None else u + "[]"
    return None


def asercje(teksty):
    nazwa, testy = None, {}
    for a in teksty:
        try:
            cialo = ast.parse(a.strip()).body
        except (SyntaxError, ValueError, MemoryError):
            return None
        if len(cialo) != 1 or not isinstance(cialo[0], ast.Assert):
            return None
        c = cialo[0].test
        if isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], (ast.Eq, ast.Is)):
            lewa, prawa = c.left, c.comparators[0]
        elif isinstance(c, ast.Call):
            lewa, prawa = c, ast.Constant(True)
        elif isinstance(c, ast.UnaryOp) and isinstance(c.op, ast.Not):
            lewa, prawa = c.operand, ast.Constant(False)
        else:
            return None
        if not (isinstance(lewa, ast.Call) and isinstance(lewa.func, ast.Name) and not lewa.keywords):
            return None
        if nazwa not in (None, lewa.func.id):
            return None
        nazwa = lewa.func.id
        try:
            arg, wynik = [ast.literal_eval(x) for x in lewa.args], ast.literal_eval(prawa)
            klucz = json.dumps(arg)
        except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
            return None
        if klucz in testy and repr(testy[klucz][1]) != repr(wynik):
            return None
        testy[klucz] = (arg, wynik)
    return (nazwa, list(testy.values())) if testy else None


def parametry(nazwa, opis, ile):
    """Nazwy parametrów z opisu, gdy podaje pełną sygnaturę; inaczej a, b, c, d."""
    for m in re.finditer(re.escape(nazwa) + r"\(([^()]*)\)", opis):
        n = [re.split(r"[:=]", x)[0].strip() for x in m.group(1).split(",")]
        if len(n) == ile == len(set(n)) and all(re.fullmatch(r"[A-Za-z_]\w*", x) and x not in ZAREZERWOWANE | NIE_PARAMETR for x in n):
            return n
    w_opisie = list(dict.fromkeys(x for x in re.findall(r"`([A-Za-z_]\w*)`", opis) if x != nazwa and x not in NIE_PARAMETR))
    if len(w_opisie) == ile and not ZAREZERWOWANE & set(w_opisie):
        return w_opisie
    return list("abcd")[:ile]


def opis_csharp(t, nazwa):
    t = re.sub(r"\b(a|the|your)?\s*Python (function|method|program)", lambda m: f"{m.group(1) or 'a'} {m.group(2)}", t)
    for a, b in [("List[List[int]]", "int[][]"), ("List[List[str]]", "string[][]"), ("List[int]", "int[]"), ("List[str]", "string[]"),
                 ("List[float]", "double[]"), ("List[bool]", "bool[]"), ("list[list[int]]", "int[][]"), ("list[list[str]]", "string[][]"), ("list[int]", "int[]"), ("list[str]", "string[]"),
                 ("list[float]", "double[]"), ("list[bool]", "bool[]")]:
        t = t.replace(a, b)
    # Nazwa będąca zwykłym słowem („sign”) zmienia się tylko tam, gdzie na pewno jest nazwą metody.
    n = re.escape(nazwa)
    t = re.sub(rf"\b{n}\b" if re.search(r"_|[a-z][A-Z]|\d", nazwa) else rf"(?<=[`'\"]){n}(?=[`'\"(])|\b{n}(?=\()", "Solve", t)
    t = re.sub(r"Solve\([^()]*\)(\s*->\s*[\w\[\]]+)?", lambda m: re.sub(r"\bstr\b", "string", re.sub(r"\bfloat\b", "double", m.group(0))), t)
    t = re.sub(r"\bTrue\b", "true", t)
    t = re.sub(r"\bFalse\b", "false", t)
    return re.sub(r"[ \t]+", " ", t).strip()


def zadanie(r, powod):
    w = asercje(r["test_cases"])
    if not w:
        return powod("asercje")
    nazwa, testy = w
    ile = len(testy[0][0])
    if any(len(a) != ile for a, _ in testy) or not 1 <= ile <= 4:
        return powod("parametry")
    typy = []
    for i in range(ile + 1):
        s = {typ(a[i] if i < ile else o) for a, o in testy}
        u = None if None in s else wspolny(s)
        if u not in TYPY:
            return powod("typ")
        typy.append(u)
    if len(testy) < 8:
        return powod("mniej niż 8 testów")
    if len({json.dumps(o) for _, o in testy}) < (2 if typy[-1] == "bool" else 3):
        return powod("mało różnych wyników")
    if len(json.dumps(testy)) > 6000 or any(len(json.dumps(o)) > 1500 for _, o in testy):
        return powod("za długie testy")
    proby = [x["pass_rate"] == 1.0 for x in r["inferences"]]
    if not any(proby):
        return powod("nikt nie rozwiązał w Pythonie")
    opis = opis_csharp(r["question"], nazwa)
    if not 80 <= len(opis) <= 900 or not opis.isascii() or "```" in opis:
        return powod("długość albo znaki opisu")
    if WYKLUCZONE.search(opis):
        return powod("opis zależny od Pythona")
    if DRUGI.search(opis):
        return powod("k-ta wartość")
    n = parametry(nazwa, r["question"], ile)
    syg = f"public static {typy[-1]} Solve({', '.join(a + ' ' + b for a, b in zip(typy, n))})"
    return {"zrodlo": r["id"], "grupa": r["source"], "nazwa": nazwa, "opis": opis, "sygnatura": syg, "param": typy[:-1], "zwraca": typy[-1],
            "wejscia": [a for a, _ in testy], "oczekiwane": [o for _, o in testy], "latwosc": round(sum(proby) / len(proby), 3)}


def goly(nazwa):
    return re.sub(r"[^a-z0-9]", "", nazwa.lower())


def slowa(t):
    return re.findall(r"[a-z0-9]+", t.lower())


def ciagi(t, n=8):
    w = slowa(t)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


STOP = set("a an the of to in is are be that this it its if or and for from by with as at on given give write function method your task you "
           "should which each all find check whether return returns using use create implement takes take input output".split())


def znaczace(t):
    return {re.sub(r"(ing|ed|es|s)$", "", w) for w in slowa(t) if w not in STOP and len(w) > 1}


def testy_egzaminow(sciezki):
    """Pary (wejście, wynik) z oryginalnych testów HumanEval i MBPP, czytane jako dane, bez uruchamiania."""
    zbior, ile = collections.defaultdict(set), 0
    for p in sciezki:
        for nr, r in enumerate(pq.read_table(p).to_pylist()):
            kod = r["test"] if "test" in r else "\n".join(r["test_list"])
            try:
                drzewo = ast.parse(kod)
            except SyntaxError:
                continue
            for w in ast.walk(drzewo):
                if isinstance(w, ast.Assert):
                    t = asercje([ast.unparse(ast.Assert(w.test, None))])
                    try:
                        klucz = json.dumps(t[1][0]) if t else None
                    except TypeError:  # zbiory, bajty, krotki jako klucze: takich typów i tak nie bierzemy
                        klucz = None
                    if klucz:
                        zbior[klucz].add(f"{p}:{nr}")
                        ile += 1
    return zbior, ile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("wyjscie", type=pathlib.Path)
    ap.add_argument("--egzaminy", nargs="+", required=True)
    ap.add_argument("--testy-egzaminow", nargs="+", required=True)
    ap.add_argument("--szablony-nowe", required=True)
    a = ap.parse_args()
    odrzucone, zadania = collections.Counter(), []
    for p in sorted(glob.glob(a.parquet + "/*.parquet")):
        for r in pq.read_table(p, columns=["id", "source", "question", "test_cases", "inferences"]).to_pylist():
            z = zadanie(r, lambda k: odrzucone.update([k]))
            if z:
                zadania.append(z)
    przed = len(zadania)

    # Cudze egzaminy: ta sama nazwa metody, wspólne 8 kolejnych słów (poza utartymi zwrotami) albo opis
    # zawierający prawie wszystkie znaczące słowa krótkiego opisu z egzaminu.
    # Utarty zwrot to taki, który występuje przy ponad 20 różnych nazwach metod (a nie w 20 kopiach jednego zadania).
    uzycia = collections.defaultdict(set)
    for z in zadania:
        for f in ciagi(z["opis"]):
            uzycia[f].add(goly(z["nazwa"]))
    nazwy, frazy, tresci = set(), set(), []
    pary, par = testy_egzaminow(a.testy_egzaminow)
    # Nowe szablony RP10: domieszka w E09 ma ich nie uczyć wprost.
    for q in (json.loads(x) for x in open(a.szablony_nowe, encoding="utf-8")):
        tresci.append(znaczace(re.sub(r"\d+|'\w'", "", q["opis"])))
    for p in a.egzaminy:
        for q in json.load(open(p, encoding="utf-8")):
            nazwy.add(goly(q["name"]))
            tekst = opis_csharp(re.split(r">>>|\bExamples?\b|\bFor example\b|\bNote\b|\bInput\b", q["text"], flags=re.I)[0], q["name"])
            frazy |= {f for f in ciagi(tekst) if len(uzycia[f]) <= 20}
            t = znaczace(tekst)
            if len(t) >= 3:
                tresci.append(t)
    czyste = []
    for z in zadania:
        t = znaczace(z["opis"])
        if goly(z["nazwa"]) in nazwy:
            odrzucone["nazwa z cudzego egzaminu"] += 1
        elif ciagi(z["opis"]) & frazy:
            odrzucone["zdanie z cudzego egzaminu"] += 1
        elif any(len(e & t) >= 0.8 * len(e) for e in tresci):
            odrzucone["treść jak w cudzym egzaminie albo nowym szablonie RP10"] += 1
        elif max(collections.Counter(k for w in zip(z["wejscia"], z["oczekiwane"]) for k in pary.get(json.dumps(w), ())).values(), default=0) >= 2:
            odrzucone["testy jak w cudzym egzaminie"] += 1
        else:
            czyste.append(z)

    # Powtórki: kolejność losowa, zadanie wchodzi, jeśli nie powtarza żadnego już przyjętego. Powtórka to ta sama
    # nazwa, te same wyniki na wspólnych wejściach (co najmniej 3 i 40% testów) albo wspólne zdania opisu (30%).
    los = random.Random(20261217)
    los.shuffle(czyste)
    zajete, po_tescie, po_frazie, wybrane = set(), collections.defaultdict(list), collections.defaultdict(list), []
    uzycia = collections.defaultdict(set)
    for z in czyste:
        for f in ciagi(z["opis"], 6):
            uzycia[f].add(goly(z["nazwa"]))
    for z in czyste:
        testy = {json.dumps([w, o]) for w, o in zip(z["wejscia"], z["oczekiwane"])}
        f6 = {f for f in ciagi(z["opis"], 6) if len(uzycia[f]) <= 40}
        wsp = collections.Counter(i for t in testy for i in po_tescie[t])
        wsf = collections.Counter(i for f in f6 for i in po_frazie[f])
        if goly(z["nazwa"]) in zajete:
            odrzucone["powtórka: nazwa"] += 1
        elif any(n >= 3 and n >= 0.4 * min(len(testy), len(wybrane[i]["wejscia"])) for i, n in wsp.items()):
            odrzucone["powtórka: te same wyniki"] += 1
        elif any(n >= 0.3 * min(len(f6), wybrane[i]["_f6"]) for i, n in wsf.items()):
            odrzucone["powtórka: opis"] += 1
        else:
            z["_f6"] = len(f6)
            zajete.add(goly(z["nazwa"]))
            for t in testy:
                po_tescie[t].append(len(wybrane))
            for f in f6:
                po_frazie[f].append(len(wybrane))
            wybrane.append(z)
    for z in wybrane:
        del z["_f6"]
    for i, z in enumerate(wybrane):
        z["id"] = f"e07-{i:05d}"
        z["skrot"] = hashlib.sha256((z["sygnatura"] + "\n" + z["opis"]).encode()).hexdigest()
    assert len({z["skrot"] for z in wybrane}) == len(wybrane)
    a.wyjscie.mkdir(parents=True, exist_ok=True)
    with open(a.wyjscie / "kandydaci.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for z in wybrane:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    lat = sorted(z["latwosc"] for z in wybrane)
    raport = {"po_regulach": przed, "par_testow_z_egzaminow": par, "bez_egzaminow": len(czyste), "kandydaci": len(wybrane),
              "odrzucone": dict(odrzucone.most_common()), "zrodla": collections.Counter(z["grupa"] for z in wybrane),
              "typy_wyniku": collections.Counter(z["zwraca"] for z in wybrane).most_common(),
              "latwosc_decyle": [lat[len(lat) * k // 10] for k in range(1, 10)],
              "sha256": hashlib.sha256((a.wyjscie / "kandydaci.jsonl").read_bytes()).hexdigest()}
    (a.wyjscie / "raport.json").write_text(json.dumps(raport, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(raport, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
