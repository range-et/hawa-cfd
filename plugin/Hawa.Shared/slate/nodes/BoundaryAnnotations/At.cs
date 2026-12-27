static Point3d At(Frame f, double x, double y, double z) => f.Origin + f.Axes[0] * (x * f.Lengths[0]) + f.Axes[1] * (y * f.Lengths[1]) + f.Axes[2] * (z * f.Lengths[2]);
