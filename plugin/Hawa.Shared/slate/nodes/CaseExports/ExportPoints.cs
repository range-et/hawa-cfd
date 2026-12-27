private static JsonArray ExportPoints(JsonObject spec, IEnumerable<Point3d>? points)
{
    var captured = points?.Take(10001).ToArray() ?? Array.Empty<Point3d>();
    if (captured.Length == 0 || captured.Length > 10000)
        throw new ArgumentException("Select 1..10000 Rhino point objects for probe export.");
    var origin = spec["origin"]!.AsArray();
    double spacing = spec["spacing"]!.GetValue<double>();
    var result = new JsonArray();
    foreach (var p in captured)
    {
        if (!double.IsFinite(p.X) || !double.IsFinite(p.Y) || !double.IsFinite(p.Z))
            throw new ArgumentException("Probe coordinates must be finite.");
        result.Add(new JsonArray((p.X-origin[0]!.GetValue<double>())/spacing,
            (p.Y-origin[1]!.GetValue<double>())/spacing, (p.Z-origin[2]!.GetValue<double>())/spacing));
    }
    return result;
}
