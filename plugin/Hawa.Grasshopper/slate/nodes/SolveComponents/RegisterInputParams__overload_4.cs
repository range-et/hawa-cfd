protected override void RegisterInputParams(GH_InputParamManager p) {
    p.AddGenericParameter("Solution", "S", "Hawa Solution", GH_ParamAccess.item);
    p.AddTextParameter("Path", "P", "Local .npz file, or .csv output for explicit CSV actions", GH_ParamAccess.item);
    p.AddTextParameter("Operation", "O", "save, load, export, export csv, export probes csv or export loads csv", GH_ParamAccess.item, "save");
    p.AddBooleanParameter("Execute", "E", "Rising edge executes; false cancels pending work. Re-arm after changing inputs.", GH_ParamAccess.item, false);
    p.AddPointParameter("Points", "P", "Optional model-coordinate probe locations; required only for export probes csv", GH_ParamAccess.list);
    p[4].Optional = true;
}
