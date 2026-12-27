public static BoundingBox Bounds(CaseState c, bool result = false)
{
    var spec = result && c.ResultSpecData != null ? c.ResultSpecData : c.Imported && !c.DataPlaceholder ? c.ImportedSourceData!["geometry"]!.AsObject() : new JsonObject
    {
        ["dx"] = c.Cell,
        ["origin_m"] = c.SelectedGeometry ? c.SetupData["origin"]!.DeepClone() : new JsonArray(0d, 0d, 0d),
        ["shape"] = new JsonArray(GridShape(c).Select(v =>
            JsonValue.Create(v)
        ).ToArray())
    };
    double scale = Rhino.RhinoMath.UnitScale(Rhino.UnitSystem.Meters, Rhino.RhinoDoc.FromRuntimeSerialNumber(c.Document)!.ModelUnitSystem);
    var o = (spec["origin_m"] ?? c.ImportedSourceData?["geometry"]?["origin_m"])?.AsArray().Select(v =>
        v!.GetValue<double>()
    ).ToArray() ?? new double[3];
    double dx = spec["dx"]!.GetValue<double>() * scale;
    var start = new Point3d(o[0] * scale, o[1] * scale, o[2] * scale);
    return new BoundingBox(start, start + new Vector3d((spec["shape"]![0]!.GetValue<int>() - 1) * dx, (spec["shape"]![1]!.GetValue<int>() - 1) * dx, (spec["shape"]![2]!.GetValue<int>() - 1) * dx));
}
