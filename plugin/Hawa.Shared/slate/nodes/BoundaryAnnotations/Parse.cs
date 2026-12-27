static BoundaryAnnotationSet Parse(string json)
{
    var c = JsonNode.Parse(json)!.AsObject();
    if (c["origin"] is not JsonArray o || c["basis"] is not JsonArray basis || c["shape"] is not JsonArray shape || c["spacing"] == null)
        return None;
    double dx = c["spacing"]!.GetValue<double>();
    var axes = basis.Select(v =>
        new Vector3d(v![0]!.GetValue<double>(), v[1]!.GetValue<double>(), v[2]!.GetValue<double>())
    ).ToArray();
    var lengths = shape.Select(n =>
        (n!.GetValue<int>() - 1) * dx
    ).ToArray();
    var frame = new Frame(new Point3d(o[0]!.GetValue<double>(), o[1]!.GetValue<double>(), o[2]!.GetValue<double>()), axes, lengths);
    return Build(frame, c["boundaries"] as JsonArray, c["boundary_set"]?["patches"] as JsonArray, c["speed"]?.GetValue<double>());
}
