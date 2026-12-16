#!/usr/bin/env python3
"""Generator zadań „napisz metodę” (C#), od E03.

Każde zadanie to opis po angielsku, sygnatura metody Solve, rozwiązanie wzorcowe i wejścia do ukrytych
testów. Generator NIE liczy oczekiwanych wyników: robi to sprawdz.py na R620, uruchamiając rozwiązanie
wzorcowe w tej samej piaskownicy, w której potem sprawdza odpowiedzi modelu.

Rodziny: tablice (int[] a), liczby (int n), napisy (string s); trzy poziomy. Każda komórka (rodzina,
poziom) ma trzy szablony znane i jeden zarezerwowany dla testu. Szablony składają się z wymiennych
warunków („even”, „divisible by 3”, „a vowel”), więc jeden szablon daje wiele różnych zadań.

Użycie:
    python3 zadania_kod.py --ziarno 5101 --na-komorke 75 --podzial trening --out pula.jsonl
    python3 zadania_kod.py --ziarno 9301 --na-komorke 60 --podzial test-znane --out test-znane.jsonl
    python3 zadania_kod.py --ziarno 9302 --na-komorke 30 --podzial test-nowe  --out test-nowe.jsonl
    python3 zadania_kod.py --lista

Zadanie i ma własny generator losowy zasiany napisem „ziarno:rodzina:poziom:i”, więc te same argumenty
dają zawsze ten sam plik. Powtórzone zadania (ten sam opis i sygnatura) są pomijane, podobnie zadania
z plików --wyklucz.
"""
import argparse
import hashlib
import json
import random
import re
import textwrap

RODZINY = ["tablice", "liczby", "napisy"]
POZIOMY = [1, 2, 3]
TESTOW = 12  # ukrytych testów na zadanie

SZABLONY = {}  # (rodzina, poziom) -> [(nazwa, tylko_test, funkcja)]


def szablon(rodzina, poziom, nazwa, tylko_test=False):
    def dekorator(f):
        SZABLONY.setdefault((rodzina, poziom), []).append((f"{rodzina}-{poziom}-{nazwa}", tylko_test, f))
        return f
    return dekorator


def cialo(tekst, **podstaw):
    """Ciało metody: tekst z polami @NAZWA@, bez wspólnego wcięcia."""
    wynik = re.sub(r"@(\w+)@", lambda m: str(podstaw[m.group(1)]), textwrap.dedent(tekst).strip("\n"))
    assert "@" not in wynik, wynik
    return wynik


def zad(opis, param, zwraca, kod, wejscia):
    return {"opis": opis, "param": param, "zwraca": zwraca, "cialo": kod, "wejscia": wejscia}


# ------------------------------------------------------------------ warunki

class War:
    """Warunek: opis, który pasuje po „that is” i po „that are”, oraz wyrażenie C# dla podanej zmiennej."""

    def __init__(self, rodzaj, opis, f, neg=False, opis1=None, wazne="", py=None):
        self.rodzaj, self.opis, self.f, self.neg = rodzaj, opis, f, neg
        self.py = py                # ten sam warunek w Pythonie (tylko warunki na liczbach)
        self.opis1 = opis1 or opis  # postać dla liczby pojedynczej, gdy różni się od mnogiej
        self.wazne = wazne          # litery, które powinny pojawiać się w wejściach


def war_int(r, lo=-6, hi=15, dodatnie=False, bez=()):
    """Warunek na liczbie całkowitej. `dodatnie`: wartości są dodatnie, więc bez „negative” i „positive”."""
    rodzaje = ["parz", "nieparz", "podz", "podz", "niepodz", "wieksze", "wieksze", "mniejsze", "mniejsze", "miedzy", "miedzy"]
    if not dodatnie:
        rodzaje += ["ujemne", "dodatnie"]
    k = r.choice([x for x in rodzaje if x not in bez])
    if k == "parz":
        return War(k, "even", lambda x: f"{x} % 2 == 0", py=lambda v: v % 2 == 0)
    if k == "nieparz":
        return War(k, "odd", lambda x: f"{x} % 2 != 0", py=lambda v: v % 2 != 0)
    if k == "podz":
        d = r.randint(3, 9)
        return War(k, f"divisible by {d}", lambda x: f"{x} % {d} == 0", py=lambda v: v % d == 0)
    if k == "niepodz":
        d = r.randint(3, 9)
        return War(k, f"not divisible by {d}", lambda x: f"{x} % {d} != 0", neg=True, py=lambda v: v % d != 0)
    if k == "wieksze":
        t = r.randint(lo, hi)
        return War(k, f"greater than {t}", lambda x: f"{x} > {t}", py=lambda v: v > t)
    if k == "mniejsze":
        t = r.randint(lo, hi)
        return War(k, f"less than {t}", lambda x: f"{x} < {t}", py=lambda v: v < t)
    if k == "miedzy":
        a = r.randint(lo, hi - 3)
        b = r.randint(a + 2, min(hi, a + 9))
        return War(k, f"between {a} and {b} inclusive", lambda x: f"{x} >= {a} && {x} <= {b}", py=lambda v: a <= v <= b)
    if k == "ujemne":
        return War(k, "negative", lambda x: f"{x} < 0", py=lambda v: v < 0)
    return War(k, "positive", lambda x: f"{x} > 0", py=lambda v: v > 0)


def nietrywialny(p, wartosci):
    """Warunek, który na podanych wartościach bywa i prawdziwy, i fałszywy."""
    wyniki = {bool(p.py(v)) for v in wartosci}
    return len(wyniki) == 2


WARTOSCI_TAB = range(-12, 26)  # zakres elementów tablic w wejściach testowych (wej_tab)


def war_tab(r, **kw):
    """Warunek na elemencie tablicy, nietrywialny w zakresie wartości testowych."""
    while True:
        p = war_int(r, **kw)
        if nietrywialny(p, WARTOSCI_TAB):
            return p


def war_cyfra(r):
    """Warunek na cyfrze dziesiętnej 0–9."""
    k = r.choice(["parz", "nieparz", "wieksze", "wieksze", "mniejsze", "mniejsze", "rowne", "rowne", "rozne", "miedzy", "miedzy"])
    if k == "parz":
        return War(k, "even", lambda x: f"{x} % 2 == 0")
    if k == "nieparz":
        return War(k, "odd", lambda x: f"{x} % 2 != 0")
    if k == "miedzy":
        a = r.randint(1, 6)
        b = r.randint(a + 1, 8)
        return War(k, f"between {a} and {b} inclusive", lambda x: f"{x} >= {a} && {x} <= {b}")
    if k == "wieksze":
        d = r.randint(1, 7)
        return War(k, f"greater than {d}", lambda x: f"{x} > {d}")
    if k == "mniejsze":
        d = r.randint(2, 8)
        return War(k, f"less than {d}", lambda x: f"{x} < {d}")
    d = r.randint(0, 9)
    if k == "rowne":
        return War(k, f"equal to {d}", lambda x: f"{x} == {d}")
    return War(k, f"different from {d}", lambda x: f"{x} != {d}", neg=True)


LITERY = "abcdefghijklmnoprstuwz"
SAMOGLOSKI = "aeiou"
SPOLGLOSKI = "bcdfghjklmnprstwz"


def war_znak(r):
    """Warunek na małej literze."""
    k = r.choice(["samogl", "spolgl", "rowny", "rowny", "rozny", "jeden_z", "jeden_z", "pozniej", "wczesniej"])
    if k == "samogl":
        return War(k, "vowels (a, e, i, o, u)", lambda c: f'"aeiou".IndexOf({c}) >= 0', opis1="a vowel (a, e, i, o, u)")
    if k == "spolgl":
        return War(k, "consonants (letters other than a, e, i, o, u)", lambda c: f'"aeiou".IndexOf({c}) < 0',
                   opis1="a consonant (a letter other than a, e, i, o, u)")
    if k == "rowny":
        l = r.choice(LITERY)
        return War(k, f"equal to '{l}'", lambda c: f"{c} == '{l}'", wazne=l)
    if k == "rozny":
        l = r.choice(LITERY)
        return War(k, f"different from '{l}'", lambda c: f"{c} != '{l}'", neg=True, wazne=l)
    if k == "jeden_z":
        a, b, d = sorted(r.sample(LITERY, 3))
        return War(k, f"one of the letters '{a}', '{b}' or '{d}'", lambda c: f"({c} == '{a}' || {c} == '{b}' || {c} == '{d}')", wazne=a + b + d)
    l = r.choice("defghijklmnopqrstuv")
    wazne = l + chr(ord(l) - 2) + chr(ord(l) + 2)
    if k == "pozniej":
        return War(k, f"later in the alphabet than '{l}'", lambda c: f"{c} > '{l}'", wazne=wazne)
    return War(k, f"earlier in the alphabet than '{l}'", lambda c: f"{c} < '{l}'", wazne=wazne)


def war_slowo(r):
    """Warunek na słowie; opis pasuje po „words that”."""
    k = r.choice(["dluzsze", "krotsze", "dokladnie", "zaczyna", "konczy", "zawiera", "nie_zawiera", "ten_sam", "samogloski"])
    if k == "dluzsze":
        n = r.randint(2, 5)
        return War(k, f"have more than {n} characters", lambda w: f"{w}.Length > {n}")
    if k == "krotsze":
        n = r.randint(3, 6)
        return War(k, f"have fewer than {n} characters", lambda w: f"{w}.Length < {n}")
    if k == "dokladnie":
        n = r.randint(2, 5)
        return War(k, f"have exactly {n} characters", lambda w: f"{w}.Length == {n}")
    if k == "ten_sam":
        return War(k, "start and end with the same letter", lambda w: f"{w}[0] == {w}[{w}.Length - 1]")
    if k == "samogloski":
        n = r.randint(1, 3)
        return War(k, f"contain at least {n} vowel{'s' if n > 1 else ''} (a, e, i, o, u)",
                   lambda w: f'{w}.Count(ch => "aeiou".IndexOf(ch) >= 0) >= {n}')
    l = r.choice(LITERY)
    if k == "zaczyna":
        return War(k, f"start with '{l}'", lambda w: f"{w}[0] == '{l}'", wazne=l)
    if k == "konczy":
        return War(k, f"end with '{l}'", lambda w: f"{w}[{w}.Length - 1] == '{l}'", wazne=l)
    if k == "zawiera":
        return War(k, f"contain the letter '{l}'", lambda w: f"{w}.IndexOf('{l}') >= 0", wazne=l)
    return War(k, f"do not contain the letter '{l}'", lambda w: f"{w}.IndexOf('{l}') < 0", neg=True, wazne=l)


# ------------------------------------------------------------------ wejścia do testów

def wej_tab(r):
    w = [[], [r.randint(-12, 25)], [r.randint(-12, 25)] * r.randint(3, 5),
         [r.randint(-12, -1) for _ in range(r.randint(3, 6))],
         sorted(r.randint(-12, 25) for _ in range(r.randint(4, 8))),
         sorted((r.randint(-12, 25) for _ in range(r.randint(4, 8))), reverse=True)]
    while len(w) < TESTOW:
        w.append([r.randint(-12, 25) for _ in range(r.choice([2, 3, 4, 5, 6, 7, 8, 10, 12, 15]))])
    return [[t] for t in w]


def wej_n(r, stale, lo, hi):
    w = []
    for x in stale:
        if x not in w:
            w.append(x)
    while len(w) < TESTOW:
        x = r.randint(lo, hi)
        if x not in w:
            w.append(x)
    return [[x] for x in w[:TESTOW]]


def wej_cyfry(r, stale=(0, 7, 10, 101, 9999, 1000000)):
    w = list(stale)
    while len(w) < TESTOW:
        k = r.randint(2, 9)
        x = r.randint(10 ** (k - 1), 10 ** k - 1)
        if x not in w:
            w.append(x)
    return [[x] for x in w[:TESTOW]]


def alfabet(r, wazne=""):
    litery = set(wazne) | set(r.sample(SAMOGLOSKI, 2)) | set(r.sample(SPOLGLOSKI, 3))
    return sorted(litery)


def wej_napis(r, alf, dlugosci=(2, 3, 4, 5, 6, 8, 10, 12, 14)):
    w = ["", r.choice(alf), r.choice(alf) * r.randint(3, 5)]
    while len(w) < TESTOW:
        n = r.choice(dlugosci)
        t = []
        while len(t) < n:  # serie tych samych liter są częstsze niż przy losowaniu niezależnym
            t.extend(r.choice(alf) * r.choice([1, 1, 1, 2, 3]))
        w.append("".join(t[:n]))
    return [[t] for t in w]


def wej_slowa(r, alf):
    def slowo():
        return "".join(r.choice(alf) for _ in range(r.choice([1, 2, 3, 3, 4, 5, 6, 7])))
    w = [slowo(), " ".join([slowo()] * 2)]
    while len(w) < TESTOW:
        w.append(" ".join(slowo() for _ in range(r.randint(1, 6))))
    return [[t] for t in w]


ZNAKI = "s contains only lowercase English letters and may be empty."
SLOWA = "s consists of one or more words separated by single spaces; every word is a non-empty sequence of lowercase English letters."
TAB = [["int[]", "a"]]
N = [["int", "n"]]
S = [["string", "s"]]


# ------------------------------------------------------------------ tablice

@szablon("tablice", 1, "suma")
def _(r):
    p = war_tab(r)
    return zad(f"Return the sum of the elements of a that are {p.opis}. If there are no such elements, return 0.", TAB, "int", cialo("""
        int s = 0;
        foreach (int x in a)
        {
            if (@W@) s += x;
        }
        return s;""", W=p.f("x")), wej_tab(r))


@szablon("tablice", 1, "licz")
def _(r):
    p = war_tab(r)
    return zad(f"Return the number of elements of a that are {p.opis}.", TAB, "int", cialo("""
        int c = 0;
        foreach (int x in a)
        {
            if (@W@) c++;
        }
        return c;""", W=p.f("x")), wej_tab(r))


@szablon("tablice", 1, "indeks")
def _(r):
    p = war_tab(r)
    if r.random() < 0.5:
        ktory, petla = "first", "for (int i = 0; i < a.Length; i++)"
    else:
        ktory, petla = "last", "for (int i = a.Length - 1; i >= 0; i--)"
    return zad(f"Return the zero-based index of the {ktory} element of a that is {p.opis}. If there is no such element, return -1.",
               TAB, "int", cialo("""
        @PETLA@
        {
            if (@W@) return i;
        }
        return -1;""", PETLA=petla, W=p.f("a[i]")), wej_tab(r))


@szablon("tablice", 1, "skrajny", tylko_test=True)
def _(r):
    p = war_tab(r)
    ktory, op = r.choice([("largest", ">"), ("smallest", "<")])
    d = r.choice([-1, 0, -100, 100, -999])
    return zad(f"Return the {ktory} element of a that is {p.opis}. If there is no such element, return {d}.", TAB, "int", cialo("""
        bool found = false;
        int best = 0;
        foreach (int x in a)
        {
            if ((@W@) && (!found || x @OP@ best))
            {
                best = x;
                found = true;
            }
        }
        return found ? best : @D@;""", W=p.f("x"), OP=op, D=d), wej_tab(r))


@szablon("tablice", 2, "dwa-warunki")
def _(r):
    while True:
        p1 = war_tab(r)
        p2 = war_tab(r, bez=(p1.rodzaj,))
        forma = r.choice(["i", "lub", "ale-nie"])
        if forma == "ale-nie" and p2.neg:
            forma = "i"
        zloz = {"i": lambda v: p1.py(v) and p2.py(v), "lub": lambda v: p1.py(v) or p2.py(v), "ale-nie": lambda v: p1.py(v) and not p2.py(v)}[forma]
        prawda = [bool(zloz(v)) for v in WARTOSCI_TAB]
        # Złożenie ma być czymś innym niż każdy z warunków osobno, zawsze-prawda i zawsze-fałsz.
        if len(set(prawda)) == 2 and prawda != [bool(p1.py(v)) for v in WARTOSCI_TAB] and prawda != [bool(p2.py(v)) for v in WARTOSCI_TAB]:
            break
    if forma == "i":
        opis, w = f"both {p1.opis} and {p2.opis}", f"({p1.f('x')}) && ({p2.f('x')})"
    elif forma == "lub":
        opis, w = f"{p1.opis} or {p2.opis} (or both)", f"({p1.f('x')}) || ({p2.f('x')})"
    else:
        opis, w = f"{p1.opis} but not {p2.opis}", f"({p1.f('x')}) && !({p2.f('x')})"
    if r.random() < 0.5:
        return zad(f"Return the sum of the elements of a that are {opis}. If there are no such elements, return 0.", TAB, "int", cialo("""
            int s = 0;
            foreach (int x in a)
            {
                if (@W@) s += x;
            }
            return s;""", W=w), wej_tab(r))
    return zad(f"Return the number of elements of a that are {opis}.", TAB, "int", cialo("""
        int c = 0;
        foreach (int x in a)
        {
            if (@W@) c++;
        }
        return c;""", W=w), wej_tab(r))


@szablon("tablice", 2, "przeksztalcenie")
def _(r):
    p = war_tab(r)
    k, c = r.randint(2, 5), r.randint(1, 9)
    t = r.choice(["x * x", "the absolute value of x", f"{k} * x + {c}", f"x * x - {c}"])
    wyr = "Math.Abs(x)" if t.startswith("the") else t
    return zad(f"For every element x of a that is {p.opis}, compute {t}. Return the sum of the computed values, or 0 if no element of a is {p.opis}.",
               TAB, "int", cialo("""
        int s = 0;
        foreach (int x in a)
        {
            if (@W@) s += @T@;
        }
        return s;""", W=p.f("x"), T=wyr), wej_tab(r))


@szablon("tablice", 2, "pary")
def _(r):
    forma = r.choice(["wieksze", "mniejsze", "rowne", "roznica", "odleglosc-max", "odleglosc-min", "suma", "suma"])
    d = r.randint(1, 8)
    if forma == "wieksze":
        opis, w = "a[i + 1] is greater than a[i]", "a[i + 1] > a[i]"
    elif forma == "mniejsze":
        opis, w = "a[i + 1] is less than a[i]", "a[i + 1] < a[i]"
    elif forma == "rowne":
        opis, w = "a[i + 1] is equal to a[i]", "a[i + 1] == a[i]"
    elif forma == "roznica":
        opis, w = f"a[i + 1] - a[i] is greater than {d}", f"a[i + 1] - a[i] > {d}"
    elif forma == "odleglosc-max":
        opis, w = f"the absolute difference between a[i] and a[i + 1] is at most {d}", f"Math.Abs(a[i] - a[i + 1]) <= {d}"
    elif forma == "odleglosc-min":
        opis, w = f"the absolute difference between a[i] and a[i + 1] is at least {d}", f"Math.Abs(a[i] - a[i + 1]) >= {d}"
    else:
        p = war_int(r, lo=-10, hi=30)
        opis, w = f"the sum a[i] + a[i + 1] is {p.opis}", p.f("(a[i] + a[i + 1])")
    return zad(f"Return the number of indices i with 0 <= i < a.Length - 1 for which {opis}. If a has fewer than two elements, return 0.",
               TAB, "int", cialo("""
        int c = 0;
        for (int i = 0; i + 1 < a.Length; i++)
        {
            if (@W@) c++;
        }
        return c;""", W=w), wej_tab(r))


@szablon("tablice", 2, "rozstep", tylko_test=True)
def _(r):
    p = war_tab(r)
    d = r.choice([-1, 0])
    return zad(f"Consider only the elements of a that are {p.opis}. Return the difference between the largest and the smallest of them. "
               f"If there are no such elements, return {d}.", TAB, "int", cialo("""
        bool found = false;
        int lo = 0, hi = 0;
        foreach (int x in a)
        {
            if (!(@W@)) continue;
            if (!found)
            {
                lo = x;
                hi = x;
                found = true;
            }
            else
            {
                if (x < lo) lo = x;
                if (x > hi) hi = x;
            }
        }
        return found ? hi - lo : @D@;""", W=p.f("x"), D=d), wej_tab(r))


@szablon("tablice", 3, "seria")
def _(r):
    p = war_tab(r)
    if r.random() < 0.5:
        return zad(f"Return the length of the longest run of consecutive elements of a that are all {p.opis}. If no element of a is {p.opis}, return 0.",
                   TAB, "int", cialo("""
            int best = 0, cur = 0;
            foreach (int x in a)
            {
                if (@W@)
                {
                    cur++;
                    if (cur > best) best = cur;
                }
                else
                {
                    cur = 0;
                }
            }
            return best;""", W=p.f("x")), wej_tab(r))
    return zad(f"A block is a maximal sequence of consecutive elements of a that are all {p.opis}. Return the number of blocks in a.",
               TAB, "int", cialo("""
        int blocks = 0;
        bool inside = false;
        foreach (int x in a)
        {
            if (@W@)
            {
                if (!inside) blocks++;
                inside = true;
            }
            else
            {
                inside = false;
            }
        }
        return blocks;""", W=p.f("x")), wej_tab(r))


@szablon("tablice", 3, "rekordy")
def _(r):
    p = war_tab(r)
    jak, op = r.choice([("greater", "<="), ("smaller", ">=")])
    return zad(f"Return the number of elements of a that are {p.opis} and strictly {jak} than every element that comes before them in a. "
               f"The first element of a counts if it is {p.opis}.", TAB, "int", cialo("""
        int c = 0;
        for (int i = 0; i < a.Length; i++)
        {
            bool ok = @W@;
            for (int j = 0; j < i && ok; j++)
            {
                if (a[i] @OP@ a[j]) ok = false;
            }
            if (ok) c++;
        }
        return c;""", W=p.f("a[i]"), OP=op), wej_tab(r))


@szablon("tablice", 3, "miedzy")
def _(r):
    p = war_tab(r)
    if r.random() < 0.5:
        co, krok = "the sum of all elements located strictly between these two positions", "s += a[i];"
    else:
        p2 = war_tab(r, bez=(p.rodzaj,))
        co, krok = f"the number of elements located strictly between these two positions that are {p2.opis}", f"if ({p2.f('a[i]')}) s++;"
    return zad(f"Find the first and the last element of a that is {p.opis}. Return {co}. If fewer than two elements of a are {p.opis}, return 0.",
               TAB, "int", cialo("""
        int first = -1, last = -1;
        for (int i = 0; i < a.Length; i++)
        {
            if (@W@)
            {
                if (first < 0) first = i;
                last = i;
            }
        }
        if (first < 0 || first == last) return 0;
        int s = 0;
        for (int i = first + 1; i < last; i++)
        {
            @KROK@
        }
        return s;""", W=p.f("a[i]"), KROK=krok), wej_tab(r))


@szablon("tablice", 3, "drugi", tylko_test=True)
def _(r):
    p = war_tab(r)
    ktory, op = r.choice([("largest", ">"), ("smallest", "<")])
    d = r.choice([-1, 0, -100, 100])
    return zad(f"Among the elements of a that are {p.opis}, find the second {ktory} distinct value. "
               f"If there are fewer than two distinct such values, return {d}.", TAB, "int", cialo("""
        bool f1 = false, f2 = false;
        int m1 = 0, m2 = 0;
        foreach (int x in a)
        {
            if (!(@W@)) continue;
            if (!f1 || x @OP@ m1)
            {
                if (f1)
                {
                    m2 = m1;
                    f2 = true;
                }
                m1 = x;
                f1 = true;
            }
            else if (x != m1 && (!f2 || x @OP@ m2))
            {
                m2 = x;
                f2 = true;
            }
        }
        return f2 ? m2 : @D@;""", W=p.f("x"), OP=op, D=d), wej_tab(r))


# ------------------------------------------------------------------ liczby

@szablon("liczby", 1, "cyfry")
def _(r):
    p = war_cyfra(r)
    forma = r.choice(["sum", "number", "largest", "smallest"])
    if forma in ("largest", "smallest"):
        op = ">" if forma == "largest" else "<"
        return zad(f"n is a non-negative integer. Return the {forma} decimal digit of n that is {p.opis}. If no digit of n is {p.opis}, "
                   "return -1. The number 0 has one digit, 0.", N, "int", cialo("""
        int r = -1;
        do
        {
            int d = n % 10;
            if (@W@ && (r == -1 || d @OP@ r)) r = d;
            n /= 10;
        } while (n > 0);
        return r;""", W=p.f("d"), OP=op), wej_cyfry(r))
    krok = "r += d;" if forma == "sum" else "r++;"
    return zad(f"n is a non-negative integer. Return the {forma} of the decimal digits of n that are {p.opis}. The number 0 has one digit, 0.",
               N, "int", cialo("""
        int r = 0;
        do
        {
            int d = n % 10;
            if (@W@) @KROK@
            n /= 10;
        } while (n > 0);
        return r;""", W=p.f("d"), KROK=krok), wej_cyfry(r))


@szablon("liczby", 1, "zakres")
def _(r):
    p = war_int(r, lo=3, hi=40, dodatnie=True)
    lo = r.randint(1, 5)
    co, krok = r.choice([("number", "r++;"), ("sum", "r += x;")])
    return zad(f"Return the {co} of the integers x with {lo} <= x <= n that are {p.opis}. If there are no such integers, return 0.",
               N, "int", cialo("""
        int r = 0;
        for (int x = @LO@; x <= n; x++)
        {
            if (@W@) @KROK@
        }
        return r;""", LO=lo, W=p.f("x"), KROK=krok), wej_n(r, [0, lo, lo + 1, 10, 25], 0, 70))


@szablon("liczby", 1, "wybor")
def _(r):
    p = war_int(r)
    k, c = r.randint(2, 6), r.randint(1, 12)
    e1, e2 = r.sample([f"n * {k} + {c}", f"n - {c}", "n * n", f"{c} - n", f"n + {c}", "the absolute value of n", f"n * {k}"], 2)
    wyr = lambda e: "Math.Abs(n)" if e.startswith("the") else e
    return zad(f"If n is {p.opis}, return {e1}. Otherwise return {e2}.", N, "int", cialo("""
        if (@W@) return @E1@;
        return @E2@;""", W=p.f("n"), E1=wyr(e1), E2=wyr(e2)), wej_n(r, [0, -1, 1, 2, 3], -40, 60))


@szablon("liczby", 1, "dzielniki", tylko_test=True)
def _(r):
    p = war_int(r, lo=2, hi=20, dodatnie=True)
    co, krok = r.choice([("number", "r++;"), ("sum", "r += d;")])
    return zad(f"n is a positive integer. Return the {co} of the positive divisors d of n (including 1 and n) that are {p.opis}. "
               "If there are none, return 0.", N, "int", cialo("""
        int r = 0;
        for (int d = 1; d <= n; d++)
        {
            if (n % d == 0 && (@W@)) @KROK@
        }
        return r;""", W=p.f("d"), KROK=krok), wej_n(r, [1, 2, 12, 36, 97, 100, 360], 3, 500))


@szablon("liczby", 2, "budowa")
def _(r):
    p = war_cyfra(r)
    d = r.choice([-1, 0])
    if r.random() < 0.5:
        kolejnosc, zmienne, krok = "in their original order", "int r = 0, m = 1;", "r += d * m;\n        m *= 10;"
    else:
        kolejnosc, zmienne, krok = "in reverse order (the last digit of n comes first)", "int r = 0;", "r = r * 10 + d;"
    return zad(f"n is a non-negative integer. Keep only the decimal digits of n that are {p.opis}, {kolejnosc}, and return the "
               f"number they form (leading zeros do not matter). If no digit of n is {p.opis}, return {d}. The number 0 has one digit, 0.", N, "int", cialo("""
        @ZMIENNE@
        bool any = false;
        do
        {
            int d = n % 10;
            if (@W@)
            {
                @KROK@
                any = true;
            }
            n /= 10;
        } while (n > 0);
        return any ? r : @D@;""", W=p.f("d"), D=d, KROK=krok, ZMIENNE=zmienne), wej_cyfry(r, stale=(0, 7, 10, 101, 9090, 123456789)))


@szablon("liczby", 2, "kroki")
def _(r):
    k, c, t = r.randint(2, 5), r.randint(1, 5), r.randint(0, 9)
    podz = "even" if k == 2 else f"divisible by {k}"
    niepodz = "odd" if k == 2 else f"not divisible by {k}"
    if r.random() < 0.5:
        krok = f"if the value is {podz}, divide it by {k}; otherwise subtract {c} from it"
    else:
        krok = f"if the value is {niepodz}, subtract {c} from it; otherwise divide it by {k}"
    return zad(f"n is a positive integer. Start with the value n. While the value is greater than {t}, perform one step: {krok}. "
               "Return the number of steps performed.", N, "int", cialo("""
        int steps = 0;
        while (n > @T@)
        {
            if (n % @K@ == 0) n /= @K@;
            else n -= @C@;
            steps++;
        }
        return steps;""", T=t, K=k, C=c), wej_n(r, [1, max(1, t), t + 1, 2, 64, 100], 1, 3000))


@szablon("liczby", 2, "nty")
def _(r):
    k1 = r.randint(2, 9)
    p1 = "even" if k1 == 2 else f"divisible by {k1}"
    w1 = f"x % {k1} == 0"
    if r.random() < 0.2:
        k1, p1, w1 = 0, "odd", "x % 2 != 0"
    if r.random() < 0.5:
        if k1 == 0:
            k2 = r.choice([3, 5, 7, 9])
        else:
            k2 = r.choice([k for k in range(3, 10) if k1 % k != 0])
        opis, w2 = f"{p1} but not divisible by {k2}", f"x % {k2} != 0"
    else:
        t = r.randint(5, 60)
        opis, w2 = f"{p1} and greater than {t}", f"x > {t}"
    return zad(f"n is a positive integer. List the positive integers that are {opis} in increasing order. "
               "Return the n-th number of this list (for n = 1, the smallest one).", N, "int", cialo("""
        int x = 0, c = 0;
        while (c < n)
        {
            x++;
            if (@W1@ && @W2@) c++;
        }
        return x;""", W1=w1, W2=w2), wej_n(r, [1, 2, 3], 4, 40))


@szablon("liczby", 2, "nastepna", tylko_test=True)
def _(r):
    k = r.randint(3, 9)
    if r.random() < 0.5:
        p1, w1 = f"divisible by {k}", f"x % {k} == 0"
    else:
        p1, w1 = f"not divisible by {k}", f"x % {k} != 0"
    forma = r.choice(["parz", "nieparz", "wieksza", "wieksza"])
    if forma == "parz":
        p2, w2 = "even", "s % 2 == 0"
    elif forma == "nieparz":
        p2, w2 = "odd", "s % 2 != 0"
    else:
        t = r.randint(5, 14)
        p2, w2 = f"greater than {t}", f"s > {t}"
    return zad(f"n is a non-negative integer. Return the smallest integer greater than n that is {p1} and whose decimal digit sum is {p2}.",
               N, "int", cialo("""
        int x = n + 1;
        while (true)
        {
            int s = 0;
            for (int t = x; t > 0; t /= 10) s += t % 10;
            if (@W1@ && @W2@) return x;
            x++;
        }""", W1=w1, W2=w2), wej_n(r, [0, 9, 99], 1, 5000))


@szablon("liczby", 3, "pary-cyfr")
def _(r):
    forma = r.choice(["wieksza", "mniejsza", "rowne", "suma", "suma", "iloczyn", "roznica"])
    if forma == "wieksza":
        opis, w = "d1 is greater than d2", "d1 > d2"
    elif forma == "mniejsza":
        opis, w = "d1 is less than d2", "d1 < d2"
    elif forma == "rowne":
        opis, w = "d1 is equal to d2", "d1 == d2"
    elif forma == "suma":
        p = war_int(r, lo=3, hi=14, dodatnie=True)
        opis, w = f"d1 + d2 is {p.opis}", p.f("(d1 + d2)")
    elif forma == "iloczyn":
        p = war_int(r, lo=4, hi=40, dodatnie=True)
        opis, w = f"d1 * d2 is {p.opis}", p.f("(d1 * d2)")
    else:
        p = war_int(r, lo=1, hi=6, dodatnie=True, bez=("podz", "niepodz", "miedzy"))
        opis, w = f"the absolute difference of d1 and d2 is {p.opis}", p.f("Math.Abs(d1 - d2)")
    return zad("n is a non-negative integer. Look at every pair of adjacent decimal digits of n, where d1 is the digit immediately to the "
               f"left of d2. Return the number of pairs for which {opis}. A one-digit number has no pairs.", N, "int", cialo("""
        int c = 0;
        while (n >= 10)
        {
            int d2 = n % 10;
            int d1 = n / 10 % 10;
            if (@W@) c++;
            n /= 10;
        }
        return c;""", W=w), wej_cyfry(r, stale=(0, 5, 10, 11, 99, 1000000)))


@szablon("liczby", 3, "ciag")
def _(r):
    a, m, c, p = r.randint(0, 9), r.randint(2, 7), r.randint(1, 9), r.randint(11, 50)
    wstep = (f"A sequence is defined by x(0) = {a} and x(i + 1) = (x(i) * {m} + {c}) % {p} for every i >= 0. "
             "n is a non-negative integer. Return ")
    wej = wej_n(r, [0, 1, 2], 3, 60)
    forma = r.choice(["n-ty", "suma", "licz", "najwiekszy"])
    if forma == "n-ty":
        return zad(wstep + "x(n).", N, "int", cialo("""
            int x = @A@;
            for (int i = 0; i < n; i++)
            {
                x = (x * @M@ + @C@) % @P@;
            }
            return x;""", A=a, M=m, C=c, P=p), wej)
    if forma == "suma":
        return zad(wstep + "the sum x(0) + x(1) + ... + x(n).", N, "int", cialo("""
            int x = @A@;
            int s = 0;
            for (int i = 0; i <= n; i++)
            {
                s += x;
                x = (x * @M@ + @C@) % @P@;
            }
            return s;""", A=a, M=m, C=c, P=p), wej)
    if forma == "licz":
        while True:
            w = war_int(r, lo=2, hi=30, dodatnie=True)
            if nietrywialny(w, range(p)):
                break
        return zad(wstep + f"the number of indices i with 0 <= i <= n for which x(i) is {w.opis}.", N, "int", cialo("""
            int x = @A@;
            int count = 0;
            for (int i = 0; i <= n; i++)
            {
                if (@W@) count++;
                x = (x * @M@ + @C@) % @P@;
            }
            return count;""", A=a, M=m, C=c, P=p, W=w.f("x")), wej)
    return zad(wstep + "the largest of the values x(0), x(1), ..., x(n).", N, "int", cialo("""
        int x = @A@;
        int best = x;
        for (int i = 1; i <= n; i++)
        {
            x = (x * @M@ + @C@) % @P@;
            if (x > best) best = x;
        }
        return best;""", A=a, M=m, C=c, P=p), wej)


@szablon("liczby", 3, "zakres-cyfry")
def _(r):
    p = war_int(r, lo=2, hi=14, dodatnie=True)
    co, krok = r.choice([("number", "r++;"), ("sum", "r += x;")])
    miara, start, dzialanie = r.choice([("decimal digit sum", 0, "s += t % 10;"), ("product of decimal digits", 1, "s *= t % 10;")])
    return zad(f"Return the {co} of the integers x with 1 <= x <= n whose {miara} is {p.opis}. If there are no such integers, return 0.",
               N, "int", cialo("""
        int r = 0;
        for (int x = 1; x <= n; x++)
        {
            int s = @START@;
            for (int t = x; t > 0; t /= 10) @DZIALANIE@
            if (@W@) @KROK@
        }
        return r;""", START=start, DZIALANIE=dzialanie, W=p.f("s"), KROK=krok), wej_n(r, [0, 1, 9, 10], 11, 400))


@szablon("liczby", 3, "pierwsze", tylko_test=True)
def _(r):
    co, krok = r.choice([("number", "r++;"), ("sum", "r += q;")])
    forma = r.choice(["wieksze", "mniejsze", "cyfra"])
    if forma == "wieksze":
        t = r.randint(2, 40)
        opis, w = f"that are greater than {t}", f"q > {t}"
    elif forma == "mniejsze":
        t = r.randint(10, 60)
        opis, w = f"that are less than {t}", f"q < {t}"
    else:
        d = r.choice([1, 3, 7, 9])
        opis, w = f"whose last decimal digit is {d}", f"q % 10 == {d}"
    return zad(f"Return the {co} of the prime numbers q with q <= n {opis}. If there are none, return 0.", N, "int", cialo("""
        int r = 0;
        for (int q = 2; q <= n; q++)
        {
            bool prime = true;
            for (int d = 2; d * d <= q; d++)
            {
                if (q % d == 0)
                {
                    prime = false;
                    break;
                }
            }
            if (prime && @W@) @KROK@
        }
        return r;""", W=w, KROK=krok), wej_n(r, [0, 1, 2, 3, 10, 30], 11, 120))


# ------------------------------------------------------------------ napisy

@szablon("napisy", 1, "licz")
def _(r):
    p = war_znak(r)
    return zad(f"{ZNAKI} Return the number of characters of s that are {p.opis}.", S, "int", cialo("""
        int c = 0;
        foreach (char ch in s)
        {
            if (@W@) c++;
        }
        return c;""", W=p.f("ch")), wej_napis(r, alfabet(r, p.wazne)))


@szablon("napisy", 1, "zmien")
def _(r):
    forma = r.choice(["usun", "zamien", "podwoj"])
    if forma == "zamien":
        a, b = r.sample(LITERY, 2)
        return zad(f"{ZNAKI} Return s with every occurrence of '{a}' replaced by '{b}'.", S, "string", cialo("""
            var sb = new StringBuilder();
            foreach (char ch in s)
            {
                sb.Append(ch == '@A@' ? '@B@' : ch);
            }
            return sb.ToString();""", A=a, B=b), wej_napis(r, alfabet(r, a + b)))
    p = war_znak(r)
    if forma == "usun":
        return zad(f"{ZNAKI} Return s with every character that is {p.opis1} removed.", S, "string", cialo("""
            var sb = new StringBuilder();
            foreach (char ch in s)
            {
                if (!(@W@)) sb.Append(ch);
            }
            return sb.ToString();""", W=p.f("ch")), wej_napis(r, alfabet(r, p.wazne)))
    return zad(f"{ZNAKI} Return s in which every character that is {p.opis1} is written twice in a row; all other characters appear once.",
               S, "string", cialo("""
        var sb = new StringBuilder();
        foreach (char ch in s)
        {
            sb.Append(ch);
            if (@W@) sb.Append(ch);
        }
        return sb.ToString();""", W=p.f("ch")), wej_napis(r, alfabet(r, p.wazne)))


@szablon("napisy", 1, "pozycja")
def _(r):
    p = war_znak(r)
    if r.random() < 0.5:
        ktory, petla = "first", "for (int i = 0; i < s.Length; i++)"
    else:
        ktory, petla = "last", "for (int i = s.Length - 1; i >= 0; i--)"
    brak, wyr = r.choice([("-1", "-1"), ("the length of s", "s.Length")])
    return zad(f"{ZNAKI} Return the zero-based index of the {ktory} character of s that is {p.opis1}. If there is no such character, return {brak}.",
               S, "int", cialo("""
        @PETLA@
        {
            if (@W@) return i;
        }
        return @BRAK@;""", PETLA=petla, W=p.f("s[i]"), BRAK=wyr), wej_napis(r, alfabet(r, p.wazne)))


# Od E05 ukryte testy tego szablonu mają napisy do 24 znaków: przy starcie 5 i kroku 7 trzeci wybierany
# znak ma indeks 19, a napisy do 14 znaków nie odróżniały rozwiązania ogólnego od takiego, które bierze
# dwa znaki (uwaga Codexa po E04). Test E03 jest zamrożony w plikach i powstał przed tą zmianą.
DLUGIE_NAPISY = (2, 3, 5, 8, 12, 16, 20, 22, 24)


@szablon("napisy", 1, "co-k", tylko_test=True)
def _(r):
    j, k = r.randint(0, 5), r.randint(2, 7)
    opis = (f"{ZNAKI} Take the characters of s at indices {j}, {j + k}, {j + 2 * k} and so on (step {k}, starting from index {j}). "
            "Return these characters as a string, in ")
    if r.random() < 0.5:
        return zad(opis + f"the same order. If s has no character at index {j}, return an empty string.", S, "string", cialo("""
            var sb = new StringBuilder();
            for (int i = @J@; i < s.Length; i += @K@)
            {
                sb.Append(s[i]);
            }
            return sb.ToString();""", J=j, K=k), wej_napis(r, alfabet(r), DLUGIE_NAPISY))
    return zad(opis + f"reverse order. If s has no character at index {j}, return an empty string.", S, "string", cialo("""
        var sb = new StringBuilder();
        for (int i = @J@; i < s.Length; i += @K@)
        {
            sb.Insert(0, s[i]);
        }
        return sb.ToString();""", J=j, K=k), wej_napis(r, alfabet(r), DLUGIE_NAPISY))


@szablon("napisy", 2, "przesun")
def _(r):
    k = r.randint(1, 25)
    koniec = "wrapping around after 'z' (for a shift of 1, 'z' becomes 'a')"
    if r.random() < 0.3:
        return zad(f"{ZNAKI} Return s with every letter replaced by the letter {k} positions later in the alphabet, {koniec}.", S, "string", cialo("""
            var sb = new StringBuilder();
            foreach (char ch in s)
            {
                sb.Append((char)('a' + (ch - 'a' + @K@) % 26));
            }
            return sb.ToString();""", K=k), wej_napis(r, alfabet(r, "yz")))
    p = war_znak(r)
    return zad(f"{ZNAKI} Return s in which every character that is {p.opis1} is replaced by the letter {k} positions later in the alphabet, "
               f"{koniec}; all other characters stay unchanged.", S, "string", cialo("""
        var sb = new StringBuilder();
        foreach (char ch in s)
        {
            if (@W@) sb.Append((char)('a' + (ch - 'a' + @K@) % 26));
            else sb.Append(ch);
        }
        return sb.ToString();""", W=p.f("ch"), K=k), wej_napis(r, alfabet(r, p.wazne + "z")))


@szablon("napisy", 2, "pary")
def _(r):
    forma = r.choice(["rowne", "rozne", "wczesniej", "pozniej", "oba", "oba", "pierwszy-tak", "pierwszy-tak"])
    wazne = ""
    if forma == "rowne":
        opis, w = "s[i] is equal to s[i + 1]", "s[i] == s[i + 1]"
    elif forma == "rozne":
        opis, w = "s[i] is different from s[i + 1]", "s[i] != s[i + 1]"
    elif forma == "wczesniej":
        opis, w = "s[i] comes earlier in the alphabet than s[i + 1]", "s[i] < s[i + 1]"
    elif forma == "pozniej":
        opis, w = "s[i] comes later in the alphabet than s[i + 1]", "s[i] > s[i + 1]"
    else:
        p = war_znak(r)
        wazne = p.wazne
        if forma == "oba":
            opis, w = f"both s[i] and s[i + 1] are {p.opis}", f"{p.f('s[i]')} && {p.f('s[i + 1]')}"
        else:
            opis, w = f"s[i] is {p.opis1} and s[i + 1] is not", f"{p.f('s[i]')} && !({p.f('s[i + 1]')})"
    return zad(f"{ZNAKI} Return the number of indices i with 0 <= i < s.Length - 1 for which {opis}. If s has fewer than two characters, return 0.",
               S, "int", cialo("""
        int c = 0;
        for (int i = 0; i + 1 < s.Length; i++)
        {
            if (@W@) c++;
        }
        return c;""", W=w), wej_napis(r, alfabet(r, wazne)))


@szablon("napisy", 2, "slowa-licz")
def _(r):
    p = war_slowo(r)
    co, krok = r.choice([("the number of words", "r++;"), ("the total number of characters in the words", "r += w.Length;")])
    return zad(f"{SLOWA} Return {co} that {p.opis}. If there are no such words, return 0.", S, "int", cialo("""
        int r = 0;
        foreach (string w in s.Split(' '))
        {
            if (@W@) @KROK@
        }
        return r;""", W=p.f("w"), KROK=krok), wej_slowa(r, alfabet(r, p.wazne)))


@szablon("napisy", 2, "odwroc-slowa", tylko_test=True)
def _(r):
    p = war_slowo(r)
    return zad(f"{SLOWA} Take the words that {p.opis} and return them in reverse order of appearance, joined by single spaces. "
               "If no word qualifies, return an empty string.", S, "string", cialo("""
        var parts = new List<string>();
        foreach (string w in s.Split(' '))
        {
            if (@W@) parts.Add(w);
        }
        parts.Reverse();
        return string.Join(" ", parts);""", W=p.f("w")), wej_slowa(r, alfabet(r, p.wazne)))


@szablon("napisy", 3, "seria")
def _(r):
    p = war_znak(r)
    wej = wej_napis(r, alfabet(r, p.wazne))
    if r.random() < 0.5:
        return zad(f"{ZNAKI} Return the length of the longest run of consecutive characters of s that are all {p.opis}. "
                   "If s has no such character, return 0.", S, "int", cialo("""
            int best = 0, cur = 0;
            foreach (char ch in s)
            {
                if (@W@)
                {
                    cur++;
                    if (cur > best) best = cur;
                }
                else
                {
                    cur = 0;
                }
            }
            return best;""", W=p.f("ch")), wej)
    return zad(f"{ZNAKI} A block is a maximal sequence of consecutive characters of s that are all {p.opis}. Return the number of blocks in s.",
               S, "int", cialo("""
        int blocks = 0;
        bool inside = false;
        foreach (char ch in s)
        {
            if (@W@)
            {
                if (!inside) blocks++;
                inside = true;
            }
            else
            {
                inside = false;
            }
        }
        return blocks;""", W=p.f("ch")), wej)


@szablon("napisy", 3, "slowo-max")
def _(r):
    forma = r.choice(["dlugosc", "litera", "litera", "dwie-litery", "dwie-litery", "samogloski", "spolgloski", "rozne"])
    wazne = ""
    if forma == "dlugosc":
        miara, wyr = "number of characters", "w.Length"
    elif forma == "litera":
        wazne = r.choice(LITERY)
        miara, wyr = f"number of occurrences of the letter '{wazne}'", f"w.Count(ch => ch == '{wazne}')"
    elif forma == "dwie-litery":
        x, y = sorted(r.sample(LITERY, 2))
        wazne = x + y
        miara, wyr = f"total number of occurrences of the letters '{x}' and '{y}'", f"w.Count(ch => ch == '{x}' || ch == '{y}')"
    elif forma == "spolgloski":
        miara, wyr = "number of consonants (letters other than a, e, i, o, u)", 'w.Count(ch => "aeiou".IndexOf(ch) < 0)'
    elif forma == "samogloski":
        miara, wyr = "number of vowels (a, e, i, o, u)", 'w.Count(ch => "aeiou".IndexOf(ch) >= 0)'
    else:
        miara, wyr = "number of distinct letters", "w.Distinct().Count()"
    jaki, ktory, op = r.choice([("largest", "first", ">"), ("largest", "last", ">="), ("smallest", "first", "<"), ("smallest", "last", "<=")])
    return zad(f"{SLOWA} Return the word with the {jaki} {miara}. If several words share that value, return the {ktory} of them.",
               S, "string", cialo("""
        string best = null;
        int bestValue = 0;
        foreach (string w in s.Split(' '))
        {
            int v = @WYR@;
            if (best == null || v @OP@ bestValue)
            {
                best = w;
                bestValue = v;
            }
        }
        return best;""", WYR=wyr, OP=op), wej_slowa(r, alfabet(r, wazne)))


@szablon("napisy", 3, "czestosc")
def _(r):
    k = r.randint(1, 3)
    ile, op = r.choice([(f"exactly {k} time{'s' if k > 1 else ''}", "=="), (f"at least {k + 1} times", ">"), (f"at most {k} time{'s' if k > 1 else ''}", "<=")])
    if op == "<=":
        ile += " (but at least once)"
        warunek = f"cnt[i] >= 1 && cnt[i] <= {k}"
    else:
        warunek = f"cnt[i] {op} {k}"
    opis = f"{ZNAKI} Return the number of distinct letters that occur {ile} in s."
    wazne = ""
    if r.random() < 0.6:
        p = war_znak(r)
        wazne = p.wazne
        opis += f" Count only letters that are {p.opis}."
        warunek += f" && {p.f('ch')}"
    return zad(opis, S, "int", cialo("""
        int[] cnt = new int[26];
        foreach (char c in s) cnt[c - 'a']++;
        int r = 0;
        for (int i = 0; i < 26; i++)
        {
            char ch = (char)('a' + i);
            if (@W@) r++;
        }
        return r;""", W=warunek), wej_napis(r, alfabet(r, wazne)))


@szablon("napisy", 3, "odwroc-wybrane", tylko_test=True)
def _(r):
    p = war_slowo(r)
    return zad(f"{SLOWA} Return s in which the words that {p.opis} have their letters reversed and all other words are unchanged. "
               "The words stay in their original order, separated by single spaces.", S, "string", cialo("""
        string[] words = s.Split(' ');
        for (int i = 0; i < words.Length; i++)
        {
            string w = words[i];
            if (@W@)
            {
                char[] cs = w.ToCharArray();
                Array.Reverse(cs);
                words[i] = new string(cs);
            }
        }
        return string.Join(" ", words);""", W=p.f("w")), wej_slowa(r, alfabet(r, p.wazne)))


# ------------------------------------------------------------------ składanie

PODZIALY = {
    "trening": lambda tylko_test: not tylko_test,
    "test-znane": lambda tylko_test: not tylko_test,
    "test-nowe": lambda tylko_test: tylko_test,
}


def skrot_zadania(sygnatura, opis):
    return hashlib.sha256((sygnatura + "\n" + opis).encode()).hexdigest()


def generuj(ziarno, na_komorke, podzial, wyklucz=frozenset()):
    """Lista zadań; `wyklucz` to skróty zadań, których nie wolno powtórzyć."""
    zadania, widziane = [], set(wyklucz)
    for rodzina in RODZINY:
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
                nazwa, f = dostepne[ile % len(dostepne)]  # szablony komórki na zmianę, żeby miały równy udział
                z = f(r)
                sygnatura = f"public static {z['zwraca']} Solve({', '.join(f'{t} {n}' for t, n in z['param'])})"
                skrot = skrot_zadania(sygnatura, z["opis"])
                if skrot in widziane:
                    continue
                widziane.add(skrot)
                ile += 1
                wciete = "\n".join("    " + linia if linia else "" for linia in z["cialo"].split("\n"))
                zadania.append({
                    "id": f"k{ziarno}-{rodzina}-{poziom}-{ile:04d}",
                    "rodzina": rodzina,
                    "poziom": poziom,
                    "szablon": nazwa,
                    "opis": z["opis"],
                    "sygnatura": sygnatura,
                    "param": [t for t, _ in z["param"]],
                    "zwraca": z["zwraca"],
                    "wzorzec_kod": f"{sygnatura}\n{{\n{wciete}\n}}",
                    "wejscia": z["wejscia"],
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
    ap.add_argument("--out")
    args = ap.parse_args()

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
    zadania = generuj(args.ziarno, args.na_komorke, args.podzial, frozenset(wyklucz))
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for z in zadania:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    print(f"{len(zadania)} zadań ({args.podzial}) -> {args.out}")


if __name__ == "__main__":
    main()
