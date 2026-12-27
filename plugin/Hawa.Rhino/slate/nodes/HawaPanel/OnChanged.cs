private void OnChanged(CaseState c, string origin)
{
    if (c.Document != document)
        return;
    if (origin == "closed")
    {
        RefreshExport(null);
        RefreshData(null);
        state.Text = "CASE CLOSED";
        link.Text = "Grasshopper: unlinked";
        run.Enabled = pause.Enabled = cancel.Enabled = reset.Enabled = refresh.Enabled = showPreview.Enabled = hidePreview.Enabled = false;
    }
    else
        RefreshState();
}
