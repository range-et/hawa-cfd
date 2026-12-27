protected override void RegisterInputParams(GH_InputParamManager p) {
    p.AddGenericParameter("Case", "C", "Stationary single-fluid body case; flow follows domain X", GH_ParamAccess.item);
    p.AddTextParameter("Device", "D", "auto, cpu, mps or cuda:0", GH_ParamAccess.item, "auto");
    p.AddIntegerParameter("Iterations", "N", "Duration per candidate", GH_ParamAccess.item, 200);
    p.AddIntegerParameter("Average window", "W", "Final force averaging window", GH_ParamAccess.item, 20);
    p.AddNumberParameter("Reference volume", "V", "Fixed reference volume in m³", GH_ParamAccess.item, 6);
    p.AddBooleanParameter("Enable", "E", "False cancels and clears the current job", GH_ParamAccess.item, false);
    p.AddBooleanParameter("Pause", "P", "Pause at the next batch boundary", GH_ParamAccess.item, false);
    p.AddBooleanParameter("Cancel", "X", "Cancel. Disable and enable to restart", GH_ParamAccess.item, false);
}
