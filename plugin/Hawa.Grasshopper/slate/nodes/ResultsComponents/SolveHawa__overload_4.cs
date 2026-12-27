protected override void SolveHawa(IGH_DataAccess da) { var s = ReadObject(da, 0); var seeds = new List<Point3d>(); int steps = 100; da.GetDataList(1, seeds); da.GetData(2, ref steps); var r = Request("streamlines", s["session"]!.GetValue<string>()); r["seeds"] = new JsonArray(seeds.Select(p =>
    (JsonNode)Coordinates.Grid(s, p)
).ToArray()); r["steps"] = steps; r["revision"]=s["revision"]?.DeepClone();var result=View(r);if(result==null)return;var paths=result["paths"]!.AsArray(); da.SetDataList(0, paths.Where(p =>
    p!.AsArray().Count >= 2
).Select(p =>
    new PolylineCurve(p!.AsArray().Select(v =>
        Coordinates.World(s, v!)
    ))
)); }
