protected override void InputsMissing()
{
    var c = CaseHub.Find(document); if (c != null) CaseHub.Unbind(c, InstanceGuid, lease);
    lease = Guid.Empty; callbackGeneration++; scheduled = false;
}
