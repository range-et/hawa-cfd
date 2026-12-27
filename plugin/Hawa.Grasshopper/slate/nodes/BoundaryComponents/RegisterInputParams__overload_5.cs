protected override void RegisterInputParams(GH_InputParamManager p){
    p.AddGenericParameter("Case","C","Domain and physical properties from Case. External mode accepts closed geometry from Geometry, including a one-cell halo.",GH_ParamAccess.item);
    p.AddNumberParameter("Reference height","H","Metres above the rough wall, inside the channel",GH_ParamAccess.item,6d);
    p.AddNumberParameter("Roughness length","z0","Aerodynamic roughness in metres; less than half a cell",GH_ParamAccess.item,.01);
    p.AddNumberParameter("Smagorinsky constant","Cs","0 to 0.3",GH_ParamAccess.item,.17);
    p.AddNumberParameter("Perturbation fraction","P","Deterministic initial disturbance, 0 to 0.1; not a validated turbulence inlet",GH_ParamAccess.item,.02);
    p.AddBooleanParameter("Experimental","E","Enable the unvalidated research model explicitly",GH_ParamAccess.item,false);
    p.AddIntegerParameter("Wall sample index","S","0: first fluid plane; higher planes require clear fluid sampling",GH_ParamAccess.item,0);
    p.AddNumberParameter("Wall filter time","T","Reference-velocity exponential filter in seconds; zero disables",GH_ParamAccess.item,0d);
    p.AddGenericParameter("External patches","B","Optional six Boundary Patch objects. Absent means periodic precursor; present enables external mode.",GH_ParamAccess.list);p[8].Optional=true;
}
