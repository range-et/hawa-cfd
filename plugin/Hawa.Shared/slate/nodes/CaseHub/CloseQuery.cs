private static void CloseQuery(CaseState c)
{
    string? query = c.Query;
    c.Query = null;
    c.QueryStamp = null;
    if (query != null)
        Release("job:" + query, new() { ["op"] = "evaluate_control", ["job"] = query, ["action"] = "close" });
}
