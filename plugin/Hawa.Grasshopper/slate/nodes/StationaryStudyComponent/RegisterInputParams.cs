protected override void RegisterInputParams(GH_InputParamManager p)
{
    p.AddGenericParameter("Case", "C", "Empty-solid, world-axis uniform physical BGK case", GH_ParamAccess.item);
    p.AddMeshParameter("Mesh", "M", "Closed reference body mesh in model coordinates", GH_ParamAccess.item);
    p.AddNumberParameter("Angles", "A", "Degrees about world +Y; ordered outer loop", GH_ParamAccess.list);
    p.AddNumberParameter("Speeds", "U", "Positive inlet speeds in m/s; ordered inner loop", GH_ParamAccess.list);
    p.AddNumberParameter("Reference area", "S", "Fixed physical reference area in m²", GH_ParamAccess.item);
    p.AddNumberParameter("Reference chord", "c", "Physical reference chord in m", GH_ParamAccess.item);
    p.AddPointParameter("Pivot", "P", "Rotation and moment origin in model coordinates", GH_ParamAccess.item);
    p.AddPointParameter("Probes", "Q", "Optional fixed-world pressure probes in model coordinates", GH_ParamAccess.list); p[7].Optional = true;
    p.AddIntegerParameter("Settling steps", "Ns", "Discard before the averaging window", GH_ParamAccess.item, 3000);
    p.AddIntegerParameter("Sample steps", "Nm", "At least four samples per candidate", GH_ParamAccess.item, 201);
    p.AddNumberParameter("Stationarity tolerance", "T", "Absolute coefficient drift criterion", GH_ParamAccess.item, .05);
    p.AddIntegerParameter("Selected case", "I", "Zero-based completed result to view; does not restart", GH_ParamAccess.item, 0);
    p.AddBooleanParameter("Run", "R", "False cancels; saved true opens idle; off/on after input edits", GH_ParamAccess.item, false);
    p.AddBooleanParameter("Pause", "P", "Cooperatively pause at a step boundary", GH_ParamAccess.item, false);
    p.AddBooleanParameter("Cancel", "X", "Cancel and clear this study; set Run off/on to restart", GH_ParamAccess.item, false);
}
