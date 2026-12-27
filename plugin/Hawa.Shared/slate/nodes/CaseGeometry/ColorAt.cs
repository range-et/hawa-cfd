public static Color ColorAt(double t, string palette)
{
    t = Math.Clamp(t, 0, 1);
    Color[] colors = palette switch
    {
        "spectrum" => new[]
        {
            Color.DarkBlue,
            Color.Cyan,
            Color.Lime,
            Color.Yellow,
            Color.Red
        },
        "diverging" => new[]
        {
            Color.RoyalBlue,
            Color.White,
            Color.Firebrick
        },
        _ => new[]
        {
            Color.FromArgb(8, 48, 107),
            Color.FromArgb(0, 160, 180),
            Color.FromArgb(150, 235, 140)
        }
    };
    double u = t * (colors.Length - 1);
    int i = Math.Min(colors.Length - 2, (int)u);
    double f = u - i;
    return Color.FromArgb((int)(colors[i].R * (1 - f) + colors[i + 1].R * f), (int)(colors[i].G * (1 - f) + colors[i + 1].G * f), (int)(colors[i].B * (1 - f) + colors[i + 1].B * f));
}
