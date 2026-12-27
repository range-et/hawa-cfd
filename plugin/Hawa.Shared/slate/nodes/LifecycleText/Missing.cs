public static string? Missing(IReadOnlyList<(string Name, bool Empty)> sources)
{
    var empty = sources.Where(s =>
        s.Empty
    ).Select(s =>
        s.Name
    ).ToArray();
    return empty.Length == 0 ? null : $"{empty.Length} of {sources.Count} wired inputs delivered no frame (cancelled, failed or still running upstream): {string.Join(", ", empty)}";
}
