public static void Close(uint doc)
{
    UI();
    if (!Cases.TryGetValue(doc, out var c))
        return;
    if (Busy.Contains(c))
    {
        PendingClose.Add(doc);
        return;
    }

    Change(c, () =>
        Stop(c)
    );
    Closing.Add(doc);
    try
    {
        Cases.Remove(doc);
        Notify(c, "closed");
    }
    finally
    {
        Closing.Remove(doc);
    }
}
