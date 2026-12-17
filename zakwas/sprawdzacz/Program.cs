// Sprawdzacz zadań „napisz metodę” (od E03). Kompiluje jedną odpowiedź naraz i uruchamia metodę Solve
// na wejściach testowych. Sam niczego nie ocenia: zwraca wyniki, a porównuje je sprawdz.py.
//
// Protokół: jedna linia JSON na wejściu to jedna praca, jedna linia JSON na wyjściu to jej wynik.
// Proces działa w piaskownicy (bwrap: bez sieci, bez katalogów domowych i danych, system plików tylko
// do odczytu), a limit czasu i zabicie procesu należą do sprawdz.py. Lista dozwolonych typów niżej
// jest drugą warstwą: pilnuje też, żeby odpowiedź nie sięgała po strumienie, którymi idzie protokół.
using System.Globalization;
using System.Reflection;
using System.Runtime.Loader;
using System.Text;
using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

var wejscie = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false));
var wyjscie = new StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false)) { AutoFlush = true, NewLine = "\n" };
Console.SetIn(TextReader.Null);
Console.SetOut(TextWriter.Null);
Console.SetError(TextWriter.Null);

var json = new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };
string? linia;
while ((linia = wejscie.ReadLine()) != null)
{
    if (linia.Length == 0) continue;
    var praca = JsonSerializer.Deserialize<Praca>(linia, json)!;
    Wynik wynik;
    try
    {
        wynik = Sedzia.Sprawdz(praca);
    }
    catch (Exception e)
    {
        wynik = new Wynik(praca.Klucz, "blad-sprawdzacza", e.GetType().Name + ": " + e.Message, []);
    }
    wyjscie.WriteLine(JsonSerializer.Serialize(wynik, json));
}

record Praca(string Klucz, string Kod, string[] Param, string Zwraca, JsonElement[][] Wejscia);

record Wynik(string Klucz, string Werdykt, string Szczegol, string[] Wyniki);

static class Sedzia
{
    const int MaxDlugoscWyniku = 2000;

    static readonly CSharpParseOptions Parsowanie = new(LanguageVersion.Latest);

    static readonly CSharpCompilationOptions Kompilacja = new(
        OutputKind.DynamicallyLinkedLibrary, optimizationLevel: OptimizationLevel.Release, allowUnsafe: false, concurrentBuild: false);

    // Biblioteki środowiska uruchomieniowego bez Microsoft.CSharp (bez niej „dynamic” się nie kompiluje).
    static readonly MetadataReference[] Referencje = Directory
        .GetFiles(Path.GetDirectoryName(typeof(object).Assembly.Location)!, "*.dll")
        .Where(p => Path.GetFileName(p) is var n && (n.StartsWith("System.") || n is "netstandard.dll" or "mscorlib.dll"))
        .Select(p => (MetadataReference)MetadataReference.CreateFromFile(p))
        .ToArray();

    static readonly Dictionary<string, Type> Typy = new()
    {
        ["int"] = typeof(int), ["long"] = typeof(long), ["bool"] = typeof(bool), ["string"] = typeof(string), ["int[]"] = typeof(int[]),
        // Od E07. Wyniki tych typów zapisujemy jako JSON; zapis pięciu typów wyżej się nie zmienił.
        ["double"] = typeof(double), ["long[]"] = typeof(long[]), ["double[]"] = typeof(double[]), ["bool[]"] = typeof(bool[]),
        ["string[]"] = typeof(string[]), ["int[][]"] = typeof(int[][]), ["string[][]"] = typeof(string[][]),
    };

    static readonly HashSet<string> TypySystem =
    [
        "Object", "String", "Char", "Boolean", "Byte", "SByte", "Int16", "UInt16", "Int32", "UInt32", "Int64", "UInt64",
        "Single", "Double", "Decimal", "Math", "MathF", "Array", "Convert", "BitConverter", "Tuple", "ValueTuple", "Nullable",
        "Func", "Action", "Predicate", "Comparison", "Converter", "Delegate", "MulticastDelegate", "Enum", "ValueType", "Void",
        "IComparable", "IEquatable", "IFormattable", "IDisposable", "ICloneable", "StringComparison", "StringSplitOptions",
        "StringComparer", "MidpointRounding", "Range", "Index", "Span", "ReadOnlySpan", "Memory", "ReadOnlyMemory",
        "MemoryExtensions", "HashCode", "Console", "Exception", "ArgumentException", "ArgumentNullException",
        "ArgumentOutOfRangeException", "InvalidOperationException", "IndexOutOfRangeException", "FormatException",
        "OverflowException", "DivideByZeroException", "ArithmeticException", "NotImplementedException",
        "NotSupportedException", "NullReferenceException", "KeyNotFoundException",
    ];

    static readonly HashSet<string> PrzestrzenieDozwolone =
    [
        "System.Collections.Generic", "System.Collections", "System.Text", "System.Globalization",
        "System.Text.RegularExpressions", "System.Numerics",
    ];

    static readonly JsonSerializerOptions Zapis = new()
    {
        Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping,
        NumberHandling = System.Text.Json.Serialization.JsonNumberHandling.AllowNamedFloatingPointLiterals,
    };

    static int licznik;

    public static Wynik Sprawdz(Praca p)
    {
        // Dyrektywy using z odpowiedzi idą na górę pliku. Jeśli odpowiedź nie jest kompletnym typem,
        // jej treść trafia do klasy.
        var surowe = CSharpSyntaxTree.ParseText(p.Kod, Parsowanie).GetCompilationUnitRoot();
        var zrodlo = new StringBuilder("using System;\nusing System.Collections.Generic;\nusing System.Linq;\nusing System.Text;\n");
        foreach (var u in surowe.Usings) zrodlo.Append(u.ToString()).Append('\n');
        string czlonki = string.Concat(surowe.Members.Select(m => m.ToFullString())) + surowe.EndOfFileToken.LeadingTrivia.ToFullString();
        bool wlasnyTyp = surowe.Members.Count > 0
            && surowe.Members.All(m => m is BaseTypeDeclarationSyntax or BaseNamespaceDeclarationSyntax or DelegateDeclarationSyntax);
        zrodlo.Append(wlasnyTyp ? czlonki : "public static class Rozw\n{\n" + czlonki + "\n}\n");

        var drzewo = CSharpSyntaxTree.ParseText(zrodlo.ToString(), Parsowanie);
        var kompilacja = CSharpCompilation.Create("odp" + ++licznik, [drzewo], Referencje, Kompilacja);
        var blad = kompilacja.GetDiagnostics().FirstOrDefault(d => d.Severity == DiagnosticSeverity.Error);
        if (blad != null) return new Wynik(p.Klucz, "kompilacja", blad.Id + ": " + blad.GetMessage(CultureInfo.InvariantCulture), []);

        var model = kompilacja.GetSemanticModel(drzewo);
        foreach (var wezel in drzewo.GetRoot().DescendantNodes())
        {
            string? zly = Niedozwolony(model.GetSymbolInfo(wezel).Symbol, kompilacja.Assembly);
            if (zly != null) return new Wynik(p.Klucz, "niedozwolone", zly, []);
        }

        using var obraz = new MemoryStream();
        var emisja = kompilacja.Emit(obraz);
        if (!emisja.Success) return new Wynik(p.Klucz, "kompilacja", "emisja: " + emisja.Diagnostics.FirstOrDefault()?.Id, []);
        obraz.Position = 0;

        var kontekst = new AssemblyLoadContext("odp", isCollectible: true);
        try
        {
            var zestaw = kontekst.LoadFromStream(obraz);
            var kandydaci = zestaw.GetTypes()
                .SelectMany(t => t.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.DeclaredOnly))
                .Where(m => m.Name == "Solve")
                .ToList();
            var typyParam = p.Param.Select(t => Typy[t]).ToArray();
            var pasujace = kandydaci
                .Where(m => !m.IsGenericMethodDefinition && m.ReturnType == Typy[p.Zwraca]
                    && m.GetParameters().Select(x => x.ParameterType).SequenceEqual(typyParam))
                .ToList();
            if (pasujace.Count != 1)
                return new Wynik(p.Klucz, "sygnatura", kandydaci.Count == 0 ? "brak statycznej metody Solve" : "inna sygnatura albo kilka metod Solve", []);

            var wyniki = new string[p.Wejscia.Length];
            for (int i = 0; i < wyniki.Length; i++)
            {
                var argumenty = new object?[p.Param.Length];
                for (int j = 0; j < argumenty.Length; j++) argumenty[j] = Argument(p.Param[j], p.Wejscia[i][j]);
                try
                {
                    wyniki[i] = Napis(pasujace[0].Invoke(null, argumenty));
                }
                catch (TargetInvocationException e)
                {
                    wyniki[i] = "!" + (e.InnerException?.GetType().Name ?? "wyjatek");
                }
            }
            return new Wynik(p.Klucz, "ok", "", wyniki);
        }
        finally
        {
            kontekst.Unload();
        }
    }

    static object? Argument(string typ, JsonElement e) => typ switch
    {
        "int" => e.GetInt32(),
        "long" => e.GetInt64(),
        "bool" => e.GetBoolean(),
        "string" => e.GetString(),
        "int[]" => e.EnumerateArray().Select(x => x.GetInt32()).ToArray(),
        "double" => e.GetDouble(),
        "long[]" => e.EnumerateArray().Select(x => x.GetInt64()).ToArray(),
        "double[]" => e.EnumerateArray().Select(x => x.GetDouble()).ToArray(),
        "bool[]" => e.EnumerateArray().Select(x => x.GetBoolean()).ToArray(),
        "string[]" => e.EnumerateArray().Select(x => x.GetString()).ToArray(),
        "int[][]" => e.EnumerateArray().Select(w => w.EnumerateArray().Select(x => x.GetInt32()).ToArray()).ToArray(),
        "string[][]" => e.EnumerateArray().Select(w => w.EnumerateArray().Select(x => x.GetString()).ToArray()).ToArray(),
        _ => throw new ArgumentException("nieznany typ parametru: " + typ),
    };

    // Wynik zaczyna się od „=”, wyjątek i null od „!”, więc nie da się ich pomylić.
    static string Napis(object? o)
    {
        string s = o switch
        {
            null => "!null",
            string t => "=" + t,
            bool b => b ? "=true" : "=false",
            int[] t => "=[" + string.Join(",", t.Select(x => x.ToString(CultureInfo.InvariantCulture))) + "]",
            double d => "=" + d.ToString("R", CultureInfo.InvariantCulture),
            long[] or double[] or bool[] or string[] or int[][] or string[][] => "=" + JsonSerializer.Serialize(o, o.GetType(), Zapis),
            IFormattable f => "=" + f.ToString(null, CultureInfo.InvariantCulture),
            _ => "=" + o,
        };
        return s.Length <= MaxDlugoscWyniku ? s : string.Concat(s.AsSpan(0, MaxDlugoscWyniku), "…");
    }

    /// Nazwa niedozwolonego typu albo składowej, do której odwołuje się odpowiedź; null, gdy wolno.
    static string? Niedozwolony(ISymbol? s, IAssemblySymbol wlasny)
    {
        if (s is null) return null;
        if (s.Kind == SymbolKind.DynamicType) return "dynamic";
        INamedTypeSymbol? typ = s switch
        {
            INamedTypeSymbol t => t,
            IMethodSymbol or IPropertySymbol or IFieldSymbol or IEventSymbol => s.ContainingType,
            _ => null,
        };
        if (typ is null) return null;
        while (typ.ContainingType != null) typ = typ.ContainingType;
        typ = typ.OriginalDefinition;
        if (SymbolEqualityComparer.Default.Equals(typ.ContainingAssembly, wlasny)) return null;

        string przestrzen = typ.ContainingNamespace?.ToDisplayString() ?? "";
        string nazwa = typ.Name;
        if (przestrzen == "System")
        {
            if (!TypySystem.Contains(nazwa)) return "System." + nazwa;
            if (nazwa == "Console" && s is not INamedTypeSymbol && s.Name is not ("Write" or "WriteLine")) return "Console." + s.Name;
            if (nazwa == "Object" && s.Name == "GetType") return "Object.GetType";
            return null;
        }
        if (przestrzen == "System.Linq")
            return nazwa is "Enumerable" or "IGrouping" or "IOrderedEnumerable" or "ILookup" or "Lookup" ? null : przestrzen + "." + nazwa;
        return PrzestrzenieDozwolone.Contains(przestrzen) ? null : przestrzen + "." + nazwa;
    }
}
