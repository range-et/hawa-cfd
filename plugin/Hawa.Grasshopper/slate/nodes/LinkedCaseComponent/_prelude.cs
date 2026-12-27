private uint document;
private Guid caseId, lease;
private long seenVersion = -1, callbackGeneration;
private bool subscribed, scheduled, pull;
public LinkedCaseComponent() : base("Hawa Linked Case", "LiveCase", "Live native case binding. Direct sliders sync both ways; calculated inputs are read-only in the panel. The shared service owns the solver.", "00 Setup") { Hidden = true; }
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077150");
