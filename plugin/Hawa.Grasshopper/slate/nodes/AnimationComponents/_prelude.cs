private string? job,key,restart,offReason;private bool first=true,requireOff;
public RecordComponent():base("Hawa Record","Record","Run a fresh simulation and write timed field frames to a new local directory. Cancellable.","11 Animation"){}
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077131");
