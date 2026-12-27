private static void CloseData(CaseState c)
{
    string? job = c.DataJob; c.DataJob = null; c.DataRequest = null;
    if (job == null) return;
    c.DataState = "cancelled"; ReleaseJob(job);
}
