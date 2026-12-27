private static JsonObject SerializeMesh(Mesh mesh, double scale)
{
    var indices = new Dictionary<(double, double, double), int>();
    var remap = new int[mesh.Vertices.Count];
    var vertices = new JsonArray();
    for (int i = 0; i < mesh.Vertices.Count; i++)
    {
        var point = mesh.Vertices.Point3dAt(i);
        if (!point.IsValid) throw new ArgumentException("Mesh coordinates must be finite");
        var key = (point.X, point.Y, point.Z);
        if (!indices.TryGetValue(key, out int index))
        {
            index = vertices.Count;
            indices.Add(key, index);
            vertices.Add(Point(point, scale));
        }
        remap[i] = index;
    }
    var triangles = new JsonArray();
    foreach (var face in mesh.Faces)
    {
        triangles.Add(new JsonArray(remap[face.A], remap[face.B], remap[face.C]));
        if (face.IsQuad) triangles.Add(new JsonArray(remap[face.A], remap[face.C], remap[face.D]));
    }
    if (triangles.Count < 4 || triangles.Count > 52000) throw new ArgumentException("Mesh requires 4..52000 triangles");
    return new JsonObject { ["vertices_m"] = vertices, ["triangles"] = triangles };
}
