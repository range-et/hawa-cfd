public sealed record SolverDecision(
    string Collision,
    double Mach,
    double ReCell,
    double TauEst,
    bool AutoSelected,
    bool CurvedWallsRecommended,
    string Reason);
