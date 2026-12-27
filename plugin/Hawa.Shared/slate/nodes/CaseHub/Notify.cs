private static void Notify(CaseState c, string origin)
{
    if (origin != "closed" && Find(c.Document) != c)
        return;
    // Views cannot turn a committed change into a solver failure or interrupt undo.
    bool added = Busy.Add(c);
    try
    {
        foreach (var handler in Changed?.GetInvocationList() ?? Array.Empty<Delegate>())
            try
            {
                ((Action<CaseState, string>)handler)(c, origin);
            }
            catch (Exception e)
            {
                RhinoApp.WriteLine("Hawa view update failed: " + e.GetBaseException().Message);
            }
    }
    finally
    {
        if (added)
        {
            Busy.Remove(c);
            Drain(c);
        }
    }
}
