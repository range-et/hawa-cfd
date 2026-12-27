protected override void SolveHawa(IGH_DataAccess da)
{
    var s = ReadObject(da, 0); var points = new List<Point3d>(); bool mean = false; da.GetDataList(1, points); da.GetData(2, ref mean);
    var r = Request("sample", s["session"]!.GetValue<string>()); r["points"] = new JsonArray(points.Select(p =>
        (JsonNode)Coordinates.Grid(s, p)
    ).ToArray()); r["mean"] = mean;
    r["revision"]=s["revision"]?.DeepClone();var data=View(r);if(data==null)return;var values = data["values"]!.AsArray(); var u = new List<Vector3d>(); var pressure = new List<double>(); var valid = new List<bool>();
    foreach (var value in values) { valid.Add(value != null); if (value == null) { u.Add(Vector3d.Unset); pressure.Add(double.NaN); } else { u.Add(Coordinates.Velocity(s, value["velocity"]!)); pressure.Add(value["pressure"]!.GetValue<double>()); } }
    da.SetDataList(0, u); da.SetDataList(1, pressure); da.SetDataList(2, valid);
}
