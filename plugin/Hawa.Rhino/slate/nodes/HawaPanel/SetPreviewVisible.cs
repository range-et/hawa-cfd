private void SetPreviewVisible(bool visible)
{
    var c = CaseHub.Find(document);
    if (c == null)
        return;
    var view = c.View;
    if (view["domain"]!.GetValue<bool>() == visible && view["body"]!.GetValue<bool>() == visible && view["field"]!.GetValue<bool>() == visible && (view["annotations"]?.GetValue<bool>() ?? true) == visible)
        return;
    view["domain"] = visible;
    view["body"] = visible;
    view["field"] = visible;
    view["annotations"] = visible;
    EditView(view);
}
