private void EditView(JsonObject view)
{
    var c = CaseHub.Find(document)!; // All view event handlers reject an absent case.
    long before = c.Version;
    CaseHub.Edit(document, new() { ["view"] = view }, displayedVersion);
    // Mark a persisted display change natively on Mac too (Modified's setter
    // is ignored there). This marker is not a source of case state.
    if (c.Version != before)
        RhinoDoc.FromRuntimeSerialNumber(document)!.Strings.SetString("Hawa", "last-preview-change", $"{c.Id}:{c.Version}");
}
