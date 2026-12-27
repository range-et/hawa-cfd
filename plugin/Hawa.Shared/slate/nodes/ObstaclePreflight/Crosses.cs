private static bool Crosses(Point3d p, Point3d q, Triangle t)
{
    var e1 = t.B - t.A;
    var e2 = t.C - t.A;
    double scale = Math.Max(e1.Length, Math.Max(e2.Length, (q - p).Length));
    e1 /= scale;
    e2 /= scale;
    var direction = (q - p) / scale;
    var offset = (p - t.A) / scale;
    var h = Vector3d.CrossProduct(direction, e2);
    double det = e1 * h;
    // Only proper transverse crossings: adjacent triangles legitimately
    // meet on edges/vertices. Coplanar and near-tangent cases are excluded.
    if (Math.Abs(det) <= 1e-12)
        return false;
    double u = (offset * h) / det;
    var cross = Vector3d.CrossProduct(offset, e1);
    double v = (direction * cross) / det;
    double s = (e2 * cross) / det;
    return u >= -1e-10 && v >= -1e-10 && u + v <= 1 + 1e-10
        && u < 1 - 1e-10 && v < 1 - 1e-10 && u + v > 1e-10
        && s > 1e-10 && s < 1 - 1e-10;
}
