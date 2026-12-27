protected override void SolveHawa(IGH_DataAccess da) {
    AddRuntimeMessage(GH_RuntimeMessageLevel.Warning, "Legacy example geometry. Use the ordinary GH construction in example 10; this archive reader is not in the Hawa tool catalogue.");
    double length=8, volume=6, bow=.8, stern=.8, ratio=2; var origin=new Point3d(8,6,5);
    da.GetData(0,ref length); da.GetData(1,ref volume); da.GetData(2,ref bow); da.GetData(3,ref stern); da.GetData(4,ref ratio); da.GetData(5,ref origin);
    if(new[]{length,volume,bow,stern,ratio}.Any(v=>!double.IsFinite(v)||v<=0)|| !origin.IsValid || bow<.4 || bow>1.6 || stern<.4 || stern>1.6 || ratio<1 || ratio>3) throw new ArgumentException("Positive length/volume; bow/stern 0.4–1.6; beam/draft 1–3");
    const int stations=40, ring=25;
    var mesh=new Mesh();
    // Each ring runs across the underwater half ellipse. Its closing edge is the deck.
    for(int i=1;i<stations;i++) {
        double t=(double)i/stations;
        double fullness=Math.Pow(Math.Sin(Math.PI*t),t<.5?bow:stern);
        for(int j=0;j<ring;j++) {double angle=Math.PI*j/(ring-1);mesh.Vertices.Add(length*(t-.5),ratio*.5*fullness*Math.Cos(angle),-fullness*Math.Sin(angle));}
    }
    for(int i=0;i<stations-2;i++) for(int j=0;j<ring;j++) {int a=i*ring+j,b=i*ring+(j+1)%ring;mesh.Faces.AddFace(a,b,b+ring,a+ring);}
    int nose=mesh.Vertices.Add(-length*.5,0,0), tail=mesh.Vertices.Add(length*.5,0,0);
    for(int j=0;j<ring;j++){mesh.Faces.AddFace(nose,(j+1)%ring,j);int a=(stations-2)*ring+j,b=(stations-2)*ring+(j+1)%ring;mesh.Faces.AddFace(tail,a,b);}
    mesh.UnifyNormals(); if(mesh.SolidOrientation()<0)mesh.Flip(true,true,true);
    double raw=Math.Abs(VolumeMassProperties.Compute(mesh)?.Volume??0);if(raw<=0)throw new Exception("Hull volume failed");
    double scale=Math.Sqrt(volume/raw); mesh.Transform(Transform.Scale(Plane.WorldXY,1,scale,scale));mesh.Transform(Transform.Translation((Vector3d)origin));mesh.Normals.ComputeNormals();mesh.Compact();
    if(!mesh.IsValid||!mesh.IsClosed)throw new Exception("Hull must be a valid closed mesh");
    var sections=new List<Curve>();for(int i=3;i<stations-1;i+=4){var points=Enumerable.Range(0,ring).Select(j=>(Point3d)mesh.Vertices[(i-1)*ring+j]).ToList();points.Add(points[0]);sections.Add(new PolylineCurve(points));}
    double actual=Math.Abs(VolumeMassProperties.Compute(mesh)!.Volume); var bounds=mesh.GetBoundingBox(true);
    da.SetData(0,mesh);da.SetDataList(1,sections);da.SetData(2,actual);da.SetData(3,$"Length: {length:g4} m\nBeam: {bounds.Max.Y-bounds.Min.Y:g4} m\nDraft: {bounds.Max.Z-bounds.Min.Z:g4} m\nVolume: {actual:g6} m³\nSingle phase: fully submerged hull. No waves or buoyancy.");
}
