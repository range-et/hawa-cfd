public sealed record Vertex(double[] Grid, double Value);
public sealed record Piece(Vertex[] Polygon, bool Solid);
