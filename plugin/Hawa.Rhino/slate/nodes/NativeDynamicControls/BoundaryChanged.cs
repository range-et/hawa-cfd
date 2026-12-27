private void BoundaryChanged(int face)
{
    if (refreshing || CaseHub.Find(document) == null || boundaries[face].SelectedIndex < 0)
        return;
    Safe(() =>
    {
        var c = CaseHub.Find(document)!;
        var setup = c.Setup;
        var values = setup["boundaries"]!.AsArray();
        string choice = boundaries[face].SelectedValue.ToString()!;
        int opposite = face ^ 1;
        // A periodic boundary is a pair: enter and leave it in one accepted edit.
        if (choice == "periodic" || values[opposite]!.GetValue<string>() == "periodic")
            values[opposite] = choice;
        values[face] = choice;
        CaseHub.Edit(document, new() { ["setup"] = setup }, displayedVersion);
    });
}
