protected override void SolveHawa(IGH_DataAccess da)
{
    scheduled = false;
    var spec = ReadObject(da, 0); string device = "auto"; int target = 200; bool run = false, reset = false;
    da.GetData(1, ref device); da.GetData(2, ref target); da.GetData(3, ref run); da.GetData(4, ref reset);
    if (target < 0) throw new ArgumentException("Target steps must be nonnegative");
    var text = spec.ToJsonString();
    // Set the saved-toggle guard before queuing the allocation.
    if (first) { previousRun = run; previousReset = reset; runArmed = !run; first = false; }
    if (!run) runArmed = true;
    bool changed = specText != text || deviceText != device;
    if (creation == null || changed)
    {
        bool restartChanged = changed && creation != null && run && runArmed;
        CloseSession();
        if (restartChanged) previousRun = false;
        var submitted=EmbeddedRuntime.Call(new JsonObject { ["op"]="evaluate_submit", ["kind"]="create", ["case"]=spec.DeepClone(), ["device"]=device });
        creation=submitted["job"]!.GetValue<string>();specText=text;deviceText=device;
    }
    if(session==null){
        var ready=EmbeddedRuntime.Call(new JsonObject { ["op"]="evaluate_poll", ["job"]=creation });
        string phase=ready["state"]!.GetValue<string>();
        if(phase=="failed")throw new Exception(ready["error"]!.GetValue<string>());
        if(phase!="completed"){
            Message=Hawa.Shared.LifecycleText.Pending(phase);da.SetData(1,Message);string expected=creation!;
            HawaPollScheduler.Request(this,()=>
                creation==expected
            );return;
        }
        session=ready["result"]!["status"]!["session"]!.GetValue<string>();
    }
    if (reset && !previousReset) EmbeddedRuntime.Call(Request("reset_async", session));
    if (run && !previousRun) { var start = Request("start", session); start["steps"] = target; EmbeddedRuntime.Call(start); }
    if (!run && previousRun) EmbeddedRuntime.Call(Request("pause_async", session));
    var status = EmbeddedRuntime.Call(Request("status", session));
    previousRun = run; previousReset = reset;
    var state = status["state"]!.GetValue<string>(); Message = state + " / " + status["quality"]?["status"]?.GetValue<string>();
    var solution = new JsonObject { ["kind"] = "Solution", ["label"] = $"Hawa {state}: {status["steps"]} steps", ["session"] = session, ["revision"]=status["steps"]!.DeepClone(), ["case"] = spec.DeepClone() };
    da.SetData(0, new HawaGoo(solution)); da.SetData(1, state); da.SetData(2, status["steps"]!.GetValue<int>()); var backend = status["backend"]!["selected"]!.GetValue<string>();
    var grid = string.Join(" × ", status["resolution"]!.AsArray().Select(v =>
        v!.ToString()
    ));
    var time = status["physical_time"]!.GetValue<double>();
    var mass = status["relative_mass_change"]!.GetValue<double>();
    da.SetData(3, $"Backend: {backend.ToUpperInvariant()}\nGrid: {grid}\nIterations: {status["steps"]} / {status["target"]}\nState: {state}\nSimulation time: {time:g5}\nRelative mass change: {mass:g3}\nMean samples: {status["averaging_samples"]}\nQuality: {status["quality"]?.ToJsonString()}");
    if (status["error"] != null) AddRuntimeMessage(GH_RuntimeMessageLevel.Error, status["error"]!.GetValue<string>());
    if ((state == "running" || state == "pausing" || state == "resetting") && !scheduled)
    {
        scheduled = true;
        string expectedSession=session;HawaPollScheduler.Request(this,()=>
            session==expectedSession
        ,200);
    }
}
