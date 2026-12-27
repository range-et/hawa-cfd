private DynamicLayout ExportControls()
{
    var layout = Layout();
    exportTable.SelectedIndex = 0;
    layout.AddSeparateRow(ExportText("Export a healthy paused or completed run. Fields contain all lattice nodes; probes sample captured Rhino point locations. Values are experimental, not convergence evidence."));
    layout.AddSeparateRow(exportTable);
    layout.AddSeparateRow(exportPath);
    layout.AddSeparateRow(Action("Browse CSV", "field", "Choose the CSV destination.", BrowseExport));
    layout.AddSeparateRow(Action("Capture selected probes", "geometry", "Capture selected point objects in this Rhino document. Later selection changes do not change this list.", CaptureProbes));
    layout.AddSeparateRow(probeCount);
    exportStart = Action("Export CSV", "field", "Capture and publish in the background. Keep the case paused or completed until capture finishes.", StartExport);
    exportCancel = Action("Cancel export", "cancel", "Cooperatively cancel this export. A file already published cannot be undone.", () =>
    {
        CaseHub.CancelExport(document);
    });
    layout.AddSeparateRow(exportStart);
    layout.AddSeparateRow(exportCancel);
    layout.AddSeparateRow(exportStatus);
    layout.AddSeparateRow(ExportText("Load CSV requires the Grasshopper moving-body workflow. Native cases are stationary and do not provide moving-body loads."));
    return layout;
}
