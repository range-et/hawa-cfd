protected override void SolveHawa(IGH_DataAccess da){
    var frame=FieldTools.Frames(da,0);Rectangle3d rect=default;int n=30;string field="speed";da.GetData(1,ref rect);da.GetData(2,ref n);da.GetData(3,ref field);var colors=ReadObject(da,4);var levels=new List<double>();da.GetDataList(5,levels);
    if(n<2||n>100)throw new ArgumentException("Resolution 2..100");
    var world=FieldTools.World(frame);var points=new JsonArray();
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)points.Add(Coordinates.Grid(world,rect.PointAt(i/(double)(n-1),j/(double)(n-1))));
    var req=FieldTools.Request(frame,"plane",field);req["points"]=points;req["shape"]=new JsonArray(n,n);req["levels"]=Numbers(levels);
    var data=View(req);if(data==null)return;
    double lo=colors["min"]!.GetValue<double>(),hi=colors["max"]!.GetValue<double>();string palette=colors["palette"]!.GetValue<string>();
    var mesh=new Mesh();
    foreach(var point in data["mesh_vertices"]!.AsArray())mesh.Vertices.Add(Coordinates.World(world,point!));
    foreach(var value in data["mesh_values"]!.AsArray())mesh.VertexColors.Add(FieldTools.ColorAt((value!.GetValue<double>()-lo)/(hi-lo),palette));
    foreach(var face in data["mesh_faces"]!.AsArray())mesh.Faces.AddFace(face![0]!.GetValue<int>(),face[1]!.GetValue<int>(),face[2]!.GetValue<int>());
    // Solid, invalid and no-data pieces are black, as on Slice, on their own
    // vertex copies so no fluid colour bleeds across a class boundary.
    var black=new Dictionary<int,int>();
    foreach(var key in new[]{"solid_faces","invalid_faces","no_data_faces"})foreach(var face in data[key]!.AsArray()){
        var corners=new int[3];
        for(int k=0;k<3;k++){int v=face![k]!.GetValue<int>();if(!black.TryGetValue(v,out int copy)){copy=mesh.Vertices.Add(mesh.Vertices[v]);mesh.VertexColors.Add(Color.Black);black[v]=copy;}corners[k]=copy;}
        mesh.Faces.AddFace(corners[0],corners[1],corners[2]);
    }
    Message=$"domains: {data["collection"]!["domains"]}";mesh.Normals.ComputeNormals();da.SetData(0,mesh);
    da.SetDataList(2,data["values"]!.AsArray().Select(x=>
        x!.GetValue<double>()
    ));
    da.SetDataList(1,data["lines"]!.AsArray().Select(l=>
        new Line(Coordinates.World(world,l![0]!),Coordinates.World(world,l[1]!))
    ));
}
