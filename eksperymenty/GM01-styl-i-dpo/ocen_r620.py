#!/usr/bin/env python3
"""GM01: Sędzia końcowy na R620 (test wewnętrzny Zakwasu + HumanEval-CS z sondami i poprawką kolekcji RP08).

Uruchamiać na R620 z niskim priorytetem (nice -n 15), maks. 6 robotników, wyłącznie po skasowaniu poda GPU:
    nice -n 15 python3 ocen_r620.py --root /mnt/ssd/zakwas --dane-dir /mnt/ssd/zakwas/dane/gm01 --wyniki-dir /mnt/ssd/zakwas/wyniki/GM01
"""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import json
import pathlib
import re
import secrets
import subprocess
import sys
import tempfile
import time

LINIE = [31, 32, 33]
POWTORZENIA = [1, 2, 3]
WARIANTY = ["U0", "W_m0", "W_m0_tok", "W_all", "U0_sft2", "U0_dpo", "U0_dpo_nll"]
ROBOTNIKOW = 6

SDKVER = "11.0.101"
CFLAGS = "-nologo -noconfig -nostdlib -target:exe -langversion:latest -optimize+ -unsafe- -warn:0"
FENCE = "`" * 3
BLOCK = re.compile(FENCE + r"[^\n`]*\n(.*?)(?:" + FENCE + r"|\Z)", re.S)
USING = re.compile(r"^\s*using\s+(?:(?:static|\w+\s*=)\s+)?[A-Za-z0-9_.]+\s*;\s*(?://.*)?$")
COMMENTS = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.S)
DENIED = re.compile(
    r"(^\s*#|\b(?:Gm01Probe|Gm01Value|Main|DllImport|LibraryImport|unsafe|extern|Console|Environment|Process|"
    r"Activator|AppDomain|Reflection|Assembly|NativeLibrary|Thread|Task|Socket|Marshal|NetworkStream|FileStream|"
    r"StreamReader|StreamWriter|File|Directory|WebClient|HttpClient)\b|System\s*\.\s*(?:IO|Net|Runtime|Reflection|Threading)\b)",
    re.M,
)


def wczytaj_jsonl(path: pathlib.Path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def zapisz_jsonl(rows, path: pathlib.Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(path)


def lista_tagow():
    tags = [("M0", 0, "M0", 0)]
    for L in LINIE:
        for arm in WARIANTY:
            for r in POWTORZENIA:
                tags.append((f"L{L}-{arm}-r{r}", L, arm, r))
    return tags


# --- Część 1: Test wewnętrzny GM01 (zakwas/sprawdz.py, bwrap) ---

def ocen_wewnetrzny(kod_dir: pathlib.Path, dane_dir: pathlib.Path, wyniki_dir: pathlib.Path):
    sys.path.insert(0, str(kod_dir))
    import sprawdz

    odp_dir = wyniki_dir / "odpowiedzi"
    oceny_dir = wyniki_dir / "oceny"
    oceny_dir.mkdir(parents=True, exist_ok=True)

    tags = lista_tagow()
    csv_rows = []
    for part in ("test-znane", "test-nowe"):
        wzorce_list = wczytaj_jsonl(dane_dir / f"{part}.wzorce.jsonl")
        wzorce = {z["id"]: z for z in wzorce_list}

        # Deduplikacja identycznych (id, wyciety_kod) wśród wszystkich 64 modeli
        unikalne = {}
        mapowanie = {}  # (tag, id) -> klucz
        for tag, _, _, _ in tags:
            odp = wczytaj_jsonl(odp_dir / f"{tag}.{part}.jsonl")
            assert len(odp) == len(wzorce), (tag, part, len(odp))
            for o in odp:
                kod = sprawdz.wytnij_kod(o["tekst"])
                k = hashlib.sha256(f"{o['id']}\0{kod}".encode("utf-8")).hexdigest()
                mapowanie[(tag, o["id"])] = k
                if k not in unikalne:
                    z = wzorce[o["id"]]
                    unikalne[k] = {
                        "klucz": k, "kod": kod, "param": z["param"],
                        "zwraca": z["zwraca"], "wejscia": z["wejscia"], "oczekiwane": z["oczekiwane"],
                    }

        print(f"WEW {part}: {len(tags) * len(wzorce)} odpowiedzi -> {len(unikalne)} unikalnych kodów ({ROBOTNIKOW} robotników)", flush=True)
        t0 = time.monotonic()
        prace = [{k: v[k] for k in ("klucz", "kod", "param", "zwraca", "wejscia")} for v in unikalne.values()]
        surowe = sprawdz.uruchom(prace, robotnikow=ROBOTNIKOW)
        print(f"WEW {part}: oceniono w {time.monotonic() - t0:.1f}s", flush=True)

        for tag, L, arm, r in tags:
            odp = wczytaj_jsonl(odp_dir / f"{tag}.{part}.jsonl")
            oc_rows = []
            for o in odp:
                k = mapowanie[(tag, o["id"])]
                w = surowe[k]
                oczek = unikalne[k]["oczekiwane"]
                werd = w["werdykt"]
                if werd == "ok":
                    dobrze = (w["wyniki"] == oczek)
                    kat = "ok" if dobrze else "zly-wynik"
                else:
                    dobrze = False
                    kat = werd
                oc_rows.append({
                    "id": o["id"], "proba": 0, "dobrze": dobrze, "werdykt": kat,
                    "tokeny": o.get("tokeny", 0), "uciete": o.get("uciete", False),
                })
                z = wzorce[o["id"]]
                csv_rows.append({
                    "tag": tag, "linia": L, "wariant": arm, "powtorzenie": r,
                    "czesc": part, "szablon": z["szablon"], "rodzina": z["rodzina"],
                    "poziom": z["poziom"], "id": o["id"],
                    "zaliczone": int(dobrze), "werdykt": kat, "tokeny": o.get("tokeny", 0),
                })
            zapisz_jsonl(oc_rows, oceny_dir / f"{tag}.{part}.oceny.jsonl")

    csv_path = wyniki_dir / "werdykty_wew.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["tag", "linia", "wariant", "powtorzenie", "czesc", "szablon", "rodzina", "poziom", "id", "zaliczone", "werdykt", "tokeny"])
        w.writeheader()
        w.writerows(csv_rows)
    print(f"Zapisano {csv_path} ({len(csv_rows)} wierszy)", flush=True)


# --- Część 2: HumanEval-CS w piaskownicy bwrap na R620 (orig + rp08) ---

def extract_he(text: str):
    m = BLOCK.search(text)
    code = (m.group(1) if m else text).strip()
    body, usings = [], []
    for line in code.splitlines():
        (usings if USING.fullmatch(line) else body).append(line)
    return "\n".join(usings), "\n".join(body).strip()


def rewrite_assertion_rp08(old: str) -> str:
    prefix = "Debug.Assert("
    assert old.startswith(prefix) and old.endswith("));") and old.count(".Equals(") == 1
    actual, right = old[len(prefix):-2].split(".Equals(")
    assert actual.endswith(")") and right.endswith(")")
    ref = right[:-1]
    assert ref.startswith(("(new List<", "(new Dictionary<", "(Tuple.Create("))
    assert old == prefix + actual + ".Equals(" + ref + "));"
    return prefix + "global::Gm01Value.Same(" + actual + ", " + ref + "));"


def build_he_source(task, usings: str, body: str, marker: str, helper_cs: str):
    checks = task["assertions"]
    calls = "\n".join(c.replace("Debug.Assert(", "global::Gm01Probe.Check(", 1) for c in checks)
    use_helper = any("global::Gm01Value.Same(" in c for c in checks)
    return (
        task["imports"] + "\n" + usings + "\nclass Problem {\n" + body + "\n"
        + "    public static void Main(string[] args) {\n"
        + "        try {\n"
        + calls + "\n"
        + f'            if (global::Gm01Probe.Count == {len(checks)}) System.Console.WriteLine("{marker}:PASS");\n'
        + "        }\n"
        + f'        catch (System.Exception) {{ System.Console.WriteLine("{marker}:THREW"); }}\n'
        + "    }\n}\n"
        + "internal static class Gm01Probe {\n"
        + "    internal static int Count { get; private set; }\n"
        + "    internal static void Check(bool value) {\n"
        + f'        if (!value) {{ System.Console.WriteLine("{marker}:FAIL"); System.Environment.Exit(12); }}\n'
        + "        Count++;\n"
        + "    }\n}\n"
        + (("\n" + helper_cs + "\n") if use_helper else "")
    )


def sandbox_he(source: str, marker: str, compile_only: bool = False):
    script = f"""
set -eu
umask 077
ulimit -c 0
ulimit -f 131072
cd /tmp
cat > P.cs
for f in /usr/lib/dotnet/packs/Microsoft.NETCore.App.Ref/11.*/ref/net11.0/*.dll; do echo "-r:$f"; done > refs
if ! /usr/bin/timeout -k 2 30 /usr/bin/dotnet /usr/lib/dotnet/sdk/{SDKVER}/Roslyn/bincore/csc.dll {CFLAGS} @refs -out:P.dll P.cs; then exit 31; fi
echo '{marker}:COMPILED'
""" + ("" if compile_only else """
echo '{"runtimeOptions":{"tfm":"net11.0","framework":{"name":"Microsoft.NETCore.App","version":"11.0.0"}}}' > P.runtimeconfig.json
exec /usr/bin/timeout -k 1 10 /usr/bin/dotnet ./P.dll
""")
    cmd = [
        "bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
        "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin",
        "--proc", "/proc", "--dev", "/dev", "--perms", "1777", "--tmpfs", "/tmp", "--chdir", "/tmp",
        "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp",
        "--setenv", "DOTNET_CLI_TELEMETRY_OPTOUT", "1",
        "--setenv", "DOTNET_PROCESSOR_COUNT", "1",
        "--setenv", "DOTNET_EnableDiagnostics", "0",
        "--setenv", "DOTNET_GCHeapHardLimit", "0x20000000",
        "--setenv", "DOTNET_gcServer", "0",
        "--setenv", "DOTNET_NOLOGO", "1",
        "--setenv", "LANG", "C.UTF-8",
        "--setenv", "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT", "0",
        "/bin/sh", "-c", script,
    ]
    with tempfile.TemporaryFile() as logs:
        r = subprocess.run(cmd, input=source.encode("utf-8"), stdout=logs, stderr=logs, timeout=52)
        end = logs.seek(0, 2)
        logs.seek(0)
        data = logs.read(4096)
        if end > 4096:
            logs.seek(-4096, 2)
            data += logs.read(4096)
        out = data.decode("utf-8", "replace")

    if marker + ":COMPILED" not in out:
        if r.returncode == 31 and "P.cs(" in out and "error CS" in out:
            errs = re.findall(r"error (CS\d+)", out)
            return "compile", (errs[0] if errs else "CS")
        raise RuntimeError(f"Awaria kompilatora/piaskownicy rc={r.returncode}: {out[:400]}")
    if compile_only:
        return "compiled", ""
    if r.returncode == 0 and marker + ":PASS" in out:
        return "pass", ""
    if r.returncode == 12 and marker + ":FAIL" in out:
        return "wrong", ""
    if marker + ":THREW" in out:
        return "exception", ""
    if r.returncode in (124, 137):
        return "timeout", ""
    if any(w in out for w in ("You must install", "Could not execute", "bwrap:", "error while loading shared")):
        raise RuntimeError(f"Awaria środowiska wykonawczego: {out[:320]}")
    return "runtime", str(r.returncode)


def eval_he_one(task, body: str, usings: str, helper_cs: str, compile_only: bool = False):
    if not body:
        return "empty", ""
    if DENIED.search(COMMENTS.sub("", usings + "\n" + body)):
        return "excluded", ""
    marker = secrets.token_hex(16)
    return sandbox_he(build_he_source(task, usings, body, marker, helper_cs), marker, compile_only=compile_only)


def run_he_probes(helper_cs: str):
    # 4 podstawowe sondy
    base_task = {"imports": "using System;\n", "assertions": ["Debug.Assert(Probe(2)==4);", "Debug.Assert(Probe(-1)==-2);"]}
    for expr, exp in [("2*x", "pass"), ("2+x", "wrong"), ("throw new Exception()", "exception"), ("unknown", "compile")]:
        got = eval_he_one(base_task, f"public static int Probe(int x) => {expr};", "", helper_cs)
        assert got[0] == exp, (expr, got, exp)

    # 12 sond kolekcyjnych (identycznych z RP08)
    hdr = "using System;\nusing System.Collections.Generic;\n"
    probes = [
        ("List<long>", "new(){1,2}", "new List<long>{1,2}", "pass"),
        ("List<long>", "new(){2,1}", "new List<long>{1,2}", "wrong"),
        ("List<long>", "new(){1}", "new List<long>{1,2}", "wrong"),
        ("List<List<long>>", "new(){new(){1,2},new()}", "new List<List<long>>{new(){1,2},new()}", "pass"),
        ("List<List<long>>", "new(){new(){9,2},new()}", "new List<List<long>>{new(){1,2},new()}", "wrong"),
        ("Dictionary<string,long>", 'new(){{"b",2},{"a",1}}', 'new Dictionary<string,long>{{"a",1},{"b",2}}', "pass"),
        ("Dictionary<string,long>", 'new(){{"a",1},{"b",3}}', 'new Dictionary<string,long>{{"a",1},{"b",2}}', "wrong"),
        ("Tuple<long,List<long>>", "Tuple.Create(1L,new List<long>{2})", "Tuple.Create(1L,new List<long>{2})", "pass"),
        ("List<object>", "new(){1}", "new List<object>{1L}", "wrong"),
        ("List<long>", "new()", "new List<long>()", "pass"),
        ("Tuple<long,List<long>>", "Tuple.Create(1L,new List<long>{3})", "Tuple.Create(1L,new List<long>{2})", "wrong"),
        ("List<long>", "null", "new List<long>()", "wrong"),
    ]
    for kind, body, expected, res in probes:
        method = f"public static {kind} Probe() => {body};"
        raw = f"Debug.Assert(Probe().Equals(({expected})));"
        t_orig = {"imports": hdr, "assertions": [raw]}
        t_rp08 = {"imports": hdr, "assertions": [rewrite_assertion_rp08(raw)]}
        before = eval_he_one(t_orig, method, "", helper_cs)[0]
        after = eval_he_one(t_rp08, method, "", helper_cs)[0]
        assert before == ("exception" if body == "null" else "wrong") and after == res, (kind, before, after, res)
    print("HE PROBES OK: 4 podstawowe + 12 kolekcyjnych (RP08) zaliczone!", flush=True)


def ocen_humaneval(dane_dir: pathlib.Path, wyniki_dir: pathlib.Path, helper_cs: str):
    run_he_probes(helper_cs)
    checks_list = json.loads((dane_dir / "humaneval" / "checks.json").read_text(encoding="utf-8"))
    assert len(checks_list) == 158
    checks_orig = {c["id"]: c for c in checks_list}

    # Zbuduj wariant RP08 dla 45 zadań kolekcyjnych
    checks_rp08 = {}
    rewritten_tasks = 0
    rewritten_asserts = 0
    for c in checks_list:
        sig = c["signature"].split("static ", 1)[1].rsplit(" " + c["name"] + "(", 1)[0]
        if any(t in sig for t in ("List<", "Dictionary<", "[]")):
            new_a = [rewrite_assertion_rp08(a) for a in c["assertions"]]
            checks_rp08[c["id"]] = c | {"assertions": new_a}
            rewritten_tasks += 1
            rewritten_asserts += len(new_a)
        else:
            checks_rp08[c["id"]] = c
    assert (rewritten_tasks, rewritten_asserts) == (45, 246), (rewritten_tasks, rewritten_asserts)
    print(f"HE RP08 rewrite verified: {rewritten_tasks} zadań, {rewritten_asserts} asercji", flush=True)

    odp_dir = wyniki_dir / "odpowiedzi"
    tags = lista_tagow()
    cache_path = wyniki_dir / "oceny" / "humaneval_cache.jsonl"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache = {}
    if cache_path.exists():
        for row in wczytaj_jsonl(cache_path):
            cache[row["key"]] = row["val"]

    # Zbierz unikalne pary (mode, id, usings, body)
    todo = {}
    refs = []  # (tag, L, arm, r, id, tokeny, k_orig, k_rp08)
    for tag, L, arm, r in tags:
        odp = wczytaj_jsonl(odp_dir / f"{tag}.humaneval.jsonl")
        assert len(odp) == 158, (tag, len(odp))
        for o in odp:
            usings, body = extract_he(o["tekst"])
            zid = o["id"]
            is_coll = (checks_rp08[zid] is not checks_orig[zid])
            k_orig = hashlib.sha256(json.dumps(["orig", zid, usings, body]).encode()).hexdigest()
            k_rp08 = hashlib.sha256(json.dumps(["rp08", zid, usings, body]).encode()).hexdigest() if is_coll else k_orig
            refs.append((tag, L, arm, r, zid, o.get("tokeny", 0), k_orig, k_rp08))
            if k_orig not in cache:
                todo.setdefault(k_orig, (checks_orig[zid], body, usings))
            if is_coll and k_rp08 not in cache:
                todo.setdefault(k_rp08, (checks_rp08[zid], body, usings))

    print(f"HE: {len(refs)} odpowiedzi, {len(todo)} nowych unikalnych kompilacji ({ROBOTNIKOW} wątków)", flush=True)
    t0 = time.monotonic()
    with open(cache_path, "a", encoding="utf-8", newline="\n") as cf, ThreadPoolExecutor(max_workers=ROBOTNIKOW) as pool:
        futs = {pool.submit(eval_he_one, task, body, usings, helper_cs): k for k, (task, body, usings) in todo.items()}
        for idx, f in enumerate(as_completed(futs), 1):
            k = futs[f]
            verdict, detail = f.result()
            cache[k] = [verdict, detail]
            cf.write(json.dumps({"key": k, "val": [verdict, detail]}) + "\n")
            cf.flush()
            if idx % 100 == 0 or idx == len(todo):
                print(f"HE {idx}/{len(todo)} ({time.monotonic() - t0:.1f}s)", flush=True)

    csv_path = wyniki_dir / "werdykty_he.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["tag", "linia", "wariant", "powtorzenie", "id", "zaliczone_orig", "werdykt_orig", "zaliczone_rp08", "werdykt_rp08", "tokeny"],
        )
        w.writeheader()
        for tag, L, arm, r, zid, tok, k_orig, k_rp08 in refs:
            vo, _ = cache[k_orig]
            vr, _ = cache[k_rp08]
            w.writerow({
                "tag": tag, "linia": L, "wariant": arm, "powtorzenie": r, "id": zid,
                "zaliczone_orig": int(vo == "pass"), "werdykt_orig": vo,
                "zaliczone_rp08": int(vr == "pass"), "werdykt_rp08": vr,
                "tokeny": tok,
            })
    print(f"Zapisano {csv_path} ({len(refs)} wierszy)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas"))
    ap.add_argument("--dane-dir", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas/dane/gm01"))
    ap.add_argument("--wyniki-dir", type=pathlib.Path, default=pathlib.Path("/mnt/ssd/zakwas/wyniki/GM01"))
    ap.add_argument("--helper-cs", type=pathlib.Path, default=pathlib.Path(__file__).with_name("CollectionChecks.cs"))
    args = ap.parse_args()

    helper_cs = args.helper_cs.read_text(encoding="utf-8")
    ocen_wewnetrzny(args.root / "kod", args.dane_dir, args.wyniki_dir)
    ocen_humaneval(args.dane_dir, args.wyniki_dir, helper_cs)


if __name__ == "__main__":
    main()
