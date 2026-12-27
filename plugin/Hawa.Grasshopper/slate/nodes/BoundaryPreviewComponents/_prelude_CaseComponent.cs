public CaseComponent() : base("Hawa Case", "Case", "Combine domain, geometry, physics and boundary assignments", "04 Case") { }
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077105");
public override bool IsPreviewCapable => true;
public override BoundingBox ClippingBox => BoundaryPreview.Bounds(this);
