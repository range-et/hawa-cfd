protected override void RegisterOutputParams(GH_OutputParamManager p) {
    p.AddNumberParameter("Fitness", "F", "Completed mean X-force coefficient using reference volume^(2/3); not an area-based Cd", GH_ParamAccess.item);
    p.AddGenericParameter("Solution", "S", "Completed candidate", GH_ParamAccess.item);
    p.AddNumberParameter("Resistance", "Fx", "Mean X force in N", GH_ParamAccess.item);
    p.AddTextParameter("Report", "R", "Progress or final diagnostics", GH_ParamAccess.item);
    p.AddTextParameter("Candidate", "ID", "Completed unique job ID", GH_ParamAccess.item);
}
