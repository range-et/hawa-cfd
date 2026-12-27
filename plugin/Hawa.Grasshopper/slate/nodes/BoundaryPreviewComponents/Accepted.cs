internal static IEnumerable<BoundaryAnnotationSet> Accepted(GH_Component c) => c.Params.Output[0].VolatileData.AllData(true).OfType<HawaGoo>().Select(g =>
    BoundaryAnnotations.ForCase(g.Value)
).Where(a =>
    a.Marks.Count > 0
);
