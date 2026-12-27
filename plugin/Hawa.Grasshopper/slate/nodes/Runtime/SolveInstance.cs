protected override void SolveInstance(IGH_DataAccess da)
{
    HawaPollScheduler.NoteSolved(this);
    // A status that outlives its job is stale: replace it when the inputs or the run go away (#74).
    if (Params.Input.Any(p =>
        !p.Optional && !p.VolatileData.AllData(true).Any(v =>
            v != null
        )
    ))
    {
        var before = Message;
        InputsMissing();
        if (!string.IsNullOrEmpty(before) && Message == before) Message = Hawa.Shared.LifecycleText.WaitingForInput;
        // Name the children that delivered nothing even when none did.
        if (ComposesFrames) FieldTools.ReportSources(this, Params.Input[0]);
        return;
    }
    try {
        if(this is HawaQueryComponent || this is SolveComponent || this is GeometryComponent || this is GeometryCheckComponent || this is EvaluateComponent || this is RecordComponent || this is RefinedSolveComponent || this is SearchComponent || this is MovingBodyComponent || this is MotionEvaluateComponent || this is StationaryStudyComponent){
            if(Params.Input.Any(p=>
                p.Access==GH_ParamAccess.item&&p.VolatileData.AllData(true).Count(v=>
                    v!=null
                )>1
            )){
                InputsMissing();throw new ArgumentException("Use one value per item input on a background component. Duplicate the component for separate cases.");
            }
        }
        if(ComposesFrames)FieldTools.ReportSources(this,Params.Input[0]);
        SolveHawa(da);
    }
    catch (Exception ex) { InputsMissing(); if(!string.IsNullOrEmpty(Message))Message=Hawa.Shared.LifecycleText.Failed; AddRuntimeMessage(GH_RuntimeMessageLevel.Error, ex.GetBaseException().Message); }
}
