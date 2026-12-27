protected override void RegisterInputParams(GH_InputParamManager p){
    p.AddTextParameter("Parent recording","M","Completed recording manifest with quality diagnostics; waits while upstream recording runs",GH_ParamAccess.item);p[0].Optional=true;
    p.AddGenericParameter("Child case","C","Stationary uniform child; Neutral Flow enables multi-face v2",GH_ParamAccess.item);p[1].Optional=true;
    p.AddTextParameter("New boundary file","P","Absolute path for a new .npz file; existing files are preserved",GH_ParamAccess.item);
    p.AddBooleanParameter("Capture","R","Enable to capture when upstream data is ready; false cancels. Saved true opens idle.",GH_ParamAccess.item,false);
    p.AddNumberParameter("Start time","T0","First parent time in seconds; v2 only. Frames before this time are excluded.",GH_ParamAccess.item,0d);
    p.AddNumberParameter("End time","T1","Last parent time in seconds; negative selects the recording end. v2 only.",GH_ParamAccess.item,-1d);
}
