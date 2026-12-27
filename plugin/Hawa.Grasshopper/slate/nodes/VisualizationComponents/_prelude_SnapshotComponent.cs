private JsonObject? previous;
private string? previousKey;
public SnapshotComponent():base("Hawa Field Snapshot","Frame","Capture an immutable field frame. Keep the last completed frame visible while the next capture runs.","06 Results"){}
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077121");
