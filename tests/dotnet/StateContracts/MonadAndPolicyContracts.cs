using System.Text.Json.Nodes;
using Eto.Forms;
using Hawa.Native;
using Hawa.Shared;
using Rhino;

static class MonadAndPolicyContracts
{
    public static void Run(Action<string, Action> test, Action<bool, string> assert)
    {
        test("MonadTheme exposes Light Warm Paper, Dark Carbon Ground, and five agnostic signal roles", () =>
        {
            var light = MonadTheme.ForMode(false);
            var dark = MonadTheme.ForMode(true);
            assert(!light.IsDark && dark.IsDark, "Palette dark flag wrong");
            assert(light.Background == new MonadRgb(244, 242, 236), "Light background mismatch");
            assert(light.Layer01.R > 0 && light.Layer02.R > 0 && light.Layer03.R > 0 && light.DisabledText.R > 0 && light.Border.R > 0 && light.BorderSubtle.R > 0, "Light surface tokens missing");
            assert(dark.Background == new MonadRgb(13, 13, 12), "Dark background mismatch");
            assert(MonadTheme.SignalColor(light, MonadSignal.Information) == light.SignalInfo, "Info signal mismatch");
            assert(MonadTheme.SignalColor(light, MonadSignal.Warning) == light.SignalWarning, "Warning signal mismatch");
            assert(MonadTheme.SignalColor(light, MonadSignal.Start) == light.SignalStart, "Start signal mismatch");
            assert(MonadTheme.SignalColor(light, MonadSignal.End) == light.SignalEnd, "End signal mismatch");
            assert(MonadTheme.SignalColor(light, MonadSignal.Alert) == light.SignalAlert, "Alert signal mismatch");
            assert(MonadTheme.SignalForCaseState("failed", false) == MonadSignal.Alert, "Failed state must be Alert");
            assert(MonadTheme.SignalForCaseState("completed", true) == MonadSignal.Warning, "Outdated state must be Warning");
            assert(MonadTheme.SignalForCaseState("running", false) == MonadSignal.Start, "Running state must be Start");
            assert(MonadTheme.SignalForCaseState("completed", false) == MonadSignal.End, "Completed state must be End");
            assert(MonadTheme.SignalForCaseState("idle", false) == MonadSignal.Information, "Idle state must be Information");
            bool threw = false;
            try { MonadTheme.SignalColor(light, (MonadSignal)99); } catch (ArgumentOutOfRangeException) { threw = true; }
            assert(threw, "Invalid signal did not throw");
        });

        test("SolverPolicy resolves Auto defaults, Fluid presets, and rejects invalid inputs", () =>
        {
            var air = SolverPolicy.FluidPreset("Air");
            var water = SolverPolicy.FluidPreset("water");
            assert(Math.Abs(air.Viscosity - 1.5e-5) < 1e-12 && Math.Abs(air.Density - 1.225) < 1e-12, "Air preset wrong");
            assert(Math.Abs(water.Viscosity - 1.0e-6) < 1e-12 && Math.Abs(water.Density - 998.0) < 1e-12, "Water preset wrong");
            assert(SolverPolicy.IsSupportedCollision("auto") && SolverPolicy.IsSupportedCollision("smagorinsky-v1"), "Supported collisions missing");
            assert(!SolverPolicy.IsSupportedCollision("bogus") && !SolverPolicy.IsSupportedCollision(null), "Invalid collision accepted");

            var low = SolverPolicy.Resolve(0.1, 0.5, 0.01, hasSolid: false, requestedCollision: "auto");
            assert(low.Collision == "regularized" && low.AutoSelected && !low.CurvedWallsRecommended && low.TauEst > 0.5, "Low-Re auto wrong");

            var high = SolverPolicy.Resolve(0.1, 10.0, 1.5e-5, hasSolid: true, requestedCollision: "auto", mach: 0.04);
            assert(high.Collision == "smagorinsky-v1" && high.AutoSelected && high.CurvedWallsRecommended && Math.Abs(high.Mach - 0.04) < 1e-12, "High-Re auto wrong");

            var manual = SolverPolicy.Resolve(0.1, 1.0, 0.01, hasSolid: false, requestedCollision: "trt");
            assert(manual.Collision == "trt" && !manual.AutoSelected && manual.Reason.Contains("Manual override"), "Manual override wrong");
            assert(SolverPolicy.BootstrapRecoveryHint("Hawa dependency setup failed").Contains("Python 3.9"), "Bootstrap recovery hint missing");
            assert(SolverPolicy.BootstrapRecoveryHint("Other error") == "" && SolverPolicy.BootstrapRecoveryHint(null) == "", "Unexpected bootstrap hint");

            var coarse = JsonNode.Parse("""{"shape":[12,12,12],"dx":0.2,"spacing":0.2,"origin":[0,0,0]}""")!.AsObject();
            var fine = JsonNode.Parse("""{"shape":[9,9,9],"dx":0.1,"spacing":0.1,"origin":[0.4,0.4,0.4],"refinement_lower":[2,2,2],"refinement_upper":[6,6,6]}""")!.AsObject();
            var summary = RefinementAdmission.Summarize(coarse, fine);
            assert(summary.Contains("9x9x9") && summary.Contains("729"), "Refinement summary wrong");

            foreach (var bad in new Action[]
            {
                () => SolverPolicy.FluidPreset(""),
                () => SolverPolicy.FluidPreset("helium"),
                () => SolverPolicy.Resolve(0, 1, 1e-5),
                () => SolverPolicy.Resolve(0.1, 1, 1e-5, mach: 0.3),
                () => SolverPolicy.Resolve(0.1, 1, 1e-5, requestedCollision: ""),
                () => SolverPolicy.Resolve(0.1, 1, 1e-5, requestedCollision: "bogus")
            })
            {
                bool failed = false;
                try { bad(); } catch (ArgumentException) { failed = true; }
                assert(failed, "Invalid SolverPolicy input did not fail closed");
            }
        });

        test("HawaPanel applies Monad palette, Fluid presets, Auto summary, and vector slice controls", () =>
        {
            uint id = 9501;
            var doc = new RhinoDoc(id);
            var previousTransport = CaseHub.Transport;
            try
            {
                CaseHub.Transport = req => new JsonObject { ["ok"] = true, ["job"] = "j-1", ["status"] = "done" };
                CaseHub.UseBlockPreset(id);
                using var panel = new HawaPanel(id);
                var controls = Walk(panel).ToArray();
                assert(panel.BackgroundColor.R == MonadTheme.Dark.Background.R, "Panel background does not use Monad Dark");

                var fluid = controls.OfType<DropDown>().Single(d => d.DataStore.Contains("air") && d.DataStore.Contains("water"));
                fluid.SelectedValue = "water";
                var c = CaseHub.Find(id)!;
                assert(Math.Abs(c.Setup["viscosity"]!.GetValue<double>() - 1.0e-6) < 1e-12, "Water preset did not update viscosity");
                assert(Math.Abs(c.Setup["density"]!.GetValue<double>() - 998.0) < 1e-12, "Water preset did not update density");
                assert(controls.OfType<Label>().Any(l => l.Text.Contains("Auto selected")), "Auto solver summary missing");

                var vecToggle = controls.OfType<CheckBox>().Single(cb => cb.Text == "Vector arrows");
                vecToggle.Checked = true;
                assert(CaseHub.Find(id)!.View["show_vectors"]!.GetValue<bool>(), "Vector arrows toggle did not persist");

                var proj = controls.OfType<DropDown>().Single(d => d.DataStore.Contains("in-plane") && d.DataStore.Contains("3d"));
                proj.SelectedValue = "3d";
                assert(CaseHub.Find(id)!.View["vector_projection"]!.GetValue<string>() == "3d", "Vector projection did not persist");

                var themePick = controls.OfType<DropDown>().Single(d => d.DataStore.Contains("dark") && d.DataStore.Contains("light"));
                themePick.SelectedValue = "light";
                assert(panel.BackgroundColor.R == MonadTheme.Light.Background.R, "Panel did not switch to Monad Light");
                themePick.SelectedValue = "dark";
                assert(panel.BackgroundColor.R == MonadTheme.Dark.Background.R, "Panel did not switch back to Monad Dark");
            }
            finally
            {
                CaseHub.Close(id);
                RhinoDoc.Remove(id);
                CaseHub.Transport = previousTransport;
            }
        });

        test("CaseComponent resolves Auto collision into concrete solver and records solver_reason", () =>
        {
            var c = new Hawa.Grasshopper.CaseComponent();
            var domain = new Hawa.Grasshopper.HawaGoo(JsonNode.Parse("""{"kind":"Domain","label":"d","shape":[8,6,6],"dx":0.1,"spacing":0.1,"origin":[0,0,0]}""")!.AsObject());
            var lowPhys = new Hawa.Grasshopper.HawaGoo(JsonNode.Parse("""{"kind":"Physics","label":"p","speed":0.5,"viscosity":0.01,"density":1.225,"mach":0.05,"collision":"auto"}""")!.AsObject());
            var daLow = new GhAccess(c, domain, null, lowPhys, null);
            c.Compute(daLow);
            var outLow = ((Hawa.Grasshopper.HawaGoo)daLow.Outputs[0]!).Data;
            assert(outLow["collision"]!.GetValue<string>() == "regularized" && outLow["solver_reason"]!.GetValue<string>().Contains("Auto selected") && c.Message == "auto → regularized", "Low-Re CaseComponent auto failed");

            var highPhys = new Hawa.Grasshopper.HawaGoo(JsonNode.Parse("""{"kind":"Physics","label":"p","speed":10.0,"viscosity":1.5e-5,"density":1.225,"mach":0.05,"collision":"auto"}""")!.AsObject());
            var daHigh = new GhAccess(c, domain, null, highPhys, null);
            c.Compute(daHigh);
            var outHigh = ((Hawa.Grasshopper.HawaGoo)daHigh.Outputs[0]!).Data;
            assert(outHigh["collision"]!.GetValue<string>() == "smagorinsky-v1" && outHigh["solver_reason"]!.GetValue<string>().Contains("Smagorinsky") && c.Message == "auto → smagorinsky-v1", "High-Re CaseComponent auto failed");
        });

        test("CaseGeometry.ResultVectors and VectorsComponent support 3d and in-plane projection (#17)", () =>
        {
            uint id = 9502;
            var doc = new RhinoDoc(id);
            try
            {
                CaseHub.UseBlockPreset(id);
                var c = CaseHub.Find(id)!;
                c.ResultSpecData = new JsonObject { ["dx"] = 0.5, ["origin_m"] = new JsonArray(0d, 0d, 0d) };
                c.SliceData = new JsonObject
                {
                    ["shape"] = new JsonArray(2, 2),
                    ["coordinates"] = new JsonArray(new JsonArray(0d, 0d, 1d), new JsonArray(0d, 1d, 1d), new JsonArray(1d, 0d, 1d), new JsonArray(1d, 1d, 1d)),
                    ["values"] = new JsonArray(1.0, 2.0, 0.0, 1.5),
                    ["valid"] = new JsonArray(true, true, false, true),
                    ["vectors"] = new JsonArray(new JsonArray(1.0, 0.0, 5.0), new JsonArray(0.0, 2.0, 3.0), new JsonArray(0.0, 0.0, 0.0), new JsonArray(1.0, 1.0, 4.0))
                };
                assert(CaseGeometry.ResultVectors(c).Length == 0, "Vectors drawn when show_vectors is false");

                c.ViewData["show_vectors"] = true;
                c.ViewData["vector_stride"] = 1;
                c.ViewData["vector_projection"] = "in-plane";
                c.ViewData["axis"] = 0;
                var inPlaneX = CaseGeometry.ResultVectors(c);
                assert(inPlaneX.Length == 3 && inPlaneX.All(l => Math.Abs(l.To.X - l.From.X) < 1e-12), "In-plane X vectors did not zero X");
                c.ViewData["axis"] = 1;
                var inPlaneY = CaseGeometry.ResultVectors(c);
                assert(inPlaneY.Length == 3 && inPlaneY.All(l => Math.Abs(l.To.Y - l.From.Y) < 1e-12), "In-plane Y vectors did not zero Y");
                c.ViewData["axis"] = 2;
                var inPlane = CaseGeometry.ResultVectors(c);
                assert(inPlane.Length == 3 && inPlane.All(l => Math.Abs(l.To.Z - l.From.Z) < 1e-12), "In-plane vectors did not zero Z");

                // Exercise NativePreview PostDrawObjects vector arrow drawing path
                using (var preview = new NativePreview())
                {
                    var disp = new Rhino.Display.DisplayPipeline();
                    preview.RaisePostDraw(new Rhino.Display.DrawEventArgs(doc, disp));
                    assert(disp.Of("arrow").Count() == 3, "NativePreview did not draw 3 vector arrows");
                }

                c.ViewData["vector_projection"] = "3d";
                var full3d = CaseGeometry.ResultVectors(c);
                assert(full3d.Length == 3 && full3d.Any(l => Math.Abs(l.To.Z - l.From.Z) > 1e-6), "3D vectors lost Z component");

                c.SliceData.Remove("vectors");
                var noVectors = CaseGeometry.ResultVectors(c);
                assert(noVectors.Length == 0, "Should not invent arrows when vectors are absent");
                c.SliceData = new JsonObject();
                assert(CaseGeometry.ResultVectors(c).Length == 0, "Malformed empty slice should return empty vectors");

                // Security validation: crafted .3dm JSON with wrong vector view key types must fail closed
                foreach (var badPatch in new[]
                {
                    new JsonObject { ["show_vectors"] = "yes" },
                    new JsonObject { ["vector_projection"] = "oblique" },
                    new JsonObject { ["vector_stride"] = 2.0 },
                    new JsonObject { ["vector_stride"] = 0 }
                })
                {
                    var s = NativeSettings.DefaultSetup();
                    var v = NativeSettings.DefaultView();
                    foreach (var kv in badPatch) v[kv.Key] = kv.Value!.DeepClone();
                    bool rejected = false;
                    try { NativeSettings.Validate(s, v, 0.5); } catch (ArgumentException) { rejected = true; }
                    assert(rejected, "Malformed vector view setting was not rejected: " + badPatch.ToJsonString());
                }

                var vc = new Hawa.Grasshopper.VectorsComponent();
                var pts = new[] { new Rhino.Geometry.Point3d(0, 0, 0) };
                var vel = new[] { new Rhino.Geometry.Vector3d(1, 2, 3) };
                var daIn = new GhAccess(vc, pts, vel, 1.0, "in-plane");
                vc.Compute(daIn);
                var linesIn = (IEnumerable<object?>)daIn.Outputs[0]!;
                var firstIn = (Rhino.Geometry.Line)linesIn.First()!;
                assert(Math.Abs(firstIn.To.Z) < 1e-12 && Math.Abs(firstIn.To.X - 1.0) < 1e-12, "GH Vectors in-plane failed");

                var da3d = new GhAccess(vc, pts, vel, 1.0, "3d");
                vc.Compute(da3d);
                var first3d = (Rhino.Geometry.Line)((IEnumerable<object?>)da3d.Outputs[0]!).First()!;
                assert(Math.Abs(first3d.To.Z - 3.0) < 1e-12, "GH Vectors 3d failed");

                var daBad = new GhAccess(vc, pts, vel, 1.0, "oblique");
                vc.Compute(daBad);
                assert(vc.Errors.Any(e => e.Contains("3d or in-plane")), "GH Vectors accepted invalid projection");
            }
            finally
            {
                CaseHub.Close(id);
                RhinoDoc.Remove(id);
            }
        });
    }

    private static IEnumerable<Control> Walk(Control root)
    {
        yield return root;
        foreach (var child in root.Children)
            foreach (var item in Walk(child))
                yield return item;
    }
}
