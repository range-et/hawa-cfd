private static double TriangleFraction(Mesh mesh, Point3d origin, Vector3d segment)
{
    double nearest = double.PositiveInfinity;
    foreach (var face in mesh.Faces)
    {
        Test((Point3d)mesh.Vertices[face.A], (Point3d)mesh.Vertices[face.B], (Point3d)mesh.Vertices[face.C]);
        if (face.IsQuad)
            Test((Point3d)mesh.Vertices[face.A], (Point3d)mesh.Vertices[face.C], (Point3d)mesh.Vertices[face.D]);
    }

    return nearest;
    void Test(Point3d a, Point3d b, Point3d c)
    {
        var e1 = b - a;
        var e2 = c - a;
        var h = Vector3d.CrossProduct(segment, e2);
        double det = e1 * h;
        if (Math.Abs(det) <= 1e-12 * e1.Length * e2.Length * segment.Length)
            return;
        double inv = 1 / det;
        var s = origin - a;
        double u = inv * (s * h);
        if (u < -1e-8 || u > 1 + 1e-8)
            return;
        var q = Vector3d.CrossProduct(s, e1);
        double v = inv * (segment * q);
        if (v < -1e-8 || u + v > 1 + 1e-8)
            return;
        double t = inv * (e2 * q);
        if (t >= -1e-8 && t <= 1 + 1e-8)
            nearest = Math.Min(nearest, Math.Clamp(t, 0, 1));
    }
}
