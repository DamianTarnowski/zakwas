#!/usr/bin/env python3
"""Odpowiedzi wzorcowe z prawdziwego kompilatora (uruchamiać na R620).

Bierze plik zadań z generator.py, składa z nich jeden projekt C# (każde zadanie to osobna metoda),
kompiluje, uruchamia i dopisuje pole „wzorzec”. Zadanie odpada, gdy rzuci wyjątek, nic nie wypisze
albo wypisze więcej niż jedną linię.

Użycie:
    python3 wzorzec.py --zadania zadania.jsonl --out zadania-wzorce.jsonl --roboczy /mnt/ssd/zakwas/tmp/wz \\
        [--bez-wzorca zadania-dla-maca.jsonl]
"""
import argparse
import json
import pathlib
import shutil
import subprocess

CSPROJ = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net11.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>disable</Nullable>
    <InvariantGlobalization>true</InvariantGlobalization>
    <NoWarn>CS0162;CS0219;CS8509;CS8846;CS0164;CS1717</NoWarn>
    <TreatWarningsAsErrors>false</TreatWarningsAsErrors>
  </PropertyGroup>
</Project>
"""

# Parametr o nazwie Console przesłania System.Console, więc program z zadania pisze do bufora.
PROGRAM = """using System.Globalization;
using System.Text.Json;

CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
var zadania = new (string Id, Action<TextWriter> Kod)[]
{
%(wpisy)s
};
foreach (var (id, kod) in zadania)
{
    var bufor = new StringWriter(CultureInfo.InvariantCulture) { NewLine = "\\n" };
    string blad = null;
    try { kod(bufor); }
    catch (Exception e) { blad = e.GetType().Name; }
    System.Console.WriteLine(JsonSerializer.Serialize(new { id, wyjscie = bufor.ToString(), blad }));
}

static class Z
{
%(metody)s
}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zadania", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--roboczy", required=True, help="katalog roboczy na projekt C# (zostanie usunięty)")
    ap.add_argument("--bez-wzorca", help="zapisz też te same zadania bez pola „wzorzec” (plik dla Maca)")
    args = ap.parse_args()

    with open(args.zadania, encoding="utf-8") as f:
        zadania = [json.loads(linia) for linia in f if linia.strip()]

    roboczy = pathlib.Path(args.roboczy)
    if roboczy.exists():
        shutil.rmtree(roboczy)
    roboczy.mkdir(parents=True)

    wpisy, metody = [], []
    for i, z in enumerate(zadania):
        wpisy.append(f"    ({json.dumps(z['id'])}, Z.T{i}),")
        cialo = "\n".join("        " + linia for linia in z["kod"].split("\n"))
        metody.append(f"    public static void T{i}(TextWriter Console)\n    {{\n{cialo}\n    }}")
    (roboczy / "Wzorzec.csproj").write_text(CSPROJ, encoding="utf-8")
    (roboczy / "Program.cs").write_text(PROGRAM % {"wpisy": "\n".join(wpisy), "metody": "\n\n".join(metody)}, encoding="utf-8")

    wynik = subprocess.run(
        ["dotnet", "run", "-c", "Release", "--project", str(roboczy)],
        capture_output=True, text=True, timeout=1800,
    )
    if wynik.returncode != 0:
        print(wynik.stdout[-6000:])
        print(wynik.stderr[-3000:])
        raise SystemExit("kompilacja albo uruchomienie nie powiodło się; katalog roboczy zostaje do wglądu")

    wyjscia = {}
    for linia in wynik.stdout.splitlines():
        if linia.startswith("{"):
            rekord = json.loads(linia)
            wyjscia[rekord["id"]] = rekord

    dobre, odrzucone = [], {}
    for z in zadania:
        rekord = wyjscia.get(z["id"])
        powod = None
        if rekord is None:
            powod = "brak wyniku"
        elif rekord["blad"]:
            powod = rekord["blad"]
        else:
            tekst = rekord["wyjscie"]
            linie = tekst.rstrip("\n").split("\n")
            if tekst.strip() == "":
                powod = "puste wyjście"
            elif len(linie) != 1:
                powod = "więcej niż jedna linia"
            elif linie[0] != linie[0].strip():
                powod = "białe znaki na brzegu"
        if powod:
            odrzucone[powod] = odrzucone.get(powod, 0) + 1
            continue
        dobre.append({**z, "wzorzec": linie[0]})

    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for z in dobre:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    if args.bez_wzorca:
        with open(args.bez_wzorca, "w", encoding="utf-8", newline="\n") as f:
            for z in dobre:
                f.write(json.dumps({k: v for k, v in z.items() if k != "wzorzec"}, ensure_ascii=False) + "\n")
    shutil.rmtree(roboczy)
    print(f"{len(dobre)} zadań ze wzorcem -> {args.out}; odrzucone: {odrzucone or 'brak'}")


if __name__ == "__main__":
    main()
