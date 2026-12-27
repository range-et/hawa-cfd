public static void Pause(uint doc)
{
    var c = Get(doc);
    Change(c, () =>
    {
        c.StartWhenReady = false;
        c.PauseRequested = true;
        try
        {
            if (c.Session != null)
                Request("pause_async", c.Session);
            c.State = c.Session == null && c.Preparation == null ? "paused" : "pausing";
        }
        catch (Exception e)
        {
            Failure(c, "control", e);
        }
    });
    Notify(c, "pause");
}
