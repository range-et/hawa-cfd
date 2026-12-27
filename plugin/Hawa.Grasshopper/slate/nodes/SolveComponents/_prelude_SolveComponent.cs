private string? session, specText, deviceText, creation;
private bool previousRun, previousReset, scheduled, runArmed;
private bool first = true;
public SolveComponent() : base("Hawa Solve", "Solve", "Persistent background solver. Run true starts/resumes, false pauses. Reset uses a rising edge. No external process.", "05 Solve") { }
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077109");
