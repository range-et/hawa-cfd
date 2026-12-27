private static void Current(CaseState c)
{
    UI();
    if (!ReferenceEquals(Find(c.Document), c))
        throw new InvalidOperationException("Case has been replaced or closed");
}
