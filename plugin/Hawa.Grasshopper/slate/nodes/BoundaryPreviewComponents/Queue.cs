internal void Queue(Guid viewport, BoundaryAnnotationSet set)
{
    if (!queued.TryGetValue(viewport, out var list))
        queued[viewport] = list = new();
    // A pipeline whose foreground never ran must not grow without bound. Like GH's
    // own 16,384 text-dot overlay cap, the bound is far above one frame's previews.
    if (list.Count >= 4096)
        list.Clear();
    list.Add(set);
    Enabled = true;
}
