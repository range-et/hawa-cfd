private void Detach()
{
    if (subscribed) CaseHub.Changed -= OnChanged; subscribed = false;
    InputsMissing(); pull = true;
}
