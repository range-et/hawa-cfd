internal static Bitmap Get(string name) {
    if (!Images.TryGetValue(name,out var image)) {
        using var stream = typeof(NativeIcons).Assembly.GetManifestResourceStream("Hawa.Rhino.Assets."+name+".png") ?? throw new InvalidOperationException("Missing Hawa icon: "+name);
        Images[name] = image = new Bitmap(stream);
    }
    return image;
}
