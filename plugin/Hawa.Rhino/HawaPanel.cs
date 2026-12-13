using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using Eto.Forms;
using Eto.Drawing;
using Rhino;
using Hawa.Shared;

namespace Hawa.Native;
[Guid("34472112-31d7-4d1e-98f9-fb6130a50501")]
public sealed partial class HawaPanel : Panel
{
    private readonly uint document;
    private readonly Dictionary<string, NumericStepper> numbers = new();
    private readonly NumericStepper[] origin = Enumerable.Range(0, 3).Select(_ =>
    {
        return Number(-1e7, 1e7, 6, .1);
    }).ToArray();
    private readonly NumericStepper[] size = Enumerable.Range(0, 3).Select(_ =>
    {
        return Number(.00001, 1e7, 6, .1);
    }).ToArray();
    private readonly NumericStepper viscosity = Number(1e-9, 100, 9, .00001), density = Number(.000001, 1e6, 6, .1), mach = Number(.001, .2, 3, .01);
    private readonly NumericStepper target = Number(1, 100000, 0, 25), position = Number(0, 1, 3, .05), low = Number(-1e12, 1e12, 6, .1), high = Number(-1e12, 1e12, 6, .1);
    private readonly CheckBox curvedWalls = new()
    {
        Text = "Interpolated stationary walls",
        ToolTip = "Resolve subcell surface intersections. Requires two-cell clearance and resolved gaps. Off uses voxel walls."
    };
    private readonly DropDown device = Choice("cpu", "mps", "auto", "cuda:0"), field = Choice("speed", "pressure", "density"), fluidPreset = Choice("air", "water", "custom"), collision = Choice(SolverPolicy.SupportedCollisions), axis = Choice("YZ · X normal", "XZ · Y normal", "XY · Z normal"), palette = Choice("blue-green", "spectrum", "diverging"), vectorProjection = Choice("in-plane", "3d"), themeMode = Choice("dark", "light");
    private readonly DropDown[] boundaries = Enumerable.Range(0, 6).Select(_ =>
    {
        return Choice("inlet", "outlet", "wall", "slip", "periodic");
    }).ToArray();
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
    private static Color ToColor(MonadRgb rgb) => Color.FromArgb(rgb.R, rgb.G, rgb.B);
    private void ApplyTheme(bool dark)
    {
        theme = MonadTheme.ForMode(dark);
        BackgroundColor = ToColor(theme.Background);
        if (Content != null) Content.BackgroundColor = ToColor(theme.Background);
        title.TextColor = ToColor(theme.PrimaryText);
        solverSummary.TextColor = ToColor(theme.SecondaryText);
        error.TextColor = ToColor(theme.SignalAlert);
        var c = CaseHub.Find(document);
        if (c != null) state.TextColor = ToColor(MonadTheme.SignalColor(theme, MonadTheme.SignalForCaseState(c.State, c.Outdated)));
    }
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
    private static Label Text(string text = "") => new()
    {
        Text = text,
        Width = 300,
        Wrap = WrapMode.Word,
        TextAlignment = TextAlignment.Left
    };
    private static NumericStepper Number(double min, double max, int decimals, double increment) => new()
    {
        MinValue = min,
        MaxValue = max,
        DecimalPlaces = decimals,
        Increment = increment,
        Width = 115
    };
    private static DropDown Choice(params string[] values) => new()
    {
        DataStore = values,
        Width = 150
    };
    private static DynamicLayout Layout() => new()
    {
        Padding = new Padding(10),
        Spacing = new Size(8, 8)
    };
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

    private void ApplySetup()
    {
        var c = CaseHub.Get(document);
        var setup = c.Setup;
        setup["curved_walls"] = curvedWalls.Checked == true;
        setup["origin"] = new JsonArray(origin.Select(v =>
        {
            return JsonValue.Create(v.Value);
        }).ToArray());
        setup["size"] = new JsonArray(size.Select(v =>
        {
            return JsonValue.Create(v.Value);
        }).ToArray());
        setup["viscosity"] = viscosity.Value;
        setup["density"] = density.Value;
        setup["mach"] = mach.Value;
        setup["fluid_preset"] = fluidPreset.SelectedIndex >= 0 ? fluidPreset.SelectedValue.ToString() : "custom";
        setup["collision"] = collision.SelectedValue.ToString();
        setup["boundaries"] = new JsonArray(boundaries.Select(v =>
        {
            return JsonValue.Create(v.SelectedValue.ToString());
        }).ToArray());
        CaseHub.Edit(document, new() { ["setup"] = setup }, displayedVersion);
    }

    private void SetPreviewVisible(bool visible)
    {
        var c = CaseHub.Find(document);
        if (c == null)
            return;
        var view = c.View;
        if (view["domain"]!.GetValue<bool>() == visible && view["body"]!.GetValue<bool>() == visible && view["field"]!.GetValue<bool>() == visible && (view["annotations"]?.GetValue<bool>() ?? true) == visible)
            return;
        view["domain"] = visible;
        view["body"] = visible;
        view["field"] = visible;
        view["annotations"] = visible;
        EditView(view);
    }

    private void ApplyView()
    {
        var view = new JsonObject
        {
            ["axis"] = axis.SelectedIndex,
            ["position"] = position.Value,
            ["palette"] = palette.SelectedValue.ToString(),
            ["auto_range"] = autoRange.Checked == true,
            ["min"] = low.Value,
            ["max"] = high.Value,
            ["domain"] = showDomain.Checked == true,
            ["body"] = showBody.Checked == true,
            ["field"] = showField.Checked == true,
            ["show_vectors"] = showVectors.Checked == true,
            ["vector_projection"] = vectorProjection.SelectedIndex >= 0 ? vectorProjection.SelectedValue.ToString() : "in-plane",
            ["vector_stride"] = 2,
            ["annotations"] = showAnnotations.Checked == true
        };
        EditView(view);
    }

    private void EditView(JsonObject view)
    {
        var c = CaseHub.Find(document)!; // All view event handlers reject an absent case.
        long before = c.Version;
        CaseHub.Edit(document, new() { ["view"] = view }, displayedVersion);
        // Mark a persisted display change natively on Mac too (Modified's setter
        // is ignored there). This marker is not a source of case state.
        if (c.Version != before)
            RhinoDoc.FromRuntimeSerialNumber(document)!.Strings.SetString("Hawa", "last-preview-change", $"{c.Id}:{c.Version}");
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
            CaseHub.Changed -= OnChanged;
        base.Dispose(disposing);
    }

    private void Safe(System.Action action)
    {
        try
        {
            error.Text = "";
            action();
            RefreshState();
        }
        catch (Exception e)
        {
            RefreshState(true);
            error.Text = e.GetBaseException().Message;
        }
    }

    private void Edit(JsonObject patch)
    {
        if (!refreshing && CaseHub.Find(document) != null)
            Safe(() =>
            {
                CaseHub.Edit(document, patch, displayedVersion);
            });
    }

    private void OnChanged(CaseState c, string origin)
    {
        if (c.Document != document)
            return;
        if (origin == "closed")
        {
            RefreshExport(null);
            RefreshData(null);
            state.Text = "CASE CLOSED";
            link.Text = "Grasshopper: unlinked";
            run.Enabled = pause.Enabled = cancel.Enabled = reset.Enabled = refresh.Enabled = showPreview.Enabled = hidePreview.Enabled = false;
        }
        else
            RefreshState();
    }

    private void RefreshState(bool force = false)
    {
        if (RhinoDoc.FromRuntimeSerialNumber(document) == null)
            return;
        var c = CaseHub.Find(document);
        RefreshExport(c);
        RefreshData(c);
        empty.Visible = c == null;
        tabs.Visible = tabs.Enabled = true;
        for (int i = 0; i < tabs.Pages.Count - 1; i++) tabs.Pages[i].Enabled = c != null;
        if (c == null) tabs.SelectedIndex = tabs.Pages.Count - 1;
        if (c == null)
        {
            viewDraftError = "";
            displayedVersion = -1;
            state.Text = "NO CASE";
            progress.Value = 0;
            run.Enabled = pause.Enabled = cancel.Enabled = reset.Enabled = refresh.Enabled = showPreview.Enabled = hidePreview.Enabled = false;
            error.Text = "";
            return;
        }

        refreshing = true;
        try
        {
            if (force || displayedVersion != c.Version)
            {
                viewDraftError = "";
                foreach (var p in NativeSettings.Parameters(c.Setup["mode"]!.GetValue<string>() == "selected"))
                {
                    var input = numbers[p.Key];
                    input.MinValue = p.Minimum;
                    input.MaxValue = p.Maximum;
                    input.Value = c.Value(p.Key);
                    input.Enabled = !c.Imported && !c.Driven.Contains(p.Key) && (!c.SelectedGeometry || p.Key != "width");
                }

                var setup = c.Setup;
                var view = c.View;
                curvedWalls.Checked = setup["curved_walls"]?.GetValue<bool>() ?? false;
                curvedWalls.Enabled = c.SelectedGeometry;
                viscosity.Enabled = density.Enabled = mach.Enabled = collision.Enabled = device.Enabled = !c.Imported;
                for (int i = 0; i < 3; i++)
                {
                    origin[i].Value = setup["origin"]![i]!.GetValue<double>();
                    size[i].Value = setup["size"]![i]!.GetValue<double>();
                    origin[i].Enabled = size[i].Enabled = c.SelectedGeometry;
                }

                viscosity.Value = setup["viscosity"]!.GetValue<double>();
                density.Value = setup["density"]!.GetValue<double>();
                mach.Value = setup["mach"]!.GetValue<double>();
                fluidPreset.SelectedValue = setup["fluid_preset"]?.GetValue<string>() ?? "custom";
                fluidPreset.Enabled = !c.Imported;
                collision.SelectedValue = setup["collision"]!.GetValue<string>();
                for (int i = 0; i < 6; i++)
                {
                    boundaries[i].SelectedValue = setup["boundaries"]![i]!.GetValue<string>();
                    boundaries[i].Enabled = !c.Imported && i >= 2;
                }

                target.Value = c.Target;
                device.SelectedValue = c.Device;
                field.SelectedValue = c.Field;
                axis.SelectedIndex = view["axis"]!.GetValue<int>();
                position.Value = view["position"]!.GetValue<double>();
                palette.SelectedValue = view["palette"]!.GetValue<string>();
                autoRange.Checked = view["auto_range"]!.GetValue<bool>();
                low.Value = view["min"]!.GetValue<double>();
                high.Value = view["max"]!.GetValue<double>();
                showDomain.Checked = view["domain"]!.GetValue<bool>();
                showBody.Checked = view["body"]!.GetValue<bool>();
                showField.Checked = view["field"]!.GetValue<bool>();
                showVectors.Checked = view["show_vectors"]?.GetValue<bool>() ?? false;
                vectorProjection.SelectedValue = view["vector_projection"]?.GetValue<string>() ?? "in-plane";
                showAnnotations.Checked = view["annotations"]?.GetValue<bool>() ?? true;
                displayedVersion = c.Version;
            }

            // Ownership changes do not require a settings version change.
            foreach (var p in CaseHub.Parameters)
                numbers[p.Key].Enabled = !c.Imported && !c.Driven.Contains(p.Key) && (!c.SelectedGeometry || p.Key != "width");
            state.Text = c.DataPlaceholder ? "NO ACCEPTED CASE · import data or choose Block preset" : $"{c.State.ToUpperInvariant()} · {c.Steps:N0} / {c.Target:N0} steps\nQuality: {c.Status?["quality"]?["status"]?.GetValue<string>() ?? "unchecked"}";
            state.TextColor = ToColor(MonadTheme.SignalColor(theme, MonadTheme.SignalForCaseState(c.State, c.Outdated)));
            var decision = SolverPolicy.Resolve(
                c.Cell,
                c.Speed,
                c.Setup["viscosity"]!.GetValue<double>(),
                hasSolid: true,
                requestedCollision: c.Setup["collision"]!.GetValue<string>(),
                mach: c.Setup["mach"]!.GetValue<double>());
            solverSummary.Text = $"{decision.Reason} (Re_cell={decision.ReCell:g3})";
            if (c.Status?["quality"]?["reasons"] is JsonArray reasons)
                foreach (var reason in reasons)
                    if (reason is JsonValue value && value.TryGetValue<string>(out var text))
                        state.Text += "\n" + text;
            progress.Value = (int)Math.Clamp(100d * c.Steps / c.Target, 0, 100);
            geometry.Text = c.DataPlaceholder ? "No accepted geometry" : c.Imported ? "Imported data · physical settings are read-only. Run / Resume is explicit; choose Block preset for a new editable case." : c.SelectedGeometry ? $"{c.Setup["objects"]!.AsArray().Count} referenced Rhino bodies · coordinates in metres" : "Block starter · 8 × 6 × 4 m · demonstration viscosity";
            var shape = CaseGeometry.GridShape(c);
            long cells = (long)shape[0] * shape[1] * shape[2];
            grid.Text = c.DataPlaceholder ? "No accepted grid" : $"{shape[0]} × {shape[1]} × {shape[2]} · {cells:N0} cells\nD3Q19 FP32 populations alone: {cells * 19 * 4 / 1048576d:F1} MiB; solver needs additional memory.";
            link.Text = c.BindingOwner == null ? "Grasshopper: unlinked" : c.Driven.Count == 0 ? "Grasshopper: linked sliders" : "Grasshopper drives: " + string.Join(", ", c.Driven);
            captured.Text = c.Result == null ? "No field captured" : $"Field {c.Result.Field} · {CaseGeometry.FieldUnits(c.Result.Field)}\nCaptured step {c.Result.Steps}, t={c.Result.PhysicalTime:g5} s" + (c.Outdated ? "\nOUTDATED · run the changed case" : "");
            bool working = c.State is "running" or "preparing" or "voxelizing" or "pausing";
            run.Enabled = !working && (!c.Imported || c.Session != null);
            pause.Enabled = c.State is "running" or "preparing" or "voxelizing";
            cancel.Enabled = working || c.Session != null;
            reset.Enabled = true;
            refresh.Enabled = c.Session != null;
            var visibility = c.View;
            showPreview.Enabled = !visibility["domain"]!.GetValue<bool>() || !visibility["body"]!.GetValue<bool>() || !visibility["field"]!.GetValue<bool>() || !(visibility["annotations"]?.GetValue<bool>() ?? true);
            hidePreview.Enabled = visibility["domain"]!.GetValue<bool>() || visibility["body"]!.GetValue<bool>() || visibility["field"]!.GetValue<bool>() || (visibility["annotations"]?.GetValue<bool>() ?? true);
            var combinedError = c.Error + (c.GeometryError.Length > 0 ? "\n" + c.GeometryError : "") + (c.ViewError.Length > 0 ? "\nField: " + c.ViewError + ". Use Refresh field." : "") + (CaseHub.PendingCleanupCount > 0 ? "\nCleanup pending; Hawa will retry." : "") + (viewDraftError.Length > 0 ? "\n" + viewDraftError : "");
            var recovery = SolverPolicy.BootstrapRecoveryHint(combinedError);
            error.Text = recovery.Length > 0 ? combinedError + "\n" + recovery : combinedError;
        }
        finally
        {
            refreshing = false;
        }
    }
}
