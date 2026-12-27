public static double Fraction(Mesh mesh, Point3d start, Vector3d segment)
{
    if (!start.IsValid || !segment.IsValid || segment.SquareLength <= 0)
        throw new ArgumentException("Wall link needs a finite nonzero segment");
    // Rhino's intersection uses the mesh acceleration structure. Do not scan
    // every triangle for every link: refined surface meshes make that quadratic.
    var hits = Intersection.MeshLine(mesh, new Line(start, start + segment));
    double nearest = double.PositiveInfinity;
    foreach (var hit in hits ?? Array.Empty<Point3d>())
    {
        double q = (hit - start) * segment / segment.SquareLength;
        if (q >= -1e-8 && q <= 1 + 1e-8)
            nearest = Math.Min(nearest, Math.Clamp(q, 0, 1));
    }

    // An endpoint on a face can be omitted by segment intersection. Use the
    // containment surface tolerance (spacing * 1e-5), so a node that counted
    // as solid because it lies within it of a face also resolves its link.
    if (!double.IsFinite(nearest))
    {
        var endpoint = start + segment;
        var point = mesh.ClosestMeshPoint(endpoint, segment.Length * 1e-5);
        if (point != null && point.Point.DistanceTo(endpoint) <= segment.Length * 1e-5)
            nearest = 1;
    }

    if (!double.IsFinite(nearest) && MeshContainment.Contains(mesh, mesh.GetBoundingBox(false), start + segment, segment.Length * 1e-8))
        nearest = TriangleFraction(mesh, start, segment);
    return nearest;
}
