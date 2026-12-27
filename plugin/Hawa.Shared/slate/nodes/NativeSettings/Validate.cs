public static void Validate(JsonObject setup, JsonObject view, double cell, int[]? importedShape = null)
{
    if (setup["mode"]?.GetValue<string>()is not ("block" or "selected"))
        throw new ArgumentException("Choose block or selected geometry");
    foreach (string key in new[]
    {
        "origin",
        "size"
    }

    )
    {
        var a = setup[key]!.AsArray();
        if (a.Count != 3 || a.Any(v =>
            !double.IsFinite(v!.GetValue<double>()) || (key == "size" && v.GetValue<double>() <= 0)
        ))
            throw new ArgumentException("Domain needs three finite coordinates and positive lengths");
    }

    foreach (string key in new[]
    {
        "viscosity",
        "density",
        "mach"
    }

    )
        if (!double.IsFinite(setup[key]!.GetValue<double>()) || setup[key]!.GetValue<double>() <= 0)
            throw new ArgumentException(key + " must be finite and positive");
    if (setup["mach"]!.GetValue<double>() > .2)
        throw new ArgumentException("Lattice Mach must be at most 0.2");
    if (!SolverPolicy.IsSupportedCollision(setup["collision"]?.GetValue<string>()))
        throw new ArgumentException("Unsupported collision model");
    _ = setup["curved_walls"]?.GetValue<bool>();
    if ((setup["curved_walls"]?.GetValue<bool>() ?? false) && setup["mode"]!.GetValue<string>() != "selected")
        throw new ArgumentException("Interpolated walls require selected stationary geometry");
    var faces = setup["boundaries"]!.AsArray().Select(v =>
        v!.GetValue<string>()
    ).ToArray();
    if (faces.Length != 6 || faces.Any(v =>
        !new[] { "inlet", "outlet", "wall", "slip", "periodic" }.Contains(v)
    ))
        throw new ArgumentException("Assign all six domain boundaries");
    if (faces[0] != "inlet" || faces[1] != "outlet" || faces.Skip(2).Any(v =>
        v is "inlet" or "outlet"
    ))
        throw new ArgumentException("Native wind cases use +X flow: X− inlet and X+ outlet");
    for (int i = 2; i < 6; i += 2)
        if ((faces[i] == "periodic") != (faces[i + 1] == "periodic"))
            throw new ArgumentException("Periodic faces must be paired");
    var ids = setup["objects"]!.AsArray();
    if (ids.Count > 100 || ids.Any(v =>
        !Guid.TryParse(v?.GetValue<string>(), out var id) || id == Guid.Empty
    ) || ids.Select(v =>
        v!.GetValue<string>()
    ).Distinct().Count() != ids.Count)
        throw new ArgumentException("Select up to 100 distinct Rhino objects");
    if (setup["mode"]!.GetValue<string>() == "selected" && importedShape == null)
        Shape(setup, cell);
    int axis = view["axis"]!.GetValue<int>();
    double position = view["position"]!.GetValue<double>();
    if (axis < 0 || axis > 2 || !double.IsFinite(position) || position < 0 || position > 1)
        throw new ArgumentException("Slice axis 0..2 and position 0..1 required");
    if (setup["mode"]!.GetValue<string>() == "selected")
    {
        var shape = importedShape ?? Shape(setup, cell);
        if ((long)shape[(axis + 1) % 3] * shape[(axis + 2) % 3] > 65536)
            throw new ArgumentException("Preview plane exceeds 65,536 samples. Choose another slice axis or increase cell size.");
    }

    if (!new[]
    {
        "blue-green",
        "spectrum",
        "diverging"
    }.Contains(view["palette"]!.GetValue<string>()))
        throw new ArgumentException("Unknown colour palette");
    double lo = view["min"]!.GetValue<double>(), hi = view["max"]!.GetValue<double>();
    if (!double.IsFinite(lo) || !double.IsFinite(hi) || hi <= lo)
        throw new ArgumentException("Colour limits must be finite and increasing");
    foreach (string key in new[]
    {
        "auto_range",
        "domain",
        "body",
        "field"
    }

    )
        _ = view[key]!.GetValue<bool>();
    // Older schema-2 documents predate the independent annotation and vector switches.
    _ = view["annotations"]?.GetValue<bool>();
    if (view["show_vectors"] != null)
    {
        if (view["show_vectors"] is not JsonValue sv || !sv.TryGetValue<bool>(out _))
            throw new ArgumentException("show_vectors must be a boolean");
    }
    if (view["vector_projection"] != null)
    {
        if (view["vector_projection"] is not JsonValue vp || !vp.TryGetValue<string>(out var proj) || proj is not ("in-plane" or "3d"))
            throw new ArgumentException("vector_projection must be in-plane or 3d");
    }
    if (view["vector_stride"] != null)
    {
        if (view["vector_stride"] is not JsonValue vs || !vs.TryGetValue<int>(out int stride) || stride < 1 || stride > 16)
            throw new ArgumentException("vector_stride must be an integer 1..16");
    }
}
