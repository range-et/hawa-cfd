private void ApplyTheme(bool dark)
{
    theme = MonadTheme.ForMode(dark);
    BackgroundColor = ToColor(theme.Background);
    if (Content != null) Content.BackgroundColor = ToColor(theme.Background);
    title.TextColor = ToColor(theme.PrimaryText);
    solverSummary.TextColor = ToColor(theme.SecondaryText);
    error.TextColor = ToColor(theme.SignalAlert);
    var c = CaseHub.Find(document);
    if (c != null) state.TextColor = ToColor(MonadTheme.SignalColor(theme, MonadTheme.SignalForCaseState(c.State, c.Outdated)));
}
