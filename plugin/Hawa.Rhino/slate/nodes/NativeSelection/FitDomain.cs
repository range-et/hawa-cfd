public static void FitDomain(uint serial)
{
    var c = CaseHub.Find(serial);
    if (c == null || !c.SelectedGeometry)
        throw new ArgumentException("Use Select bodies to choose closed Rhino meshes or solid Breps first. Adding geometry to Rhino does not assign it to the case.");
    SelectObjects(serial, c.Setup["objects"]!.AsArray().Select(v =>
    {
        return Guid.Parse(v!.GetValue<string>());
    }), true);
}
