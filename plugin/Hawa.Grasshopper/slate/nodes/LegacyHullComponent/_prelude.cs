public LegacyHullComponent() : base("Hawa Parametric Hull", "Hull", "Closed canoe hull with a flat deck. Length and mesh volume stay fixed while bow, stern and beam/draft ratio change. Model units: meters.", "02 Geometry") { }
public override GH_Exposure Exposure => GH_Exposure.hidden;
public override Guid ComponentGuid => new("a7bb3b0a-ae4f-42ae-9301-a3c55f077116");
