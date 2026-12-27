protected override void DrawForeground(DrawEventArgs e) {
    var c = CaseHub.Find(e.RhinoDoc.RuntimeSerialNumber); if (c == null || c.DataPlaceholder) return;
    var view = c.View;
    if (!(view["annotations"]?.GetValue<bool>() ?? true)) return;
    if (!view["domain"]!.GetValue<bool>() && !view["body"]!.GetValue<bool>() && !view["field"]!.GetValue<bool>()) return;
    // Foreground runs after native and GH field meshes. Depth-disabled labels
    // drawn in PostDrawObjects can still be covered by a later mesh draw.
    if (view["domain"]!.GetValue<bool>() && !c.Outdated)
        BoundaryAnnotations.Draw(e.Display, BoundaryAnnotations.ForNative(c));
    e.Display.Draw2dText($"Hawa · {c.Result?.Field ?? c.Field} · field {c.Result?.Steps ?? 0} / solver {c.Steps} · t={c.Result?.PhysicalTime ?? 0:g4} s" + (c.Outdated ? " · OUTDATED · boundary labels hidden" : ""),Color.DarkSlateGray,new Point2d(20,55),false,14);
    if (view["field"]!.GetValue<bool>() && c.Result != null && cache.TryGetValue(c.Document, out var entry)) {
        var (lo,hi) = (entry.low,entry.high);
        for (int i=0;i<5;i++) e.Display.Draw2dText($"■ {lo+(hi-lo)*i/4:g4}",CaseGeometry.ColorAt(i/4d,view["palette"]!.GetValue<string>()),new Point2d(20,80+i*20),false,13);
        e.Display.Draw2dText(CaseGeometry.FieldUnits(c.Result.Field)+(view["auto_range"]!.GetValue<bool>() ? " · auto range" : " · fixed range"),Color.DarkSlateGray,new Point2d(20,184),false,12);
        if(c.HasInterpolatedWalls)
            e.Display.Draw2dText(c.Result.Field=="speed"?"Clipped boundary · stationary wall speed = 0":"Clipped boundary · colours use adjacent fluid samples",Color.DarkSlateGray,new Point2d(20,207),false,12);
    }
}
