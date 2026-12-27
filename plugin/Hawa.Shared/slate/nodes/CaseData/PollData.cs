private static void PollData(CaseState c)
{
    string? job = c.DataJob; if (job == null) return;
    var request = c.DataRequest!;
    try
    {
        var response = Transport(new() { ["op"] = "evaluate_poll", ["job"] = job });
        if (Find(c.Document) != c || c.DataJob != job) return;
        string state = response["state"]!.GetValue<string>();
        if (state is "failed" or "cancelled") throw new InvalidOperationException(response["error"]?.GetValue<string>() ?? "Data operation cancelled.");
        if (state != "completed") return;
        var result = response["result"]!.DeepClone().AsObject();
        bool importing = request["kind"]?.GetValue<string>() == "native_data_import";
        var context = (importing ? request["context"] : request["attribution"])!.AsObject();
        var current = DataContext(c);
        if (!importing) current["version"] = context["version"]!.DeepClone();
        CheckDataContext(context, current);
        var metadata = result["metadata"]!.AsObject();
        if (metadata["schema"]?.GetValue<string>() != "hawa-native-data-1" || string.IsNullOrWhiteSpace(metadata["artifact_id"]?.GetValue<string>()))
            throw new InvalidOperationException("Invalid data artifact identity.");
        foreach (var key in new[] { "local_time", "time_origin", "absolute_time" })
            if (!double.IsFinite(metadata[key]!.GetValue<double>()) || metadata[key]!.GetValue<double>() < 0)
                throw new InvalidOperationException("Invalid data capture time.");
        if (metadata["absolute_time"]!.GetValue<double>() != metadata["local_time"]!.GetValue<double>() + metadata["time_origin"]!.GetValue<double>())
            throw new InvalidOperationException("Inconsistent data capture time.");
        if (importing) AdoptData(c, job, request, result);
        else
        {
            CheckDataContext(metadata["attribution"], context);
            if (result["path"]?.GetValue<string>() != request["path"]!.GetValue<string>() || result["format"]?.GetValue<string>() != "npz" || result["schema"]?.GetValue<string>() != "hawa-native-data-1" || metadata["source_session"]?.GetValue<string>() != c.Session || metadata["case_hash"]?.GetValue<string>() != request["expected"]!["case_hash"]!.GetValue<string>() || metadata["iteration"]?.GetValue<int>() != request["expected"]!["iteration"]!.GetValue<int>() || metadata["source_state"]?.GetValue<string>() != request["expected"]!["state"]!.GetValue<string>())
                throw new InvalidOperationException("Saved data does not match its requested capture.");
            CloseData(c);
        }
        c.DataResultData = DataSummary(result, request["path"]!.GetValue<string>()); c.DataState = importing ? "imported" : "saved";
    }
    catch (Exception e) { CloseData(c); c.DataState = "failed"; c.DataError = e.GetBaseException().Message; }
}
