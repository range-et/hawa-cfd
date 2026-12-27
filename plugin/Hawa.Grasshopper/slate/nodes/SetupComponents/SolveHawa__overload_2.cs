protected override void SolveHawa(IGH_DataAccess da)
{
    var meshes = new List<Mesh>(); Vector3d wind = Vector3d.XAxis; double dx = 1, clearance = 3;
    da.GetDataList(0, meshes); da.GetData(1, ref wind); da.GetData(2, ref dx); da.GetData(3, ref clearance); bool ground=true; da.GetData(4,ref ground);
    if (meshes.Count == 0 || !wind.IsValid || wind.Length < 1e-12 || !double.IsFinite(clearance) || clearance <= 0) throw new ArgumentException("Provide meshes, nonzero wind and positive clearance");
    var speed = wind.Length; var x = wind; x.Unitize();
    var up = Math.Abs(x.Z) > .99 ? Vector3d.YAxis : Vector3d.ZAxis;
    var y = Vector3d.CrossProduct(up, x); y.Unitize(); var frame = new Plane(Point3d.Origin, x, y);
    var local = meshes.SelectMany(m => m.Vertices.Select(v => new Point3d((Vector3d)(Point3d)v * frame.XAxis, (Vector3d)(Point3d)v * frame.YAxis, (Vector3d)(Point3d)v * frame.ZAxis))).ToArray();
    var b = new BoundingBox(local); var h = Math.Max(dx, b.Max.Z - b.Min.Z); var pad = clearance * h;
    var box = new Box(frame, new Interval(b.Min.X - pad, b.Max.X + 2 * pad), new Interval(b.Min.Y - pad, b.Max.Y + pad), new Interval(b.Min.Z-(ground?0:pad), b.Max.Z + pad));
    var domain=DomainComponent.MakeDomain(box,dx);var n=domain["shape"]!.AsArray().Select(v=>v!.GetValue<int>()).ToArray();
    da.SetData(0,new HawaGoo(domain));da.SetData(1,new Box(frame,new Interval(box.X.T0,box.X.T0+(n[0]-1)*dx),new Interval(box.Y.T0,box.Y.T0+(n[1]-1)*dx),new Interval(box.Z.T0,box.Z.T0+(n[2]-1)*dx)));da.SetData(2,speed);
}
