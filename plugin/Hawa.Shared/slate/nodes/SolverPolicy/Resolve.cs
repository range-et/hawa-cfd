public static SolverDecision Resolve(
    double dx,
    double speed,
    double viscosity,
    bool hasSolid = false,
    string requestedCollision = "auto",
    double? mach = null)
{
    if (!double.IsFinite(dx) || dx <= 0 || !double.IsFinite(speed) || speed <= 0 || !double.IsFinite(viscosity) || viscosity <= 0)
        throw new ArgumentException("dx, speed, and viscosity must be positive finite numbers");
    double effMach = mach ?? 0.05;
    if (!double.IsFinite(effMach) || effMach <= 0 || effMach > 0.2)
        throw new ArgumentException("mach must be in (0, 0.2]");
    if (string.IsNullOrWhiteSpace(requestedCollision))
        throw new ArgumentException("Unsupported collision model");

    string req = requestedCollision.Trim().ToLowerInvariant();
    if (req != "auto" && !ExplicitCollisions.Contains(req))
        throw new ArgumentException("Unsupported collision model");

    double reCell = speed * dx / viscosity;
    double tauEst = 0.5 + (Math.Sqrt(3.0) * effMach) / Math.Max(reCell, 1e-12);

    string chosen;
    string reason;
    if (req == "auto")
    {
        if (reCell <= 20.0)
        {
            chosen = "regularized";
            reason = "Auto selected regularized LBM for well-resolved flow.";
        }
        else
        {
            chosen = "smagorinsky-v1";
            reason = "Auto selected Smagorinsky SGS for high-Re flow.";
        }
    }
    else
    {
        chosen = req;
        reason = $"Manual override selected {chosen}.";
    }

    return new(chosen, effMach, reCell, tauEst, req == "auto", hasSolid, reason);
}
