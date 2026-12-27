protected override void SolveHawa(IGH_DataAccess da) { var points = new List<Point3d>(); var u = new List<Vector3d>(); double scale = 1; string projection = "3d"; da.GetDataList(0, points); da.GetDataList(1, u); da.GetData(2, ref scale); da.GetData(3, ref projection); string proj = (projection ?? "3d").Trim().ToLowerInvariant(); if (proj is not ("3d" or "in-plane")) throw new ArgumentException("Projection must be 3d or in-plane"); if (points.Count != u.Count) throw new ArgumentException("Point and velocity counts differ"); da.SetDataList(0, points.Zip(u).Select(p => {
    if (!p.Second.IsValid) return null;
    var vec = proj == "in-plane" ? new Vector3d(p.Second.X, p.Second.Y, 0) : p.Second;
    return (object)new Line(p.First, p.First + vec * scale);
})); }
