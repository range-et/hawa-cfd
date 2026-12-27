private JsonObject Submission(IGH_DataAccess da, out double scale, out JsonArray points)
{
    var spec = ReadObject(da, 0); spec.Remove("kind"); spec.Remove("label");
    double dx = Number(spec["dx"]), spacing = spec["spacing"] == null ? dx : Number(spec["spacing"]);
    if (dx <= 0 || spacing <= 0 || !double.IsFinite(scale = dx / spacing) || scale <= 0)
        throw new ArgumentException("Case spacing and physical dx must be positive finite");
    var origin = spec["origin"] == null ? new double[3] : Triple(spec["origin"]);
    double factor = scale;
    spec["origin"] = Numbers(origin.Select(v =>
        v * factor
    )); spec["spacing"] = dx;
    Mesh mesh = null!; da.GetData(1, ref mesh);
    if (mesh == null || !mesh.IsValid || !mesh.IsClosed || mesh.Vertices.Count < 4 || mesh.Vertices.Count > 26000 || mesh.Faces.Count > 52000)
        throw new ArgumentException("Use one valid closed mesh with at most 26000 vertices and 52000 triangles");
    var geometry = SerializeMesh(mesh, scale);
    var angles = new List<double>(); var speeds = new List<double>(); var probes = new List<Point3d>();
    da.GetDataList(2, angles); da.GetDataList(3, speeds); da.GetDataList(7, probes);
    if (angles.Count == 0 || speeds.Count == 0 || (long)angles.Count * speeds.Count > 64 ||
        angles.Any(v =>
            !double.IsFinite(v)
        ) || speeds.Any(v =>
            !double.IsFinite(v) || v <= 0
        ) || probes.Count > 256)
        throw new ArgumentException("Use 1..64 finite angle/speed pairs, positive speeds and at most 256 probes");
    points = new JsonArray();
    foreach (var angle in angles) foreach (var speed in speeds) points.Add(new JsonObject { ["angle_deg"] = angle, ["speed_m_s"] = speed });
    double area = 0, chord = 0, tolerance = .05; int settling = 3000, samples = 201; Point3d pivot = default;
    da.GetData(4, ref area); da.GetData(5, ref chord); da.GetData(6, ref pivot);
    da.GetData(8, ref settling); da.GetData(9, ref samples); da.GetData(10, ref tolerance);
    if (!double.IsFinite(area) || area <= 0 || !double.IsFinite(chord) || chord <= 0 || !double.IsFinite(tolerance) || tolerance < 0 ||
        settling < 0 || samples < 4 || (long)settling + samples > 100000)
        throw new ArgumentException("Positive area/chord, nonnegative settling/tolerance, at least four samples and at most 100000 steps required");
    var probeNodes = new JsonArray();
    for (int i = 0; i < probes.Count; i++) probeNodes.Add(new JsonObject { ["probe_id"] = "p" + i, ["position_world_m"] = Point(probes[i], scale) });
    return new JsonObject { ["op"] = "evaluate_submit", ["kind"] = "stationary_study", ["device"] = "cpu", ["case"] = spec,
        ["geometry"] = geometry, ["operating_points"] = points.DeepClone(),
        ["references"] = new JsonObject { ["area_m2"] = area, ["chord_m"] = chord, ["pressure_pa"] = 0d },
        ["pivot_world_m"] = Point(pivot, scale), ["probes"] = probeNodes, ["settling_steps"] = settling,
        ["sample_steps"] = samples, ["stationarity_tolerance"] = tolerance, ["case_id"] = InstanceGuid.ToString() };
}
