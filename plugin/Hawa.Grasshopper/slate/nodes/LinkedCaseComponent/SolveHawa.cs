protected override void SolveHawa(IGH_DataAccess da)
{
    if (document == 0 || Rhino.RhinoDoc.FromRuntimeSerialNumber(document) == null) {
        var doc = Rhino.RhinoDoc.ActiveDoc ?? throw new Exception("Open a Rhino document"); document = doc.RuntimeSerialNumber;
    }
    var c = CaseHub.Get(document);
    if (caseId != Guid.Empty && caseId != c.Id) throw new Exception("This definition belongs to another native case. Reopen its Rhino file or place a new Linked Case component.");
    var parameters = NativeSettings.Parameters(c.SelectedGeometry);
    if (c.SelectedGeometry && Params.Input[2].Sources.Count > 0) throw new Exception("Block width applies to the block preset. Disconnect width for selected Rhino geometry.");
    bool savedBinding = caseId != Guid.Empty && seenVersion < 0;
    caseId = c.Id;
    if (!subscribed) { CaseHub.Changed += OnChanged; subscribed = true; }
    var precision = new Dictionary<string, int>();
    for (int i = 0; i < 3; i++) {
        var input = Params.Input[i];
        if (input.Sources.Count > 0 && (input.Sources.Count != 1 || input.VolatileDataCount != 1)) throw new Exception("Each linked input requires exactly one finite value from one source");
        if (input.Sources.Count == 1 && input.Sources[0] is GH_NumberSlider slider) {
            var p = parameters[i];
            if ((double)slider.Slider.Minimum > p.Minimum || (double)slider.Slider.Maximum < p.Maximum || slider.Slider.DecimalPlaces < 2)
                throw new Exception($"{p.Label}: linked slider must cover {p.Minimum}..{p.Maximum} with at least two decimal places");
            precision[p.Key] = slider.Slider.DecimalPlaces;
        }
    }
    // Data access may already contain stale values when a scheduled pull is overtaken
    // by another GH solution. Defer slider writes to GH's pre-solution callback.
    if (pull || savedBinding || (seenVersion >= 0 && seenVersion != c.Version)) {
        pull = true; Schedule(c); Message = "syncing"; return;
    }
    var patch = new JsonObject();
    for (int i = 0; i < 3; i++) if (Params.Input[i].Sources.Count > 0) {
        double value = 0;
        if (!da.GetData(i, ref value) || !double.IsFinite(value)) throw new Exception("Linked input must be one finite number");
        var p = parameters[i];
        if (value < p.Minimum || value > p.Maximum) throw new Exception($"{p.Label}: {p.Minimum}..{p.Maximum} {p.Unit}");
        if (Math.Abs(value - c.Value(p.Key)) > 1e-9) patch[p.Key] = value;
    }
    var driven = Enumerable.Range(0, 3).Where(i => Params.Input[i].Sources.Count > 0 && Params.Input[i].Sources[0] is not GH_NumberSlider).Select(i => CaseHub.Parameters[i].Key);
    lease = CaseHub.Bind(c, InstanceGuid, driven);
    CaseHub.ConfigureBinding(c, InstanceGuid, lease, precision);
    if (patch.Count > 0) CaseHub.EditFromBinding(document, caseId, InstanceGuid, lease, patch, c.Version);
    seenVersion = c.Version;
    if (c.Session != null && c.Spec != null) da.SetData(0, new HawaGoo(new() {
        ["kind"] = "Solution", ["session"] = c.Session, ["revision"] = c.Steps, ["case"] = CaseGeometry.SpecInModelUnits(c),
        ["case_id"] = c.Id.ToString(), ["physics_revision"] = c.Revision, ["generation"] = c.Generation, ["completed"] = c.State == "completed"
    }));
    if (!c.Outdated) { var mesh = CaseGeometry.ResultMesh(c); if (mesh != null) da.SetData(1, mesh); }
    da.SetData(2, c.Describe().ToJsonString()); da.SetData(3, c.Id.ToString()); Message = c.State;
}
