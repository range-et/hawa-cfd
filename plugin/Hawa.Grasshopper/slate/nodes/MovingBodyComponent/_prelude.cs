private Task<JsonObject>? task;
private CancellationTokenSource? cancel;
private string? signature;
public MovingBodyComponent() : base("Hawa Moving Body", "Body", "Prepare a closed rigid mesh once in a background task. Experimental signed-distance representation, half-cell sampling.", "02 Geometry")
{
}
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077142");
