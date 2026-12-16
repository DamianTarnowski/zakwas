"""C# compiler and isolated execution for AZ01. No model or credential is needed here."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SDK = Path("/opt/dotnet")
CFLAGS = "-nologo -noconfig -nostdlib -target:exe -langversion:latest -optimize+ -unsafe- -warn:0"
FENCE = chr(96)*3
BLOCK = re.compile(FENCE+r"[^\n"+chr(96)+r"]*\n(.*?)(?:"+FENCE+r"|\Z)", re.S)
USING = re.compile(r"^\s*using\s+(?:(?:static|\w+\s*=)\s+)?[A-Za-z0-9_.]+\s*;\s*(?://.*)?$")
COMMENTS = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',re.S)
DENIED = re.compile(r"(^\s*#|\b(?:AZ01Probe|Main|DllImport|LibraryImport|unsafe|extern|Console|Environment|Process|Activator|AppDomain|Reflection|Assembly|NativeLibrary|Thread|Task|Socket|Marshal|NetworkStream|FileStream|StreamReader|StreamWriter|File|Directory|WebClient|HttpClient)\b|System\s*\.\s*(?:IO|Net|Runtime|Reflection|Threading)\b)", re.M)


def extract(text):
    m = BLOCK.search(text)
    code = (m[1] if m else text).strip()
    body, usings = [], []
    for line in code.splitlines():
        (usings if USING.fullmatch(line) else body).append(line)
    return "\n".join(usings),"\n".join(body).strip()


def build_source(task, usings, body, marker):
    checks = task["assertions"]
    assert checks and all(c.startswith("Debug.Assert(") and c.endswith(");") for c in checks)
    calls = "\n".join(c.replace("Debug.Assert(", "global::AZ01Probe.Check(", 1) for c in checks)
    return (task["imports"] + "\n" + usings + "\nclass Problem {\n" + body + "\n" + r"""
    public static void Main(string[] args) {
        try {
""" + calls + f"""
            if (global::AZ01Probe.Count == {len(checks)})
                System.Console.WriteLine("{marker}:PASS");
        }}
        catch (System.Exception) {{
            System.Console.WriteLine("{marker}:THREW");
        }}
    }}
}}
internal static class AZ01Probe {{
    internal static int Count {{ get; private set; }}
    internal static void Check(bool value) {{
        if (!value) {{
            System.Console.WriteLine("{marker}:FAIL");
            System.Environment.Exit(12);
        }}
        Count++;
    }}
}}
""")


def sandbox(source,marker,compile_only=False):
    sdkver = "11.0.101"
    script = f"""
set -eu
umask 077
ulimit -c 0
ulimit -f 131072
cd /tmp
cat > P.cs
for f in /dotnet/packs/Microsoft.NETCore.App.Ref/11.*/ref/net11.0/*.dll; do echo "-r:$f"; done > refs
if ! /usr/bin/timeout -k 2 30 /dotnet/dotnet /dotnet/sdk/{sdkver}/Roslyn/bincore/csc.dll {CFLAGS} @refs -out:P.dll P.cs; then exit 31; fi
echo '{marker}:COMPILED'
""" + ("" if compile_only else """
echo '{"runtimeOptions":{"tfm":"net11.0","framework":{"name":"Microsoft.NETCore.App","version":"11.0.0"}}}' > P.runtimeconfig.json
exec /usr/bin/timeout -k 1 10 /dotnet/dotnet ./P.dll
""")
    cmd=["sudo","-n","/usr/bin/bwrap","--unshare-all","--die-with-parent","--new-session",
         "--uid","65534","--gid","65534","--cap-drop","ALL","--clearenv",
         "--ro-bind","/usr","/usr","--symlink","usr/lib","/lib","--symlink","usr/bin","/bin",
         "--symlink","usr/lib64","/lib64","--ro-bind",str(SDK),"/dotnet","--dev","/dev","--proc","/proc",
         "--perms","1777","--tmpfs","/tmp","--chdir","/tmp",
         "--setenv","PATH","/usr/bin:/bin","--setenv","HOME","/tmp",
         "--setenv","DOTNET_ROOT","/dotnet","--setenv","DOTNET_CLI_TELEMETRY_OPTOUT","1",
         "--setenv","DOTNET_PROCESSOR_COUNT","1","--setenv","DOTNET_EnableDiagnostics","0",
         "--setenv","DOTNET_GCHeapHardLimit","0x20000000","--setenv","DOTNET_gcServer","0",
         "--setenv","LANG","C.UTF-8","--setenv","DOTNET_SYSTEM_GLOBALIZATION_INVARIANT","0","/bin/sh","-c",script]
    with tempfile.TemporaryFile() as logs:
        r=subprocess.run(cmd,input=source.encode(),stdout=logs,stderr=logs,timeout=52)
        end = logs.seek(0,2)
        logs.seek(0)
        data = logs.read(4096)
        if end>4096:
            logs.seek(-4096,2)
            data+=logs.read(4096)
        out=data.decode("utf-8","replace")
    if marker+":COMPILED" not in out:
        if r.returncode==31 and "P.cs(" in out and "error CS" in out:
            return "compile", re.findall(r"error (CS\d+)",out)[0]
        raise RuntimeError(f"compiler or isolation failure {r.returncode}: {out[:400]}")
    if compile_only:
        return "compiled",""
    if r.returncode==0 and marker+":PASS" in out:
        return "pass",""
    if r.returncode==12 and marker+":FAIL" in out:
        return "wrong",""
    if marker+":THREW" in out:
        return "exception",""
    if r.returncode in (124,137):
        return "timeout",""
    if any(w in out for w in ["You must install","Could not execute","bwrap:","error while loading shared"]):
        raise RuntimeError(f"runtime failure {out[:320]}")
    return "runtime",str(r.returncode)


def evaluate(task, body, usings="", dry=False):
    if not body:
        return "empty",""
    if DENIED.search(COMMENTS.sub("", usings+"\n"+body)):
        return "excluded",""
    marker=secrets.token_hex(16)
    return sandbox(build_source(task,usings,body,marker),marker,dry)


def validate(samples, checks, workers):
    # Test the compiler and judge, no fake model outputs are supplied.
    example={"imports":"using System;\n", "assertions":["Debug.Assert(Probe(2)==4);","Debug.Assert(Probe(-1)==-2);"]}
    for expr,expected in [("2*x","pass"),("2+x","wrong"),("throw new Exception()","exception"),("unknown","compile")]:
        result=evaluate(example,f"public static int Probe(int x) => {expr};")
        assert result[0]==expected,result
    extra = {"imports":"using System;\n","assertions":["Debug.Assert(Probe());"]}
    probe = 'public static bool Probe() => System.Security.Cryptography.MD5.HashData(new byte[]{1,2,3}).Length==16 && System.Globalization.CultureInfo.GetCultureInfo("pl-PL").Name=="pl-PL";'
    assert evaluate(extra,probe)[0]=="pass"
    def check(row):
        return evaluate(checks[row["id"]],row["signature"]+" { throw new System.NotSupportedException(); }",dry=True)
    with ThreadPoolExecutor(workers) as pool:
        outcomes=list(pool.map(check,samples))
    failed=[(row["id"],out) for row,out in zip(samples,outcomes) if out[0]!="compiled"]
    assert not failed, failed
    print("Preflight passed: five judge checks and",len(outcomes),"signatures with tests",flush=True)


def score(arm, samples, checks, workers):
    out_dir = Path("evidence")
    rows = [json.loads(l) for l in (out_dir/f"exam.{arm}.jsonl").read_text().splitlines()]
    byid={r["id"]:r for r in rows}
    keys={r["id"] for r in samples}
    assert set(byid)==keys and len(rows)==len(keys)==158
    path = out_dir/f"judge.{arm}.jsonl"
    prev={v["id"]:v for v in map(json.loads,path.read_text().splitlines())} if path.exists() else {}
    assert set(prev)<=keys
    def one(row):
        ident=row["id"]
        usings,body=extract(byid[ident]["text"])
        verdict,detail=evaluate(checks[ident],body,usings)
        aux=None
        if verdict=="compile" and row["name"]!="Solve" and re.search(r"\bSolve\s*\(",body):
            renamed=re.sub(r"\bSolve(?=\s*\()",row["name"],body)
            aux=evaluate(checks[ident],renamed,usings)[0]
        return dict(id=ident,verdict=verdict,detail=detail,rename=aux)
    with path.open("a",encoding="utf-8") as f,ThreadPoolExecutor(workers) as pool:
        for record in pool.map(one,[row for row in samples if row["id"] not in prev]):
            f.write(json.dumps(record)+"\n")
            f.flush()
            prev[record["id"]]=record
    assert keys==set(prev)
    print(arm,dict(Counter(v["verdict"] for v in prev.values())),flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("arms",nargs="+")
    ap.add_argument("--workers",type=int,default=5)
    args=ap.parse_args()
    questions=json.loads(Path("questions.json").read_text())
    checks={v["id"]:v for v in json.loads(Path("checks.json").read_text())}
    assert len(questions)==len(checks)==158
    assert {q["id"] for q in questions}==set(checks)
    for arm in args.arms:
        if arm=="preflight":
            validate(questions,checks,args.workers)
        else:
            score(arm,questions,checks,args.workers)
