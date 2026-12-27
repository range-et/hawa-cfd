private static string? FirstCrossing(List<Triangle> triangles, CancellationToken token)
{
    var ordered = triangles.ToArray();
    var root = Tree(ordered, 0, ordered.Length, token);
    var pending = new Stack<(Node, Node)>();
    pending.Push((root, root));
    int comparisons = 0;
    while (pending.Count > 0)
    {
        token.ThrowIfCancellationRequested();
        var (a, b) = pending.Pop();
        if (!BoxesOverlap(a.Bounds, b.Bounds))
            continue;
        if (a.Left == null && b.Left == null)
        {
            for (int i = a.Start; i < a.Start + a.Count; i++)
                for (int j = b.Start; j < b.Start + b.Count; j++)
                {
                    if (ReferenceEquals(a, b) && j <= i)
                        continue;
                    var x = ordered[i];
                    var y = ordered[j];
                    if (x.Face == y.Face || !Overlap(x, y))
                        continue;
                    if (++comparisons > 2_000_000)
                        return "self-intersection preflight exceeded 2,000,000 overlapping candidate pairs. Simplify the mesh or split separate bodies into separate obstacle inputs.";
                    if (Crosses(x.A, x.B, y) || Crosses(x.B, x.C, y) || Crosses(x.C, x.A, y)
                        || Crosses(y.A, y.B, x) || Crosses(y.B, y.C, x) || Crosses(y.C, y.A, x))
                        return $"self-intersection between faces {x.Face} and {y.Face}.";
                }
        }
        else if (ReferenceEquals(a, b))
        {
            pending.Push((a.Left!, a.Left!));
            pending.Push((a.Right!, a.Right!));
            pending.Push((a.Left!, a.Right!));
        }
        else if (a.Left != null && (b.Left == null || a.Count >= b.Count))
        {
            pending.Push((a.Left, b));
            pending.Push((a.Right!, b));
        }
        else
        {
            pending.Push((a, b.Left!));
            pending.Push((a, b.Right!));
        }
    }
    return null;
}
