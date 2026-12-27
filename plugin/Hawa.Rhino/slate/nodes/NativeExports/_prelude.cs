private readonly TextBox exportPath = new() { Width = 240, ToolTip = "CSV destination; existing file is replaced only after successful publication." };
private readonly DropDown exportTable = Choice("fields", "probes");
private readonly Label exportStatus = ExportText(), probeCount = ExportText("Select Rhino point objects, then capture probes.");
private Point3d[] exportProbes = Array.Empty<Point3d>();
private UnitSystem probeUnits;
private Button exportStart = null!, exportCancel = null!;
