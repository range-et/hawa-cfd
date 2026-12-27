private void BrowseExport()
{
    using var dialog = new SaveFileDialog { Title = "Export Hawa CSV", FileName = exportPath.Text };
    dialog.Filters.Add(new FileFilter("CSV files", ".csv"));
    if (dialog.ShowDialog(this) == DialogResult.Ok)
        exportPath.Text = dialog.FileName;
}
