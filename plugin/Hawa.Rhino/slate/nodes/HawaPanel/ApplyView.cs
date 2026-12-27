private void ApplyView()
{
    var view = new JsonObject
    {
        ["axis"] = axis.SelectedIndex,
        ["position"] = position.Value,
        ["palette"] = palette.SelectedValue.ToString(),
        ["auto_range"] = autoRange.Checked == true,
        ["min"] = low.Value,
        ["max"] = high.Value,
        ["domain"] = showDomain.Checked == true,
        ["body"] = showBody.Checked == true,
        ["field"] = showField.Checked == true,
        ["show_vectors"] = showVectors.Checked == true,
        ["vector_projection"] = vectorProjection.SelectedIndex >= 0 ? vectorProjection.SelectedValue.ToString() : "in-plane",
        ["vector_stride"] = 2,
        ["annotations"] = showAnnotations.Checked == true
    };
    EditView(view);
}
