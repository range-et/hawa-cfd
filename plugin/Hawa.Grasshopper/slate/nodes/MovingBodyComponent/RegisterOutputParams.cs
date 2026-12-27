protected override void RegisterOutputParams(GH_OutputParamManager p)
{
    p.AddGenericParameter("Body", "B", "Prepared body assigned to this domain", GH_ParamAccess.item);
    p.AddTextParameter("Report", "R", "Geometry preparation status", GH_ParamAccess.item);
}
