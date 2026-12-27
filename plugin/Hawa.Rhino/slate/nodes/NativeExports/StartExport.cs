private void StartExport()
{
    string table = exportTable.SelectedValue.ToString()!;
    if (table == "probes" && RhinoDoc.FromRuntimeSerialNumber(document)!.ModelUnitSystem != probeUnits)
        throw new InvalidOperationException("Document units changed. Capture probe points again.");
    CaseHub.Export(document, exportPath.Text, table, exportProbes);
}
