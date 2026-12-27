public static void Cancel(GH_Component component)
{
    if (draining)
        solved.Add(component);
    pending.Remove(component);
    UnsubscribeIfEmpty();
}
