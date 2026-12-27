private void OnChanged(CaseState c, string origin)
{
    if (c.Document != document) return;
    if (origin == "closed") { Detach(); return; }
    if (origin == "binding" || origin == InstanceGuid.ToString()) return;
    if (c.Version != seenVersion) pull = true; // Remember changes even while locked.
    if (Locked || (c.BindingOwner != InstanceGuid && origin == "progress")) return;
    Schedule(c);
}
