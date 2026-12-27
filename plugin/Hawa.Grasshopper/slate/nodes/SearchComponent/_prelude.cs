private bool first=true, previousRun, requireOff, previousRestore;
private int generation;
private decimal[]? pending;
private bool scheduled;
private string? seen;
private int count;
private double best=double.PositiveInfinity;
private decimal[]? bestGenes;
private readonly Random random=new(7331);
public SearchComponent():base("Hawa Search","Search","Completion-driven bounded mutation search. Connect gene sliders directly, and completed fitness and candidate ID from Evaluate. Minimize. Run and Evaluate Enable should share a toggle.","05 Solve"){}
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077118");
private readonly List<string> history=new();
