private string? job, signature;
private bool first = true, requireDisable, wasCancelled;
public EvaluateComponent() : base("Hawa Evaluate", "Evaluate", "Cancellable stationary-body resistance evaluation. Fitness is mean domain-X force / (0.5 rho U² V^(2/3)), not an arbitrary objective or a conventional area-based Cd. Outputs only completed candidates.", "05 Solve") { }
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077117");
