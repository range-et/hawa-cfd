private static Node Tree(Triangle[] triangles, int start, int count, CancellationToken token)
{
    token.ThrowIfCancellationRequested();
    var points = new List<Point3d>();
    for (int i = start; i < start + count; i++)
    {
        points.Add(triangles[i].A);
        points.Add(triangles[i].B);
        points.Add(triangles[i].C);
    }
    var box = new BoundingBox(points);
    if (count <= 8)
        return new Node(box, start, count, null, null);
    var size = box.Diagonal;
    int axis = size.X >= size.Y && size.X >= size.Z ? 0 : size.Y >= size.Z ? 1 : 2;
    Array.Sort(triangles, start, count, Comparer<Triangle>.Create((a, b) =>
        Center(a, axis).CompareTo(Center(b, axis))
    ));
    int left = count / 2;
    return new Node(box, start, count, Tree(triangles, start, left, token), Tree(triangles, start + left, count - left, token));
}
