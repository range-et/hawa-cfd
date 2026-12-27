private readonly List<(Point3d point,string text)> labels=new();
public LegendComponent():base("Hawa Legend","Legend","Colored legend with fixed range, units and viewport labels","07 Visualize"){}
public override Guid ComponentGuid=>new("a7bb3b0a-ae4f-42ae-9301-a3c55f077136");
