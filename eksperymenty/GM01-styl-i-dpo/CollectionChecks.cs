// Pomocnik strukturalnego porównywania kolekcji C# (zgodny z RP08) dla sędziego HumanEval-CS w GM01.
internal static class Gm01Value
{
    internal static bool Same(object? actual, object? expected)
    {
        if (global::System.Object.ReferenceEquals(actual, expected)) return true;
        if (actual is null || expected is null || actual.GetType() != expected.GetType()) return false;
        if (actual is global::System.Collections.IDictionary a && expected is global::System.Collections.IDictionary b)
        {
            if (a.Count != b.Count) return false;
            foreach (global::System.Collections.DictionaryEntry e in a)
            {
                if (!b.Contains(e.Key) || !Same(e.Value, b[e.Key])) return false;
            }
            return true;
        }
        if (actual is global::System.Collections.IList x && expected is global::System.Collections.IList y)
        {
            if (x.Count != y.Count) return false;
            for (var i = 0; i < x.Count; ++i)
                if (!Same(x[i], y[i])) return false;
            return true;
        }
        if (actual is global::System.Runtime.CompilerServices.ITuple s &&
            expected is global::System.Runtime.CompilerServices.ITuple t)
        {
            if (s.Length != t.Length) return false;
            for (var i = 0; i < s.Length; ++i)
                if (!Same(s[i], t[i])) return false;
            return true;
        }
        return global::System.Object.Equals(actual, expected);
    }
}
