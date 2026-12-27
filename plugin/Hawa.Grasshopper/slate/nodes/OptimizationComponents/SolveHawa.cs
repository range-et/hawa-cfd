protected override void SolveHawa(IGH_DataAccess da) {
    bool enable=false,pause=false,cancel=false;
    da.GetData(5,ref enable);da.GetData(6,ref pause);da.GetData(7,ref cancel);
    if(first){first=false;requireDisable=enable;}
    if(!enable){requireDisable=false;wasCancelled=false;Close();Message="disabled";return;}
    if(requireDisable){Message="enable again";return;}
    if(cancel){wasCancelled=true;Close();}
    if(wasCancelled){Message="cancelled";da.SetData(3,"Disable and enable to restart.");return;}
    var doc=OnPingDocument();
    if(doc!=null && doc.Objects.Any(o=>o.GetType().Name=="GalapagosObject" && o.GetType().GetProperty("Output")?.GetValue(o) is Guid target && target==Params.Output[0].InstanceGuid))throw new InvalidOperationException("Use Hawa Search for background evaluation. The legacy Galapagos fitness connection cannot wait for an asynchronous result.");
    var spec=ReadObject(da,0);string device="auto";int steps=200,window=20;double volume=6;
    da.GetData(1,ref device);da.GetData(2,ref steps);da.GetData(3,ref window);da.GetData(4,ref volume);
    var request=new JsonObject{["op"]="evaluate_submit",["case"]=spec.DeepClone(),["device"]=device,["steps"]=steps,["window"]=window,["reference_volume"]=volume};
    string key=request.ToJsonString();
    if(key!=signature || job==null){Close();var submitted=EmbeddedRuntime.Call(request);job=submitted["job"]!.GetValue<string>();signature=key;}
    EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_control",["job"]=job,["action"]=pause?"pause":"resume"});
    var status=EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_poll",["job"]=job});
    string state=status["state"]!.GetValue<string>();Message=state;
    da.SetData(3,$"{state}: {status["steps"]} / {status["target"]} iterations\n{status["error"]}");
    if(state=="failed"){AddRuntimeMessage(GH_RuntimeMessageLevel.Error,status["error"]!.GetValue<string>());return;}
    if(state=="completed") {
        var result=status["result"]!;var runtime=result["status"]!;
        da.SetData(0,result["fitness"]!.GetValue<double>());
        da.SetData(1,new HawaGoo(new JsonObject{["kind"]="Solution",["session"]=runtime["session"]!.DeepClone(),["case"]=spec.DeepClone(),["candidate"]=job}));
        da.SetData(2,result["force_newtons"]![0]!.GetValue<double>());da.SetData(4,job);
        da.SetData(3,$"{runtime["backend"]!["selected"]} / completed\nIterations: {steps}\nFitness: {result["fitness"]}\nForce: {result["force_newtons"]} N\nSingle phase submerged body. No waves.");
    } else if(state!="cancelled") {
        string expected=job;
        HawaPollScheduler.Request(this,()=>job==expected);
    }
}
