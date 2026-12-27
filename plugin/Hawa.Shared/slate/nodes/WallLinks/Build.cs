public static JsonArray Build(IReadOnlyList<Mesh> meshes, int[] n, IEnumerable<int> solid, Point3d origin, Vector3d ax, Vector3d ay, Vector3d az, CancellationToken token)
{
    var occupied = solid.ToHashSet();
    var links = new JsonArray();
    foreach (int site in occupied.OrderBy(v =>
        v
    ))
    {
        token.ThrowIfCancellationRequested();
        int[] c =
        {
            site / (n[1] * n[2]),
            site / n[2] % n[1],
            site % n[2]
        };
        if (Enumerable.Range(0, 3).Any(a =>
            c[a] < 2 || c[a] >= n[a] - 2
        ))
            throw new ArgumentException("Curved walls require two-cell domain clearance");
        for (int dir = 1; dir < Directions.Length; dir++)
        {
            var e = Directions[dir];
            int x = c[0] - e[0], y = c[1] - e[1], z = c[2] - e[2];
            int index = (x * n[1] + y) * n[2] + z;
            if (occupied.Contains(index))
                continue;
            var point = origin + x * ax + y * ay + z * az;
            var segment = e[0] * ax + e[1] * ay + e[2] * az;
            double q = double.PositiveInfinity;
            foreach (var mesh in meshes)
                q = Math.Min(q, Fraction(mesh, point, segment));
            if (!double.IsFinite(q) || q <= 0)
                throw new ArgumentException("Cannot resolve a wall intersection. Refine the mesh/grid or shift the domain origin slightly.");
            // Concave corners and one-cell gaps where q < 0.5 and the site behind
            // the fluid node is solid are emitted with their geometric fraction and
            // handled via halfway bounce-back fallback in walls.py (#78).
            links.Add(new JsonArray(dir, index, q));
        }
    }

    return links;
}
