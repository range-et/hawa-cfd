protected override void RegisterInputParams(GH_InputParamManager p){
    p.AddNumberParameter("Genes","G","Connect number sliders directly",GH_ParamAccess.list);p[0].Optional=true;
    p.AddNumberParameter("Fitness","F","Completed fitness from Evaluate",GH_ParamAccess.item);p[1].Optional=true;
    p.AddTextParameter("Candidate","ID","Completed candidate ID from Evaluate",GH_ParamAccess.item);p[2].Optional=true;
    p.AddBooleanParameter("Run","R","True advances search after completed results",GH_ParamAccess.item,false);
    p.AddBooleanParameter("Pause","P","Pause candidate changes; connect the same toggle to Evaluate Pause",GH_ParamAccess.item,false);
    p.AddIntegerParameter("Budget","N","Maximum completed candidates",GH_ParamAccess.item,10);
    p.AddNumberParameter("Mutation","M","Fraction of slider range",GH_ParamAccess.item,.15);
    p.AddBooleanParameter("Restore best","B","Restore best genes while stopped",GH_ParamAccess.item,false);
}
