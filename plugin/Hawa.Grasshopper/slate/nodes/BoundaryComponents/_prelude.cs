private bool first=true, requireOff;
public BoundaryCaptureComponent():base("Hawa Boundary Capture","Capture BC","Map a completed parent recording to a child. Neutral external cases use v2 velocity/pressure on all open/velocity faces and mapped initial fields; legacy cases retain v1 X-. Cancellable worker.","12 Flow Transfer"){}
public override Guid ComponentGuid=>new("3c7b9535-cfa0-473e-8dbb-61c984374f10");
