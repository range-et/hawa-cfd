private string? job, signature;
private bool first = true, requireOff;
private int generation;
public StationaryStudyComponent() : base("Hawa Stationary Study", "Study", "Experimental CPU body-load and pressure study. Each angle/speed starts fresh. Run off/on after edits. Forces are whole-body fluid loads, not per-face pressure or qualified aerodynamics.", "05 Solve") { }
public override Guid ComponentGuid => new("4823e5ad-f4fb-4b62-96e3-127989a184b5");
