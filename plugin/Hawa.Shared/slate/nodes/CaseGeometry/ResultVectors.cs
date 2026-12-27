public static Line[] ResultVectors(CaseState c)
{
    if (c.SliceData == null || c.ResultSpecData == null || !(c.ViewData["show_vectors"]?.GetValue<bool>() ?? false))
        return Array.Empty<Line>();
    var coords = c.SliceData["coordinates"] as JsonArray;
    var valid = c.SliceData["valid"] as JsonArray;
    var values = c.SliceData["values"] as JsonArray;
    var shape = c.SliceData["shape"] as JsonArray;
    if (coords == null || valid == null || values == null || shape == null || shape.Count < 2)
        return Array.Empty<Line>();

    int nx = shape[0]!.GetValue<int>(), ny = shape[1]!.GetValue<int>();
    int stride = Math.Max(1, c.ViewData["vector_stride"]?.GetValue<int>() ?? 2);
    int axis = Math.Clamp(c.ViewData["axis"]?.GetValue<int>() ?? 2, 0, 2);
    bool inPlane = string.Equals(c.ViewData["vector_projection"]?.GetValue<string>() ?? "in-plane", "in-plane", StringComparison.OrdinalIgnoreCase);

    static double Num(JsonNode? n) => n is JsonValue v && v.TryGetValue<double>(out var d) ? d : n!.GetValue<int>();
    var vecs = c.SliceData["vectors"] as JsonArray;
    if (vecs == null || vecs.Count == 0)
        return Array.Empty<Line>();

    double scale = Rhino.RhinoMath.UnitScale(Rhino.UnitSystem.Meters, Rhino.RhinoDoc.FromRuntimeSerialNumber(c.Document)!.ModelUnitSystem);
    var origin = new double[3];
    var originArr = (c.ResultSpecData["origin_m"] ?? c.ImportedSourceData?["geometry"]?["origin_m"])?.AsArray();
    if (originArr != null)
    {
        for (int i = 0; i < Math.Min(3, originArr.Count); i++)
            origin[i] = Num(originArr[i]) * scale;
    }
    double dx = Num(c.ResultSpecData["dx"]) * scale;
    double maxMag = 1e-12;
    for (int i = 0; i < Math.Min(vecs.Count, valid.Count); i++)
    {
        if (valid[i]!.GetValue<bool>() && vecs[i] is JsonArray mv && mv.Count >= 3)
        {
            double x = Num(mv[0]), y = Num(mv[1]), z = Num(mv[2]);
            maxMag = Math.Max(maxMag, Math.Sqrt(x * x + y * y + z * z));
        }
    }

    var lines = new List<Line>();
    double arrowLen = dx * stride * 0.85;
    for (int ix = 0; ix < nx; ix += stride)
    {
        for (int iy = 0; iy < ny; iy += stride)
        {
            int idx = ix * ny + iy;
            if (idx >= coords.Count || idx >= vecs.Count || !valid[idx]!.GetValue<bool>() || vecs[idx] is not JsonArray va || va.Count < 3)
                continue;
            var p = coords[idx]!.AsArray();
            var start = new Point3d(
                origin[0] + Num(p[0]) * dx,
                origin[1] + Num(p[1]) * dx,
                origin[2] + Num(p[2]) * dx);
            double vx = Num(va[0]), vy = Num(va[1]), vz = Num(va[2]);
            if (inPlane)
            {
                if (axis == 0) vx = 0;
                else if (axis == 1) vy = 0;
                else vz = 0;
            }
            double norm = Math.Sqrt(vx * vx + vy * vy + vz * vz);
            if (norm < 1e-12) continue;
            double frac = Math.Clamp(norm / maxMag, 0.15, 1.0);
            double k = arrowLen * frac / norm;
            lines.Add(new Line(start, start + new Vector3d(vx * k, vy * k, vz * k)));
        }
    }
    return lines.ToArray();
}
