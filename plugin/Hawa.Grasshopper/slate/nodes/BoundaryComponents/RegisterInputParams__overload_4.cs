protected override void RegisterInputParams(GH_InputParamManager p){
    p.AddTextParameter("Face","F","x-, x+, y-, y+, z-, z+",GH_ParamAccess.item,"x-");
    p.AddTextParameter("Condition","C","velocity, pressure, open, wall, slip, periodic",GH_ParamAccess.item,"velocity");
    p.AddVectorParameter("Velocity","U","Domain-axis m/s. Velocity peak; wall velocity; or exterior incoming velocity for open.",GH_ParamAccess.item,Rhino.Geometry.Vector3d.Zero);
    p.AddNumberParameter("Pressure","P","Gauge Pa, used only by pressure/open",GH_ParamAccess.item,0);
    p.AddTextParameter("Profile","V","uniform, parabolic, mapped (attached X- file), neutral (Neutral Flow only)",GH_ParamAccess.item,"uniform");
    p.AddIntegerParameter("Profile axis","A","Parabolic cross-channel axis: 0=X, 1=Y, 2=Z",GH_ParamAccess.item,1);
    p.AddTextParameter("Backflow mode","B","Open faces: velocity prescribes incoming U; pressure derives normal speed from the flow and prescribes only incoming tangential U. Pressure mode requires Neutral Flow. Mapped v2 uses parent data.",GH_ParamAccess.item,"velocity");
}
