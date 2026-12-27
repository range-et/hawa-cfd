static BoundaryAnnotationSet Build(Frame f, JsonArray? legacy, JsonArray? patches, double? speed)
{
    var marks = new List<BoundaryMark>();
    var types = new string[6];
    double l = .2 * f.Lengths.Min();
    if (patches != null)
        foreach (var node in patches)
        {
            int face = Array.IndexOf(Faces, node!["face"]!.GetValue<string>());
            var condition = node["condition"]!.AsObject();
            types[face] = condition["type"]!.GetValue<string>();
            marks.Add(Patch(f, face, node["id"]!.GetValue<string>(), types[face], condition, l));
        }
    else
        for (int i = 0; i < 6; i++)
        {
            types[i] = legacy?[i]!.GetValue<string>() ?? LegacyDefault[i];
            marks.Add(Legacy(f, i, types[i], speed, l));
        }
    var pairs = new List<Line>();
    for (int a = 0; a < 3; a++)
        if (types[2 * a] == "periodic" && types[2 * a + 1] == "periodic")
            pairs.Add(new Line(Anchor(f, 2 * a), Anchor(f, 2 * a + 1)));
    var corners = new List<Point3d>();
    for (int i = 0; i < 8; i++)
        corners.Add(At(f, i & 1, i >> 1 & 1, i >> 2));
    return new(marks, pairs, new BoundingBox(corners));
}
