public static void RetryCleanup()
{
    UI();
    if (cleaning)
        return;
    cleaning = true;
    try
    {
        // Bound UI work. The Idle subscription survives GH document disposal
        // and works even when the native panel/plugin has never been opened.
        int count = Math.Min(8, CleanupOrder.Count);
        for (int i = 0; i < count; i++)
        {
            string key = CleanupOrder.Dequeue();
            if (Cleanup.TryGetValue(key, out var request) && !AttemptCleanup(key, request))
                CleanupOrder.Enqueue(key);
        }
    }
    finally
    {
        cleaning = false;
        StopCleanupWatchIfEmpty();
    }
}
