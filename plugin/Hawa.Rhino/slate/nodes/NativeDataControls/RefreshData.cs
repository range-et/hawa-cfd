private void RefreshData(CaseState? c)
{
    saveData.Enabled = c != null && c.Session != null && c.State is "paused" or "completed" && c.DataJob == null;
    importData.Enabled = c?.DataJob == null;
    cancelData.Enabled = c?.DataJob != null;
    dataStatus.Text = c == null ? "Choose data to import." : $"Data: {c.DataState}." + (c.DataError.Length > 0 ? "\nHover for error details." : c.Imported && c.Session == null ? "\nImport the saved NPZ again to view or resume." : "");
    dataStatus.ToolTip = c?.DataError ?? "";
    if (c?.DataResult is System.Text.Json.Nodes.JsonObject result)
    {
        dataStatus.Text += "\nArtifact: " + ExportAbbreviation(result["metadata"]!["artifact_id"]!.GetValue<string>()) + "\nHover for capture details.";
        dataStatus.ToolTip = result["path"]!.GetValue<string>() + "\n" + result["metadata"]!.ToJsonString();
    }
}
