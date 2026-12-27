public static void ReleaseSession(string? session)
{
    UI();
    if (session != null)
        Release("session:" + session, new() { ["op"] = "close_async", ["session"] = session });
}
