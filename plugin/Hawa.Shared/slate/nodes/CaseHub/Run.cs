public static void Run(uint doc)
{
    var c = Get(doc);
    if (c.Imported && c.Session == null)
        throw new InvalidOperationException("Import the saved data again before Run / Resume.");
    if (c.Imported && c.Target <= c.Steps)
        throw new InvalidOperationException("Set total target iterations above the imported capture before resuming.");
    Change(c, () =>
    {
        try
        {
            c.Error = "";
            c.Fault = null;
            c.PauseRequested = false;
            if (c.Preparation != null)
            {
                c.StartWhenReady = true;
                c.State = "voxelizing";
                return;
            }

            if (c.Job != null && c.Session == null)
            {
                c.StartWhenReady = true;
                c.State = c.JobQueued ? "queued" : "preparing";
                return;
            }

            if (c.Session != null && c.RunRevision == c.Revision)
            {
                var status = Transport(new() { ["op"] = "start", ["session"] = c.Session, ["steps"] = c.Target });
                c.StatusData = null;
                c.State = status["state"]?.GetValue<string>() ?? "running";
                return;
            }

            Stop(c);
            c.Steps = 0;
            c.GeometryError = "";
            c.SpecData = BuildSpec(c);
            c.ViewFailures = 0;
            c.ViewError = "";
            if (c.SelectedGeometry)
            {
                Transport(new() { ["op"] = "check", ["case"] = c.SpecData.DeepClone() });
                if (PrepareGeometry == null)
                    throw new InvalidOperationException("Native geometry service is unavailable");
                c.PreparationCancel = new();
                c.Preparation = PrepareGeometry(c, c.PreparationCancel.Token);
                c.RunRevision = c.Revision;
                c.StartWhenReady = true;
                c.State = "voxelizing";
                return;
            }

            Transport(new() { ["op"] = "check", ["case"] = c.SpecData.DeepClone() });
            var response = Transport(new() { ["op"] = "evaluate_submit", ["kind"] = "create", ["case"] = c.SpecData.DeepClone(), ["device"] = c.Device });
            c.Job = response["job"]!.GetValue<string>();
            c.RunRevision = c.Revision;
            c.StartWhenReady = true;
            c.JobQueued = response["state"]?.GetValue<string>() == "queued";
            c.State = c.JobQueued ? "queued" : "preparing";
        }
        catch (Exception e)
        {
            Failure(c, "solver", e);
        }
    });
    Notify(c, "run");
}
