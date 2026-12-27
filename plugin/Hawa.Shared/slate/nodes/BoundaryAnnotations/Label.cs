static Point3d Label(Frame f, int face)
{
    int t = face < 4 ? 2 : 1;
    return Anchor(f, face) + f.Axes[t] * (.25 * f.Lengths[t]);
}
