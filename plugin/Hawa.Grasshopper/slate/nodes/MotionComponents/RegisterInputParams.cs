protected override void RegisterInputParams(GH_InputParamManager p){
    p.AddVectorParameter("Axis","A","Direction in model coordinates",GH_ParamAccess.item,Vector3d.ZAxis);
    p.AddNumberParameter(kind=="rotation"?"RPM":kind=="translation"?"Speed":"Amplitude","V",kind=="rotation"?"Revolutions per minute":kind=="translation"?"Metres per second":"Metres for translation; radians for rotation",GH_ParamAccess.item,kind=="rotation"?10:.1);
    p.AddNumberParameter("Ramp","R","Smooth startup duration in seconds",GH_ParamAccess.item,0);
    if(kind=="oscillation"){p.AddNumberParameter("Frequency","Hz","Cycles per second",GH_ParamAccess.item,.5);p.AddBooleanParameter("Angular","Rot","True pitches about the axis; false translates",GH_ParamAccess.item,false);p.AddNumberParameter("Phase","P","Radians",GH_ParamAccess.item,0);}
}
