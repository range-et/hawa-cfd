private void CloseSession()
{
    var ownedCreation=creation;var ownedSession=session;
    creation=session=null; // Invalidate local ownership before bridge callbacks.
    Hawa.Shared.CaseHub.ReleaseJob(ownedCreation);
    Hawa.Shared.CaseHub.ReleaseSession(ownedSession);
}
