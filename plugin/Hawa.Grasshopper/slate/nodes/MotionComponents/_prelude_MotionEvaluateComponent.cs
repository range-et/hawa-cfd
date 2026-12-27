private string? job,key;private bool first=true,requireOff;
public MotionEvaluateComponent():base("Hawa Motion Evaluate","CycleEval","Publish a signed mean force, torque or power after complete prescribed cycles. Connect completed ID and fitness to Hawa Search.","05 Solve"){}
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077146");
