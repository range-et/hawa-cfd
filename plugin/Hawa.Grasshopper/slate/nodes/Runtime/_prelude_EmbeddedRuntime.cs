public static string Root => Hawa.Shared.EmbeddedRuntime.Root;
// RhinoCode's first-use loader owns host progress UI and must run on the
// host thread. A successful foreground call establishes worker readiness.
public static bool IsReady { get; internal set; }
