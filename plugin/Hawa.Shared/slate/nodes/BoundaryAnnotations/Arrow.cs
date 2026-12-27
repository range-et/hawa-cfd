static Line Arrow(Frame f, int face, Vector3d direction, double l)
{
    var d = direction;
    d.Unitize();
    d *= l;
    var anchor = Anchor(f, face);
    return d * Normal(f, face) > 0 ? new Line(anchor + d * -1, anchor) : new Line(anchor, anchor + d);
}
