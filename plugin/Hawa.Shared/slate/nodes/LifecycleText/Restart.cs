public static string? Restart(JsonObject previous, JsonObject next)
{
    var changed = next.Select(p =>
        p.Key
    ).Union(previous.Select(p =>
        p.Key
    )).Where(k =>
        previous[k]?.ToJsonString() != next[k]?.ToJsonString()
    ).ToArray();
    return changed.Length == 0 ? null : "restarted: " + string.Join(", ", changed) + " changed";
}
