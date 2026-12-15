#!/usr/bin/env python3
"""Generator zadań „co wypisze program” (C#), wersja 2 (od E1).

Każde zadanie to krótki program z instrukcjami najwyższego poziomu, który wypisuje jedną linię.
Generator NIE liczy odpowiedzi — robi to prawdziwy kompilator (wzorzec.py na R620).

Różnice wobec wersji z E00 (eksperymenty/E00-rozruch w historii gita):
- każde zadanie ma pole „szablon”; część szablonów jest oznaczona jako „tylko test” i nigdy nie trafia
  do pul treningowych (pomiar przeniesienia na nowe szablony);
- nie ma zadań, których odpowiedź należy do dziedziny 2–3 wartości (True/False, tak/nie), bo cztery
  losowane próby trafiałyby je zgadywaniem.

Użycie:
    python3 generator.py --ziarno 2001 --na-komorke 80 --podzial trening --out pula.jsonl
    python3 generator.py --ziarno 9001 --na-komorke 40 --podzial test-znane --out test-znane.jsonl
    python3 generator.py --ziarno 9002 --na-komorke 20 --podzial test-nowe  --out test-nowe.jsonl
    python3 generator.py --lista      # spis szablonów

Zadanie i ma własny generator losowy zasiany napisem „ziarno:rodzina:poziom:i”, więc te same argumenty
dają zawsze ten sam plik. Powtórzone programy są pomijane, podobnie programy z plików --wyklucz.
"""
import argparse
import hashlib
import json
import random

# Wersja szablonów. 2: stan z E00b–E1. 3 (od E02): szersza przestrzeń szablonu petle-3-zagniezdzone
# (w wersji 2 ma on tylko 81 różnych programów). Domyślna zostaje 2, żeby dawne pliki dało się odtworzyć.
WERSJA = 2

RODZINY = ["arytm", "petle", "napisy", "kolekcje", "warunki"]
POZIOMY = [1, 2, 3]

SLOWA = [
    "kot", "dom", "las", "rower", "zamek", "burak", "chleb", "mleko", "okno", "ptak",
    "ryba", "stolik", "trawa", "woda", "zakwas", "maka", "piec", "noc", "dzien", "lampa",
    "banan", "kawa", "herbata", "sernik", "ogorek", "kapusta", "drozdze", "bochenek",
    "miska", "sito", "garnek", "talerz", "widelec", "kubek", "dzbanek", "fartuch", "blacha",
    "ciasto", "skorka", "kromka", "maslo", "miod", "sol", "cukier", "jajko", "orzech",
    "sliwka", "jablko", "gruszka", "wisnia", "malina", "porzeczka", "rabarbar", "koper",
    "czosnek", "cebula", "marchew", "pietruszka", "seler", "fasola", "groch", "kasza",
]
NAZWY_INT = ["a", "b", "c", "n", "k", "m", "p", "q", "t", "u", "v", "w"]

SZABLONY = {}  # (rodzina, poziom) -> [(nazwa, tylko_test, funkcja)]


def szablon(rodzina, poziom, nazwa, tylko_test=False):
    def dekorator(f):
        SZABLONY.setdefault((rodzina, poziom), []).append((f"{rodzina}-{poziom}-{nazwa}", tylko_test, f))
        return f
    return dekorator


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
    if any(o in lewa for o in "+-") and op in "*/%":
        lewa = f"({lewa})"
    if any(o in prawa for o in "+-*/%") and op in "-*":
        prawa = f"({prawa})"
    return f"{lewa} {op} {prawa}"


def porownanie(r, zm):
    a = r.choice(zm)
    return r.choice([
        f"{a} {r.choice(['>', '<', '>=', '<=', '==', '!='])} {lisc(r, [z for z in zm if z != a] or zm, (1, 15))}",
        f"{a} % {r.randint(2, 4)} == {r.randint(0, 1)}",
        f"{a} * 2 {r.choice(['>', '<'])} {lisc(r, zm, (5, 20))}",
    ])


def dekl(r, zm, lo=2, hi=15):
    return [f"int {z} = {r.randint(lo, hi)};" for z in zm]


def lista_int(r, ile=None, lo=-9, hi=20):
    return [r.randint(lo, hi) for _ in range(ile or r.randint(4, 6))]


def dekl_listy(xs, nazwa="xs"):
    return f"var {nazwa} = new List<int> {{ {', '.join(map(str, xs))} }};"


def wypisz(wyr):
    return f"Console.WriteLine({wyr});"


# ---------------------------------------------------------------- arytmetyka

@szablon("arytm", 1, "dwa-dzialania")
def _(r):
    a, b = nazwy(r, 2)
    return [*dekl(r, [a, b]), wypisz(f"{a} {r.choice('+-*/%')} {b} {r.choice('+-*')} {r.randint(1, 9)}")]


@szablon("arytm", 1, "nawias")
def _(r):
    a, b = nazwy(r, 2)
    return [*dekl(r, [a, b]), wypisz(f"({a} {r.choice('+-')} {b}) {r.choice('*/%')} {r.randint(2, 9)}")]


@szablon("arytm", 1, "abs", tylko_test=True)
def _(r):
    a, b = nazwy(r, 2)
    return [*dekl(r, [a, b], 1, 20), wypisz(f"Math.Abs({a} - {b}) {r.choice('+*')} {r.randint(2, 6)}")]


@szablon("arytm", 2, "drzewo")
def _(r):
    zm = nazwy(r, 3)
    return [*dekl(r, zm, 2, 20), wypisz(wyrazenie(r, zm, 2))]


@szablon("arytm", 2, "minmax")
def _(r):
    a, b, c = nazwy(r, 3)
    return [*dekl(r, [a, b, c], 1, 20), wypisz(f"Math.Max({a}, {b}) {r.choice('+-*')} Math.Min({b}, {c}) {r.choice('+-')} {r.randint(1, 9)}")]


@szablon("arytm", 2, "inkrementacja", tylko_test=True)
def _(r):
    a, b = nazwy(r, 2)
    lewa = r.choice([f"{a}++", f"++{a}", f"{a}--", f"--{a}"])
    prawa = r.choice([f"{b}++", f"++{b}", f"--{b}"])
    return [*dekl(r, [a, b]), f"int r = {lewa} {r.choice('+-*')} {prawa};", wypisz(f"r + {a} {r.choice('+-*')} {b}")]


@szablon("arytm", 3, "przypisania")
def _(r):
    zm = nazwy(r, 3)
    linie = dekl(r, zm, 2, 12)
    for _i in range(r.randint(3, 4)):
        cel = r.choice(zm)
        los = r.random()
        if los < 0.5:
            linie.append(f"{cel} = {wyrazenie(r, zm, 1)};")
        elif los < 0.8:
            linie.append(f"{cel} {r.choice(['+=', '-=', '*='])} {lisc(r, zm, (2, 5))};")
        else:
            linie.append(f"{cel} {r.choice(['/=', '%='])} {r.randint(2, 5)};")
    linie.append(wypisz(wyrazenie(r, zm, 1)))
    return linie


@szablon("arytm", 3, "zamiana")
def _(r):
    a, b, c = nazwy(r, 3)
    return [
        *dekl(r, [a, b, c], 2, 12),
        f"int tmp = {a};",
        f"{a} = {b} {r.choice('+-*')} {r.randint(2, 4)};",
        f"{b} = tmp {r.choice('+-')} {c};",
        f"{c} = {a} {r.choice('+-')} {b};",
        wypisz(f"{a} {r.choice('+-')} {b} {r.choice('+-*')} {c}"),
    ]


@szablon("arytm", 3, "bitowe", tylko_test=True)
def _(r):
    a, b = nazwy(r, 2)
    return [
        *dekl(r, [a, b], 3, 20),
        f"int x = {a} {r.choice(['&', '|', '^'])} {b};",
        f"int y = {r.choice([a, b])} {r.choice(['<<', '>>'])} {r.randint(1, 2)};",
        wypisz(f"x {r.choice('+-')} y"),
    ]


# ---------------------------------------------------------------------- pętle

@szablon("petle", 1, "suma-for")
def _(r):
    s = r.choice(["s", "sum", "acc"])
    start, krok = r.randint(0, 3), r.randint(1, 3)
    koniec = start + krok * r.randint(2, 5)
    cialo = r.choice([f"{s} += i;", f"{s} += i * {r.randint(2, 4)};", f"{s} -= i;", f"{s} += {r.randint(2, 6)};"])
    inkr = "i++" if krok == 1 else f"i += {krok}"
    return [f"int {s} = {r.randint(0, 10)};", f"for (int i = {start}; i <= {koniec}; {inkr})", "{", f"    {cialo}", "}", wypisz(s)]


@szablon("petle", 1, "odliczanie")
def _(r):
    krok = r.randint(1, 3)
    start = krok * r.randint(2, 5) + r.randint(0, 2)
    dekr = "i--" if krok == 1 else f"i -= {krok}"
    return [f"int s = {r.randint(0, 10)};", f"for (int i = {start}; i > 0; {dekr})", "{", f"    s {r.choice(['+=', '-='])} i;", "}", wypisz("s")]


@szablon("petle", 1, "while-licznik", tylko_test=True)
def _(r):
    krok = r.randint(1, 3)
    return [
        f"int s = {r.randint(0, 5)};",
        "int i = 0;",
        f"while (i < {r.randint(4, 10)})",
        "{",
        f"    s += {r.choice(['i', str(r.randint(2, 5)), 'i + 1'])};",
        f"    i += {krok};",
        "}",
        wypisz(r.choice(["s", "s + i"])),
    ]


@szablon("petle", 2, "warunek-modulo")
def _(r):
    k = r.randint(2, 4)
    return [
        f"int s = {r.randint(0, 6)};",
        f"for (int i = 1; i <= {r.randint(5, 9)}; i++)",
        "{",
        f"    if (i % {k} == {r.randint(0, k - 1)}) s += i;",
        f"    else s -= {r.randint(1, 3)};",
        "}",
        wypisz("s"),
    ]


@szablon("petle", 2, "reszta")
def _(r):
    return [
        f"int s = {r.randint(0, 6)};",
        f"for (int i = 1; i <= {r.randint(5, 9)}; i++)",
        "{",
        f"    s = (s * {r.randint(2, 3)} + i) % {r.randint(7, 13)};",
        "}",
        wypisz("s"),
    ]


@szablon("petle", 2, "prog")
def _(r):
    return [
        f"int s = {r.randint(0, 6)};",
        f"for (int i = 1; i <= {r.randint(5, 9)}; i++)",
        "{",
        f"    if (s > {r.randint(8, 15)}) s -= {r.randint(5, 9)};",
        f"    s += i * {r.randint(1, 3)};",
        "}",
        wypisz("s"),
    ]


@szablon("petle", 2, "break", tylko_test=True)
def _(r):
    return [
        f"int s = {r.randint(0, 4)};",
        "int i;",
        f"for (i = 1; i <= {r.randint(6, 10)}; i++)",
        "{",
        f"    if (s > {r.randint(8, 20)}) break;",
        f"    s += i * {r.randint(1, 3)};",
        "}",
        wypisz(r.choice(["s", "i", "s + i", "s - i"])),
    ]


@szablon("petle", 3, "zagniezdzone")
def _(r):
    if WERSJA >= 3:
        # Granica wewnętrzna nie jest mniejsza od zewnętrznej, więc nie ma obiegów zewnętrznych bez pracy.
        a = r.randint(3, 5)
        b = r.randint(a, 5)
        m = r.randint(2, 4)
        return [
            f"int c = {r.randint(0, 9)};",
            f"for (int i = 1; i <= {a}; i++)",
            "{",
            f"    for (int j = i; j <= {b}; j++)",
            "    {",
            f"        if ((i + j) % {m} == {r.randint(0, m - 1)}) c += {r.choice(['1', 'i', 'j'])};",
            "    }",
            "}",
            wypisz("c"),
        ]
    return [
        "int c = 0;",
        f"for (int i = 1; i <= {r.randint(3, 5)}; i++)",
        "{",
        f"    for (int j = i; j <= {r.randint(3, 5)}; j++)",
        "    {",
        f"        if ((i + j) % {r.randint(2, 4)} == 0) c += {r.choice(['1', 'i', 'j'])};",
        "    }",
        "}",
        wypisz("c"),
    ]


@szablon("petle", 3, "collatz")
def _(r):
    return [
        f"int x = {r.randint(3, 25)};",
        "int steps = 0;",
        f"while (x != 1 && steps < {r.randint(6, 12)})",
        "{",
        "    x = x % 2 == 0 ? x / 2 : 3 * x + 1;",
        "    steps++;",
        "}",
        wypisz(r.choice(["steps", "x", "x + steps"])),
    ]


@szablon("petle", 3, "maks-tablicy")
def _(r):
    t = [r.randint(-5, 20) for _ in range(r.randint(5, 7))]
    return [
        f"int[] t = {{ {', '.join(map(str, t))} }};",
        "int best = t[0];",
        "int idx = 0;",
        "for (int i = 1; i < t.Length; i++)",
        "{",
        f"    if (t[i] {r.choice(['>', '<'])} best) {{ best = t[i]; idx = i; }}",
        "}",
        wypisz(r.choice(["idx", "best", "best + idx", "best * idx"])),
    ]


@szablon("petle", 3, "cyfry-suma")
def _(r):
    return [f"int n = {r.randint(100, 99999)};", "int s = 0;", "while (n > 0)", "{", f"    s += n % 10{r.choice(['', ' * 2', ' + 1'])};", "    n /= 10;", "}", wypisz("s")]


@szablon("petle", 3, "cyfry-odwroc")
def _(r):
    return [
        f"int n = {r.randint(100, 99999)};",
        "int rev = 0;",
        "while (n > 0)",
        "{",
        "    rev = rev * 10 + n % 10;",
        "    n /= 10;",
        "}",
        wypisz(f"rev {r.choice(['+ 1', '% 100', '/ 10', '- 7'])}"),
    ]


@szablon("petle", 3, "fibonacci", tylko_test=True)
def _(r):
    return [
        f"int a = {r.randint(0, 3)};",
        f"int b = {r.randint(1, 4)};",
        f"for (int i = 0; i < {r.randint(3, 7)}; i++)",
        "{",
        f"    int t = a + b{r.choice(['', ' + 1', ' - 1'])};",
        "    a = b;",
        "    b = t;",
        "}",
        wypisz(r.choice(["b", "a + b", "b - a"])),
    ]


# --------------------------------------------------------------------- napisy

def _n1(nazwa, f, tylko_test=False):
    @szablon("napisy", 1, nazwa, tylko_test)
    def _(r):
        s = r.choice(SLOWA)
        return [f"string s = \"{s}\";", wypisz(f(r, s))]


def _poz(r, s):
    i = r.randint(0, len(s) - 1)
    return i, r.randint(1, len(s) - i)


_n1("toupper", lambda r, s: r.choice(["s.ToUpper()", "s.ToUpper() + s.Length", f"s.ToUpper()[{r.randint(0, len(s) - 1)}] + s"]))
_n1("substring1", lambda r, s: f"s.Substring({r.randint(1, len(s) - 1)}) + {r.choice(['s.Length', 's[0]', 's.ToUpper()'])}")
_n1("substring2", lambda r, s: "s.Substring({}, {}) + s.Length".format(*_poz(r, s)))
_n1("replace", lambda r, s: f"s.Replace('{r.choice(s)}', '{r.choice('xyz')}') + {r.randint(1, 9)}")
_n1("indexof", lambda r, s: f"s.IndexOf('{r.choice(s + 'xz')}') {r.choice('+*')} {r.randint(2, 9)} + s.Length")
_n1("znak", lambda r, s: f"s[{r.randint(0, len(s) - 1)}] + s.Substring({r.randint(1, len(s) - 1)})")
_n1("dlugosc", lambda r, s: f"s + s.Length * {r.randint(2, 5)}")
_n1("lastindexof", lambda r, s: f"s.LastIndexOf('{r.choice(s)}') {r.choice('+*')} {r.randint(2, 9)} - s.Length")
_n1("wielka-pierwsza", lambda r, s: f"char.ToUpper(s[{r.choice([0, len(s) - 1])}]) + s.Substring(1)", tylko_test=True)
_n1("remove", lambda r, s: "s.Remove({}, {}) + s.Length".format(*_poz(r, s)), tylko_test=True)


def _n2(nazwa, f, tylko_test=False):
    @szablon("napisy", 2, nazwa, tylko_test)
    def _(r):
        a, b = r.sample(SLOWA, 2)
        return [f"string a = \"{a}\";", f"string b = \"{b}\";", wypisz(f(r, a, b))]


_n2("substr-upper", lambda r, a, b: f"(a + b).Substring({r.randint(1, len(a))}, {r.randint(2, len(b))}).ToUpper()")
_n2("interpolacja", lambda r, a, b: f"$\"{{a.Length}}-{{b.ToUpper()}}-{{a[{r.randint(0, len(a) - 1)}]}}\"")
_n2("replace-sub", lambda r, a, b: f"a.Replace(\"{r.choice(a)}\", b.Substring(0, {r.randint(1, len(b))}))")
_n2("koniec", lambda r, a, b: f"a.Substring({r.randint(0, len(a) - 1)}) + b[^1] + b.Length")
_n2("padleft", lambda r, a, b: f"a.PadLeft({len(a) + r.randint(1, 3)}, '*') + b.Substring({r.randint(0, len(b) - 1)})")
_n2("insert", lambda r, a, b: f"a.Insert({r.randint(0, len(a) - 1)}, b.Substring(0, {r.randint(1, len(b))}))")
_n2("remove", lambda r, a, b: f"a.Remove({r.randint(0, len(a) - 1)}) + b.ToUpper()[{r.randint(0, len(b) - 1)}] + a.Length")
_n2("indexof-suma", lambda r, a, b: f"(a + b).IndexOf('{r.choice(b)}') * {r.randint(2, 5)} + a.Length")
_n2("dluzszy", lambda r, a, b: f"(a.Length > b.Length ? a : b).Substring({r.randint(0, 2)}) + (a.Length + b.Length)")
_n2("join", lambda r, a, b: f"string.Join(\"{r.choice('+-/')}\", b, a.ToUpper(), b.Length)", tylko_test=True)
_n2("przeplot", lambda r, a, b: f"\"\" + a[0] + b[0] + a[^1] + b[^1] + (a + b).Length", tylko_test=True)


@szablon("napisy", 3, "odwroc-filtr")
def _(r):
    s = r.choice(SLOWA)
    return [f"string s = \"{s}\";", "string r = \"\";", "foreach (char ch in s)", "{", f"    if (ch != '{r.choice(s)}') r = ch + r;", "}", wypisz("r + r.Length")]


@szablon("napisy", 3, "split-reverse")
def _(r):
    czesci = r.sample(SLOWA, r.randint(3, 4))
    return [f"string[] parts = \"{','.join(czesci)}\".Split(',');", "Array.Reverse(parts);", wypisz(f"string.Join(\"{r.choice('-+')}\", parts)")]


@szablon("napisy", 3, "split-dlugosci")
def _(r):
    czesci = r.sample(SLOWA, r.randint(3, 5))
    return [f"string[] parts = \"{','.join(czesci)}\".Split(',');", wypisz("string.Join(\"\", parts.Select(x => x.Length))")]


@szablon("napisy", 3, "split-inicjaly")
def _(r):
    czesci = r.sample(SLOWA, r.randint(3, 5))
    return [f"string[] parts = \"{' '.join(czesci)}\".Split(' ');", wypisz(f"string.Join(\"\", parts.Select(x => x[{r.choice(['0', '^1'])}])).ToUpper()")]


@szablon("napisy", 3, "split-indeks")
def _(r):
    czesci = r.sample(SLOWA, r.randint(3, 4))
    return [f"string[] parts = \"{','.join(czesci)}\".Split(',');", wypisz(f"parts[{r.randint(0, 2)}] + parts.Length + parts[^1][0]")]


@szablon("napisy", 3, "samogloski")
def _(r):
    s = r.choice(SLOWA) + r.choice(SLOWA)
    return [
        f"string s = \"{s}\";",
        "int c = 0;",
        "foreach (char ch in s)",
        "{",
        "    if (\"aeiou\".Contains(ch)) c++;",
        "}",
        wypisz(r.choice(["c * 10 + s.Length", "s.Length - c + s.Substring(0, 2)", "c + s.Substring(s.Length - 2)"])),
    ]


@szablon("napisy", 3, "co-drugi")
def _(r):
    return [
        f"string s = \"{r.choice(SLOWA)}{r.choice(SLOWA)}\";",
        "string r = \"\";",
        f"for (int i = {r.randint(0, 1)}; i < s.Length; i += {r.randint(2, 3)})",
        "{",
        "    r += char.ToUpper(s[i]);",
        "}",
        wypisz("r"),
    ]


def _n3_linq(nazwa, f, tylko_test=False):
    @szablon("napisy", 3, nazwa, tylko_test)
    def _(r):
        s = r.choice(SLOWA)
        return [f"string s = \"{s}\";", wypisz(f(r, s))]


_n3_linq("linq-reverse", lambda r, s: "new string(s.Reverse().ToArray()) + s.Length")
_n3_linq("linq-orderby", lambda r, s: f"string.Join(\"\", s.{r.choice(['OrderBy', 'OrderByDescending'])}(x => x))")
_n3_linq("linq-distinct", lambda r, s: "string.Join(\"\", s.Distinct()) + s.Distinct().Count()")
_n3_linq("linq-where", lambda r, s: f"string.Join(\"\", s.Where(x => x != '{r.choice(s)}')).ToUpper() + s.Length")
_n3_linq("linq-skip", lambda r, s: f"new string(s.Skip({r.randint(1, 2)}).Take({r.randint(2, 3)}).Reverse().ToArray()) + s[0]")
_n3_linq("linq-count", lambda r, s: f"s.Count(x => x == '{r.choice(s)}') * 10 + s.Count(x => x > '{r.choice('hkm')}') + s", tylko_test=True)


@szablon("napisy", 3, "stringbuilder", tylko_test=True)
def _(r):
    s = r.choice(SLOWA)
    return [
        f"string s = \"{s}\";",
        "var sb = new System.Text.StringBuilder();",
        "for (int i = 0; i < s.Length; i++)",
        "{",
        f"    if (i % 2 == {r.randint(0, 1)}) sb.Append(s[i]);",
        "    else sb.Append(i);",
        "}",
        wypisz("sb.ToString()"),
    ]


# ------------------------------------------------------------------- kolekcje

def _k(poziom, nazwa, f, tylko_test=False):
    @szablon("kolekcje", poziom, nazwa, tylko_test)
    def _(r):
        xs = lista_int(r)
        return [dekl_listy(xs), wypisz(f(r, xs))]


_k(1, "sum", lambda r, xs: f"xs.Sum() {r.choice('+-')} xs[{r.randint(0, len(xs) - 1)}]")
_k(1, "rozstep", lambda r, xs: "xs.Max() - xs.Min()")
_k(1, "count-plus", lambda r, xs: f"xs.Count * {r.randint(2, 5)} + xs[{r.randint(0, len(xs) - 1)}]")
_k(1, "indeksy", lambda r, xs: f"xs[{r.randint(0, len(xs) - 1)}] {r.choice('+-*')} xs[^{r.randint(1, 2)}]")
_k(1, "first-last", lambda r, xs: f"xs.First() {r.choice('+-*')} xs.Last()")
_k(1, "indexof", lambda r, xs: f"xs.IndexOf({r.choice(xs + [r.randint(-9, 20)])}) * {r.randint(2, 5)} + xs.Count")
_k(1, "max-min", lambda r, xs: f"xs.{r.choice(['Max', 'Min'])}() * {r.randint(2, 4)} + xs[0]")
_k(1, "srednia", lambda r, xs: f"xs.Sum() / xs.Count {r.choice('+-')} xs.Count", tylko_test=True)

_k(2, "where-sum", lambda r, xs: f"xs.Where(x => x % 2 == {r.randint(0, 1)}).Sum()")
_k(2, "count-pred", lambda r, xs: f"xs.Count(x => x > {r.randint(0, 10)}) * 10 + xs.Count(x => x < 0)")
_k(2, "select-max", lambda r, xs: f"xs.Select(x => x * {r.randint(2, 4)} {r.choice('+-')} {r.randint(1, 5)}).{r.choice(['Max', 'Min', 'Sum'])}()")
_k(2, "orderby-elementat", lambda r, xs: f"xs.{r.choice(['OrderBy', 'OrderByDescending'])}(x => x).ElementAt({r.randint(0, 3)}) + xs[0]")
_k(2, "join-where", lambda r, xs: f"string.Join(\",\", xs.Where(x => x > {r.randint(0, 10)})) + \"!\"")
_k(2, "skip-take", lambda r, xs: f"xs.Skip({r.randint(1, 2)}).Take({r.randint(2, 3)}).Sum()")
_k(2, "distinct", lambda r, xs: f"xs.Distinct().Count() * 100 + xs.Distinct().Sum()")
_k(2, "takewhile", lambda r, xs: f"string.Join(\",\", xs.TakeWhile(x => x {r.choice(['>', '<'])} {r.randint(0, 10)})) + \"|\" + xs.Count", tylko_test=True)
_k(2, "last-pred", lambda r, xs: f"xs.Last(x => x % 2 == {r.randint(0, 1)}) * 2 + xs.First(x => x > {r.randint(-5, 5)})", tylko_test=True)

_k(3, "lancuch", lambda r, xs: f"string.Join(\",\", xs.Where(x => x > {r.randint(-5, 5)}).Select(x => x * {r.randint(2, 4)}).OrderByDescending(x => x).Take({r.randint(2, 3)})) + \";\"")
_k(3, "select-indeks", lambda r, xs: f"xs.Select((x, i) => x * {r.choice(['i', '(i + 1)', '(i % 2)'])}).Sum()")
_k(3, "groupby", lambda r, xs: f"string.Join(\",\", xs.GroupBy(x => x % {r.randint(2, 4)}).OrderBy(g => g.Key).Select(g => g.{r.choice(['Sum()', 'Count()', 'Max()'])}))")
_k(3, "aggregate", lambda r, xs: f"xs.Aggregate((a, b) => {r.choice(['a * 2 - b', 'a - b', 'a + b * 2', 'a > b ? a - b : b'])})")


@szablon("kolekcje", 3, "zip")
def _(r):
    xs = lista_int(r)
    ys = lista_int(r, len(xs), 1, 6)
    return [dekl_listy(xs), dekl_listy(ys, "ys"), wypisz(f"xs.Zip(ys, (a, b) => a {r.choice('*+-')} b).{r.choice(['Sum()', 'Max()', 'Min()'])}")]


@szablon("kolekcje", 3, "slownik")
def _(r):
    slowa = [r.choice(SLOWA[:8]) for _ in range(r.randint(4, 6))]
    return [
        f"string[] words = {{ {', '.join(chr(34) + w + chr(34) for w in slowa)} }};",
        "var d = new Dictionary<string, int>();",
        "foreach (var w in words)",
        "{",
        f"    d[w] = d.GetValueOrDefault(w) + {r.choice(['1', 'w.Length'])};",
        "}",
        wypisz(r.choice(["d.Count * 10 + d.Values.Max()", "d[words[0]] * 10 + d.Count", "d.Values.Sum() - d.Count"])),
    ]


@szablon("kolekcje", 3, "sort-usun", tylko_test=True)
def _(r):
    xs = lista_int(r, r.randint(5, 6))
    return [dekl_listy(xs), "xs.Sort();", f"xs.RemoveAt({r.randint(0, 2)});", f"xs.Add(xs[0] {r.choice('+*')} 2);", wypisz(f"string.Join(\",\", xs.Skip({r.randint(1, 2)}))")]


@szablon("kolekcje", 3, "stos", tylko_test=True)
def _(r):
    xs = lista_int(r, 4, 1, 9)
    return [
        "var st = new Stack<int>();",
        f"foreach (var x in new[] {{ {', '.join(map(str, xs))} }})",
        "{",
        f"    if (st.Count > 0 && x {r.choice(['>', '<'])} st.Peek()) st.Pop();",
        "    st.Push(x);",
        "}",
        wypisz("string.Join(\",\", st) + \"/\" + st.Count"),
    ]


# -------------------------------------------------------------------- warunki
# Każde zadanie składa się z kilku niezależnych decyzji, żeby nie dało się trafić zgadywaniem gałęzi.

@szablon("warunki", 1, "dwa-if")
def _(r):
    a, b = nazwy(r, 2)
    return [
        *dekl(r, [a, b], 1, 15),
        f"int r = {a};",
        f"if ({porownanie(r, [a, b])}) r += {b};",
        f"else r -= {r.randint(2, 5)};",
        f"if ({porownanie(r, [a, b])}) r *= {r.randint(2, 3)};",
        f"else r += {r.randint(5, 9)};",
        wypisz("r"),
    ]


@szablon("warunki", 1, "ternary-suma")
def _(r):
    a, b = nazwy(r, 2)
    zm = [a, b]
    return [
        *dekl(r, zm, 1, 15),
        f"int r = ({porownanie(r, zm)} ? {a} : {b}) + ({porownanie(r, zm)} ? 10 : 20) * ({porownanie(r, zm)} ? 1 : 3);",
        wypisz("r"),
    ]


@szablon("warunki", 1, "zagniezdzony-if", tylko_test=True)
def _(r):
    a, b = nazwy(r, 2)
    zm = [a, b]
    return [
        *dekl(r, zm, 1, 15),
        "int r = 0;",
        f"if ({porownanie(r, zm)})",
        "{",
        f"    if ({porownanie(r, zm)}) r = {a} + {b};",
        f"    else r = {a} * 2;",
        "}",
        "else",
        "{",
        f"    r = {porownanie(r, zm)} ? {b} - {a} : {b} + 1;",
        "}",
        wypisz(f"r + ({porownanie(r, zm)} ? 100 : 200)"),
    ]


@szablon("warunki", 2, "switch-wyr")
def _(r):
    zm = nazwy(r, 3)
    p1, p2 = sorted(r.sample(range(1, 14), 2))
    return [
        *dekl(r, zm, -3, 15),
        f"string r = ({wyrazenie(r, zm, 1)}) switch {{ < {p1} => \"low\", < {p2} => \"mid\", _ => \"high\" }};",
        wypisz(f"r + ({porownanie(r, zm)} ? {zm[0]} + {zm[1]} : {zm[1]} - {zm[2]})"),
    ]


@szablon("warunki", 2, "logika-suma")
def _(r):
    zm = nazwy(r, 3)
    c = [porownanie(r, zm) for _ in range(4)]
    return [
        *dekl(r, zm, -3, 15),
        f"int r = ({c[0]} && {c[1]} ? 1 : 0) + ({c[1]} || {c[2]} ? 10 : 0) + (!({c[3]}) ? 100 : 0);",
        wypisz(f"r + {zm[0]}"),
    ]


@szablon("warunki", 2, "if-elseif")
def _(r):
    zm = nazwy(r, 3)
    return [
        *dekl(r, zm, -3, 15),
        "string r;",
        f"if ({porownanie(r, zm)}) r = \"A\" + ({zm[0]} + {zm[1]});",
        f"else if ({porownanie(r, zm)}) r = \"B\" + ({zm[1]} * 2);",
        f"else r = \"C\" + ({zm[2]} - {zm[0]});",
        wypisz(f"r + ({porownanie(r, zm)} ? \"x\" : \"y\") + ({porownanie(r, zm)} ? \"1\" : \"2\")"),
    ]


@szablon("warunki", 2, "switch-instrukcja", tylko_test=True)
def _(r):
    a, b = nazwy(r, 2)
    return [
        *dekl(r, [a, b], 1, 20),
        f"int r = {b};",
        f"switch ({a} % 4)",
        "{",
        f"    case 0: r += {r.randint(1, 9)}; break;",
        f"    case 1: r *= {r.randint(2, 3)}; break;",
        f"    case 2: r -= {a}; break;",
        f"    default: r = {a} - r; break;",
        "}",
        wypisz(f"r + ({porownanie(r, [a, b])} ? {a} : -{b})"),
    ]


@szablon("warunki", 3, "zlozone")
def _(r):
    x, y = nazwy(r, 2)
    zm = [x, y]
    p1, p2 = sorted(r.sample(range(3, 25), 2))
    return [
        f"int {x} = {r.randint(-3, 15)};",
        f"int {y} = {r.randint(1, 15)};",
        "string r;",
        f"if ({porownanie(r, zm)} && {porownanie(r, zm)}) r = \"A\";",
        f"else if ({porownanie(r, zm)} || {porownanie(r, zm)}) r = \"B\";",
        "else r = \"C\";",
        f"r += {porownanie(r, zm)} ? \"1\" : \"2\";",
        f"r += ({x} + {y}) switch {{ < {p1} => \"x\", < {p2} => \"y\", _ => \"z\" }};",
        wypisz(f"r + ({x} - {y})"),
    ]


@szablon("warunki", 3, "krotka")
def _(r):
    x, y = nazwy(r, 2)
    zm = [x, y]
    return [
        f"int {x} = {r.randint(-3, 15)};",
        f"int {y} = {r.randint(1, 15)};",
        f"string r = ({x} % 2, {y} % 3) switch",
        "{",
        "    (0, 0) => \"both\",",
        "    (0, _) => \"first\",",
        "    (_, 0) => \"second\",",
        "    _ => \"none\",",
        "};",
        wypisz(f"r + ({porownanie(r, zm)} ? {x} * 2 : {y} + 1) + ({porownanie(r, zm)} ? \"!\" : \"?\")"),
    ]


@szablon("warunki", 3, "bool-xor")
def _(r):
    x, y = nazwy(r, 2)
    zm = [x, y]
    return [
        f"int {x} = {r.randint(-3, 15)};",
        f"int {y} = {r.randint(1, 15)};",
        f"bool f = {porownanie(r, zm)};",
        f"bool g = !({porownanie(r, zm)}) {r.choice(['&&', '||', '^'])} f;",
        f"int res = f ? (g ? {x} + {y} : {x} - {y}) : (g ? {y} * 2 : -{x});",
        wypisz(f"res * 10 + (f == g ? 1 : 2) + ({porownanie(r, zm)} ? 100 : 0)"),
    ]


@szablon("warunki", 3, "petla-klasy", tylko_test=True)
def _(r):
    t = [r.randint(-9, 20) for _ in range(r.randint(4, 5))]
    return [
        f"int[] t = {{ {', '.join(map(str, t))} }};",
        "string r = \"\";",
        "foreach (int x in t)",
        "{",
        "    if (x < 0) r += \"n\";",
        f"    else if (x % {r.randint(2, 3)} == 0) r += \"e\";",
        f"    else if (x > {r.randint(8, 14)}) r += \"b\";",
        "    else r += \"o\";",
        "}",
        wypisz("r"),
    ]


# ------------------------------------------------------------------ składanie

PODZIALY = {
    "trening": lambda tylko_test: not tylko_test,
    "test-znane": lambda tylko_test: not tylko_test,
    "test-nowe": lambda tylko_test: tylko_test,
}


def generuj(ziarno, na_komorke, podzial, wyklucz=frozenset(), rodziny=None):
    """Lista zadań; `wyklucz` to skróty programów, których nie wolno powtórzyć.

    `rodziny` ogranicza wynik do wybranych rodzin. Losowanie jest osobne dla każdej komórki, więc
    zadania wybranej rodziny są takie same jak przy generowaniu wszystkich rodzin naraz."""
    zadania, widziane = [], set(wyklucz)
    for rodzina in rodziny or RODZINY:
        for poziom in POZIOMY:
            dostepne = [(n, f) for n, tt, f in SZABLONY[(rodzina, poziom)] if PODZIALY[podzial](tt)]
            if not dostepne:
                raise RuntimeError(f"brak szablonów: {rodzina} poziom {poziom} podział {podzial}")
            ile, i = 0, 0
            while ile < na_komorke:
                if i > na_komorke * 200:
                    raise RuntimeError(f"za mało różnych zadań: {rodzina} poziom {poziom} podział {podzial}")
                r = random.Random(f"{ziarno}:{rodzina}:{poziom}:{i}")
                i += 1
                nazwa, f = r.choice(dostepne)
                kod = "\n".join(f(r))
                skrot = hashlib.sha256(kod.encode()).hexdigest()
                if skrot in widziane:
                    continue
                widziane.add(skrot)
                ile += 1
                zadania.append({
                    "id": f"z{ziarno}-{rodzina}-{poziom}-{ile:04d}",
                    "rodzina": rodzina,
                    "poziom": poziom,
                    "szablon": nazwa,
                    "kod": kod,
                    "skrot": skrot,
                })
    return zadania


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", action="store_true", help="wypisz szablony i zakończ")
    ap.add_argument("--ziarno", type=int)
    ap.add_argument("--na-komorke", type=int, help="liczba zadań na parę (rodzina, poziom)")
    ap.add_argument("--podzial", choices=sorted(PODZIALY))
    ap.add_argument("--wyklucz", action="append", default=[], help="plik .jsonl z zadaniami, których nie wolno powtórzyć")
    ap.add_argument("--rodziny", nargs="+", choices=RODZINY, help="tylko te rodziny (domyślnie wszystkie)")
    ap.add_argument("--wersja", type=int, choices=[2, 3], default=2, help="wersja szablonów (3 od E02)")
    ap.add_argument("--out")
    args = ap.parse_args()
    global WERSJA
    WERSJA = args.wersja

    if args.lista:
        for (rodzina, poziom), lista in sorted(SZABLONY.items()):
            for nazwa, tylko_test, _f in lista:
                print(f"{nazwa}{'  [tylko test]' if tylko_test else ''}")
        return
    if args.ziarno is None or not args.na_komorke or not args.podzial or not args.out:
        ap.error("potrzebne: --ziarno, --na-komorke, --podzial, --out")

    wyklucz = set()
    for sciezka in args.wyklucz:
        with open(sciezka, encoding="utf-8") as f:
            wyklucz.update(json.loads(linia)["skrot"] for linia in f if linia.strip())
    zadania = generuj(args.ziarno, args.na_komorke, args.podzial, frozenset(wyklucz), args.rodziny)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for z in zadania:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    print(f"{len(zadania)} zadań ({args.podzial}) -> {args.out}")


if __name__ == "__main__":
    main()
