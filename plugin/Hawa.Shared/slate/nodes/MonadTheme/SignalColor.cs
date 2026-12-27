public static MonadRgb SignalColor(MonadPalette palette, MonadSignal signal) => signal switch
{
    MonadSignal.Information => palette.SignalInfo,
    MonadSignal.Warning => palette.SignalWarning,
    MonadSignal.Start => palette.SignalStart,
    MonadSignal.End => palette.SignalEnd,
    MonadSignal.Alert => palette.SignalAlert,
    _ => throw new ArgumentOutOfRangeException(nameof(signal))
};
