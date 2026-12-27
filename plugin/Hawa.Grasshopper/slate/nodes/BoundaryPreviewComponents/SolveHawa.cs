protected override void SolveHawa(IGH_DataAccess da)
{
    if(new[]{1,3}.Any(i=>
        Params.Input[i].Sources.Count>0 && !Params.Input[i].VolatileData.AllData(true).Any(v=>
            v!=null
        )
    ))return;
    var domain = ReadObject(da, 0); var physics = ReadObject(da, 2); var result = domain.DeepClone().AsObject();
    foreach (var pair in physics.Where(p =>
        p.Key != "kind" && p.Key != "label"
    )) result[pair.Key] = pair.Value?.DeepClone();
    if (Params.Input[1].VolatileDataCount > 0) { var geometry = ReadObject(da, 1); if (domain.ToJsonString() != geometry["domain"]!.ToJsonString()) throw new ArgumentException("Geometry was voxelized on a different domain"); result["solid"] = geometry["solid"]!.DeepClone(); if(geometry["solid_halo"]!=null)result["solid_halo"]=geometry["solid_halo"]!.DeepClone(); if(geometry["wall_links"]!=null)result["wall_links"]=geometry["wall_links"]!.DeepClone(); }
    if (Params.Input[3].VolatileDataCount > 0) result["boundaries"] = ReadObject(da, 3)["boundaries"]!.DeepClone();
    if (string.Equals(result["collision"]?.GetValue<string>(), "auto", StringComparison.OrdinalIgnoreCase))
    {
        var decision = Hawa.Shared.SolverPolicy.Resolve(
            result["dx"]!.GetValue<double>(),
            result["speed"]!.GetValue<double>(),
            result["viscosity"]!.GetValue<double>(),
            hasSolid: result["solid"] != null,
            requestedCollision: "auto",
            mach: result["mach"]?.GetValue<double>());
        result["collision"] = decision.Collision;
        result["solver_reason"] = decision.Reason;
        Message = "auto → " + decision.Collision;
    }
    else
        Message = "";
    result["kind"] = "Case"; result["label"] = "Hawa wind case";
    da.SetData(0, new HawaGoo(result));
}
