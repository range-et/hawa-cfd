private void ViewChanged(object? sender, EventArgs e)
{
    if (refreshing || CaseHub.Find(document) == null || axis.SelectedIndex < 0 || palette.SelectedIndex < 0)
        return;
    if (high.Value <= low.Value)
    {
        // Keep the last accepted view while the user edits the second limit.
        // An external settings/version change refreshes both controls from accepted state.
        viewDraftError = "Set the upper colour limit above the lower limit. The accepted view is unchanged.";
        error.Text = viewDraftError;
        return;
    }
    viewDraftError = "";
    Safe(ApplyView);
}
