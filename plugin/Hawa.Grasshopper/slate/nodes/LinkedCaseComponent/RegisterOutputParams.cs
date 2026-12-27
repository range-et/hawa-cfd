protected override void RegisterOutputParams(GH_OutputParamManager p)
{
    p.AddGenericParameter("Solution", "S", "Live shared session, not an optimization fitness result", GH_ParamAccess.item);
    p.AddMeshParameter("Field preview", "M", "Current case field; withheld while outdated", GH_ParamAccess.item);
    p.AddTextParameter("Status", "R", "Case version, result provenance and failures", GH_ParamAccess.item);
    p.AddTextParameter("Case ID", "ID", "Persistent native case ID", GH_ParamAccess.item);
}
