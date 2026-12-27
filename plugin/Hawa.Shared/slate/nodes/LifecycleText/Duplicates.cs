public static string? Duplicates(IReadOnlyList<string> frames)
{
    int extra = frames.Count - frames.Distinct().Count();
    return extra == 0 ? null : $"{extra} duplicate frame{(extra == 1 ? " is" : "s are")} used once";
}
