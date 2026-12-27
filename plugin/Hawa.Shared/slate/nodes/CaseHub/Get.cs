public static CaseState Get(uint document)
{
    UI();
    if (Closing.Contains(document) || RhinoDoc.FromRuntimeSerialNumber(document) == null)
        throw new InvalidOperationException("Rhino document is closed");
    if (!Cases.TryGetValue(document, out var c))
    {
        Cases[document] = c = new()
        {
            Document = document,
            ModelUnits = RhinoDoc.FromRuntimeSerialNumber(document)!.ModelUnitSystem
        };
        Notify(c, "created");
    }

    return c;
}
