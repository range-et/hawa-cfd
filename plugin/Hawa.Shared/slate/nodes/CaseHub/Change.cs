private static void Change(CaseState c, Action action)
{
    Current(c);
    if (!Busy.Add(c))
        throw new InvalidOperationException("Case is applying another command; refresh and retry");
    try
    {
        action();
    }
    finally
    {
        Busy.Remove(c);
        Drain(c);
    }
}
