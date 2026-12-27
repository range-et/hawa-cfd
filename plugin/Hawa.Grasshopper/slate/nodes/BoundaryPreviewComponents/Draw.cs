internal static void Draw(GH_Component c, IGH_PreviewArgs args)
{
    if (c.Attributes.Selected)
        foreach (var a in Accepted(c))
            BoundaryOverlay.Instance.Queue(args.Viewport.Id, a);
}
