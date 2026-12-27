private string? job,key;private bool first=true,requireOff;
private Task<string>? submission;
// Eto's native timer does not itself guarantee a managed GC root. Keep
// detached submissions process-owned until their result has been drained.
private static readonly HashSet<UITimer> submissionDrains=new();
public static int PendingSubmissions => submissionDrains.Count;
public RefinedSolveComponent():base("Hawa Refined Solve","Refine","Experimental static two-level BGK solver. Run false cancels. Outputs two field frames on completion.","05 Solve"){}
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077138");
