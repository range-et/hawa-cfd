private Task<JsonObject>? task;
private CancellationTokenSource? cancellation;
private string? signature;
public GeometryComponent() : base("Hawa Geometry", "Geometry", "Cancellable background discretization of closed meshes or solid Breps. Brep approximation follows cell size; interpolated walls resolve subcell positions.", "02 Geometry")
{
}
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077102");
