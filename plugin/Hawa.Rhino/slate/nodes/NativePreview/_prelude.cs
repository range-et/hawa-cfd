private readonly Dictionary<uint, (Guid caseId, long version, UnitSystem units, Mesh? mesh, double low, double high)> cache = new();
public NativePreview() { CaseHub.Changed += Changed; }
