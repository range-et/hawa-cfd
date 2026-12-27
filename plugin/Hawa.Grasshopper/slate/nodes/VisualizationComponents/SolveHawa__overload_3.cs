protected override void SolveHawa(IGH_DataAccess da){
    var s=ReadObject(da,0);bool mean=false;da.GetData(1,ref mean);
    string identity=s["session"]!.GetValue<string>()+":"+mean;
    var last=identity==previousKey?previous:null;
    var frame=View(new JsonObject{["op"]="field",["action"]="capture",["session"]=s["session"]!.DeepClone(),["mean"]=mean,["revision"]=s["revision"]?.DeepClone()},true);
    previous=frame??last;previousKey=identity;
    if(previous==null)return;
    var output=previous.DeepClone().AsObject();output["kind"]="Frame";
    da.SetData(0,new HawaGoo(output));da.SetData(1,output["time"]!.GetValue<double>());
}
