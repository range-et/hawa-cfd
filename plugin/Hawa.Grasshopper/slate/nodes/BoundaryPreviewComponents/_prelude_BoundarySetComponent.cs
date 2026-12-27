public BoundarySetComponent():base("Hawa Boundary Set","Boundary Set","Compile six physical patches for stationary uniform-grid NEE. Supports one opposite flow-face pair and compatible wall/slip edges. Validation runs in a worker.","03 Physics"){}
public override Guid ComponentGuid=>new("3c7b9535-cfa0-473e-8dbb-61c984374f14");
public override bool IsPreviewCapable => true;
public override BoundingBox ClippingBox => BoundaryPreview.Bounds(this);
