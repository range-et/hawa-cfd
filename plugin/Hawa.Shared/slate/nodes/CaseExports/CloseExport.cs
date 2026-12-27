private static void CloseExport(CaseState c)
{
    var job = c.ExportJob;
    c.ExportJob = null;
    c.ExportRequest = null;
    if (job == null) return;
    c.ExportState = "cancelled";
    ReleaseJob(job);
}
