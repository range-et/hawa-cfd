protected override void SolveHawa(IGH_DataAccess da)
{
    var s = ReadObject(da, 0); int axis = 2, index = -1; string field = "speed"; bool mean = false; da.GetData(1, ref axis); da.GetData(2, ref index); da.GetData(3, ref field); da.GetData(4, ref mean);
    var req = Request("slice", s["session"]!.GetValue<string>()); req["axis"] = axis; if (index >= 0) req["index"] = index; req["field"] = field; req["mean"] = mean;
    req["revision"]=s["revision"]?.DeepClone();var data = View(req);if(data==null)return; var values = data["values"]!.AsArray().Select(v =>
        v!.GetValue<double>()
    ).ToArray();
    var valid = data["valid"]!.AsArray().Select(v =>
        v!.GetValue<bool>()
    ).ToArray();
    var shape = data["shape"]!.AsArray().Select(v =>
        v!.GetValue<int>()
    ).ToArray(); var mesh = new Mesh(); var fluid = values.Where((v, i) =>
        valid[i]
    ).ToArray(); var min = fluid.Length > 0 ? fluid.Min() : 0; var max = fluid.Length > 0 ? fluid.Max() : 0;
    if(field=="speed"&&s["case"]?["wall_links"] is JsonArray links&&links.Count>0)min=0;
    mesh.Dispose();mesh=Hawa.Shared.SliceDisplay.Build(data,s["case"]!.AsObject(),field,
        p=>
            Coordinates.World(s,new JsonArray(p.Select(v=>
                JsonValue.Create(v)
            ).ToArray())),
        v=>
            FieldTools.ColorAt(max>min?Math.Clamp((v-min)/(max-min),0,1):.5,"blue-green")
    );
    // The solver installs interpolated walls only for a non-empty link list.
    bool interpolated=s["case"]?["wall_links"] is JsonArray { Count: > 0 };
    Message=interpolated?"wall-clipped display":"lattice display";
    // The key and near-wall caveat follow the solver's actual wall mode and cell size (#29).
    var cell=s["case"]?["dx"] is JsonNode dx?$"{dx.GetValue<double>():g3} m":$"{Coordinates.Spacing(s):g3} model units";
    AddRuntimeMessage(GH_RuntimeMessageLevel.Remark,$"Black = not simulated (solid or no-data nodes). Walls: {(interpolated?"interpolated at link crossings":"voxel, halfway between nodes")}; cell {cell}. Colours within about one cell of a surface depend on the wall mode and this resolution, so treat near-wall flow as approximate.");
    mesh.Normals.ComputeNormals(); da.SetData(0, mesh); da.SetDataList(1, values); da.SetDataList(2, new[] { min, max }); da.SetDataList(3, valid);
}
