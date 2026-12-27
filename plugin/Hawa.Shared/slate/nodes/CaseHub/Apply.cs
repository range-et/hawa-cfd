private static void Apply(CaseState c, JsonObject n)
{
    var setup = n["setup"]?.DeepClone().AsObject() ?? NativeSettings.DefaultSetup();
    var view = n["view"]?.DeepClone().AsObject() ?? NativeSettings.DefaultView();
    bool physical = c.SetupData.ToJsonString() != setup.ToJsonString() || c.Speed != n["speed"]!.GetValue<double>() || c.Cell != n["cell"]!.GetValue<double>() || c.Width != n["width"]!.GetValue<double>() || c.Device != n["device"]!.GetValue<string>();
    bool display = c.Field != n["field"]!.GetValue<string>() || c.ViewData["axis"]!.ToJsonString() != view["axis"]!.ToJsonString() || c.ViewData["position"]!.ToJsonString() != view["position"]!.ToJsonString();
    bool recolor = c.ViewData.ToJsonString() != view.ToJsonString();
    if (physical)
    {
        Stop(c);
        c.Revision++;
        c.State = c.SliceData == null ? "idle" : "outdated";
    }

    c.Id = Guid.Parse(n["id"]!.GetValue<string>());
    c.Speed = n["speed"]!.GetValue<double>();
    c.Cell = n["cell"]!.GetValue<double>();
    c.Width = n["width"]!.GetValue<double>();
    c.Target = n["target"]!.GetValue<int>();
    c.Device = n["device"]!.GetValue<string>();
    c.Field = n["field"]!.GetValue<string>();
    c.ImportedSourceData = n["imported_source"]?.DeepClone().AsObject();
    c.SetupData = setup;
    c.ViewData = view;
    if (recolor)
        c.ResultVersion++;
    c.Version++;
    c.Error = c.GeometryError = "";
    c.Fault = null;
    if (display)
    {
        CloseQuery(c);
        ClearResult(c);
        c.ViewError = "";
        c.ViewFailures = 0;
        c.LastQuery = DateTime.MinValue;
    }
}
