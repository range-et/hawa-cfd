protected override void InputsMissing()
{
    cancel?.Cancel();
    task = null;
    signature = null;
}
