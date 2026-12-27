public static void Restore(uint doc, string settings)
{
    var data = JsonNode.Parse(settings)!.AsObject();
    Validate(data);
    var c = Get(doc);
    Change(c, () =>
    {
        Stop(c);
        if (c.Id != Guid.Parse(data["id"]!.GetValue<string>()))
        {
            c.BindingOwner = null;
            c.BindingLease = null;
            c.BindingPrecision.Clear();
            c.DrivenKeys.Clear();
        }

        Apply(c, data);
        ClearResult(c);
        c.SpecData = null;
        c.Steps = 0;
        c.RunRevision = -1;
        c.State = "idle";
    });
    Notify(c, "restore"); // Publish exactly one coherent, idle snapshot.
}
