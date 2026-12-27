private static JsonObject ImportedGeometry(JsonObject spec)
{
    double dx = spec["dx"]!.GetValue<double>();
    double spacing = spec["spacing"]?.GetValue<double>() ?? dx;
    var origin = spec["origin_m"]?.DeepClone() ?? new JsonArray((spec["origin"]?.AsArray() ?? new JsonArray(0d, 0d, 0d)).Select(v =>
        JsonValue.Create(v!.GetValue<double>() * dx / spacing)
    ).ToArray());
    return new JsonObject { ["shape"] = spec["shape"]!.DeepClone(), ["dx"] = dx, ["origin_m"] = origin };
}
