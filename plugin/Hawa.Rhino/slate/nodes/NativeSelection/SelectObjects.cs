public static void SelectObjects(uint serial, IEnumerable<Guid> objectIds, bool fitDomain)
{
    if (RhinoApp.InvokeRequired)
        throw new InvalidOperationException("Hawa selection must run on Rhino's UI thread");
    var doc = RhinoDoc.FromRuntimeSerialNumber(serial) ?? throw new InvalidOperationException("Document closed");
    var ids = objectIds.Distinct().ToArray();
    if (ids.Length == 0 || ids.Length > 100)
        throw new ArgumentException("Select 1..100 closed meshes or solids");
    var bounds = BoundingBox.Empty;
    foreach (var id in ids)
    {
        var obj = doc.Objects.FindId(id) ?? throw new ArgumentException("A selected object no longer exists");
        CheckGeometry(obj.Geometry, $"Obstacle {id}");
        bounds.Union(obj.Geometry.GetBoundingBox(true));
    }

    double scale = RhinoMath.UnitScale(doc.ModelUnitSystem, UnitSystem.Meters);
    bounds.Transform(Transform.Scale(Point3d.Origin, scale));
    var c = CaseHub.Find(serial) ?? new CaseState();
    var setup = c.Setup;
    bool switchingToSelected = setup["mode"]?.GetValue<string>() != "selected";
    setup["mode"] = "selected";
    if (switchingToSelected)
        setup["curved_walls"] = true;
    setup["objects"] = new JsonArray(ids.Select(id =>
    {
        return JsonValue.Create(id.ToString());
    }).ToArray());
    if (fitDomain)
        Fit(setup, bounds, c.Cell);
    // Reject geometry/domain errors before publishing a first case or preview.
    var settings = c.Settings();
    settings["setup"] = JsonNode.Parse(setup.ToJsonString());
    CaseHub.Validate(settings);
    CaseHub.Get(serial);
    CaseHub.Edit(serial, new() { ["setup"] = setup }, c.Version);
}
