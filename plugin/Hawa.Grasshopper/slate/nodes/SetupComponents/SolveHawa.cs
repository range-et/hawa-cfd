protected override void SolveHawa(IGH_DataAccess da)
{
    Box box = default; double dx = 1;
    if (!da.GetData(0, ref box) || !da.GetData(1, ref dx)) return;
    if (!box.IsValid || !double.IsFinite(dx) || dx <= 0) throw new ArgumentException("Provide a valid box and positive cell size");
    string units = "model"; da.GetData(2, ref units);
    double? scale = units.ToLowerInvariant() switch { "model" => null, "meters" => 1d, "millimeters" => .001d, _ => throw new ArgumentException("Length units: model, meters or millimeters") };
    var data = MakeDomain(box, dx, scale);
    var shape = data["shape"]!.AsArray().Select(v => v!.GetValue<int>()).ToArray();
    var cells = (long)shape[0] * shape[1] * shape[2];
    da.SetData(0, new HawaGoo(data));
    da.SetData(1, new Box(box.Plane, new Interval(box.X.T0, box.X.T0 + (shape[0] - 1) * dx), new Interval(box.Y.T0, box.Y.T0 + (shape[1] - 1) * dx), new Interval(box.Z.T0, box.Z.T0 + (shape[2] - 1) * dx)));
    da.SetData(2, $"{shape[0]} × {shape[1]} × {shape[2]} = {cells:N0} cells");
}
