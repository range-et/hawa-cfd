private void Schedule(CaseState c)
{
    if (scheduled) return;
    var doc = OnPingDocument(); if (doc == null) return;
    scheduled = true; long token = callbackGeneration;
    doc.ScheduleSolution(100, _ => {
        if (token != callbackGeneration) return;
        scheduled = false;
        if (!subscribed || Locked || OnPingDocument() != doc || CaseHub.Find(document) != c) return;
        try {
            if (c.Id != caseId || (c.BindingOwner != null && c.BindingOwner != InstanceGuid) ||
                (lease != Guid.Empty && c.BindingLease != lease))
                throw new InvalidOperationException("Native case binding changed; reconnect before syncing");
            if (pull || seenVersion != c.Version) {
                long version = c.Version;
                PullSliders(c); seenVersion = version; pull = c.Version != version;
            }
            ExpireSolution(false);
        } catch (Exception e) {
            InputsMissing(); Message = "sync failed";
            AddRuntimeMessage(GH_RuntimeMessageLevel.Error, e.Message);
        }
    });
}
