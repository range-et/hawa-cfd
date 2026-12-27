private static JsonArray Point(Point3d point, double scale)
{
    if (!point.IsValid) throw new ArgumentException("Mesh, pivot and probe coordinates must be finite");
    return Numbers(new[] { point.X * scale, point.Y * scale, point.Z * scale });
}
