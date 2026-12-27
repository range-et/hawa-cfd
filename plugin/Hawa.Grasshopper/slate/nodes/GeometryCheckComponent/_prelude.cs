private Task<(bool[] Accepted, string[] Reports, Curve[] Edges)>? task;
private CancellationTokenSource? cancellation;
private string? signature;
public GeometryCheckComponent() : base("Hawa Geometry Check", "GeoCheck", "Check obstacle topology and bounded transverse self-intersections before voxelization", "02 Geometry") { }
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077134");
