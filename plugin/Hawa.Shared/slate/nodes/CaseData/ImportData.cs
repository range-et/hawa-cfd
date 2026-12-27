public static void ImportData(uint document, string path, string device)
{
    UI();
    bool empty = Find(document) == null;
    var c = Get(document);
    if (empty) c.ImportedSourceData = new JsonObject { ["placeholder"] = true };
    Change(c, () =>
    {
        if (string.IsNullOrWhiteSpace(path)) throw new ArgumentException("Choose a Hawa data file.");
        if (device is not ("cpu" or "auto" or "mps" or "cuda:0")) throw new ArgumentException("Choose an available backend.");
        var request = new JsonObject { ["op"] = "evaluate_submit", ["kind"] = "native_data_import", ["path"] = Path.GetFullPath(path), ["device"] = device, ["context"] = DataContext(c) };
        StartData(c, request.DeepClone().AsObject(), request);
    });
    Notify(c, "data");
}
