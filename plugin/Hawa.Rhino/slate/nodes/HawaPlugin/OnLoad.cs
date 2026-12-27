protected override LoadReturnCode OnLoad(ref string errorMessage)
{
    Rhino.UI.Panels.RegisterPanel(this, typeof(HawaPanel), "Hawa", NativeIcons.PanelIcon());
    CaseHub.PrepareGeometry = NativeGeometry.Prepare;
    RhinoDoc.DeleteRhinoObject += GeometryDeleted;
    RhinoDoc.ReplaceRhinoObject += GeometryReplaced;
    RhinoDoc.UndeleteRhinoObject += GeometryDeleted;
    preview = new NativePreview { Enabled = true };
    timer = new UITimer { Interval = .2 }; timer.Elapsed += (_, _) => CaseHub.Tick(); timer.Start();
    RhinoDoc.CloseDocument += Closed;
    CaseHub.Changed += Redraw;
    return LoadReturnCode.Success;
}
