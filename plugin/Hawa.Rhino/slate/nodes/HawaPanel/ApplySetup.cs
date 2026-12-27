private void ApplySetup()
{
    var c = CaseHub.Get(document);
    var setup = c.Setup;
    setup["curved_walls"] = curvedWalls.Checked == true;
    setup["origin"] = new JsonArray(origin.Select(v =>
    {
        return JsonValue.Create(v.Value);
    }).ToArray());
    setup["size"] = new JsonArray(size.Select(v =>
    {
        return JsonValue.Create(v.Value);
    }).ToArray());
    setup["viscosity"] = viscosity.Value;
    setup["density"] = density.Value;
    setup["mach"] = mach.Value;
    setup["fluid_preset"] = fluidPreset.SelectedIndex >= 0 ? fluidPreset.SelectedValue.ToString() : "custom";
    setup["collision"] = collision.SelectedValue.ToString();
    setup["boundaries"] = new JsonArray(boundaries.Select(v =>
    {
        return JsonValue.Create(v.SelectedValue.ToString());
    }).ToArray());
    CaseHub.Edit(document, new() { ["setup"] = setup }, displayedVersion);
}
