public static MonadSignal SignalForCaseState(string? state, bool outdated)
{
    if (string.Equals(state, "failed", StringComparison.OrdinalIgnoreCase))
        return MonadSignal.Alert;
    if (outdated)
        return MonadSignal.Warning;
    return (state ?? "").ToLowerInvariant() switch
    {
        "running" or "starting" or "preparing" => MonadSignal.Start,
        "completed" or "paused" => MonadSignal.End,
        _ => MonadSignal.Information
    };
}
