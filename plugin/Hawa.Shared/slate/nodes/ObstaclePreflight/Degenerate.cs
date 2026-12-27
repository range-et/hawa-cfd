private static bool Degenerate(Triangle t)
{
    var ab = t.B - t.A;
    var ac = t.C - t.A;
    double scale = Math.Max(ab.Length, ac.Length);
    if (!double.IsFinite(scale) || scale == 0)
        return true;
    // Normalize locally: distant world origins and small but valid bodies
    // must not change the area decision.
    double area = Vector3d.CrossProduct(ab / scale, ac / scale).Length;
    return !double.IsFinite(area) || area == 0;
}
