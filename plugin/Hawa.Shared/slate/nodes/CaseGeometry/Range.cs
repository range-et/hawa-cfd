public static (double Min, double Max) Range(CaseState c)
{
    if (!c.ViewData["auto_range"]!.GetValue<bool>())
        return (c.ViewData["min"]!.GetValue<double>(), c.ViewData["max"]!.GetValue<double>());
    if (c.SliceData == null)
        return (0, 1);
    var values = c.SliceData["values"]!.AsArray().Where((_, i) =>
        c.SliceData["valid"]![i]!.GetValue<bool>()
    ).Select(v =>
        v!.GetValue<double>()
    ).ToArray();
    return values.Length == 0 ? (0, 1) : ((c.Result?.Field == "speed" && c.ResultSpecData?["wall_links"] is JsonArray links && links.Count > 0 ? 0 : values.Min()), values.Max());
}
