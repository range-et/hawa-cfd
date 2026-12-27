private static JsonObject DataContext(CaseState c) => new()
{
    ["case_id"] = c.Id.ToString(), ["revision"] = c.Revision, ["generation"] = c.Generation, ["version"] = c.Version
};
