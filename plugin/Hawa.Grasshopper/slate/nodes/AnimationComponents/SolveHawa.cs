protected override void SolveHawa(IGH_DataAccess da){
    bool run=false,pause=false;da.GetData(5,ref run);da.GetData(6,ref pause);if(first){first=false;requireOff=run;}
    if(!run){requireOff=false;offReason=null;InputsMissing();Message="stopped";return;}
    // A document switch cancelled the recording; say why it is idle (#74).
    if(requireOff){Message=offReason??"enable again";if(offReason!=null)AddRuntimeMessage(GH_RuntimeMessageLevel.Remark,Hawa.Shared.LifecycleText.DocumentInactiveReason+" Set Run false, then true, to record again.");return;}
    if(!Params.Input[0].VolatileData.AllData(true).Any(v=>
        v!=null
    )){InputsMissing();Message="waiting for case";return;}
    var spec=ReadObject(da,0);string path="",device="auto";int steps=200,interval=10;da.GetData(1,ref path);da.GetData(2,ref steps);da.GetData(3,ref interval);da.GetData(4,ref device);if(!System.IO.Path.IsPathRooted(path))throw new ArgumentException("Choose an absolute path for a new recording directory");
    var req=new JsonObject{["op"]="evaluate_submit",["kind"]="record",["case"]=spec.DeepClone(),["directory"]=path,["device"]=device,["steps"]=steps,["interval"]=interval};string signature=req.ToJsonString();
    // A changed input starts a new recording; name what changed instead of restarting silently.
    if(job==null||key!=signature){var why=job!=null?Hawa.Shared.LifecycleText.Restart(JsonNode.Parse(key!)!.AsObject(),req):null;InputsMissing();restart=why;job=EmbeddedRuntime.Call(req)["job"]!.GetValue<string>();key=signature;}
    EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_control",["job"]=job,["action"]=pause?"pause":"resume"});var status=EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_poll",["job"]=job});string state=status["state"]!.GetValue<string>();
    Message=restart==null?state:$"{state} ({restart})";da.SetData(1,$"{Message}: {status["steps"]}/{status["target"]}");
    if(restart!=null)AddRuntimeMessage(GH_RuntimeMessageLevel.Remark,"A changed input started a new recording; the previous one stays in its own directory.");
    if(state=="failed")throw new Exception(status["error"]!.GetValue<string>());
    if(state=="completed"){var r=status["result"]!;da.SetData(0,r["manifest"]!.GetValue<string>());da.SetData(2,new HawaGoo(new JsonObject{["kind"]="Solution",["session"]=r["status"]!["session"]!.DeepClone(),["case"]=spec.DeepClone()}));}
    else{string expected=job;HawaPollScheduler.Request(this,()=>
        job==expected
    );}
}
