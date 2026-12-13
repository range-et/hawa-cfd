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
            assert(low.Collision == "regularized" && low.AutoSelected && !low.CurvedWallsRecommended, "Low-Re auto wrong");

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
    }

    private static IEnumerable<Control> Walk(Control root)
    {
        yield return root;
        foreach (var child in root.Children)
            foreach (var item in Walk(child))
                yield return item;
    }
}
