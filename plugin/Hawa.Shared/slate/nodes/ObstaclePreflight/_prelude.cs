public const string Limits = "Coplanar overlap and near-coincident self-contact are not certified; self-intersecting single meshes are unsupported. Split separate bodies into separate obstacle inputs or union them.";
private readonly record struct Triangle(Point3d A, Point3d B, Point3d C, int Face);
private sealed record Node(BoundingBox Bounds, int Start, int Count, Node? Left, Node? Right);
