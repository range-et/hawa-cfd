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
        string stateLabel = c.State == "queued" ? LifecycleText.Pending("queued").ToUpperInvariant() : c.State.ToUpperInvariant();
        state.Text = c.DataPlaceholder ? "NO ACCEPTED CASE · import data or choose Block preset" : $"{stateLabel} · {c.Steps:N0} / {c.Target:N0} steps\nQuality: {c.Status?["quality"]?["status"]?.GetValue<string>() ?? "unchecked"}";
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
        bool working = c.State is "running" or "preparing" or "queued" or "voxelizing" or "pausing";
        run.Enabled = !working && (!c.Imported || c.Session != null);
        pause.Enabled = c.State is "running" or "preparing" or "queued" or "voxelizing";
        cancel.Enabled = working || c.Session != null || c.Job != null;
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
