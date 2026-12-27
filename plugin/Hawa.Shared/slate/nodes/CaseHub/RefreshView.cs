public static void RefreshView(uint doc)
{
    var c = Get(doc);
    Change(c, () =>
    {
        CloseQuery(c);
        c.ViewError = "";
        c.ViewFailures = 0;
        c.SliceSteps = -1;
        c.LastQuery = DateTime.MinValue;
    });
    Notify(c, "view");
}
