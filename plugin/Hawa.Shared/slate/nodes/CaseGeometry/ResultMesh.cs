public static Mesh? ResultMesh(CaseState c)
{
    if (c.SliceData == null || c.ResultSpecData == null)
        return null;
    var(lo, hi) = Range(c);
    double scale = Rhino.RhinoMath.UnitScale(Rhino.UnitSystem.Meters, Rhino.RhinoDoc.FromRuntimeSerialNumber(c.Document)!.ModelUnitSystem);
    var origin = (c.ResultSpecData["origin_m"] ?? c.ImportedSourceData?["geometry"]?["origin_m"])?.AsArray().Select(v =>
        v!.GetValue<double>() * scale
    ).ToArray() ?? new double[3];
    double dx = c.ResultSpecData["dx"]!.GetValue<double>() * scale;
    return SliceDisplay.Build(c.SliceData, c.ResultSpecData, c.Result?.Field ?? c.Field, p =>
        new Point3d(origin[0] + p[0] * dx, origin[1] + p[1] * dx, origin[2] + p[2] * dx)
    , v =>
        ColorAt(hi > lo ? (v - lo) / (hi - lo) : .5, c.ViewData["palette"]!.GetValue<string>())
    );
}
