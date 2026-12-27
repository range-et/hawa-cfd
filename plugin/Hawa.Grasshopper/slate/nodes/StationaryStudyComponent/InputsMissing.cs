protected override void InputsMissing()
{
    HawaPollScheduler.Cancel(this); var owned = job; job = signature = null; requireOff = true; Hawa.Shared.CaseHub.ReleaseJob(owned);
}
