private static void ValidateImportedSource(JsonObject source)
{
    if (source.Count == 1 && source["placeholder"]?.GetValue<bool>() == true) return;
    if (source["schema"]?.GetValue<string>() != "hawa-native-data-1" || string.IsNullOrWhiteSpace(source["artifact_id"]?.GetValue<string>()) || string.IsNullOrWhiteSpace(source["case_hash"]?.GetValue<string>()))
        throw new ArgumentException("Invalid imported data identity.");
    var geometry = source["geometry"]!.AsObject();
    var shape = geometry["shape"]!.AsArray();
    double dx = geometry["dx"]!.GetValue<double>();
    var origin = geometry["origin_m"]!.AsArray();
    if (shape.Count != 3 || shape.Any(v =>
        v!.GetValue<int>() < 4
    ) || shape.Aggregate(1d, (a, v) =>
        a * v!.GetValue<int>()
    ) > 2000000 || !double.IsFinite(dx) || dx <= 0 || origin.Count != 3 || origin.Any(v =>
        !double.IsFinite(v!.GetValue<double>())
    )) throw new ArgumentException("Invalid imported physical geometry.");
}
