public sealed class HawaInfo : GH_AssemblyInfo
{
    public override string Name => "Hawa";
    public override string Description => "Embedded Python 3.9 GPU LBM. Lettuce numerical engine (MIT); Butterfly workflow reference.";
    public override Guid Id => new("e8e18bc1-cb70-4d66-9969-6fd9ec6d152e");
    public override string AuthorName => "Hawa contributors";
    public override string AuthorContact => "See THIRD_PARTY_NOTICES.md in the package";
    public override System.Drawing.Bitmap? Icon => HawaIcons.Get("Hawa");
}
