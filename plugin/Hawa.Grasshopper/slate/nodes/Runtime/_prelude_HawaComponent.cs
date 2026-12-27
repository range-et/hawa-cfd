protected HawaComponent(string name, string nick, string description, string group)
    : base(name, nick, description, "Hawa", group) { }
protected override System.Drawing.Bitmap? Icon => HawaIcons.Get(Name);
private bool ComposesFrames => this is PlaneFieldComponent || this is IsosurfaceComponent || this is FlowDisplayComponent || this is SurfaceFieldComponent;
