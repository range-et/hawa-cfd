public static void GeometryChanged(uint doc, Guid objectId)
{
    var c = Find(doc);
    if (c == null || !c.SelectedGeometry || !c.SetupData["objects"]!.AsArray().Any(v =>
        v!.GetValue<string>() == objectId.ToString()
    ))
        return;
    UI();
    if (Busy.Contains(c))
    {
        PendingGeometry.Add((doc, objectId));
        return;
    }

    Change(c, () =>
    {
        Stop(c);
        c.Version++;
        c.Revision++;
        c.GeometryError = "Selected geometry changed. Review it and run again; reselect any deleted objects.";
        c.State = c.Result == null ? "idle" : "outdated";
    });
    Notify(c, "geometry");
}
