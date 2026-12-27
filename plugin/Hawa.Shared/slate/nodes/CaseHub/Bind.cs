public static Guid Bind(CaseState c, Guid owner, IEnumerable<string> driven)
{
    bool changed = false;
    Change(c, () =>
    {
        if (c.Imported)
            throw new InvalidOperationException("Imported data has read-only physics; create a native case before linking controls.");
        if (owner == Guid.Empty)
            throw new ArgumentException("Binding requires a component identity");
        if (c.BindingOwner != null && c.BindingOwner != owner)
            throw new InvalidOperationException("This case already has a live Grasshopper binding");
        var keys = new HashSet<string>(driven);
        if (keys.Any(k =>
            !Parameters.Any(p =>
            p.Key == k
        )
        ))
            throw new ArgumentException("Unknown driven parameter");
        changed = c.BindingOwner != owner || !c.DrivenKeys.SetEquals(keys);
        if (c.BindingOwner != owner)
        {
            c.BindingLease = Guid.NewGuid();
            c.BindingPrecision.Clear();
        }

        c.BindingOwner = owner;
        c.DrivenKeys = keys;
    });
    if (changed)
        Notify(c, "binding");
    return c.BindingLease!.Value;
}
