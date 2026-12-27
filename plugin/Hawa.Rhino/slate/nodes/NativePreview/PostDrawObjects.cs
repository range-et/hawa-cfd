protected override void PostDrawObjects(DrawEventArgs e) {
    var c = CaseHub.Find(e.RhinoDoc.RuntimeSerialNumber); if (c == null || c.DataPlaceholder) return;
    var view = c.View;
    if (!view["domain"]!.GetValue<bool>() && !view["body"]!.GetValue<bool>() && !view["field"]!.GetValue<bool>()) return;
    if (view["domain"]!.GetValue<bool>()) {
        e.Display.DrawBox(CaseGeometry.Bounds(c,c.Outdated), Color.FromArgb(65,85,95),2);
    }
    double s = RhinoMath.UnitScale(UnitSystem.Meters,e.RhinoDoc.ModelUnitSystem);
    if (view["body"]!.GetValue<bool>() && !c.Imported) {
        if (!c.SelectedGeometry) {
            double h = (c.Outdated ? c.ResultSpec?["hawa_block_width"]?.GetValue<double>() ?? c.Width : c.Width)/2;
            e.Display.DrawBox(new BoundingBox(new Point3d((3-h)*s,(3-h)*s,(2-h)*s),new Point3d((3+h)*s,(3+h)*s,(2+h)*s)),Color.DarkOrange,2);
        } else if (!c.Outdated) foreach (var id in c.Setup["objects"]!.AsArray()) {
            var obj = e.RhinoDoc.Objects.FindId(Guid.Parse(id!.GetValue<string>()));
            if (obj != null) e.Display.DrawBox(obj.Geometry.GetBoundingBox(false),Color.DarkOrange,1);
        }
    }
    if (!cache.TryGetValue(c.Document,out var entry) || entry.caseId != c.Id || entry.version != c.ResultVersion || entry.units != e.RhinoDoc.ModelUnitSystem) {
        entry.mesh?.Dispose(); var range = CaseGeometry.Range(c); entry = (c.Id,c.ResultVersion,e.RhinoDoc.ModelUnitSystem,CaseGeometry.ResultMesh(c),range.Min,range.Max); cache[c.Document] = entry;
    }
    if (view["field"]!.GetValue<bool>() && entry.mesh != null) e.Display.DrawMeshFalseColors(entry.mesh);
    if (view["field"]!.GetValue<bool>() && (view["show_vectors"]?.GetValue<bool>() ?? false)) {
        var ink = Color.FromArgb(MonadTheme.Light.PrimaryText.R, MonadTheme.Light.PrimaryText.G, MonadTheme.Light.PrimaryText.B);
        foreach (var arrow in CaseGeometry.ResultVectors(c))
            e.Display.DrawArrow(arrow, ink);
    }
}
