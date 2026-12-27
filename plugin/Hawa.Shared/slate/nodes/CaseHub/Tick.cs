public static void Tick()
{
    UI();
    if (polling)
        return;
    polling = true;
    try
    {
        PollCleanup();
        foreach (var c in All)
        {
            if (Find(c.Document) != c || Busy.Contains(c))
                continue;
            var doc = RhinoDoc.FromRuntimeSerialNumber(c.Document);
            if (doc == null)
            {
                Close(c.Document);
                continue;
            }

            if (c.ModelUnits != doc.ModelUnitSystem)
            {
                c.ModelUnits = doc.ModelUnitSystem;
                // Referenced geometry is reinterpreted by Rhino unit changes. Invalidate
                // conservatively even if Rhino also scales the objects to preserve size.
                if (c.SelectedGeometry && c.SetupData["objects"]!.AsArray().Count > 0)
                    GeometryChanged(c.Document, Guid.Parse(c.SetupData["objects"]![0]!.GetValue<string>()));
                Notify(c, "units");
            }

            if (Find(c.Document) != c)
                continue;
            var before = (c.State, c.Steps, c.Session, c.Job, c.ResultVersion, c.ViewError, c.ExportState, c.ExportError, c.DataState, c.DataError);
            Change(c, () =>
            {
                try
                {
                    PollData(c);
                    if (c.Preparation != null)
                    {
                        if (!c.Preparation.IsCompleted)
                            return;
                        var preparation = c.Preparation;
                        c.Preparation = null;
                        c.PreparationCancel?.Dispose();
                        c.PreparationCancel = null;
                        if (preparation.IsCanceled)
                        {
                            c.State = "cancelled";
                            return;
                        }

                        if (preparation.IsFaulted)
                            throw preparation.Exception!.GetBaseException();
                        c.SpecData = preparation.Result;
                        Transport(new() { ["op"] = "check", ["case"] = c.SpecData.DeepClone() });
                        var created = Transport(new() { ["op"] = "evaluate_submit", ["kind"] = "create", ["case"] = c.SpecData.DeepClone(), ["device"] = c.Device });
                        c.Job = created["job"]!.GetValue<string>();
                        c.JobQueued = created["state"]?.GetValue<string>() == "queued";
                        c.State = c.PauseRequested ? "paused" : c.JobQueued ? "queued" : "preparing";
                    }

                    if (c.Job != null && c.Session == null)
                    {
                        var response = Transport(new() { ["op"] = "evaluate_poll", ["job"] = c.Job });
                        string state = response["state"]!.GetValue<string>();
                        if (state is "failed" or "cancelled")
                            throw new InvalidOperationException(response["error"]?.GetValue<string>() ?? "Preparation cancelled");
                        if (state != "completed")
                        {
                            c.JobQueued = state == "queued";
                            c.State = c.PauseRequested ? "paused" : c.JobQueued ? "queued" : "preparing";
                            return;
                        }
                        c.JobQueued = false;
                        c.Session = response["result"]!["status"]!["session"]!.GetValue<string>();
                        if (c.StartWhenReady)
                            Transport(new() { ["op"] = "start", ["session"] = c.Session, ["steps"] = c.Target });
                    }

                    if (c.Session == null)
                        return;
                    PollExport(c);
                    if (c.StatusData == null || c.State is not ("paused" or "completed" or "ready" or "failed" or "cancelled"))
                    {
                        c.StatusData = Request("status", c.Session);
                        c.Steps = c.StatusData["steps"]!.GetValue<int>();
                        c.State = c.StatusData["state"]!.GetValue<string>();
                        if (c.PauseRequested && c.State == "ready")
                            c.State = "paused";
                        if (c.StatusData["error"] != null)
                            throw new InvalidOperationException(c.StatusData["error"]!.GetValue<string>());
                    }
                    PollView(c);
                }
                catch (Exception e)
                {
                    Failure(c, "solver", e);
                }
            });
            if (before != (c.State, c.Steps, c.Session, c.Job, c.ResultVersion, c.ViewError, c.ExportState, c.ExportError, c.DataState, c.DataError))
                Notify(c, "progress");
        }
    }
    finally
    {
        polling = false;
    }
}
