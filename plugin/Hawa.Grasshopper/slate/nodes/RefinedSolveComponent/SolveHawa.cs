protected override void SolveHawa(IGH_DataAccess da){bool run=false,pause=false;da.GetData(4,ref run);da.GetData(5,ref pause);if(first){first=false;requireOff=run;}if(!run){requireOff=false;InputsMissing();Message="stopped";return;}if(requireOff){Message="enable again";return;}var coarse=ReadObject(da,0);var fine=ReadObject(da,1);int steps=200;string device="auto";da.GetData(2,ref steps);da.GetData(3,ref device);
    var req=new JsonObject{["op"]="evaluate_submit",["kind"]="refine",["case"]=coarse.DeepClone(),["fine_case"]=fine.DeepClone(),["steps"]=steps,["device"]=device};string signature=req.ToJsonString();
    string patchSummary;
    try { patchSummary = RefinementAdmission.Summarize(coarse,fine); }
    catch(ArgumentException e) { throw new ArgumentException(Identity()+": "+e.Message); }
    if(key!=signature){
        InputsMissing();
        if(!EmbeddedRuntime.IsReady)
            throw new InvalidOperationException("Initialize Hawa Runtime first: add the existing Runtime component (Hawa / 00 Setup), set Initialize true and wait for its report, then run refinement again.");
        key=signature;
        submission=Task.Run(()=>
            EmbeddedRuntime.Call(req)["job"]!.GetValue<string>()
        );
    }
    if(submission!=null){
        if(!submission.IsCompleted){Message="checking refinement";da.SetData(3,patchSummary);string expected=key!;HawaPollScheduler.Request(this,()=>
            key==expected
        );return;}
        var finished=submission;submission=null;
        if(finished.IsFaulted)throw new ArgumentException(Identity()+": "+finished.Exception!.GetBaseException().Message);
        job=finished.Result;
    }
    EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_control",["job"]=job,["action"]=pause?"pause":"resume"});var status=EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_poll",["job"]=job});string state=status["state"]!.GetValue<string>();Message=state;da.SetData(2,$"{state}: {status["steps"]}/{status["target"]}");if(state=="failed")throw new Exception(status["error"]!.GetValue<string>());
    if(state=="completed"){var r=status["result"]!;for(int i=0;i<2;i++){var f=r[i==0?"coarse_frame":"fine_frame"]!.DeepClone().AsObject();f["kind"]="Frame";da.SetData(i,new HawaGoo(f));}da.SetData(3,$"{patchSummary}\n{r["report"]}\nRelative composite mass change: {r["relative_mass_change"]}");}else{da.SetData(3,patchSummary);string expected=job!;HawaPollScheduler.Request(this,()=>
        job==expected
    );}}
