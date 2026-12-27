private static bool Overlap(Triangle a, Triangle b)
{
    return Math.Min(a.A.X, Math.Min(a.B.X, a.C.X)) <= Math.Max(b.A.X, Math.Max(b.B.X, b.C.X))
        && Math.Min(b.A.X, Math.Min(b.B.X, b.C.X)) <= Math.Max(a.A.X, Math.Max(a.B.X, a.C.X))
        && Math.Min(a.A.Y, Math.Min(a.B.Y, a.C.Y)) <= Math.Max(b.A.Y, Math.Max(b.B.Y, b.C.Y))
        && Math.Min(b.A.Y, Math.Min(b.B.Y, b.C.Y)) <= Math.Max(a.A.Y, Math.Max(a.B.Y, a.C.Y))
        && Math.Min(a.A.Z, Math.Min(a.B.Z, a.C.Z)) <= Math.Max(b.A.Z, Math.Max(b.B.Z, b.C.Z))
        && Math.Min(b.A.Z, Math.Min(b.B.Z, b.C.Z)) <= Math.Max(a.A.Z, Math.Max(a.B.Z, a.C.Z));
}
