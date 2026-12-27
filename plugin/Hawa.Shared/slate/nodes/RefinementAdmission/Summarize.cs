public static string Summarize(JsonObject coarse, JsonObject fine)
{
    Require(coarse, fine);
    var lower = fine["refinement_lower"]!.AsArray();
    var upper = fine["refinement_upper"]!.AsArray();
    var shape = fine["shape"]!.AsArray();
    int nx = shape[0]!.GetValue<int>(), ny = shape[1]!.GetValue<int>(), nz = shape[2]!.GetValue<int>();
    long fineCells = (long)nx * ny * nz;
    return $"2:1 refinement patch [{lower[0]},{lower[1]},{lower[2]}]..[{upper[0]},{upper[1]},{upper[2]}] -> {nx}x{ny}x{nz} ({fineCells:N0} fine nodes).";
}
