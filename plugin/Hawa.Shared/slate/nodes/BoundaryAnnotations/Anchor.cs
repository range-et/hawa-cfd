static Point3d Anchor(Frame f, int face)
{
    var t = new[] { .5, .5, .5 };
    t[face / 2] = face % 2;
    return At(f, t[0], t[1], t[2]);
}
