public static void SaveData(uint document, string path)
{
    UI();
    var c = Find(document) ?? throw new InvalidOperationException("Create or import a case before saving data.");
    Change(c, () =>
    {
        if (c.Session == null || c.State is not ("paused" or "completed") || c.Fault != null || c.RunRevision != c.Revision)
            throw new InvalidOperationException("Pause or complete a healthy case before saving data.");
        var request = new JsonObject
        {
            ["op"] = "data", ["action"] = "save", ["path"] = Path.GetFullPath(path), ["session"] = c.Session,
            ["expected"] = new JsonObject { ["case_hash"] = c.StatusData!["case_hash"]!.DeepClone(), ["iteration"] = c.Steps, ["state"] = c.State },
            ["native_settings"] = c.Settings(), ["attribution"] = DataContext(c)
        };
        StartData(c, new() { ["op"] = "evaluate_submit", ["kind"] = "query", ["request"] = request }, request);
    });
    Notify(c, "data");
}
