public static void Edit(uint document, JsonObject values, long expectedVersion, string origin = "panel", bool undo = true)
{
    if (origin != "panel")
        throw new ArgumentException("Use EditFromBinding for a Grasshopper writer");
    EditCore(Get(document), values, expectedVersion, null, origin, undo);
}
