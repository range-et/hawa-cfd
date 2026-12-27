private static void Release(string key, JsonObject request)
{
    // Register ownership before crossing a bridge that can pump UI messages.
    // IDs are never reused. Repeated close requests share the same entry.
    if (!Cleanup.TryAdd(key, request))
        return;
    if (!cleanupSubscribed)
    {
        RhinoApp.Idle += CleanupIdle;
        cleanupSubscribed = true;
    }

    if (cleaning)
    {
        CleanupOrder.Enqueue(key);
        return;
    }

    cleaning = true;
    try
    {
        if (!AttemptCleanup(key, request))
            CleanupOrder.Enqueue(key);
    }
    finally
    {
        cleaning = false;
        StopCleanupWatchIfEmpty();
    }
}
