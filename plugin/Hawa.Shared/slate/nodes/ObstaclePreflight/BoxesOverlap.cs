private static bool BoxesOverlap(BoundingBox a, BoundingBox b) => a.Min.X <= b.Max.X && b.Min.X <= a.Max.X
    && a.Min.Y <= b.Max.Y && b.Min.Y <= a.Max.Y && a.Min.Z <= b.Max.Z && b.Min.Z <= a.Max.Z;
