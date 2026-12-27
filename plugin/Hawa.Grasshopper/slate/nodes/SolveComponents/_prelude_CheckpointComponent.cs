private bool previous, querying;
private JsonObject? operation;
private string? inputIdentity, completedReport;
private bool first = true;
public CheckpointComponent() : base("Hawa Checkpoint", "Checkpoint", "Save/load checkpoints or export field, probe or load CSV. Execute rising edge submits; false cancels a pending action. Changed inputs require re-arming. Reports identify the actual captured result.", "08 Files") { }
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077110");
