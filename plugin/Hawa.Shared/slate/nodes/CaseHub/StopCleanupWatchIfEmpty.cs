private static void StopCleanupWatchIfEmpty()
{
    if (Cleanup.Count == 0 && cleanupSubscribed)
    {
        RhinoApp.Idle -= CleanupIdle;
        cleanupSubscribed = false;
    }
}
