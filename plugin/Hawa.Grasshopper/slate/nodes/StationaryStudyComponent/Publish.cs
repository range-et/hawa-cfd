private void Publish(IGH_DataAccess da, JsonObject? payload, JsonArray points, int selected, double scale, bool completed)
{
    var rows = payload?["records"] as JsonArray;
    if (completed && rows == null) throw new InvalidOperationException("Completed study has no candidate records");
    if (rows != null && rows.Count != points.Count) throw new InvalidOperationException("Study candidate inventory mismatch");
    var cl = new object?[points.Count]; var cd = new object?[points.Count]; var cm = new object?[points.Count]; var labels = new string[points.Count];
    for (int i = 0; i < points.Count; i++)
    {
        var row = rows?[i]; string id = "study-" + i.ToString("D3"); string state = row?["state"]?.GetValue<string>() ?? "queued";
        if (row != null && (row["candidate"]?["candidate_id"]?.GetValue<string>() != id ||
            Number(row["candidate"]?["angle_deg"]) != Number(points[i]!["angle_deg"]) ||
            Number(row["candidate"]?["speed_m_s"]) != Number(points[i]!["speed_m_s"])))
            throw new InvalidOperationException("Study candidate ordering mismatch");
        labels[i] = $"{id}: {state}; {row?["reason"]}";
        if (state == "completed")
        {
            CheckIdentity(row!["result"]!["identity"]!, row["candidate"]!);
            cl[i] = Number(row["result"]!["coefficients"]!["CL"]); cd[i] = Number(row["result"]!["coefficients"]!["CD"]);
            if (completed && row["CM"] == null) throw new InvalidOperationException("Completed candidate has no pitching coefficient");
            if (row["CM"] != null) cm[i] = Number(row["CM"]);
        }
    }
    JsonObject? frame = null; Mesh? mesh = null; Vector3d force = default, moment = default; string? identity = null;
    var detail = payload?["selected"] as JsonObject;
    if (completed && rows?[selected]?["state"]?.GetValue<string>() == "completed")
    {
        if (detail == null || detail["frame"] is not JsonObject captured) throw new InvalidOperationException("Completed selected candidate has no retained capture");
        var candidate = rows[selected]!["candidate"]!;
        CheckIdentity(detail["identity"]!, candidate); CheckIdentity(captured["identity"]!, candidate);
        if (detail["session"]?.GetValue<string>() != captured["session"]?.GetValue<string>() || detail["phase"]?.GetValue<string>() != captured["phase"]?.GetValue<string>())
            throw new InvalidOperationException("Selected field and loads do not share a source");
        var stamp = captured["snapshot"]!;
        if (stamp["session"]?.GetValue<string>() != detail["session"]?.GetValue<string>() ||
            stamp["phase"]?.GetValue<string>() != detail["phase"]?.GetValue<string>() ||
            stamp["steps"]?.GetValue<int>() != captured["iteration"]?.GetValue<int>() ||
            Number(stamp["physical_time"]) != Number(captured["time"]))
            throw new InvalidOperationException("Selected capture stamp mismatch");
        var summary = detail["summary"]!;
        CheckIdentity(summary["identity"]!, candidate);
        if (summary["usable"]?.GetValue<bool>() != true || summary["bodies"]!.AsArray().Count != 1)
            throw new InvalidOperationException("Selected mean summary is unusable");
        var body = summary["bodies"]![0]!;
        if (body["body_id"]?.GetValue<string>() != "body" || body["usable"]?.GetValue<bool>() != true)
            throw new InvalidOperationException("Selected whole-body mean is unusable");
        if (Number(body["mean"]?["CL"]) != (double)cl[selected]! || Number(body["mean"]?["CD"]) != (double)cd[selected]! || Number(body["mean"]?["Cm"]) != (double)cm[selected]!)
            throw new InvalidOperationException("Selected window coefficients mismatch");
        var f = Triple(body["force_mean_world_n"]); var m = Triple(body["torque_mean_world_nm"]);
        force = new Vector3d(f[0], f[1], f[2]); moment = new Vector3d(m[0], m[1], m[2]);
        frame = captured.DeepClone().AsObject(); frame["kind"] = "Frame";
        var displayCase = frame["case"]!.AsObject(); displayCase["origin"] = Numbers(Triple(displayCase["origin"]).Select(v =>
            v / scale
        ));
        displayCase["spacing"] = Number(displayCase["dx"]) / scale;
        frame["display_metres_per_model_unit"] = scale;
        identity = new JsonObject { ["identity"] = detail["identity"]!.DeepClone(), ["session"] = detail["session"]!.DeepClone(),
            ["phase"] = detail["phase"]!.DeepClone(), ["capture"] = captured["snapshot"]!.DeepClone(), ["summary"] = detail["summary"]!.DeepClone() }.ToJsonString();
        var geometry = detail["geometry"]!; mesh = new Mesh();
        try
        {
            foreach (var node in geometry["vertices_m"]!.AsArray())
            {
                var p = Triple(node); var point = new Point3d(p[0] / scale, p[1] / scale, p[2] / scale);
                if (!point.IsValid) throw new InvalidOperationException("Selected mesh display coordinates overflow");
                mesh.Vertices.Add(point);
            }
            foreach (var face in geometry["triangles"]!.AsArray())
            {
                if (face is not JsonArray indices || indices.Count != 3) throw new InvalidOperationException("Selected mesh requires triangles");
                var ids = indices.Select(n =>
                    n!.GetValue<int>()
                ).ToArray();
                if (ids.Any(i =>
                    i < 0 || i >= mesh.Vertices.Count
                )) throw new InvalidOperationException("Selected mesh index outside vertices");
                mesh.Faces.AddFace(ids[0], ids[1], ids[2]);
            }
            mesh.Normals.ComputeNormals();
        }
        catch { mesh.Dispose(); throw; }
    }
    da.SetDataList(4, cl); da.SetDataList(5, cd); da.SetDataList(6, cm); da.SetDataList(7, labels);
    da.SetDataList(10, points.Select(p =>
        Number(p!["angle_deg"])
    )); da.SetDataList(11, points.Select(p =>
        Number(p!["speed_m_s"])
    ));
    if (frame != null) { da.SetData(0, new HawaGoo(frame)); da.SetData(1, mesh); da.SetData(2, force); da.SetData(3, moment); da.SetData(9, identity); da.SetData(12, force.Z); da.SetData(13, force.X); }
}
