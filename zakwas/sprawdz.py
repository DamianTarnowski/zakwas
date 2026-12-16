#!/usr/bin/env python3
"""Sędzia zadań „napisz metodę” (od E03). Program, nie model. Uruchamiać na R620.

    sprawdz.py wzorce --zadania Z.jsonl --na-komorke N --out W.jsonl [--dla-maca M.jsonl]
    sprawdz.py ocen   --wzorce W.jsonl --odp ODP.jsonl --out OCENY.jsonl [--json P.json]
    sprawdz.py szerzej --wzorce W.jsonl --odp ODP.jsonl --oceny OCENY.jsonl --out SZERZEJ.jsonl [--json P.json]

wzorce: uruchamia rozwiązania wzorcowe na wejściach testowych i dopisuje pole „oczekiwane”. Zadanie
        odpada, gdy wzorzec się nie kompiluje, rzuca wyjątek albo daje mniej niż MIN_ROZNYCH różnych
        wyników (wtedy przeszłaby odpowiedź zwracająca stałą). Z każdej komórki (rodzina, poziom)
        zostaje N dobrych zadań, branych na zmianę z każdego szablonu komórki (żeby szablon, którego
        zadania częściej odpadają, nie zniknął z zestawu). --dla-maca zapisuje te same zadania
        bez wzorca, wejść i oczekiwanych wyników.
ocen:   z każdej odpowiedzi modelu wycina kod (pierwszy blok ``` albo cały tekst), kompiluje go
        i uruchamia na tych samych wejściach. Odpowiedź jest dobra, gdy wszystkie wyniki są równe
        oczekiwanym. Pozostałe kategorie: kompilacja, sygnatura, niedozwolone (typ spoza listy),
        wyjatek (metoda rzuciła wyjątek na którymś wejściu), zly-wynik, czas (przekroczony limit),
        awaria (proces padł). Błąd samego sprawdzacza zatrzymuje ocenę.
szerzej: odpowiedzi, które przeszły ukryte testy, uruchamia jeszcze raz na szerszym zestawie wejść
        (zakwas/szersze.py) i porównuje z rozwiązaniem wzorcowym na tych samych wejściach. Mierzy, ile
        zaakceptowanych odpowiedzi jest błędnych poza 12 testami (od E03b).

Kod uruchamia sprawdzacz (zakwas/sprawdzacz, C#) w piaskownicy bwrap: bez sieci, bez katalogów
domowych i dysków z danymi, system plików tylko do odczytu, osobna przestrzeń procesów. Każdy
robotnik to jeden taki proces. Odpowiedź, która przekroczy limit czasu albo zabije proces, dostaje
jedną powtórkę na świeżym procesie.
"""
import argparse
import collections
import hashlib
import json
import os
import pathlib
import queue
import re
import select
import subprocess
import sys
import threading
import time

BIN = str(pathlib.Path(__file__).resolve().parent / "sprawdzacz-bin")
MIN_ROZNYCH = 3      # wzorzec musi dawać co najmniej tyle różnych wyników na wejściach testowych
ROBOTNIKOW = 16
LIMIT_S = 10.0       # na jedną odpowiedź (wszystkie jej testy)
LIMIT_STARTU_S = 120.0
LIMIT_SZERZEJ_S = 60.0  # na jedną odpowiedź przy kilkuset wejściach
PAMIEC = "0x20000000"  # 512 MB sterty na proces

BWRAP = [
    "bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
    "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin",
    "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--ro-bind", BIN, "/app", "--chdir", "/tmp",
    "--setenv", "PATH", "/usr/bin", "--setenv", "HOME", "/tmp", "--setenv", "DOTNET_EnableDiagnostics", "0",
    "--setenv", "DOTNET_GCHeapHardLimit", PAMIEC, "--setenv", "DOTNET_gcServer", "0", "--setenv", "DOTNET_NOLOGO", "1",
    "/usr/bin/dotnet", "/app/Sprawdzacz.dll",
]
ROZRUCH = {"klucz": "rozruch", "kod": "public static int Solve(int n) { return n + 1; }", "param": ["int"], "zwraca": "int", "wejscia": [[1]]}
# Blok kończy się na najbliższych trzech grawisach, gdziekolwiek stoją (w C# nie mają znaczenia), albo na końcu tekstu.
PLOT = re.compile(r"```[^\n`]*\n(.*?)(?:```|\Z)", re.S)


def wytnij_kod(tekst):
    """Kod z odpowiedzi modelu: zawartość pierwszego bloku ``` (także niedomkniętego) albo cały tekst."""
    m = PLOT.search(tekst)
    return (m.group(1) if m else tekst).strip()


def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def zapisz(rekordy, sciezka):
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        for r in rekordy:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


class Robotnik:
    """Jeden proces sprawdzacza w piaskownicy."""

    def __init__(self):
        self.p = subprocess.Popen(BWRAP, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
        stan, odp = self.wyslij(ROZRUCH, LIMIT_STARTU_S)
        if stan != "ok" or odp.get("wyniki") != ["=2"]:
            self.zabij()
            raise RuntimeError(f"sprawdzacz nie wystartował ({stan}, {odp})")

    def wyslij(self, praca, limit):
        """('ok', wynik) albo ('czas', None), gdy minął limit, albo ('awaria', None), gdy proces padł."""
        try:
            self.p.stdin.write((json.dumps(praca) + "\n").encode())
        except OSError:
            return "awaria", None
        # Czytamy do końca linii z jednym limitem na całość, żeby urwana odpowiedź nie zawiesiła wątku.
        termin, linia, fd = time.monotonic() + limit, b"", self.p.stdout.fileno()
        while not linia.endswith(b"\n"):
            zostalo = termin - time.monotonic()
            if zostalo <= 0 or not select.select([fd], [], [], zostalo)[0]:
                return "czas", None
            kawalek = os.read(fd, 65536)
            if not kawalek:
                return "awaria", None
            linia += kawalek
        return "ok", json.loads(linia)

    def zabij(self):
        self.p.kill()
        self.p.wait()
        self.p.stdin.close()
        self.p.stdout.close()


def uruchom(prace, robotnikow=ROBOTNIKOW, limit=LIMIT_S):
    """prace: słowniki z polami klucz, kod, param, zwraca, wejscia. Zwraca {klucz: wynik sprawdzacza}."""
    kolejka = queue.Queue()
    for p in prace:
        kolejka.put((p, 0))
    wyniki, bledy = {}, []

    def petla():
        rob = None
        try:
            while True:
                try:
                    praca, proba = kolejka.get_nowait()
                except queue.Empty:
                    break
                if rob is None:
                    rob = Robotnik()
                stan, odp = rob.wyslij(praca, limit)
                if stan == "ok":
                    if odp["werdykt"] == "blad-sprawdzacza":
                        raise RuntimeError(f"błąd sprawdzacza przy pracy {praca['klucz']}: {odp['szczegol'][:300]}")
                    wyniki[praca["klucz"]] = odp
                    continue
                rob.zabij()
                rob = None
                if proba == 0:
                    kolejka.put((praca, 1))
                else:
                    wyniki[praca["klucz"]] = {"klucz": praca["klucz"], "werdykt": stan, "szczegol": "", "wyniki": []}
        except Exception as e:  # błąd sędziego ma zatrzymać całość, a nie zniknąć w wątku
            bledy.append(e)
        finally:
            if rob is not None:
                rob.zabij()

    watki = [threading.Thread(target=petla) for _ in range(min(robotnikow, max(1, len(prace))))]
    for w in watki:
        w.start()
    for w in watki:
        w.join()
    if bledy:
        raise bledy[0]
    brak = [p["klucz"] for p in prace if p["klucz"] not in wyniki]
    if brak:
        raise RuntimeError(f"brak wyniku dla {len(brak)} prac")
    return wyniki


def praca(klucz, kod, zadanie):
    return {"klucz": klucz, "kod": kod, "param": zadanie["param"], "zwraca": zadanie["zwraca"], "wejscia": zadanie["wejscia"]}


def wzorce(args):
    zadania = wczytaj(args.zadania)
    wyniki = uruchom([praca(z["id"], z["wzorzec_kod"], z) for z in zadania])
    odrzucone = collections.Counter()
    kolejki = collections.defaultdict(lambda: collections.defaultdict(list))  # komórka -> szablon -> dobre zadania w kolejności pliku
    for z in zadania:
        w = wyniki[z["id"]]
        if w["werdykt"] != "ok":
            odrzucone[f"{w['werdykt']}: {z['szablon']}: {w['szczegol'][:80]}"] += 1
        elif any(x.startswith("!") for x in w["wyniki"]):
            odrzucone[f"wyjątek albo null we wzorcu: {z['szablon']}"] += 1
        elif len(set(w["wyniki"])) < MIN_ROZNYCH:
            odrzucone[f"za mało różnych wyników: {z['szablon']}"] += 1
        else:
            kolejki[(z["rodzina"], z["poziom"])][z["szablon"]].append(z)
    # Z każdej komórki N zadań, na zmianę z każdego szablonu (w kolejności nazw), dopóki szablon ma dobre zadania.
    wybrane, za_malo = set(), {}
    for komorka in sorted({(z["rodzina"], z["poziom"]) for z in zadania}):
        po_szablonach = [list(v) for _, v in sorted(kolejki[komorka].items())]
        ile = 0
        while ile < args.na_komorke and any(po_szablonach):
            for lista in po_szablonach:
                if lista and ile < args.na_komorke:
                    wybrane.add(lista.pop(0)["id"])
                    ile += 1
        if ile < args.na_komorke:
            za_malo[komorka] = ile
    if za_malo:
        sys.exit(f"za mało dobrych zadań w komórkach: {za_malo}; odrzucone: {dict(odrzucone)}")
    dobre = [{**z, "oczekiwane": wyniki[z["id"]]["wyniki"]} for z in zadania if z["id"] in wybrane]  # w kolejności pliku
    zapisz(dobre, args.out)
    if args.dla_maca:
        zapisz([{k: z[k] for k in ("id", "rodzina", "poziom", "szablon", "opis", "sygnatura", "skrot")} for z in dobre], args.dla_maca)
    print(f"{len(dobre)} zadań z oczekiwanymi wynikami -> {args.out}; wygenerowanych {len(zadania)}, odrzucone: {dict(odrzucone) or 'brak'}")


def ocen_odpowiedzi(zadania, odpowiedzi):
    """Dopisuje do odpowiedzi pola „dobrze”, „kategoria” i „szczegol”. zadania: {id: zadanie z polem „oczekiwane”}."""
    prace, klucze = {}, []
    for o in odpowiedzi:
        z = zadania.get(o["id"])
        if z is None:
            sys.exit(f"odpowiedź do nieznanego zadania: {o['id']}")
        kod = wytnij_kod(o["tekst"])
        # Te same odpowiedzi na to samo zadanie kompilujemy raz.
        klucz = hashlib.sha256((o["id"] + "\0" + kod).encode()).hexdigest()
        klucze.append(klucz)
        prace.setdefault(klucz, praca(klucz, kod, z))
    wyniki = uruchom(list(prace.values()))
    for o, klucz in zip(odpowiedzi, klucze):
        w = wyniki[klucz]
        if w["werdykt"] != "ok":
            kategoria = w["werdykt"]
        elif w["wyniki"] == zadania[o["id"]]["oczekiwane"]:
            kategoria = "dobrze"
        elif any(x.startswith("!") and x != "!null" for x in w["wyniki"]):
            kategoria = "wyjatek"
        else:
            kategoria = "zly-wynik"  # także zwrócony null
        o["dobrze"], o["kategoria"], o["szczegol"] = kategoria == "dobrze", kategoria, w["szczegol"][:200]
    return odpowiedzi


def ocen(args):
    zadania = {z["id"]: z for z in wczytaj(args.wzorce)}
    odpowiedzi = ocen_odpowiedzi(zadania, wczytaj(args.odp))
    proby = collections.defaultdict(list)
    for o in odpowiedzi:
        proby[o["id"]].append(o["dobrze"])
    brak = [i for i in zadania if i not in proby]
    if brak:
        sys.exit(f"brak odpowiedzi do {len(brak)} zadań, np. {brak[:3]}")
    if len({len(p) for p in proby.values()}) != 1:
        sys.exit("liczba prób nie jest równa dla wszystkich zadań")
    zapisz([{k: v for k, v in o.items() if k != "tekst"} for o in odpowiedzi], args.out)

    komorki = collections.defaultdict(lambda: [0, 0.0, 0])  # (rodzina, poziom) -> [zadań, suma trafień, choć raz]
    szablony = collections.defaultdict(lambda: [0, 0.0, 0])
    for i, w in proby.items():
        z = zadania[i]
        for k in [komorki[(z["rodzina"], z["poziom"])], komorki[(z["rodzina"], 0)], komorki[("razem", z["poziom"])], komorki[("razem", 0)],
                  szablony[z["szablon"]]]:
            k[0] += 1
            k[1] += sum(w) / len(w)
            k[2] += any(w)
    ile_prob = len(next(iter(proby.values())))
    kategorie = collections.Counter(o["kategoria"] for o in odpowiedzi)
    print(f"zadań: {len(proby)}, prób na zadanie: {ile_prob}, kategorie: {dict(kategorie.most_common())}")
    print(f"{'rodzina':10s} {'poz.1':>7s} {'poz.2':>7s} {'poz.3':>7s} {'razem':>7s}" + ("   choć raz (razem)" if ile_prob > 1 else ""))
    podsumowanie = {}
    for rodzina in sorted({k[0] for k in komorki if k[0] != "razem"}) + ["razem"]:
        wiersz = f"{rodzina:10s}"
        for poziom in (1, 2, 3, 0):
            n, trafienia, raz = komorki[(rodzina, poziom)]
            wiersz += f" {100 * trafienia / n:6.1f}%" if n else "       —"
            podsumowanie[f"{rodzina}:{poziom}"] = {"n": n, "skutecznosc": trafienia / n if n else None, "choc_raz": raz / n if n else None}
        if ile_prob > 1:
            n, _, raz = komorki[(rodzina, 0)]
            wiersz += f"   {100 * raz / n:6.1f}%"
        print(wiersz)
    podsumowanie["kategorie"] = dict(kategorie)
    podsumowanie["szablony"] = {n: {"n": k[0], "skutecznosc": k[1] / k[0], "choc_raz": k[2] / k[0]} for n, k in sorted(szablony.items())}
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(podsumowanie, f, ensure_ascii=False, indent=1)


def szerzej(args):
    from szersze import szersze_wejscia
    zadania = {z["id"]: z for z in wczytaj(args.wzorce)}
    oceny = {(o["id"], o["proba"]): o["dobrze"] for o in wczytaj(args.oceny)}
    przyjete = [o for o in wczytaj(args.odp) if oceny[(o["id"], o["proba"])]]
    wejscia = {i: szersze_wejscia(zadania[i]) for i in sorted({o["id"] for o in przyjete})}
    # Wyniki wzorcowe na szerszych wejściach; wejście, na którym wzorzec rzuca wyjątek, nie bierze udziału.
    wz = uruchom([{"klucz": i, "kod": zadania[i]["wzorzec_kod"], "param": zadania[i]["param"], "zwraca": zadania[i]["zwraca"], "wejscia": w}
                  for i, w in wejscia.items()], limit=LIMIT_SZERZEJ_S)
    for i in list(wejscia):
        if wz[i]["werdykt"] != "ok":
            sys.exit(f"wzorzec zadania {i} na szerszych wejściach: {wz[i]['werdykt']} {wz[i]['szczegol'][:200]}")
        dobre = [k for k, x in enumerate(wz[i]["wyniki"]) if not x.startswith("!")]
        wejscia[i] = [wejscia[i][k] for k in dobre]
        wz[i] = [wz[i]["wyniki"][k] for k in dobre]
    prace, klucze = {}, []
    for o in przyjete:
        z = zadania[o["id"]]
        kod = wytnij_kod(o["tekst"])
        klucz = hashlib.sha256((o["id"] + "\0" + kod).encode()).hexdigest()
        klucze.append(klucz)
        prace.setdefault(klucz, {"klucz": klucz, "kod": kod, "param": z["param"], "zwraca": z["zwraca"], "wejscia": wejscia[o["id"]]})
    wyniki = uruchom(list(prace.values()), limit=LIMIT_SZERZEJ_S)
    rekordy, kategorie = [], collections.Counter()
    po_szablonach = collections.defaultdict(lambda: [0, 0])
    for o, klucz in zip(przyjete, klucze):
        w, oczekiwane = wyniki[klucz], wz[o["id"]]
        rekord = {"id": o["id"], "proba": o["proba"], "wejsc": len(oczekiwane)}
        if w["werdykt"] != "ok":
            rekord.update(dobrze_szerzej=False, kategoria=w["werdykt"])
        elif w["wyniki"] == oczekiwane:
            rekord.update(dobrze_szerzej=True, kategoria="dobrze")
        else:
            k = next(k for k, (a, b) in enumerate(zip(w["wyniki"], oczekiwane)) if a != b)
            rekord.update(dobrze_szerzej=False, kategoria="inny-wynik", rozni_sie_na=sum(a != b for a, b in zip(w["wyniki"], oczekiwane)),
                          przyklad={"wejscie": wejscia[o["id"]][k][0], "wzorzec": oczekiwane[k][:80], "odpowiedz": w["wyniki"][k][:80]})
        rekordy.append(rekord)
        kategorie[rekord["kategoria"]] += 1
        s = po_szablonach[zadania[o["id"]]["szablon"]]
        s[0] += 1
        s[1] += not rekord["dobrze_szerzej"]
    zapisz(rekordy, args.out)
    zle = sum(not x["dobrze_szerzej"] for x in rekordy)
    print(f"odpowiedzi przyjętych przez 12 testów: {len(rekordy)}; błędnych na szerszych wejściach: {zle} "
          f"({100 * zle / max(1, len(rekordy)):.1f}%); kategorie: {dict(kategorie.most_common())}")
    print("  szablony z błędnie przyjętymi:", {n: f"{b}/{a}" for n, (a, b) in sorted(po_szablonach.items()) if b})
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"przyjete": len(rekordy), "bledne_szerzej": zle, "kategorie": dict(kategorie),
                       "szablony": {n: {"przyjete": a, "bledne_szerzej": b} for n, (a, b) in sorted(po_szablonach.items())}}, f, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="tryb", required=True)
    w = sub.add_parser("wzorce")
    w.add_argument("--zadania", required=True)
    w.add_argument("--na-komorke", type=int, required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--dla-maca")
    w.set_defaults(f=wzorce)
    o = sub.add_parser("ocen")
    o.add_argument("--wzorce", required=True)
    o.add_argument("--odp", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--json")
    o.set_defaults(f=ocen)
    s = sub.add_parser("szerzej")
    s.add_argument("--wzorce", required=True)
    s.add_argument("--odp", required=True)
    s.add_argument("--oceny", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--json")
    s.set_defaults(f=szerzej)
    args = ap.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
