private static readonly object Gate = new();
private static object? script;
private static MethodInfo? execute;
private static bool initialized;
public static string Root => Path.GetDirectoryName(typeof(EmbeddedRuntime).Assembly.Location)!;
