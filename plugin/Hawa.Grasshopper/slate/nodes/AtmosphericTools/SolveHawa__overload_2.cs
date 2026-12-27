protected override void SolveHawa(IGH_DataAccess da){
    string manifest="";double start=0,end=-1;da.GetData(0,ref manifest);var frame=ReadObject(da,1);var world=FieldTools.World(frame);var probes=new List<Point3d>();da.GetDataList(2,probes);da.GetData(3,ref start);da.GetData(4,ref end);
    var r=View(new JsonObject{["op"]="statistics",["manifest"]=LocalPath(manifest),["points"]=new JsonArray(probes.Select(p=>(JsonNode)Coordinates.Grid(world,p)).ToArray()),["start_time"]=start,["end_time"]=end<0?null:JsonValue.Create(end)});if(r==null)return;
    if(r["case"]!.ToJsonString()!=frame["case"]!.ToJsonString())throw new ArgumentException("Playback frame and statistics recording belong to different cases");
    da.SetDataList(0,r["mean_velocity"]!.AsArray().Select(v=>Coordinates.Velocity(world,v!)));da.SetDataList(1,r["mean_pressure"]!.AsArray().Select(v=>v!.GetValue<double>()));da.SetDataList(2,r["resolved_tke"]!.AsArray().Select(v=>v!.GetValue<double>()));
    var summary=(JsonObject)r.DeepClone();foreach(var key in new[]{"case","source","velocity_psd","frequency_hz"})summary.Remove(key);da.SetData(3,summary.ToJsonString());da.SetData(4,new HawaGoo(r));
    Message=r["status"]!.GetValue<string>();foreach(var warning in r["warnings"]!.AsArray())AddRuntimeMessage(GH_RuntimeMessageLevel.Warning,warning!.GetValue<string>());
}
