public static void EditFromBinding(uint document, Guid caseId, Guid owner, Guid lease, JsonObject values, long expectedVersion)
{
    var c = Get(document);
    if (caseId != c.Id || c.BindingOwner != owner || c.BindingLease != lease)
        throw new InvalidOperationException("Grasshopper binding is stale; reconnect before editing");
    EditCore(c, values, expectedVersion, owner, owner.ToString(), true);
}
