public static void Reset(uint doc)
{
    var c = Get(doc);
    Change(c, () =>
    {
        Stop(c);
        ClearResult(c);
        c.SpecData = null;
        c.Steps = 0;
        c.RunRevision = -1;
        c.State = "idle";
        c.Error = c.ViewError = "";
        c.Fault = null;
        c.ViewFailures = 0;
    });
    Notify(c, "reset");
}
