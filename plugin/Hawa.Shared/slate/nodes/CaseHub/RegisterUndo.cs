private static void RegisterUndo(RhinoDoc doc, CaseState expected, string settings)
{
    var id = expected.Id;
    doc.AddCustomUndoEvent("Hawa case edit", (_, e) =>
    {
        var c = Find(e.Document.RuntimeSerialNumber);
        if (c != expected || c.Id != id)
            return; // An old undo record cannot resurrect a case.
        Change(c, () =>
        {
            RegisterUndo(e.Document, c, c.Settings().ToJsonString());
            Apply(c, JsonNode.Parse(settings)!.AsObject());
        });
        Notify(c, "undo");
    });
}
