internal static JsonObject MakeDomain(Box box, double dx, double? metersPerUnit = null)
{
    if (!box.IsValid || !double.IsFinite(dx) || dx <= 0) throw new ArgumentException("Provide a valid box and positive spacing");
    var n = new[] { box.X.Length, box.Y.Length, box.Z.Length }.Select(v => Math.Max(4, (int)Math.Ceiling(v / dx) + 1)).ToArray();
    if ((long)n[0] * n[1] * n[2] > 2_000_000) throw new ArgumentException("Dense grid exceeds two million cells; increase spacing");
    var o = box.PointAt(0, 0, 0);
    var axes = new[] { box.Plane.XAxis, box.Plane.YAxis, box.Plane.ZAxis };
    var meters = metersPerUnit ?? RhinoMath.UnitScale(RhinoDoc.ActiveDoc?.ModelUnitSystem ?? UnitSystem.Meters, UnitSystem.Meters);
    return new JsonObject { ["kind"] = "Domain", ["label"] = $"Hawa {n[0]} × {n[1]} × {n[2]}", ["shape"] = new JsonArray(n.Select(v => JsonValue.Create(v)).ToArray()), ["origin"] = Numbers(new[] { o.X, o.Y, o.Z }), ["basis"] = new JsonArray(axes.Select(v => (JsonNode)Numbers(new[] { v.X, v.Y, v.Z })).ToArray()), ["spacing"] = dx, ["dx"] = dx * meters };
}
