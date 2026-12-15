#!/usr/bin/env python3
"""Generator zadań „co wypisze program” (C#).

Każde zadanie to krótki program z instrukcjami najwyższego poziomu, który wypisuje jedną linię.
Generator NIE liczy odpowiedzi — robi to prawdziwy kompilator (wzorzec.py na R620).

Użycie:
    python3 generator.py --ziarno 1000 --na-komorke 40 --out zadania.jsonl

Zadanie i ma własny generator losowy zasiany napisem „ziarno:rodzina:poziom:i”, więc ten sam zestaw
argumentów daje zawsze ten sam plik. Powtórzone programy są pomijane.
"""
import argparse
import hashlib
import json
import random

RODZINY = ["arytm", "petle", "napisy", "kolekcje", "warunki"]
POZIOMY = [1, 2, 3]

SLOWA = [
    "kot", "dom", "las", "rower", "zamek", "burak", "chleb", "mleko", "okno", "ptak",
    "ryba", "stolik", "trawa", "woda", "zakwas", "maka", "piec", "noc", "dzien", "lampa",
    "banan", "kawa", "herbata", "sernik", "ogorek", "kapusta", "drozdze", "bochenek",
]
NAZWY_INT = ["a", "b", "c", "n", "k", "m", "p", "q", "t", "u", "v", "w"]


def nazwy(r, ile):
    return r.sample(NAZWY_INT, ile)


def lisc(r, zmienne, stale=(1, 9)):
    """Zmienna albo mała stała dodatnia."""
    if r.random() < 0.7:
        return r.choice(zmienne)
    return str(r.randint(*stale))


def wyrazenie(r, zmienne, glebokosc):
    """Wyrażenie całkowite. Dzielnikiem jest zawsze stała dodatnia, więc nie ma dzielenia przez zero."""
    if glebokosc == 0:
        return lisc(r, zmienne)
    op = r.choice(["+", "-", "*", "+", "-", "*", "/", "%"])
    lewa = wyrazenie(r, zmienne, glebokosc - 1)
    if op in ("/", "%"):
        prawa = str(r.randint(2, 7))
    else:
        prawa = wyrazenie(r, zmienne, glebokosc - 1 if r.random() < 0.5 else 0)
    if glebokosc > 1 or r.random() < 0.4:
        if any(o in lewa for o in "+-") and op in "*/%":
            lewa = f"({lewa})"
    if any(o in prawa for o in "+-*/%") and op in "-*":
        prawa = f"({prawa})"
    return f"{lewa} {op} {prawa}"


# ---------------------------------------------------------------- arytmetyka

def arytm(r, poziom):
    if poziom == 1:
        a, b = nazwy(r, 2)
        linie = [f"int {a} = {r.randint(2, 15)};", f"int {b} = {r.randint(2, 9)};"]
        op1 = r.choice(["+", "-", "*", "/", "%"])
        op2 = r.choice(["+", "-", "*"])
        linie.append(f"Console.WriteLine({a} {op1} {b} {op2} {r.randint(1, 9)});")
        return linie
    if poziom == 2:
        zm = nazwy(r, 3)
        linie = [f"int {z} = {r.randint(2, 20)};" for z in zm]
        linie.append(f"Console.WriteLine({wyrazenie(r, zm, 2)});")
        return linie
    zm = nazwy(r, 3)
    linie = [f"int {z} = {r.randint(2, 12)};" for z in zm]
    for _ in range(r.randint(3, 4)):
        cel = r.choice(zm)
        los = r.random()
        if los < 0.5:
            linie.append(f"{cel} = {wyrazenie(r, zm, 1)};")
        elif los < 0.8:
            linie.append(f"{cel} {r.choice(['+=', '-=', '*='])} {lisc(r, zm, (2, 5))};")
        else:
            linie.append(f"{cel} {r.choice(['/=', '%='])} {r.randint(2, 5)};")
    linie.append(f"Console.WriteLine({wyrazenie(r, zm, 1)});")
    return linie


# ---------------------------------------------------------------------- pętle

def petle(r, poziom):
    if poziom == 1:
        s = r.choice(["s", "sum", "acc"])
        start, krok = r.randint(0, 3), r.randint(1, 3)
        koniec = start + krok * r.randint(2, 5)
        cialo = r.choice([f"{s} += i;", f"{s} += i * {r.randint(2, 4)};", f"{s} -= i;", f"{s} += {r.randint(2, 6)};"])
        inkr = "i++" if krok == 1 else f"i += {krok}"
        return [
            f"int {s} = {r.randint(0, 10)};",
            f"for (int i = {start}; i <= {koniec}; {inkr})",
            "{",
            f"    {cialo}",
            "}",
            f"Console.WriteLine({s});",
        ]
    if poziom == 2:
        s = r.choice(["s", "sum", "acc"])
        n = r.randint(5, 9)
        k = r.randint(2, 4)
        wariant = r.randint(0, 2)
        if wariant == 0:
            cialo = [f"    if (i % {k} == {r.randint(0, k - 1)}) {s} += i;", f"    else {s} -= {r.randint(1, 3)};"]
        elif wariant == 1:
            cialo = [f"    {s} = ({s} * {r.randint(2, 3)} + i) % {r.randint(7, 13)};"]
        else:
            cialo = [f"    if ({s} > {r.randint(8, 15)}) {s} -= {r.randint(5, 9)};", f"    {s} += i * {r.randint(1, 3)};"]
        return [f"int {s} = {r.randint(0, 6)};", f"for (int i = 1; i <= {n}; i++)", "{", *cialo, "}", f"Console.WriteLine({s});"]
    wariant = r.randint(0, 3)
    if wariant == 0:
        n, m, k = r.randint(3, 5), r.randint(3, 5), r.randint(2, 4)
        return [
            "int c = 0;",
            f"for (int i = 1; i <= {n}; i++)",
            "{",
            f"    for (int j = i; j <= {m}; j++)",
            "    {",
            f"        if ((i + j) % {k} == 0) c += {r.choice(['1', 'i', 'j'])};",
            "    }",
            "}",
            "Console.WriteLine(c);",
        ]
    if wariant == 1:
        return [
            f"int x = {r.randint(3, 25)};",
            "int steps = 0;",
            f"while (x != 1 && steps < {r.randint(6, 12)})",
            "{",
            "    x = x % 2 == 0 ? x / 2 : 3 * x + 1;",
            "    steps++;",
            "}",
            f"Console.WriteLine({r.choice(['steps', 'x', 'x + steps'])});",
        ]
    if wariant == 2:
        t = [r.randint(-5, 20) for _ in range(r.randint(5, 7))]
        znak = r.choice([">", "<"])
        return [
            f"int[] t = {{ {', '.join(map(str, t))} }};",
            "int best = t[0];",
            "int idx = 0;",
            "for (int i = 1; i < t.Length; i++)",
            "{",
            f"    if (t[i] {znak} best) {{ best = t[i]; idx = i; }}",
            "}",
            f"Console.WriteLine({r.choice(['idx', 'best', 'best + idx', 'best * idx'])});",
        ]
    n = r.randint(100, 99999)
    if r.random() < 0.5:
        return [f"int n = {n};", "int s = 0;", "while (n > 0)", "{", "    s += n % 10;", "    n /= 10;", "}", "Console.WriteLine(s);"]
    return [
        f"int n = {n};",
        "int rev = 0;",
        "while (n > 0)",
        "{",
        "    rev = rev * 10 + n % 10;",
        "    n /= 10;",
        "}",
        f"Console.WriteLine(rev {r.choice(['+ 1', '% 100', '/ 10', '- 7'])});",
    ]


# --------------------------------------------------------------------- napisy

def napisy(r, poziom):
    if poziom == 1:
        s = r.choice(SLOWA)
        i = r.randint(0, len(s) - 1)
        dl = r.randint(1, len(s) - i)
        zn = r.choice(s)
        wyr = r.choice([
            "s.ToUpper()",
            f"s.Substring({i})",
            f"s.Substring({i}, {dl})",
            f"s.Replace('{zn}', '{r.choice('xyz')}')",
            f"s.IndexOf('{r.choice(s + 'xz')}')",
            f"s[{i}]",
            "s + s.Length",
            f"s.Contains(\"{s[i:i + 2] if r.random() < 0.6 else r.choice(['ab', 'ko', 'la'])}\")",
            f"s.StartsWith(\"{s[:2] if r.random() < 0.5 else r.choice(SLOWA)[:2]}\")",
            f"s.Length * {r.randint(2, 5)}",
            f"s.LastIndexOf('{zn}')",
        ])
        return [f"string s = \"{s}\";", f"Console.WriteLine({wyr});"]
    if poziom == 2:
        a, b = r.sample(SLOWA, 2)
        i = r.randint(0, len(a) - 1)
        j = r.randint(1, len(b))
        wyr = r.choice([
            f"(a + b).Substring({r.randint(1, len(a))}, {r.randint(2, len(b))}).ToUpper()",
            f"$\"{{a.Length}}-{{b.ToUpper()}}-{{a[{i}]}}\"",
            f"a.Replace(\"{r.choice(a)}\", b.Substring(0, {j}))",
            f"a.Substring({i}) + b[^1] + b.Length",
            f"a.PadLeft({len(a) + r.randint(1, 3)}, '*') + b.Substring({j - 1})",
            f"a.Insert({i}, b.Substring(0, {j}))",
            f"a.Remove({i}) + b.ToUpper()[{j - 1}]",
            f"(a + b).IndexOf('{r.choice(b)}') + a.Length",
            f"b.Substring(0, {j}).Length + a.LastIndexOf('{r.choice(a)}')",
            f"(a.Length > b.Length ? a : b).Substring({r.randint(0, 2)})",
        ])
        return [f"string a = \"{a}\";", f"string b = \"{b}\";", f"Console.WriteLine({wyr});"]
    wariant = r.randint(0, 4)
    s = r.choice(SLOWA)
    if wariant == 0:
        return [
            f"string s = \"{s}\";",
            "string r = \"\";",
            "foreach (char ch in s)",
            "{",
            f"    if (ch != '{r.choice(s)}') r = ch + r;",
            "}",
            "Console.WriteLine(r + r.Length);",
        ]
    if wariant == 1:
        czesci = r.sample(SLOWA, r.randint(3, 4))
        koniec = r.choice([
            "Array.Reverse(parts);\nConsole.WriteLine(string.Join(\"-\", parts));",
            "Console.WriteLine(string.Join(\"\", parts.Select(x => x.Length)));",
            "Console.WriteLine(string.Join(\"\", parts.Select(x => x[0])).ToUpper());",
            f"Console.WriteLine(parts[{r.randint(0, 2)}] + parts.Length + parts[^1][0]);",
        ])
        return [f"string[] parts = \"{','.join(czesci)}\".Split(',');", *koniec.split("\n")]
    if wariant == 2:
        return [
            f"string s = \"{s}\";",
            "int c = 0;",
            "foreach (char ch in s)",
            "{",
            "    if (\"aeiou\".Contains(ch)) c++;",
            "}",
            f"Console.WriteLine({r.choice(['c', 's.Length - c', 'c * 10 + s.Length'])});",
        ]
    if wariant == 3:
        return [
            f"string s = \"{s}{r.choice(SLOWA)}\";",
            "string r = \"\";",
            f"for (int i = {r.randint(0, 1)}; i < s.Length; i += {r.randint(2, 3)})",
            "{",
            "    r += char.ToUpper(s[i]);",
            "}",
            "Console.WriteLine(r);",
        ]
    wyr = r.choice([
        "new string(s.Reverse().ToArray()) + s.Length",
        "string.Join(\"\", s.OrderBy(x => x))",
        "s.Distinct().Count() * 10 + s.Length",
        f"string.Join(\"\", s.Where(x => x != '{r.choice(s)}')).ToUpper()",
        f"new string(s.Skip({r.randint(1, 2)}).Take({r.randint(2, 3)}).Reverse().ToArray())",
    ])
    return [f"string s = \"{s}\";", f"Console.WriteLine({wyr});"]


# ------------------------------------------------------------------- kolekcje

def lista(r, ile=None, lo=-9, hi=20):
    return [r.randint(lo, hi) for _ in range(ile or r.randint(4, 6))]


def kolekcje(r, poziom):
    xs = lista(r)
    dekl = f"var xs = new List<int> {{ {', '.join(map(str, xs))} }};"
    if poziom == 1:
        wyr = r.choice([
            "xs.Sum()",
            "xs.Max() - xs.Min()",
            f"xs.Count + xs[{r.randint(0, len(xs) - 1)}]",
            f"xs[{r.randint(0, len(xs) - 1)}] + xs[^1]",
            "xs.First() * xs.Last()",
            f"xs.Contains({r.choice(xs + [r.randint(-9, 20)])})",
            f"xs.IndexOf({r.choice(xs + [r.randint(-9, 20)])})",
            "xs.Max()",
            "xs.Min() * 2",
        ])
        return [dekl, f"Console.WriteLine({wyr});"]
    prog = r.randint(0, 10)
    k = r.randint(2, 4)
    if poziom == 2:
        wyr = r.choice([
            "xs.Where(x => x % 2 == 0).Sum()",
            f"xs.Count(x => x > {prog})",
            f"xs.Select(x => x * {k}).Max()",
            f"xs.OrderByDescending(x => x).ElementAt({r.randint(0, 3)})",
            f"string.Join(\",\", xs.Where(x => x > {prog})) + \"!\"",
            f"xs.Any(x => x % {k + 3} == 0)",
            f"xs.All(x => x > {r.randint(-9, 0)})",
            f"xs.Skip({r.randint(1, 2)}).Take({r.randint(2, 3)}).Sum()",
            "xs.Distinct().Count()",
            f"xs.Where(x => x < {prog}).Count() * {k}",
            f"xs.OrderBy(x => x).First() + xs.Count(x => x % {k} == 0)",
        ])
        return [dekl, f"Console.WriteLine({wyr});"]
    wariant = r.randint(0, 5)
    if wariant == 0:
        return [dekl, f"Console.WriteLine(string.Join(\",\", xs.Where(x => x > {prog - 5}).Select(x => x * {k}).OrderByDescending(x => x).Take({r.randint(2, 3)})) + \";\");"]
    if wariant == 1:
        return [dekl, f"Console.WriteLine(xs.Select((x, i) => x * {r.choice(['i', '(i + 1)', '(i % 2)'])}).Sum());"]
    if wariant == 2:
        return [dekl, f"Console.WriteLine(string.Join(\",\", xs.GroupBy(x => x % {k}).OrderBy(g => g.Key).Select(g => g.{r.choice(['Sum()', 'Count()', 'Max()'])})));"]
    if wariant == 3:
        return [dekl, f"Console.WriteLine(xs.Aggregate((a, b) => {r.choice(['a * 2 - b', 'a - b', 'a + b * 2', 'a > b ? a - b : b'])}));"]
    if wariant == 4:
        ys = lista(r, len(xs), 1, 6)
        return [dekl, f"var ys = new List<int> {{ {', '.join(map(str, ys))} }};", f"Console.WriteLine(xs.Zip(ys, (a, b) => a {r.choice(['*', '+', '-'])} b).{r.choice(['Sum()', 'Max()', 'Min()'])});"]
    slowa = [r.choice(SLOWA[:8]) for _ in range(r.randint(4, 6))]
    return [
        f"string[] words = {{ {', '.join(chr(34) + w + chr(34) for w in slowa)} }};",
        "var d = new Dictionary<string, int>();",
        "foreach (var w in words)",
        "{",
        f"    d[w] = d.GetValueOrDefault(w) + {r.choice(['1', 'w.Length'])};",
        "}",
        f"Console.WriteLine({r.choice(['d.Count', 'd.Values.Max()', 'd[words[0]] + d.Count', 'd.Values.Sum() - d.Count'])});",
    ]


# -------------------------------------------------------------------- warunki

def porownanie(r, zm):
    a = r.choice(zm)
    return r.choice([
        f"{a} {r.choice(['>', '<', '>=', '<=', '==', '!='])} {lisc(r, [z for z in zm if z != a] or zm, (1, 15))}",
        f"{a} % {r.randint(2, 4)} == {r.randint(0, 1)}",
        f"{a} * 2 {r.choice(['>', '<'])} {lisc(r, zm, (5, 20))}",
    ])


def warunki(r, poziom):
    if poziom == 1:
        a, b = nazwy(r, 2)
        dekl = [f"int {a} = {r.randint(1, 15)};", f"int {b} = {r.randint(1, 15)};"]
        if r.random() < 0.5:
            return [*dekl, f"if ({porownanie(r, [a, b])}) Console.WriteLine({wyrazenie(r, [a, b], 1)});", f"else Console.WriteLine({wyrazenie(r, [a, b], 1)});"]
        return [*dekl, f"Console.WriteLine({porownanie(r, [a, b])} ? \"{r.choice(['yes', 'A', 'low'])}\" : \"{r.choice(['no', 'B', 'high'])}\");"]
    if poziom == 2:
        zm = nazwy(r, 3)
        dekl = [f"int {z} = {r.randint(-3, 15)};" for z in zm]
        wariant = r.randint(0, 2)
        if wariant == 0:
            p1, p2 = sorted(r.sample(range(1, 14), 2))
            return [*dekl, f"string r = ({wyrazenie(r, zm, 1)}) switch {{ < {p1} => \"low\", < {p2} => \"mid\", _ => \"high\" }};", "Console.WriteLine(r);"]
        if wariant == 1:
            return [*dekl, f"bool ok = {porownanie(r, zm)} {r.choice(['&&', '||'])} {porownanie(r, zm)} {r.choice(['&&', '||'])} {porownanie(r, zm)};", "Console.WriteLine(ok);"]
        return [
            *dekl,
            f"if ({porownanie(r, zm)}) Console.WriteLine(\"A\" + {zm[0]});",
            f"else if ({porownanie(r, zm)}) Console.WriteLine(\"B\" + {zm[1]});",
            f"else Console.WriteLine(\"C\" + {zm[2]});",
        ]
    x, y = nazwy(r, 2)
    dekl = [f"int {x} = {r.randint(-3, 15)};", f"int {y} = {r.randint(1, 15)};"]
    wariant = r.randint(0, 2)
    if wariant == 0:
        p1, p2 = sorted(r.sample(range(3, 25), 2))
        return [
            *dekl,
            "string r;",
            f"if ({porownanie(r, [x, y])} && {porownanie(r, [x, y])}) r = \"A\";",
            f"else if ({porownanie(r, [x, y])} || {porownanie(r, [x, y])}) r = \"B\";",
            "else r = \"C\";",
            f"r += {porownanie(r, [x, y])} ? \"1\" : \"2\";",
            f"r += ({x} + {y}) switch {{ < {p1} => \"x\", < {p2} => \"y\", _ => \"z\" }};",
            "Console.WriteLine(r);",
        ]
    if wariant == 1:
        return [
            *dekl,
            f"string r = ({x} % 2, {y} % 3) switch",
            "{",
            "    (0, 0) => \"both\",",
            "    (0, _) => \"first\",",
            "    (_, 0) => \"second\",",
            "    _ => \"none\",",
            "};",
            f"Console.WriteLine(r + ({porownanie(r, [x, y])} ? {x} : {y}));",
        ]
    return [
        *dekl,
        f"bool f = {porownanie(r, [x, y])};",
        f"bool g = !({porownanie(r, [x, y])}) {r.choice(['&&', '||', '^'])} f;",
        f"int res = f ? (g ? {x} + {y} : {x} - {y}) : (g ? {y} * 2 : -{x});",
        "Console.WriteLine(res);",
    ]


GENERATORY = {"arytm": arytm, "petle": petle, "napisy": napisy, "kolekcje": kolekcje, "warunki": warunki}


def generuj(ziarno, na_komorke, wyklucz=frozenset()):
    """Zwraca listę zadań; `wyklucz` to skróty programów, których nie wolno powtórzyć."""
    zadania, widziane = [], set(wyklucz)
    for rodzina in RODZINY:
        for poziom in POZIOMY:
            ile, i = 0, 0
            while ile < na_komorke:
                if i > na_komorke * 200:
                    raise RuntimeError(f"za mało różnych zadań: {rodzina} poziom {poziom}")
                r = random.Random(f"{ziarno}:{rodzina}:{poziom}:{i}")
                i += 1
                kod = "\n".join(GENERATORY[rodzina](r, poziom))
                skrot = hashlib.sha256(kod.encode()).hexdigest()
                if skrot in widziane:
                    continue
                widziane.add(skrot)
                ile += 1
                zadania.append({
                    "id": f"z{ziarno}-{rodzina}-{poziom}-{ile:04d}",
                    "rodzina": rodzina,
                    "poziom": poziom,
                    "kod": kod,
                    "skrot": skrot,
                })
    return zadania


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ziarno", type=int, required=True)
    ap.add_argument("--na-komorke", type=int, required=True, help="liczba zadań na parę (rodzina, poziom)")
    ap.add_argument("--wyklucz", action="append", default=[], help="plik .jsonl z zadaniami, których nie wolno powtórzyć")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    wyklucz = set()
    for sciezka in args.wyklucz:
        with open(sciezka, encoding="utf-8") as f:
            wyklucz.update(json.loads(linia)["skrot"] for linia in f if linia.strip())
    zadania = generuj(args.ziarno, args.na_komorke, frozenset(wyklucz))
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for z in zadania:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    print(f"{len(zadania)} zadań -> {args.out}")


if __name__ == "__main__":
    main()
