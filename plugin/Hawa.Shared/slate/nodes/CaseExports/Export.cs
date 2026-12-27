public static void Export(uint document, string path, string table, IEnumerable<Point3d>? points = null)
{
    UI();
    var c = Find(document) ?? throw new InvalidOperationException("Create and complete a case before exporting.");
    Change(c, () =>
    {
        if (c.ExportJob != null)
            throw new InvalidOperationException("An export is already pending. Cancel it or wait for completion.");
        if (c.State is not ("paused" or "completed") || c.Session == null || c.SpecData == null || c.RunRevision != c.Revision || c.Fault != null)
            throw new InvalidOperationException("Export requires a healthy paused or completed run.");
        if (table is not ("fields" or "probes"))
            throw new ArgumentException("Native export supports fields and probes. Use the Grasshopper moving-body workflow for loads.");
        if (string.IsNullOrWhiteSpace(path))
            throw new ArgumentException("Choose a CSV destination.");
        if (c.ModelUnits != RhinoDoc.FromRuntimeSerialNumber(document)!.ModelUnitSystem)
            throw new InvalidOperationException("Document units changed. Review and rerun the case before exporting.");
        string hash = c.StatusData?["case_hash"]?.GetValue<string>() ?? throw new InvalidOperationException("Completed case identity is unavailable.");
        var request = new JsonObject
        {
            ["op"] = "export", ["format"] = "csv", ["table"] = table,
            ["session"] = c.Session, ["path"] = Path.GetFullPath(path),
            ["expected"] = new JsonObject { ["case_hash"] = hash, ["iteration"] = c.Steps, ["state"] = c.State },
            ["attribution"] = new JsonObject { ["case_id"] = c.Id.ToString(), ["revision"] = c.Revision, ["generation"] = c.Generation, ["version"] = c.Version }
        };
        if (table == "probes")
            request["points"] = ExportPoints(CaseGeometry.SpecInModelUnits(c)!, points);
        c.ExportError = "";
        c.ExportResultData = null;
        c.ExportRequest = request;
        try
        {
            c.ExportJob = Transport(new() { ["op"] = "evaluate_submit", ["kind"] = "query", ["request"] = request.DeepClone() })["job"]!.GetValue<string>();
            if (string.IsNullOrWhiteSpace(c.ExportJob))
                throw new InvalidOperationException("Export submission returned no job identity.");
            c.ExportState = "pending";
        }
        catch (Exception e)
        {
            CloseExport(c);
            c.ExportState = "failed";
            c.ExportError = e.GetBaseException().Message;
        }
    });
    Notify(c, "export");
}
