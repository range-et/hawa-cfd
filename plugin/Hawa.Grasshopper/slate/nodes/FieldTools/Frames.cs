internal static JsonObject Frames(IGH_DataAccess da,int index){
    var inputs=new List<IGH_Goo>();da.GetDataList(index,inputs);
    var frames=new List<JsonObject>();
    foreach(var input in inputs.Where(v=>
        v!=null
    )){
        var h=Unwrap(input);
        if(h==null)throw new ArgumentException("Connect Field Snapshot or Playback frames");
        var f=h.Data;if(f["frame"]==null||f["case"]==null)throw new ArgumentException("Connect immutable field frames");frames.Add(f);
    }
    if(frames.Count<1||frames.Count>16)throw new ArgumentException("Use 1..16 field frames");
    var result=frames[0].DeepClone().AsObject();
    if(frames.Count>1)result["frames"]=new JsonArray(frames.Select(f=>
        f["frame"]!.DeepClone()
    ).ToArray());
    return result;
}
