public static void UseBlockPreset(uint document)
{
    var c = Get(document);
    if (c.Imported)
    {
        var settings = new CaseState().Settings(); settings["id"] = Guid.NewGuid().ToString();
        Restore(document, settings.ToJsonString());
    }
    else Edit(document, new() { ["setup"] = NativeSettings.DefaultSetup(), ["cell"] = .5, ["speed"] = 1d, ["width"] = 1d }, c.Version);
}
