protected override void CalculateBoundingBox(CalculateBoundingBoxEventArgs e) {
    var c = CaseHub.Find(e.RhinoDoc.RuntimeSerialNumber); if (c == null || c.DataPlaceholder) return;
    var view = c.View;
    if (view["domain"]!.GetValue<bool>() || view["body"]!.GetValue<bool>() || view["field"]!.GetValue<bool>())
        e.IncludeBoundingBox(CaseGeometry.Bounds(c,c.Outdated));
}
