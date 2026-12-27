public static JsonObject Call(JsonObject request)
{
    if (!IsReady && Rhino.RhinoApp.InvokeRequired)
        throw new InvalidOperationException("Initialize Hawa Runtime on the host before starting background work.");
    var result = Hawa.Shared.EmbeddedRuntime.Call(request);
    IsReady = true;
    return result;
}
