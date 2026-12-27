public sealed record BoundaryMark(Point3d Anchor, string Text, Color Color, Line? Arrow = null, Line? Tick = null, bool Dotted = false);
