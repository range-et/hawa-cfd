public static void CancelExport(uint document)
{
    UI();
    var c = Find(document);
    if (c == null) return;
    Change(c, () =>
    {
        CloseExport(c);
    });
    Notify(c, "export");
}
