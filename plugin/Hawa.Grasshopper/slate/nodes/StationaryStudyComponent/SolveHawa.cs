protected override void SolveHawa(IGH_DataAccess da)
{
    bool run = false, pause = false, cancel = false; int selected = 0;
    da.GetData(12, ref run); da.GetData(13, ref pause); da.GetData(14, ref cancel); da.GetData(11, ref selected);
    if (first) { first = false; requireOff = run; }
    if (!run) { InputsMissing(); requireOff = false; Message = "stopped"; return; }
    if (cancel) { InputsMissing(); Message = "cancelled; set Run off/on"; return; }
    if (requireOff) { Message = "set Run off/on"; return; }
    var request = Submission(da, out var scale, out var points);
    if (selected < 0 || selected >= points.Count) throw new ArgumentException("Selected case index is outside this study");
    string key = request.ToJsonString();
    if (job != null && signature != key) { InputsMissing(); Message = "inputs changed; set Run off/on"; return; }
    if (job == null)
    {
        request["generation"] = ++generation;
        job = EmbeddedRuntime.Call(request)["job"]!.GetValue<string>(); signature = key;
    }
    EmbeddedRuntime.Call(new JsonObject { ["op"] = "evaluate_control", ["job"] = job, ["action"] = pause ? "pause" : "resume" });
    var status = EmbeddedRuntime.Call(new JsonObject { ["op"] = "evaluate_poll", ["job"] = job, ["selected_candidate"] = selected });
    if (status["job"]?.GetValue<string>() != job) throw new InvalidOperationException("Study job identity mismatch");
    string state = status["state"]!.GetValue<string>();
    if (!new[] { "queued", "preparing", "running", "pausing", "paused", "cancelling", "cancelled", "failed", "completed" }.Contains(state))
        throw new InvalidOperationException("Unknown stationary study state");
    if (state == "failed") throw new InvalidOperationException(status["error"]?.GetValue<string>() ?? "Stationary study failed");
    if (state == "cancelled") { InputsMissing(); Message = "cancelled; set Run off/on"; return; }
    var payload = (state == "completed" ? status["result"] : status["progress"]) as JsonObject;
    Publish(da, payload, points, selected, scale, state == "completed");
    Message = state;
    da.SetData(8, $"{state}: {status["steps"]}/{status["target"]} candidates. CPU experimental whole-body loads; no aerodynamic qualification. Field is a retained instantaneous capture; loads are window means.");
    if (state != "completed") { string expected = job!; HawaPollScheduler.Request(this, () =>
        job == expected
    ); }
    else HawaPollScheduler.Cancel(this);
}
