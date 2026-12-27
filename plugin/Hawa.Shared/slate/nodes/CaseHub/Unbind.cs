public static void Unbind(CaseState c, Guid owner, Guid lease)
{
    if (Find(c.Document) != c || c.BindingOwner != owner || c.BindingLease != lease)
        return;
    Change(c, () =>
    {
        c.BindingOwner = null;
        c.BindingLease = null;
        c.BindingPrecision.Clear();
        c.DrivenKeys.Clear();
    });
    Notify(c, "binding");
}
