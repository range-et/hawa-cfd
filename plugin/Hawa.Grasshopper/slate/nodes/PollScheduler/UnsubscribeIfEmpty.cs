private static void UnsubscribeIfEmpty()
{
    // During Drain, due requests temporarily live outside pending. A
    // completed sibling must not dispose the timer before retries return.
    if (!draining && timer != null && pending.Count == 0)
    {
        timer.Stop();
        timer.Elapsed -= Drain;
        timer.Dispose();
        timer = null;
    }
}
