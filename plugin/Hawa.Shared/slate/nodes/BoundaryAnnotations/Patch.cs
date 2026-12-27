static BoundaryMark Patch(Frame f, int face, string id, string type, JsonObject c, double l)
{
    var u = c["velocity"]?.AsArray().Select(v =>
        v!.GetValue<double>()
    ).ToArray() ?? new double[3];
    var world = f.Axes[0] * u[0] + f.Axes[1] * u[1] + f.Axes[2] * u[2];
    Line? arrow = world.Length > 0 ? Arrow(f, face, world, l) : null;
    var anchor = Label(f, face);
    return type switch
    {
        "velocity" => new(anchor, $"{id} velocity · {world.Length:g3} m/s {c["profile"]?.GetValue<string>()}".TrimEnd(), Velocity, arrow),
        "wall" => new(anchor, arrow == null ? $"{id} wall" : $"{id} wall · moving {world.Length:g3} m/s", Wall, arrow),
        "pressure" => new(anchor, $"{id} pressure reference · {c["pressure_pa"]!.GetValue<double>():g3} Pa gauge", Pressure, Tick: Tick(f, face, l)),
        "open" => new(anchor, $"{id} open/pressure reference · {c["pressure_pa"]!.GetValue<double>():g3} Pa gauge", Open, Tick: Tick(f, face, l), Dotted: true),
        "periodic" => new(anchor, $"{id} periodic ↔ {Faces[face ^ 1]}", Periodic),
        _ => new(anchor, $"{id} {type}", Slip)
    };
}
