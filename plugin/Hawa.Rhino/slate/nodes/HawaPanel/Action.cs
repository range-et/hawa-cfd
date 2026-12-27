private Button Action(string text, string icon, string hint, System.Action action)
{
    var button = new Button
    {
        Text = text,
        Image = NativeIcons.Get(icon),
        ImagePosition = ButtonImagePosition.Left,
        ToolTip = hint,
        MinimumSize = new Size(145, 30)
    };
    button.Click += (_, _) =>
    {
        Safe(action);
    };
    return button;
}
