public static BoundaryAnnotationSet ForNative(CaseState c)
{
    var b = CaseGeometry.Bounds(c);
    var d = b.Diagonal;
    return Build(new Frame(b.Min, new[] { Vector3d.XAxis, Vector3d.YAxis, Vector3d.ZAxis }, new[] { d.X, d.Y, d.Z }), c.Setup["boundaries"]!.AsArray(), null, c.Speed);
}
