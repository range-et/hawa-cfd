private static void PollCleanup()
{
    if (Cleanup.Count == 0 || cleaning || (DateTime.UtcNow - cleanupAttempt).TotalSeconds < 2)
        return;
    cleanupAttempt = DateTime.UtcNow;
    RetryCleanup();
}
