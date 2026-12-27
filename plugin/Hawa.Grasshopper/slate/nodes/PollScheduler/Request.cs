public static void Request(GH_Component component, Func<bool> current, int delay = 100)
{
    var document = component.OnPingDocument();
    if (document == null)
        return;
    if (draining)
        solved.Add(component);
    long due = Clock() + delay;
    if (pending.TryGetValue(component, out var old) && old.Document == document)
        due = Math.Min(due, old.Due);
    pending[component] = new(document, current, due, delay);
    // Idle alone need not wake again after the due time. Own the UI timer
    // so this works even when the native Hawa panel has never been loaded.
    if (timer == null)
    {
        timer = new UITimer
        {
            Interval = .1
        };
        timer.Elapsed += Drain;
        timer.Start();
    }
}
