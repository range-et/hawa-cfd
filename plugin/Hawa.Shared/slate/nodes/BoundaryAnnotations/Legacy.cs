static BoundaryMark Legacy(Frame f, int face, string type, double? speed, double l)
{
    string name = Faces[face].ToUpperInvariant();
    return type switch
    {
        "inlet" => new(Label(f, face), $"{name} inlet · +X" + (speed is double u ? $" {u:g3} m/s" : ""), Velocity, Arrow(f, face, f.Axes[0], l)),
        "outlet" => new(Label(f, face), $"{name} outlet · open, extrapolated", Open, Tick: Tick(f, face, l), Dotted: true),
        "periodic" => new(Label(f, face), $"{name} periodic ↔ {Faces[face ^ 1].ToUpperInvariant()}", Periodic),
        _ => new(Label(f, face), $"{name} {type}", type == "slip" ? Slip : Wall)
    };
}
