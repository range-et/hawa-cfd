public static IReadOnlyList<Parameter> Parameters { get; } = Array.AsReadOnly(new[] { new Parameter("speed", "Inlet speed", .1, 3, 1, "m/s"), new Parameter("cell", "Cell size", .25, 1, .5, "m"), new Parameter("width", "Block width", .5, 2, 1, "m") });
private static readonly Dictionary<uint, CaseState> Cases = new();
private static readonly HashSet<uint> Closing = new();
private static readonly HashSet<uint> PendingClose = new();
private static readonly HashSet<CaseState> Busy = new();
private static readonly HashSet<(uint Document, Guid Object)> PendingGeometry = new();
private static readonly Dictionary<string, JsonObject> Cleanup = new();
private static readonly Queue<string> CleanupOrder = new();
private static DateTime cleanupAttempt;
private static bool polling, cleaning, cleanupSubscribed;
internal static Func<JsonObject, JsonObject> Transport = EmbeddedRuntime.Call;
public static Func<CaseState, CancellationToken, Task<JsonObject>>? PrepareGeometry { get; set; }
public static event Action<CaseState, string>? Changed;
public static int PendingCleanupCount => Cleanup.Count;
public static IEnumerable<CaseState> All => Cases.Values.ToArray();
