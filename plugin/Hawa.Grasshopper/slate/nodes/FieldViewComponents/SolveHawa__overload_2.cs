protected override void SolveHawa(IGH_DataAccess da){
    var frame=FieldTools.Frames(da,0);var seeds=new List<Point3d>();da.GetDataList(1,seeds);var map=ReadObject(da,2);string field="speed";int steps=150;double radius=.03;bool backward=false;da.GetData(3,ref field);da.GetData(4,ref steps);da.GetData(5,ref radius);da.GetData(6,ref backward);
    if(!double.IsFinite(radius)||radius<0)throw new ArgumentException("Radius must be nonnegative");
    var world=FieldTools.World(frame);var req=FieldTools.Request(frame,"trace",field);req["seeds"]=new JsonArray(seeds.Select(p=>
        (JsonNode)Coordinates.Grid(world,p)
    ).ToArray());req["steps"]=steps;req["direction"]=backward?-1:1;
    var data=View(req);if(data==null)return;
    var curves=new List<Curve>();var mesh=new Mesh();double lo=map["min"]!.GetValue<double>(),hi=map["max"]!.GetValue<double>();string palette=map["palette"]!.GetValue<string>();
    // One entry per seed: a seed that is not in the flow or stalls at once has no line to draw.
    var paths=data["paths"]!.AsArray();
    for(int pathIndex=0;pathIndex<paths.Count;pathIndex++){
        var points=paths[pathIndex]!.AsArray().Select(p=>
            Coordinates.World(world,p!)
        ).ToArray();
        if(points.Length<2)continue;
        curves.Add(new PolylineCurve(points));
        if(radius==0)continue;
        int start=mesh.Vertices.Count;
        for(int i=0;i<points.Length;i++){
            var tangent=points[Math.Min(i+1,points.Length-1)]-points[Math.Max(0,i-1)];var plane=new Plane(points[i],tangent);
            var color=data["valid"]![pathIndex]![i]!.GetValue<bool>()?FieldTools.ColorAt((data["values"]![pathIndex]![i]!.GetValue<double>()-lo)/(hi-lo),palette):Color.Black;
            for(int j=0;j<6;j++){double a=j*Math.PI/3;mesh.Vertices.Add(plane.PointAt(radius*Math.Cos(a),radius*Math.Sin(a)));mesh.VertexColors.Add(color);}
            if(i>0)for(int j=0;j<6;j++){int a=start+(i-1)*6+j,b=start+(i-1)*6+(j+1)%6;mesh.Faces.AddFace(a,b,b+6,a+6);}
        }
    }
    mesh.Normals.ComputeNormals();da.SetDataList(0,curves);da.SetData(1,mesh);
}
