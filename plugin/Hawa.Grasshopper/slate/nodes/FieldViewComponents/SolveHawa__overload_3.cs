protected override void SolveHawa(IGH_DataAccess da){
    var f=FieldTools.Frames(da,0);Mesh input=null!;string field="pressure";double offset=1;da.GetData(1,ref input);da.GetData(2,ref field);da.GetData(3,ref offset);var colors=ReadObject(da,4);
    if(!double.IsFinite(offset)||offset<0)throw new ArgumentException("Offset must be nonnegative");
    var mesh=input.DuplicateMesh();mesh.Normals.ComputeNormals();var world=FieldTools.World(f);var points=new JsonArray();
    for(int i=0;i<mesh.Vertices.Count;i++)points.Add(Coordinates.Grid(world,(Point3d)mesh.Vertices[i]+offset*(Vector3d)mesh.Normals[i]));
    var req=FieldTools.Request(f,"sample",field);req["points"]=points;var r=View(req);if(r==null){mesh.Dispose();return;}
    var valid=r["valid"]!.AsArray().Select(x=>
        x!.GetValue<bool>()
    ).ToArray();
    var values=r["values"]!.AsArray().Select(x=>
        x!.GetValue<double>()
    ).ToArray();
    double lo=colors["min"]!.GetValue<double>(),hi=colors["max"]!.GetValue<double>();string palette=colors["palette"]!.GetValue<string>();
    mesh.VertexColors.Clear();
    for(int i=0;i<values.Length;i++)mesh.VertexColors.Add(valid[i]?FieldTools.ColorAt((values[i]-lo)/(hi-lo),palette):Color.Black);
    // Keep every face. A face with an invalid corner is black on its own vertex
    // copies; an invalid vertex is only ever used by such faces.
    var black=new Dictionary<int,int>();int marked=0;
    // A copied vertex extends every per-vertex array (#100): texture coordinates are copied;
    // surface parameters and curvatures cannot be, so they are cleared before the first copy.
    int Black(int v){if(!valid[v])return v;if(!black.TryGetValue(v,out int copy)){if(black.Count==0)mesh.ClearSurfaceData();copy=mesh.Vertices.Add(mesh.Vertices[v]);mesh.VertexColors.Add(Color.Black);if(mesh.TextureCoordinates.Count>0)mesh.TextureCoordinates.Add(mesh.TextureCoordinates[v]);black[v]=copy;}return copy;}
    for(int i=0;i<mesh.Faces.Count;i++){
        var a=mesh.Faces[i];
        if(valid[a.A]&&valid[a.B]&&valid[a.C]&&(!a.IsQuad||valid[a.D]))continue;
        marked++;
        if(a.IsQuad)mesh.Faces.SetFace(i,Black(a.A),Black(a.B),Black(a.C),Black(a.D));
        else mesh.Faces.SetFace(i,Black(a.A),Black(a.B),Black(a.C));
    }
    mesh.Normals.ComputeNormals();da.SetData(0,mesh);da.SetDataList(1,valid);da.SetDataList(2,values);
    Message=marked==0?"offset sample":$"offset sample; {marked} of {mesh.Faces.Count} faces not simulated";
}
