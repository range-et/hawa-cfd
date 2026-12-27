static Vector3d Normal(Frame f, int face) => f.Axes[face / 2] * (face % 2 == 1 ? 1 : -1);
