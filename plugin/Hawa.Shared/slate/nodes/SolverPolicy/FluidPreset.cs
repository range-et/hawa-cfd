public static FluidPresetSpec FluidPreset(string name)
{
    if (string.IsNullOrWhiteSpace(name))
        throw new ArgumentException("Fluid preset must be air or water");
    return name.Trim().ToLowerInvariant() switch
    {
        "air" => new("air", "Air (20 C)", 1.5e-5, 1.225),
        "water" => new("water", "Water (20 C)", 1.0e-6, 998.0),
        _ => throw new ArgumentException("Fluid preset must be air or water")
    };
}
