protected override void RegisterInputParams(GH_InputParamManager p)
{
    p.AddGenericParameter("Case", "C", "Base physical Case; uniform BGK", GH_ParamAccess.item);
    p.AddMeshParameter("Mesh", "M", "Closed reference mesh", GH_ParamAccess.item);
    p.AddGenericParameter("Motion", "V", "Translation, Rotation or Oscillation", GH_ParamAccess.item);
    p.AddPointParameter("Pivot", "P", "Rotation pivot in model coordinates", GH_ParamAccess.item);
    p.AddTextParameter("Body ID", "ID", "Unique stable body name", GH_ParamAccess.item, "body");
}
