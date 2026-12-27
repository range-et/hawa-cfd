private readonly TextBox dataPath = new() { Width = 240, ToolTip = "Hawa data NPZ file: accepted physics, populations and capture provenance." };
private readonly DropDown importDevice = Choice("cpu", "auto", "mps", "cuda:0");
private readonly Label dataStatus = ExportText();
private Button saveData = null!, importData = null!, cancelData = null!;
