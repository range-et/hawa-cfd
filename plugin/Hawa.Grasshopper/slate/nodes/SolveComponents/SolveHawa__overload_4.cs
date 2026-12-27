protected override void SolveHawa(IGH_DataAccess da) {
    bool execute=false; da.GetData(3,ref execute);
    if(first){previous=execute;first=false;}
    var source=ReadObject(da,0); string path="",op="save";
    da.GetData(1,ref path); da.GetData(2,ref op);
    if(!new[]{"save","load","export","export csv","export probes csv","export loads csv"}.Contains(op))
        throw new ArgumentException("Use save, load, export, export csv, export probes csv or export loads csv");
    var request=Request(op.StartsWith("export ")?"export":op,source["session"]!.GetValue<string>());
    request["path"]=LocalPath(path);
    var points=new List<Rhino.Geometry.Point3d>();
    if(op.StartsWith("export "))request["format"]="csv";
    if(op=="export loads csv")request["table"]="loads";
    if(op=="export probes csv"){
        da.GetDataList(4,points);
        if(points.Count>10000 || points.Any(p=>
            !p.IsValid
        ))throw new ArgumentException("Probe export requires 1..10000 finite model points");
        request["table"]="probes";
        request["points"]=new JsonArray(points.Select(p=>
            (JsonNode)Coordinates.Grid(source,p)
        ).ToArray());
    }
    // Live progress changes revision/label; it must not replace an in-flight
    // frozen capture. Session/case/generation changes still invalidate it.
    var identitySource=source.DeepClone().AsObject();identitySource.Remove("revision");identitySource.Remove("label");
    string identity=new JsonObject{["source"]=identitySource,["request"]=request.DeepClone()}.ToJsonString();
    if(inputIdentity!=null && inputIdentity!=identity){bool wasHigh=previous;InputsMissing();previous=wasHigh;}
    inputIdentity=identity;
    if(!execute){
        base.InputsMissing();operation=null;previous=false;
        Message=completedReport==null?"idle":"completed";
    }else if(!previous){
        if(op=="export probes csv" && points.Count==0)throw new ArgumentException("Probe export requires 1..10000 finite model points");
        operation=request;operation["request_id"]=Guid.NewGuid().ToString();completedReport=null;previous=true;
    }
    if(operation!=null){
        querying=true;
        try{var result=View(operation);if(result!=null)completedReport=result.ToJsonString();}
        finally{querying=false;}
    }
    else if(execute && completedReport==null)Message="enable again";
    if(completedReport!=null)da.SetData(0,completedReport);
}
