private readonly uint document;
private readonly Dictionary<string, NumericStepper> numbers = new();
private readonly NumericStepper[] origin = Enumerable.Range(0, 3).Select(_ => Number(-1e7, 1e7, 6, .1)).ToArray();
private readonly NumericStepper[] size = Enumerable.Range(0, 3).Select(_ => Number(.00001, 1e7, 6, .1)).ToArray();
private readonly NumericStepper viscosity = Number(1e-9, 100, 9, .00001), density = Number(.000001, 1e6, 6, .1), mach = Number(.001, .2, 3, .01);
private readonly NumericStepper target = Number(1, 100000, 0, 25), position = Number(0, 1, 3, .05), low = Number(-1e12, 1e12, 6, .1), high = Number(-1e12, 1e12, 6, .1);
private readonly CheckBox curvedWalls = new()
{
    Text = "Interpolated stationary walls",
    ToolTip = "Resolve subcell surface intersections. Requires two-cell clearance and resolved gaps. Off uses voxel walls."
};
private readonly DropDown device = Choice("cpu", "mps", "auto", "cuda:0"), field = Choice("speed", "pressure", "density"), fluidPreset = Choice("air", "water", "custom"), collision = Choice(SolverPolicy.SupportedCollisions), axis = Choice("YZ · X normal", "XZ · Y normal", "XY · Z normal"), palette = Choice("blue-green", "spectrum", "diverging"), vectorProjection = Choice("in-plane", "3d"), themeMode = Choice("dark", "light");
private readonly DropDown[] boundaries = Enumerable.Range(0, 6).Select(_ => Choice("inlet", "outlet", "wall", "slip", "periodic")).ToArray();
private readonly CheckBox autoRange = new()
{
    Text = "Automatic colour limits"
}, showDomain = new()
{
    Text = "Domain wireframe"
}, showBody = new()
{
    Text = "Body bounds"
}, showField = new()
{
    Text = "Field plane"
}, showVectors = new()
{
    Text = "Vector arrows"
}, showAnnotations = new()
{
    Text = "Annotations and legend"
};
private readonly Label title = new() { Text = "Hawa 0.5", Font = new Font(SystemFont.Bold, 17), TextAlignment = TextAlignment.Left };
private readonly Label state = Text(), solverSummary = Text(), link = Text(), error = Text(), geometry = Text(), grid = Text(), captured = Text();
private MonadPalette theme = MonadTheme.Dark;
private readonly ProgressBar progress = new()
{
    MinValue = 0,
    MaxValue = 100
};
private readonly Button run, pause, cancel, reset, refresh, showPreview, hidePreview;
private readonly TabControl tabs = new();
private readonly Label empty = Text("Select bodies to create a case, or choose Block preset for the demonstration.");
private bool refreshing;
private long displayedVersion = -1;
public HawaPanel(uint documentSerialNumber)
{
    document = documentSerialNumber;
    MinimumSize = new Size(350, 570);
    BackgroundColor = ToColor(theme.Background);
    error.TextColor = ToColor(theme.SignalAlert);
    solverSummary.TextColor = ToColor(theme.SecondaryText);
    var root = Layout();
    root.BackgroundColor = ToColor(theme.Background);
    root.AddSeparateRow(new ImageView { Image = NativeIcons.Get("hawa") }, title, null);
    root.AddSeparateRow(state);
    root.AddSeparateRow(progress);
    showPreview = Action("Show preview", "field", "Show the native domain, body bounds and field preview. Keep the saved case and solver unchanged.", () =>
    {
        SetPreviewVisible(true);
    });
    hidePreview = Action("Hide preview", "field", "Hide all native Hawa overlays. Keep the saved case, Rhino objects and solver unchanged.", () =>
    {
        SetPreviewVisible(false);
    });
    root.AddSeparateRow(showPreview, hidePreview);
    run = Action("Run / Resume", "run", "Run the accepted physical case to its total target. First runtime initialization can take time.", () =>
    {
        CaseHub.Run(document);
    });
    pause = Action("Pause", "pause", "Request a cooperative pause. Wait for PAUSED before inspecting a stationary result.", () =>
    {
        CaseHub.Pause(document);
    });
    cancel = Action("Cancel", "cancel", "Stop this run and release its runtime resources. Retained results are marked outdated.", () =>
    {
        CaseHub.Cancel(document);
    });
    reset = Action("Reset", "reset", "Stop the run and clear its results; preserve geometry and settings.", () =>
    {
        CaseHub.Reset(document);
    });
    root.AddSeparateRow(run, pause);
    root.AddSeparateRow(cancel, reset);
    root.AddSeparateRow(empty);
    root.AddSeparateRow(Action("Select bodies", "geometry", "Select closed Rhino meshes or solid Breps to create or update a case.", () =>
    {
        NativeGeometry.Pick(document);
    }), Action("Block preset", "reset", "Create the original demonstration. Geometry in Rhino is preserved.", () =>
    {
        bool creating = CaseHub.Find(document) == null;
        var c = CaseHub.Get(document);
        CaseHub.UseBlockPreset(document);
        if (creating)
        {
            // Rhino for Mac ignores Modified's setter. A namespaced document
            // record makes the explicit creation a native, saveable change.
            // Case settings still live exclusively in the plugin archive.
            RhinoDoc.FromRuntimeSerialNumber(document)!.Strings.SetString("Hawa", "last-created-case", c.Id.ToString());
        }
    }));
    var setup = Layout();
    setup.AddSeparateRow(Text("1 / Geometry · global +X flow"));
    setup.AddSeparateRow(Action("Fit domain", "domain", "Refit domain padding around bodies already assigned with Select bodies.", () =>
    {
        NativeGeometry.FitDomain(document);
    }));
    setup.AddSeparateRow(geometry);
    setup.AddSeparateRow(curvedWalls);
    setup.AddSeparateRow(Text("2 / Fluid and solver defaults"));
    fluidPreset.SelectedIndexChanged += (_, _) =>
    {
        if (refreshing || fluidPreset.SelectedIndex < 0 || CaseHub.Find(document) == null)
            return;
        var sel = fluidPreset.SelectedValue.ToString() ?? "custom";
        if (sel is "air" or "water")
        {
            var preset = SolverPolicy.FluidPreset(sel);
            refreshing = true;
            try
            {
                viscosity.Value = preset.Viscosity;
                density.Value = preset.Density;
            }
            finally
            {
                refreshing = false;
            }
        }
        Safe(ApplySetup);
    };
    setup.AddSeparateRow(new Label { Text = "Fluid preset" }, fluidPreset);
    setup.AddSeparateRow(solverSummary);
    var advanced = Layout();
    for (int i = 0; i < 3; i++)
    {
        advanced.AddSeparateRow(new Label { Text = "Origin " + "XYZ"[i] + " (m)" }, origin[i]);
        advanced.AddSeparateRow(new Label { Text = "Length " + "XYZ"[i] + " (m)" }, size[i]);
    }
    advanced.AddSeparateRow(new Label { Text = "Kinematic viscosity (m²/s)" }, viscosity);
    advanced.AddSeparateRow(new Label { Text = "Density (kg/m³)" }, density);
    advanced.AddSeparateRow(new Label { Text = "Lattice Mach" }, mach);
    advanced.AddSeparateRow(new Label { Text = "Collision model" }, collision);
    string[] faces =
    {
        "X−",
        "X+",
        "Y−",
        "Y+",
        "Z−",
        "Z+"
    };
    for (int i = 0; i < 6; i++)
        advanced.AddSeparateRow(new Label { Text = faces[i] + " boundary" }, boundaries[i]);
    advanced.AddSeparateRow(Text("Native cases use an X− inlet and X+ outlet. Pair periodic side faces."));
    setup.AddSeparateRow(new Expander
    {
        Header = new Label { Text = "Advanced domain, solver and boundaries", TextColor = ToColor(theme.SecondaryText) },
        Expanded = false,
        Content = advanced
    });
    setup.AddSeparateRow(Text("Changes stop the old physical run. Run stays explicit."));
    setup.Add(null);
    var solve = Layout();
    solve.AddSeparateRow(Text("3 / Resolution and run"));
    foreach (var p in CaseHub.Parameters)
    {
        var input = Number(p.Minimum, p.Maximum, 6, p.Key == "cell" ? .01 : .1);
        numbers[p.Key] = input;
        input.ToolTip = p.Label + " in " + p.Unit + ". Changes stop the old physical run.";
        input.ValueChanged += (_, _) =>
        {
            Edit(new() { [p.Key] = input.Value });
        };
        solve.AddSeparateRow(new Label { Text = p.Label + " (" + p.Unit + ")" }, input);
    }
    target.ValueChanged += (_, _) =>
    {
        Edit(new() { ["target"] = (int)target.Value });
    };
    device.SelectedIndexChanged += (_, _) =>
    {
        if (device.SelectedIndex >= 0)
            Edit(new() { ["device"] = device.SelectedValue.ToString() });
    };
    solve.AddSeparateRow(new Label { Text = "Total target iterations" }, target);
    solve.AddSeparateRow(new Label { Text = "Backend" }, device);
    solve.AddSeparateRow(grid);
    solve.AddSeparateRow(link);
    solve.AddSeparateRow(Text("Use Linked Case for GH control. Direct sliders sync both ways; calculated values are read-only here. Disconnect block width when using selected bodies. Save the Rhino file and linked GH definition together. Reopening stays idle."));
    solve.Add(null);
    var view = Layout();
    view.AddSeparateRow(Text("4 / Field display"));
    field.SelectedIndexChanged += (_, _) =>
    {
        if (field.SelectedIndex >= 0)
            Edit(new() { ["field"] = field.SelectedValue.ToString() });
    };
    view.AddSeparateRow(new Label { Text = "Scalar field" }, field);
    view.AddSeparateRow(new Label { Text = "Slice orientation" }, axis);
    view.AddSeparateRow(new Label { Text = "Slice position (0..1)" }, position);
    view.AddSeparateRow(new Label { Text = "Colour palette" }, palette);
    view.AddSeparateRow(autoRange);
    view.AddSeparateRow(new Label { Text = "Lower limit (field units)" }, low);
    view.AddSeparateRow(new Label { Text = "Upper limit (field units)" }, high);
    view.AddSeparateRow(showDomain);
    view.AddSeparateRow(showBody);
    view.AddSeparateRow(showField);
    showVectors.CheckedChanged += (_, _) =>
    {
        if (!refreshing && CaseHub.Find(document) != null)
            Safe(ApplyView);
    };
    vectorProjection.SelectedIndexChanged += (_, _) =>
    {
        if (!refreshing && vectorProjection.SelectedIndex >= 0 && CaseHub.Find(document) != null)
            Safe(ApplyView);
    };
    view.AddSeparateRow(showVectors);
    view.AddSeparateRow(new Label { Text = "Vector projection" }, vectorProjection);
    themeMode.SelectedValue = "dark";
    themeMode.SelectedIndexChanged += (_, _) =>
    {
        if (themeMode.SelectedIndex >= 0)
            ApplyTheme(themeMode.SelectedValue.ToString() != "light");
    };
    view.AddSeparateRow(new Label { Text = "Panel theme" }, themeMode);
    view.AddSeparateRow(showAnnotations);
    refresh = Action("Refresh field", "reset", "Retry a failed or stale field query while preserving a healthy run.", () =>
    {
        CaseHub.RefreshView(document);
    });
    view.AddSeparateRow(refresh, Action("Zoom domain", "fit", "Frame the physical domain in this Rhino document.", () =>
    {
        var doc = RhinoDoc.FromRuntimeSerialNumber(document)!;
        doc.Views.ActiveView.ActiveViewport.ZoomBoundingBox(CaseGeometry.Bounds(CaseHub.Get(document)));
        doc.Views.Redraw();
    }));
    view.AddSeparateRow(captured);
    view.AddSeparateRow(Text("Pressure is physical pressure from the LBM conversion. Colours use the displayed frame. A completed run does not establish convergence or engineering accuracy."));
    view.Add(null);
    tabs.Pages.Add(new TabPage { Text = "Setup", Content = new Scrollable { Content = setup } });
    tabs.Pages.Add(new TabPage { Text = "Solve", Content = new Scrollable { Content = solve } });
    tabs.Pages.Add(new TabPage { Text = "View", Content = new Scrollable { Content = view } });
    tabs.Pages.Add(new TabPage { Text = "Export", Content = new Scrollable { Content = ExportControls() } });
    tabs.Pages.Add(new TabPage { Text = "Save / Import", Content = new Scrollable { Content = DataControls() } });
    root.Add(tabs, true, true);
    root.AddSeparateRow(error);
    Content = root;
    WireDynamicControls();
    CaseHub.Changed += OnChanged;
    RefreshState(true);
}
