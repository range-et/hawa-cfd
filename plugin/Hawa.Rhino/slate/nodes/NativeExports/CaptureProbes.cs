private void CaptureProbes()
{
    var doc = RhinoDoc.FromRuntimeSerialNumber(document) ?? throw new InvalidOperationException("Document closed.");
    var points = doc.Objects.GetSelectedObjects(false, false).Select(o =>
        o.Geometry
    ).OfType<Rhino.Geometry.Point>().Take(10001).ToArray();
    if (points.Length == 0 || points.Length > 10000)
        throw new ArgumentException("Select 1..10000 Rhino point objects in this document.");
    exportProbes = points.Select(p =>
        p.Location
    ).ToArray();
    probeUnits = doc.ModelUnitSystem;
    probeCount.Text = $"Captured probes: {exportProbes.Length} ({probeUnits})";
}
