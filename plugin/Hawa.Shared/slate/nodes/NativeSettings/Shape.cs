public static int[] Shape(JsonObject setup, double cell)
{
    var shape = setup["size"]!.AsArray().Select(v =>
        Math.Ceiling(v!.GetValue<double>() / cell) + 1
    ).ToArray();
    if (shape.Any(v =>
        !double.IsFinite(v) || v < 4 || v > 2000000
    ) || shape.Aggregate(1d, (a, b) =>
        a * b
    ) > 2000000)
        throw new ArgumentException("Domain needs at least four cells per axis and at most 2,000,000 cells. Adjust cell size or domain.");
    return shape.Select(v =>
        (int)v
    ).ToArray();
}
