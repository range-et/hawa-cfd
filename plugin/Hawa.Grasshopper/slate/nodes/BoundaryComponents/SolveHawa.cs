protected override void SolveHawa(IGH_DataAccess da){
    bool run=false;da.GetData(3,ref run);if(first){first=false;requireOff=run;}if(!run){requireOff=false;InputsMissing();Message="idle";return;}if(requireOff){Message="enable again";return;}
    if(new[]{0,1}.Any(i=>!Params.Input[i].VolatileData.AllData(true).Any(v=>v!=null))){InputsMissing();Message="waiting for upstream data";return;}
    string manifest="",path="";double start=0,end=-1;da.GetData(0,ref manifest);da.GetData(2,ref path);da.GetData(4,ref start);da.GetData(5,ref end);
    var r=View(new JsonObject{["op"]="boundary",["action"]="capture",["manifest"]=LocalPath(manifest),["case"]=ReadObject(da,1),["path"]=LocalPath(path),["start_time"]=start,["end_time"]=end<0?null:JsonValue.Create(end)});
    if(r==null)return;da.SetData(0,new HawaGoo(r["case"]!.AsObject()));da.SetData(1,path);da.SetData(2,r["report"]!.ToJsonString());
}
