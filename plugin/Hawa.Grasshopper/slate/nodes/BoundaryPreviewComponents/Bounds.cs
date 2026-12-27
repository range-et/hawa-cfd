internal static BoundingBox Bounds(GH_Component c)
{
    var corners = Accepted(c).SelectMany(a =>
        new[] { a.Bounds.Min, a.Bounds.Max }
    ).ToList();
    return corners.Count == 0 ? BoundingBox.Empty : new BoundingBox(corners);
}
