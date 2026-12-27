public static JsonObject? SpecInModelUnits(CaseState c)
{
    var spec = c.Spec;
    if (spec == null)
        return null;
    double scale = Rhino.RhinoMath.UnitScale(Rhino.UnitSystem.Meters, Rhino.RhinoDoc.FromRuntimeSerialNumber(c.Document)!.ModelUnitSystem);
    spec["spacing"] = spec["dx"]!.GetValue<double>() * scale;
    var physicalOrigin = spec["origin_m"]?.AsArray() ?? c.ImportedSourceData?["geometry"]?["origin_m"]?.AsArray();
    if (physicalOrigin != null)
        spec["origin"] = new JsonArray(physicalOrigin.Select(v =>
            JsonValue.Create(v!.GetValue<double>() * scale)
        ).ToArray());
    return spec;
}
