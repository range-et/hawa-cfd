internal static readonly BoundaryOverlay Instance = new();
// Keyed by viewport Id: RhinoCommon wraps each draw event's pipeline in a new object.
readonly Dictionary<Guid, List<BoundaryAnnotationSet>> queued = new();
