private static void Drain(CaseState c)
{
    if (PendingClose.Remove(c.Document))
        Close(c.Document);
    foreach (var item in PendingGeometry.Where(v =>
        v.Document == c.Document
    ).ToArray())
    {
        PendingGeometry.Remove(item);
        GeometryChanged(item.Document, item.Object);
    }
}
