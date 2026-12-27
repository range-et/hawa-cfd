private static void AdoptData(CaseState c, string job, JsonObject request, JsonObject result)
{
    CheckDataContext(result["context"], request["context"]!.AsObject());
    var metadata = result["metadata"]!.AsObject();
    var spec = result["case"]!.DeepClone().AsObject();
    var status = result["status"]!.DeepClone().AsObject();
    string session = status["session"]!.GetValue<string>();
    if (status["error"] != null || string.IsNullOrWhiteSpace(session) || session == c.Session || status["state"]?.GetValue<string>() != "paused" || status["steps"]?.GetValue<int>() != metadata["iteration"]!.GetValue<int>() || status["case_hash"]?.GetValue<string>() != metadata["case_hash"]!.GetValue<string>())
        throw new InvalidOperationException("Imported session does not match the paused artifact.");
    if (spec.ToJsonString() != metadata["case"]!.ToJsonString()) throw new InvalidOperationException("Imported case differs from artifact.");
    var presentation = metadata["native_settings"]!.AsObject();
    var settings = new CaseState().Settings();
    foreach (var key in new[] { "view", "target", "field" })
        if (presentation[key] != null) settings[key] = presentation[key]!.DeepClone();
    settings["id"] = Guid.NewGuid().ToString(); settings["device"] = request["device"]!.DeepClone();
    var geometry = ImportedGeometry(spec);
    var setup = NativeSettings.DefaultSetup();
    setup["mode"] = "selected"; setup["objects"] = new JsonArray();
    setup["origin"] = geometry["origin_m"]!.DeepClone();
    double dx = spec["dx"]!.GetValue<double>();
    setup["size"] = new JsonArray(spec["shape"]!.AsArray().Select(v =>
        JsonValue.Create((v!.GetValue<int>() - 1) * dx)
    ).ToArray());
    setup["viscosity"] = spec["viscosity"]!.DeepClone();
    setup["density"] = spec["density"]?.DeepClone() ?? JsonValue.Create(1.225);
    setup["mach"] = spec["mach"]?.DeepClone() ?? JsonValue.Create(.05);
    setup["collision"] = spec["collision"]?.DeepClone() ?? JsonValue.Create("regularized");
    setup["boundaries"] = spec["boundaries"]?.DeepClone() ?? NativeSettings.DefaultSetup()["boundaries"]!.DeepClone();
    setup["curved_walls"] = spec["wall_links"] is JsonArray links && links.Count > 0;
    settings["setup"] = setup; settings["cell"] = dx; settings["speed"] = spec["speed"]!.DeepClone();
    settings["width"] = spec["hawa_block_width"]?.DeepClone() ?? JsonValue.Create(1d);
    var source = new JsonObject { ["schema"] = "hawa-native-data-1", ["artifact_id"] = metadata["artifact_id"]!.DeepClone(), ["case_hash"] = metadata["case_hash"]!.DeepClone(), ["path"] = request["path"]!.DeepClone(), ["geometry"] = geometry };
    source["attribution"] = metadata["attribution"]?.DeepClone();
    source["iteration"] = metadata["iteration"]!.DeepClone();
    source["absolute_time"] = metadata["absolute_time"]!.DeepClone();
    source["source_session"] = metadata["source_session"]?.DeepClone();
    settings["imported_source"] = source; Validate(settings);
    // All untrusted metadata is checked before detaching the prior case.
    c.DataJob = null; c.DataRequest = null;
    Stop(c); Apply(c, settings); ClearResult(c);
    c.BindingOwner = null; c.BindingLease = null; c.BindingPrecision.Clear(); c.DrivenKeys.Clear();
    c.SpecData = spec; c.Job = job; c.Session = session; c.StatusData = status;
    c.RunRevision = c.Revision; c.Steps = status["steps"]!.GetValue<int>(); c.State = "paused";
    c.Error = c.ViewError = c.GeometryError = ""; c.Fault = null; c.ViewFailures = 0; c.LastQuery = DateTime.MinValue;
    RhinoDoc.FromRuntimeSerialNumber(c.Document)!.Strings.SetString("Hawa", "last-imported-data", source["artifact_id"]!.GetValue<string>());
}
