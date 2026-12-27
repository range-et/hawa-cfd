protected override void SolveHawa(IGH_DataAccess da){
    var spec=ReadObject(da,0);var regions=new List<Rectangle3d>();var lengths=new List<double>();da.GetDataList(1,regions);da.GetDataList(2,lengths);
    if(lengths.Count!=1&&lengths.Count!=regions.Count)throw new ArgumentException("Use one roughness or one value per region");
    var world=new JsonObject{["case"]=spec.DeepClone()};var rows=new JsonArray();
    for(int i=0;i<regions.Count;i++){
        if(!regions[i].IsValid)throw new ArgumentException("Valid ground rectangles required");
        var points=Enumerable.Range(0,4).Select(k=>Coordinates.Grid(world,regions[i].Corner(k))).ToArray();
        var zs=points.Select(p=>p[2]!.GetValue<double>()).ToArray();if(zs.Max()-zs.Min()>1e-7)throw new ArgumentException("Roughness regions must be parallel to the ground plane");
        rows.Add(new JsonObject{["polygon"]=new JsonArray(points.Select(p=>(JsonNode)new JsonArray(p[0]!.DeepClone(),p[1]!.DeepClone())).ToArray()),["length_m"]=lengths.Count==1?lengths[0]:lengths[i]});
    }
    var result=View(new JsonObject{["op"]="wall_roughness",["case"]=spec,["regions"]=rows});if(result==null)return;da.SetData(0,new HawaGoo(result["case"]!.AsObject()));da.SetData(1,result["report"]!.ToJsonString());
}
