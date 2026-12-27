public static string? Error(Mesh mesh, string obstacle, CancellationToken token = default)
{
    if (mesh == null || mesh.Vertices.Count == 0 || mesh.Faces.Count == 0)
        return $"{obstacle}: invalid or empty mesh. Supply a valid closed volumetric mesh.";
    var vertices = new Point3d[mesh.Vertices.Count];
    var welded = new int[vertices.Length];
    var indices = new Dictionary<(double, double, double), int>();
    for (int i = 0; i < vertices.Length; i++)
    {
        token.ThrowIfCancellationRequested();
        var p = mesh.Vertices.Point3dAt(i);
        if (!p.IsValid)
            return $"{obstacle}: non-finite vertex {i}. Repair mesh coordinates.";
        vertices[i] = p;
        var key = (p.X, p.Y, p.Z);
        if (!indices.TryGetValue(key, out var index))
        {
            index = indices.Count;
            indices.Add(key, index);
        }
        welded[i] = index;
    }
    var edges = new Dictionary<(int, int), int>();
    var triangles = new List<Triangle>();
    int degenerate = 0;
    for (int i = 0; i < mesh.Faces.Count; i++)
    {
        token.ThrowIfCancellationRequested();
        var f = mesh.Faces[i];
        var ids = f.IsQuad ? new[] { f.A, f.B, f.C, f.D } : new[] { f.A, f.B, f.C };
        if (ids.Any(v =>
            v < 0 || v >= vertices.Length
        ))
            return $"{obstacle}: face {i} has an invalid vertex index. Repair mesh faces.";
        var a = new Triangle(vertices[f.A], vertices[f.B], vertices[f.C], i);
        Triangle? b = f.IsQuad ? new Triangle(vertices[f.A], vertices[f.C], vertices[f.D], i) : null;
        if (ids.Select(v =>
            welded[v]
        ).Distinct().Count() != ids.Length || Degenerate(a) || (b.HasValue && Degenerate(b.Value)))
            degenerate++;
        triangles.Add(a);
        if (b.HasValue)
            triangles.Add(b.Value);
        for (int j = 0; j < ids.Length; j++)
        {
            int x = welded[ids[j]], y = welded[ids[(j + 1) % ids.Length]];
            var edge = (Math.Min(x, y), Math.Max(x, y));
            edges.TryGetValue(edge, out int count);
            edges[edge] = count + 1;
        }
    }
    if (degenerate > 0)
        return $"{obstacle}: {degenerate} degenerate/zero-area faces. Remove degenerate faces and close the mesh.";
    int naked = edges.Count(e =>
        e.Value == 1
    );
    int nonManifold = edges.Count(e =>
        e.Value > 2
    );
    if (naked > 0 || nonManifold > 0)
        return $"{obstacle}: {naked} naked edges; {nonManifold} non-manifold edges. Close the mesh; every edge must have exactly two faces. Split separate bodies into separate obstacle inputs or union them.";
    if (!mesh.IsValid)
        return $"{obstacle}: invalid mesh data. Repair the mesh before voxelization.";
    if (!mesh.IsClosed)
        return $"{obstacle}: Rhino reports an open mesh. Close the mesh before voxelization.";
    var intersection = FirstCrossing(triangles, token);
    return intersection == null ? null : $"{obstacle}: {intersection} {Limits}";
}
