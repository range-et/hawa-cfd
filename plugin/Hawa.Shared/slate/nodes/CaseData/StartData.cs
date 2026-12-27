private static void StartData(CaseState c, JsonObject submission, JsonObject request)
{
    if (c.DataJob != null) throw new InvalidOperationException("A data operation is pending; wait or cancel it first.");
    c.DataError = ""; c.DataResultData = null; c.DataRequest = request;
    try
    {
        c.DataJob = Transport(submission)["job"]!.GetValue<string>();
        if (string.IsNullOrWhiteSpace(c.DataJob)) throw new InvalidOperationException("Data submission returned no job identity.");
        c.DataState = request["kind"]?.GetValue<string>() == "native_data_import" ? "importing" : "saving";
    }
    catch (Exception e) { CloseData(c); c.DataState = "failed"; c.DataError = e.GetBaseException().Message; }
}
