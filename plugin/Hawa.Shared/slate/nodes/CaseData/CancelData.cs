public static void CancelData(uint document)
{
    UI(); var c = Find(document); if (c == null) return;
    Change(c, () =>
    {
        CloseData(c);
    });
    Notify(c, "data");
}
