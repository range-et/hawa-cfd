private void RefreshExport(CaseState? c)
{
    exportStart.Enabled = c != null && c.State is "paused" or "completed" && c.Session != null && c.ExportJob == null;
    exportCancel.Enabled = c?.ExportJob != null;
    if (c == null) { exportStatus.Text = "No case."; exportStatus.ToolTip = ""; return; }
    var result = c.ExportResult;
    exportStatus.ToolTip = result == null ? c.ExportError :
        $"Completed {result["table"]}: {result["rows"]} rows\n{result["path"]}\nArtifact: {result["artifact_id"]}\nCase: {result["attribution"]!["case_id"]}, revision {result["attribution"]!["revision"]}, generation {result["attribution"]!["generation"]}\nCaptured iteration {result["iteration"]}, time {result["absolute_time"]} s\nSession: {result["session"]}";
    exportStatus.Text = result == null ? $"Export: {c.ExportState}." + (c.ExportError.Length == 0 ? "" : "\nHover for error details.") :
        $"Completed {result["table"]}: {result["rows"]} rows\n{ExportAbbreviation(System.IO.Path.GetFileName(result["path"]!.GetValue<string>()))}\nArtifact: {ExportAbbreviation(result["artifact_id"]!.GetValue<string>())}\nRevision {result["attribution"]!["revision"]}\nGeneration {result["attribution"]!["generation"]}\nIteration {result["iteration"]}\nHover for full path and capture identity.";
}
