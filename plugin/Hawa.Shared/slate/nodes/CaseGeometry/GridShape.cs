public static int[] GridShape(CaseState c) => c.Imported && !c.DataPlaceholder ? c.ImportedSourceData!["geometry"]!["shape"]!.AsArray().Select(v =>
    v!.GetValue<int>()
).ToArray() : c.SelectedGeometry ? NativeSettings.Shape(c.SetupData, c.Cell) : new[]
{
    8d,
    6d,
    4d
}.Select(v =>
    (int)Math.Floor(v / c.Cell) + 1
).ToArray();
