public static Parameter[] Parameters(bool selected) => selected ? new[]
{
    new Parameter("speed", "Inlet speed", .001, 300, 1, "m/s"),
    new Parameter("cell", "Cell size", .00001, 100, .01, "m"),
    new Parameter("width", "Block width", .5, 2, 1, "m")
}

: CaseHub.Parameters.ToArray();
