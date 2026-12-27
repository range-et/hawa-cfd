public static void Cancel(uint doc)
{
    var c = Get(doc);
    Change(c, () =>
    {
        Stop(c);
        c.State = "cancelled";
    });
    Notify(c, "cancel");
}
