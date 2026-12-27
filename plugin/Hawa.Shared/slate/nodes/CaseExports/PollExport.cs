private static void PollExport(CaseState c)
{
    var job = c.ExportJob;
    if (job == null) return;
    var request = c.ExportRequest!;
    try
    {
        var response = Transport(new() { ["op"] = "evaluate_poll", ["job"] = job });
        if (Find(c.Document) != c || c.ExportJob != job) return;
        string state = response["state"]!.GetValue<string>();
        if (state is "failed" or "cancelled")
            throw new InvalidOperationException(response["error"]?.GetValue<string>() ?? "Export cancelled.");
        if (state != "completed") return;
        var result = response["result"]!.DeepClone().AsObject();
        var attribution = request["attribution"]!;
        if (c.Id.ToString() != attribution["case_id"]!.GetValue<string>() || c.Revision != attribution["revision"]!.GetValue<long>() || c.Generation != attribution["generation"]!.GetValue<long>() || c.Session != request["session"]!.GetValue<string>())
            throw new InvalidOperationException("Export belongs to a replaced run.");
        foreach (var key in new[] { "session", "path", "format", "table" })
            if (result[key]?.GetValue<string>() != request[key]!.GetValue<string>())
                throw new InvalidOperationException("Export capture identity mismatch: " + key);
        if (result["case_hash"]?.GetValue<string>() != request["expected"]!["case_hash"]!.GetValue<string>() || result["iteration"]?.GetValue<int>() != request["expected"]!["iteration"]!.GetValue<int>() || result["source_state"]?.GetValue<string>() != request["expected"]!["state"]!.GetValue<string>())
            throw new InvalidOperationException("Export capture does not match the stopped run.");
        var returnedAttribution = result["attribution"]!.AsObject();
        if (returnedAttribution.Count != 4 || returnedAttribution["case_id"]?.GetValue<string>() != attribution["case_id"]!.GetValue<string>())
            throw new InvalidOperationException("Export attribution mismatch.");
        foreach (var key in new[] { "revision", "generation", "version" })
            if (returnedAttribution[key]?.GetValue<long>() != attribution[key]!.GetValue<long>())
                throw new InvalidOperationException("Export attribution mismatch: " + key);
        if (string.IsNullOrWhiteSpace(result["artifact_id"]!.GetValue<string>()) || result["rows"]!.GetValue<int>() < 1)
            throw new InvalidOperationException("Export artifact is incomplete.");
        foreach (var key in new[] { "local_time", "time_origin", "absolute_time" })
            if (!double.IsFinite(result[key]!.GetValue<double>()) || result[key]!.GetValue<double>() < 0)
                throw new InvalidOperationException("Invalid export capture time.");
        if (result["absolute_time"]!.GetValue<double>() != result["local_time"]!.GetValue<double>() + result["time_origin"]!.GetValue<double>())
            throw new InvalidOperationException("Inconsistent export capture time.");
        CloseExport(c);
        c.ExportResultData = result;
        c.ExportState = "completed";
    }
    catch (Exception e)
    {
        CloseExport(c);
        c.ExportState = "failed";
        c.ExportError = e.GetBaseException().Message;
    }
}
