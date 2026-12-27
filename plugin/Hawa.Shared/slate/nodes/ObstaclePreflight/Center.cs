private static double Center(Triangle t, int axis) => axis == 0 ? t.A.X / 3 + t.B.X / 3 + t.C.X / 3
    : axis == 1 ? t.A.Y / 3 + t.B.Y / 3 + t.C.Y / 3 : t.A.Z / 3 + t.B.Z / 3 + t.C.Z / 3;
