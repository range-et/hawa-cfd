public static void ReleaseJob(string? job)
{
    UI();
    if (job != null)
        Release("job:" + job, new() { ["op"] = "evaluate_control", ["job"] = job, ["action"] = "close" });
}
