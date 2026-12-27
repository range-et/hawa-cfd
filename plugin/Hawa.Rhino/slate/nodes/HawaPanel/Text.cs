private static Label Text(string text = "") => new()
{
    Text = text,
    Width = 300,
    Wrap = WrapMode.Word,
    TextAlignment = TextAlignment.Left
};
