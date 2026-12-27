public static readonly string[] Faces = { "x-", "x+", "y-", "y+", "z-", "z+" };
public static readonly BoundaryAnnotationSet None = new(Array.Empty<BoundaryMark>(), Array.Empty<Line>(), BoundingBox.Empty);
static readonly string[] LegacyDefault = { "inlet", "outlet", "periodic", "periodic", "wall", "slip" };
public static readonly Color Velocity = Color.FromArgb(25, 105, 210), Pressure = Color.FromArgb(135, 60, 175), Open = Color.FromArgb(0, 135, 125), Wall = Color.FromArgb(85, 85, 85), Slip = Color.FromArgb(160, 115, 30), Periodic = Color.FromArgb(40, 140, 60);
static readonly ConditionalWeakTable<string, BoundaryAnnotationSet> parsed = new();
readonly record struct Frame(Point3d Origin, Vector3d[] Axes, double[] Lengths);
