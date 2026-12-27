internal static System.Drawing.Icon PanelIcon() {
    using var stream = typeof(NativeIcons).Assembly.GetManifestResourceStream("Hawa.Rhino.Assets.hawa.ico")!;
    using var icon = new System.Drawing.Icon(stream);
    return (System.Drawing.Icon)icon.Clone();
}
