private static void ValidateSlice(JsonObject result)
{
    var values = result["values"]!.AsArray();
    var valid = result["valid"]!.AsArray();
    var coordinates = result["coordinates"]!.AsArray();
    int nx = result["shape"]![0]!.GetValue<int>(), ny = result["shape"]![1]!.GetValue<int>();
    if (nx < 1 || ny < 1 || (long)nx * ny != values.Count || valid.Count != values.Count || coordinates.Count != values.Count)
        throw new InvalidOperationException("Invalid field snapshot dimensions");
    for (int i = 0; i < values.Count; i++)
    {
        if (!double.IsFinite(values[i]!.GetValue<double>()) || coordinates[i]!.AsArray().Count != 3 || coordinates[i]!.AsArray().Any(v =>
            !double.IsFinite(v!.GetValue<double>())
        ))
            throw new InvalidOperationException("Invalid field snapshot values");
        _ = valid[i]!.GetValue<bool>();
    }
}
