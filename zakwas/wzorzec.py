#!/usr/bin/env python3
"""Odpowiedzi wzorcowe z prawdziwego kompilatora (uruchamiać na R620).

Bierze plik zadań z generator.py, składa z nich jeden projekt C# (każde zadanie to osobna metoda),
kompiluje, uruchamia i dopisuje pole „wzorzec”. Zadanie odpada, gdy rzuci wyjątek, nic nie wypisze
albo wypisze więcej niż jedną linię.

Z --slad (zadania z pętlą, od E02) kompiluje też wersję programu z dopisanym wypisywaniem stanu
zmiennych (slad.py) i dopisuje pola „zmienne” (nazwy) i „slad” (linie stanu po każdym obiegu pętli).
Zadanie odpada, gdy ślad ma mniej niż 1 albo więcej niż MAX_SLAD linii albo gdy ostatnia linia
programu ze śladem różni się od wzorca.

Użycie:
    python3 wzorzec.py --zadania zadania.jsonl --out zadania-wzorce.jsonl --roboczy /mnt/ssd/zakwas/tmp/wz \\
        [--bez-wzorca zadania-dla-maca.jsonl] [--slad]
"""
import argparse
import json
import pathlib
import shutil
import subprocess

from slad import zmienne_i_kod

MAX_SLAD = 16  # najdłuższy ślad w liniach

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
    ap.add_argument("--bez-wzorca", help="zapisz też te same zadania bez pól „wzorzec” i „slad” (plik dla Maca)")
    ap.add_argument("--slad", action="store_true", help="dopisz ślad pętli liczony przez kompilator")
    args = ap.parse_args()

    with open(args.zadania, encoding="utf-8") as f:
        zadania = [json.loads(linia) for linia in f if linia.strip()]

    roboczy = pathlib.Path(args.roboczy)
    if roboczy.exists():
        shutil.rmtree(roboczy)
    roboczy.mkdir(parents=True)

    wpisy, metody, zmienne = [], [], {}

    def metoda(nazwa, klucz, kod):
        wpisy.append(f"    ({json.dumps(klucz)}, Z.{nazwa}),")
        cialo = "\n".join("        " + linia for linia in kod.split("\n"))
        metody.append(f"    public static void {nazwa}(TextWriter Console)\n    {{\n{cialo}\n    }}")

    for i, z in enumerate(zadania):
        metoda(f"T{i}", z["id"], z["kod"])
        if args.slad:
            zmienne[z["id"]], kod_slad = zmienne_i_kod(z["kod"])
            metoda(f"S{i}", z["id"] + "#slad", kod_slad)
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
        dodatki = {}
        if not powod and args.slad:
            ze_sladem = wyjscia.get(z["id"] + "#slad")
            if ze_sladem is None or ze_sladem["blad"]:
                powod = "program ze śladem nie zadziałał"
            else:
                linie_s = ze_sladem["wyjscie"].rstrip("\n").split("\n")
                if linie_s[-1] != linie[0]:
                    powod = "ślad niezgodny z wynikiem"
                elif not 1 <= len(linie_s) - 1 <= MAX_SLAD:
                    powod = "ślad poza zakresem długości"
                else:
                    dodatki = {"zmienne": zmienne[z["id"]], "slad": linie_s[:-1]}
        if powod:
            odrzucone[powod] = odrzucone.get(powod, 0) + 1
            continue
        dobre.append({**z, "wzorzec": linie[0], **dodatki})

    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        for z in dobre:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    if args.bez_wzorca:
        with open(args.bez_wzorca, "w", encoding="utf-8", newline="\n") as f:
            for z in dobre:
                f.write(json.dumps({k: v for k, v in z.items() if k not in ("wzorzec", "slad")}, ensure_ascii=False) + "\n")
    shutil.rmtree(roboczy)
    print(f"{len(dobre)} zadań ze wzorcem -> {args.out}; odrzucone: {odrzucone or 'brak'}")


if __name__ == "__main__":
    main()
