public static JsonObject BuildSpec(CaseState c)
{
    if (c.Imported)
        throw new InvalidOperationException("Import the saved data again; imported physics cannot be rebuilt from Rhino objects.");
    if (c.SelectedGeometry)
    {
        var shape = NativeSettings.Shape(c.SetupData, c.Cell);
        double units = RhinoMath.UnitScale(UnitSystem.Meters, RhinoDoc.FromRuntimeSerialNumber(c.Document)!.ModelUnitSystem);
        return new()
        {
            ["kind"] = "Case",
            ["label"] = "Hawa selected geometry",
            ["shape"] = new JsonArray(shape.Select(v =>
                JsonValue.Create(v)
            ).ToArray()),
            ["origin_m"] = c.SetupData["origin"]!.DeepClone(),
            ["origin"] = new JsonArray(c.SetupData["origin"]!.AsArray().Select(v =>
                JsonValue.Create(v!.GetValue<double>() * units)
            ).ToArray()),
            ["spacing"] = c.Cell * units,
            ["dx"] = c.Cell,
            ["speed"] = c.Speed,
            ["viscosity"] = c.SetupData["viscosity"]!.DeepClone(),
            ["density"] = c.SetupData["density"]!.DeepClone(),
            ["mach"] = c.SetupData["mach"]!.DeepClone(),
            ["collision"] = SolverPolicy.Resolve(
                c.Cell,
                c.Speed,
                c.SetupData["viscosity"]!.GetValue<double>(),
                hasSolid: true,
                requestedCollision: c.SetupData["collision"]!.GetValue<string>(),
                mach: c.SetupData["mach"]!.GetValue<double>()).Collision,
            ["boundaries"] = c.SetupData["boundaries"]!.DeepClone()
        };
    }

    var lengths = new[]
    {
        8d,
        6d,
        4d
    };
    var n = lengths.Select(x =>
        (int)Math.Floor(x / c.Cell) + 1
    ).ToArray();
    var solid = new JsonArray();
    // Same surface tolerance as mesh voxelization: faces on lattice planes keep both layers.
    double half = c.Width / 2 + c.Cell * 1e-5;
    for (int x = 0; x < n[0]; x++)
        for (int y = 0; y < n[1]; y++)
            for (int z = 0; z < n[2]; z++)
                if (Math.Abs(x * c.Cell - 3) <= half && Math.Abs(y * c.Cell - 3) <= half && Math.Abs(z * c.Cell - 2) <= half)
                    solid.Add((x * n[1] + y) * n[2] + z);
    if (solid.Count == 0)
        throw new ArgumentException("The block is unresolved; reduce cell size or increase block width");
    double scale = RhinoMath.UnitScale(UnitSystem.Meters, RhinoDoc.FromRuntimeSerialNumber(c.Document)!.ModelUnitSystem);
    return new()
    {
        ["kind"] = "Case",
        ["label"] = "Hawa native block prototype",
        ["hawa_block_width"] = c.Width,
        ["shape"] = new JsonArray(n[0], n[1], n[2]),
        ["origin"] = new JsonArray(0d, 0d, 0d),
        ["spacing"] = c.Cell * scale,
        ["dx"] = c.Cell,
        ["speed"] = c.Speed,
        ["viscosity"] = c.SetupData["viscosity"]!.DeepClone(),
        ["density"] = c.SetupData["density"]!.DeepClone(),
        ["mach"] = c.SetupData["mach"]!.DeepClone(),
        ["collision"] = SolverPolicy.Resolve(
            c.Cell,
            c.Speed,
            c.SetupData["viscosity"]!.GetValue<double>(),
            hasSolid: true,
            requestedCollision: c.SetupData["collision"]!.GetValue<string>(),
            mach: c.SetupData["mach"]!.GetValue<double>()).Collision,
        ["boundaries"] = c.SetupData["boundaries"]!.DeepClone(),
        ["solid"] = solid
    };
}
