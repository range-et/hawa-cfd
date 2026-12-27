protected override void DrawForeground(DrawEventArgs e)
{
    if (!queued.Remove(e.Viewport.Id, out var list))
        return;
    foreach (var set in list)
        BoundaryAnnotations.Draw(e.Display, set);
}
