private void SetupChanged(object? sender, EventArgs e)
{
    if (!refreshing && CaseHub.Find(document) != null && collision.SelectedIndex >= 0)
        Safe(ApplySetup);
}
