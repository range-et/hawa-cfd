private sealed record Entry(GH_Document Document, Func<bool> Current, long Due, int Delay);
private static readonly Dictionary<GH_Component, Entry> pending = new(ReferenceEqualityComparer.Instance);
private static readonly HashSet<GH_Component> solved = new(ReferenceEqualityComparer.Instance);
private static UITimer? timer;
private static bool draining;
// Injectable monotonic clock for deterministic deadline contracts. UI-thread only.
internal static Func<long> Clock = () =>
    Environment.TickCount64;
public static int PendingCount => pending.Count;
