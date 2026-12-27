public static void Validate(JsonObject settings)
{
    if (settings["schema"]?.GetValue<int>()is not (1 or 2) || !Guid.TryParse(settings["id"]?.GetValue<string>(), out var id) || id == Guid.Empty)
        throw new ArgumentException("Unsupported case schema or ID");
    if (settings["imported_source"] is JsonObject imported)
        ValidateImportedSource(imported);
    var setup = settings["setup"]?.AsObject() ?? NativeSettings.DefaultSetup();
    var view = settings["view"]?.AsObject() ?? NativeSettings.DefaultView();
    foreach (var p in NativeSettings.Parameters(setup["mode"]?.GetValue<string>() == "selected"))
    {
        double value = settings[p.Key]?.GetValue<double>() ?? double.NaN;
        if (!double.IsFinite(value) || value < p.Minimum || value > p.Maximum)
            throw new ArgumentException($"{p.Label}: {p.Minimum}..{p.Maximum} {p.Unit}");
    }

    var importedShape = settings["imported_source"]?["geometry"]?["shape"]?.AsArray().Select(v =>
        v!.GetValue<int>()
    ).ToArray();
    NativeSettings.Validate(setup, view, settings["cell"]!.GetValue<double>(), importedShape);
    int target = settings["target"]?.GetValue<int>() ?? 0;
    if (target < 1 || target > 100000)
        throw new ArgumentException("Target steps: 1..100000");
    if (!new[]
    {
        "cpu",
        "mps",
        "auto",
        "cuda:0"
    }.Contains(settings["device"]?.GetValue<string>()))
        throw new ArgumentException("Unknown backend");
    if (!new[]
    {
        "speed",
        "pressure",
        "density"
    }.Contains(settings["field"]?.GetValue<string>()))
        throw new ArgumentException("Unknown field");
}
