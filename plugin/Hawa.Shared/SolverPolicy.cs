namespace Hawa.Shared;

public sealed record FluidPresetSpec(string Name, string Label, double Viscosity, double Density);

public sealed record SolverDecision(
    string Collision,
    double Mach,
    double ReCell,
    double TauEst,
    bool AutoSelected,
    bool CurvedWallsRecommended,
    string Reason);

/// <summary>
/// Shared Auto solver and fluid-preset policy mirroring src/hawa/solver_policy.py.
/// Minimizes solver-choice overhead while keeping explicit overrides available.
/// </summary>
public static class SolverPolicy
{
    public static readonly string[] SupportedCollisions =
    {
        "auto",
        "regularized",
        "smagorinsky-v1",
        "bgk",
        "trt",
        "smagorinsky"
    };

    private static readonly string[] ExplicitCollisions =
    {
        "bgk",
        "trt",
        "regularized",
        "smagorinsky",
        "smagorinsky-v1"
    };

    public static FluidPresetSpec FluidPreset(string name)
    {
        if (string.IsNullOrWhiteSpace(name))
            throw new ArgumentException("Fluid preset must be air or water");
        return name.Trim().ToLowerInvariant() switch
        {
            "air" => new("air", "Air (20 C)", 1.5e-5, 1.225),
            "water" => new("water", "Water (20 C)", 1.0e-6, 998.0),
            _ => throw new ArgumentException("Fluid preset must be air or water")
        };
    }

    public static bool IsSupportedCollision(string? value) =>
        value != null && SupportedCollisions.Contains(value.Trim().ToLowerInvariant());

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

    /// <summary>
    /// Plain ASD-STE100 recovery hint for embedded Python dependency errors (#16).
    /// </summary>
    public static string BootstrapRecoveryHint(string? errorMessage)
    {
        if (string.IsNullOrWhiteSpace(errorMessage))
            return "";
        string lower = errorMessage.ToLowerInvariant();
        if (lower.Contains("dependency") || lower.Contains("embedded python") || lower.Contains("torch") || lower.Contains("module"))
            return "Recovery: open Rhino ScriptEditor, verify Python 3.9 packages, then restart Rhino.";
        return "";
    }
}
