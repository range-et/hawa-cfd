protected override void InputsMissing()
{
    cancellation?.Cancel();
    task = null;
    signature = null;
}
