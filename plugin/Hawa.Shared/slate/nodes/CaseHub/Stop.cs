private static void Stop(CaseState c)
{
    CloseData(c);
    c.DataResultData = null;
    if (c.DataState is "saved" or "imported") c.DataState = "idle";
    CloseExport(c);
    c.ExportResultData = null;
    if (c.ExportState == "completed")
        c.ExportState = "idle";
    c.PreparationCancel?.Cancel();
    c.PreparationCancel?.Dispose();
    c.PreparationCancel = null;
    var preparation = c.Preparation;
    c.Preparation = null;
    if (preparation != null)
        _ = preparation.ContinueWith(t =>
        {
            _ = t.Exception;
        }, TaskContinuationOptions.OnlyOnFaulted);
    c.Generation++; // Invalidate replies before calling the bridge, which may pump UI messages.
    var job = c.Job;
    var session = c.Session;
    c.Job = c.Session = null;
    c.StartWhenReady = c.PauseRequested = c.JobQueued = false;
    c.StatusData = null;
    CloseQuery(c);
    if (job != null)
        Release("job:" + job, new() { ["op"] = "evaluate_control", ["job"] = job, ["action"] = "close" });
    else if (session != null)
        Release("session:" + session, new() { ["op"] = "close_async", ["session"] = session });
}
