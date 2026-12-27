private void Safe(System.Action action)
{
    try
    {
        error.Text = "";
        action();
        RefreshState();
    }
    catch (Exception e)
    {
        RefreshState(true);
        error.Text = e.GetBaseException().Message;
    }
}
