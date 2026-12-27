private static void EditCore(CaseState c, JsonObject values, long expectedVersion, Guid? owner, string origin, bool undo)
{
    bool changed = false;
    Change(c, () =>
    {
        if (c.Version != expectedVersion)
            throw new InvalidOperationException("Case changed; refresh before applying this edit");
        if (c.Imported && values.Any(p =>
            p.Key is not ("target" or "field" or "view")
        ))
            throw new InvalidOperationException("Imported physics is read-only. Re-import to change backend, or choose Block preset for a new editable case.");
        var next = c.Settings();
        foreach (var pair in values)
        {
            if (!new[]
            {
                "speed",
                "cell",
                "width",
                "target",
                "device",
                "field",
                "setup",
                "view"
            }.Contains(pair.Key))
                throw new ArgumentException("Unknown setting: " + pair.Key);
            if (owner == null && c.DrivenKeys.Contains(pair.Key))
                throw new InvalidOperationException(pair.Key + " is driven by Grasshopper");
            next[pair.Key] = pair.Value?.DeepClone();
        }

        next = JsonNode.Parse(next.ToJsonString())!.AsObject();
        Validate(next);
        if (owner == null)
            foreach (var p in c.BindingPrecision)
            {
                double value = next[p.Key]!.GetValue<double>();
                if (Math.Abs(value - Math.Round(value, p.Value)) > 1e-9)
                    throw new ArgumentException($"{p.Key}: linked slider supports {p.Value} decimal places");
            }

        if (next.ToJsonString() == c.Settings().ToJsonString())
            return;
        var doc = RhinoDoc.FromRuntimeSerialNumber(c.Document)!;
        string before = c.Settings().ToJsonString();
        uint record = undo ? doc.BeginUndoRecord("Hawa case edit") : 0;
        try
        {
            if (undo)
                RegisterUndo(doc, c, before);
            Apply(c, next);
            doc.Modified = true;
            changed = true;
        }
        finally
        {
            if (record != 0)
                doc.EndUndoRecord(record);
        }
    });
    if (changed)
        Notify(c, origin);
}
