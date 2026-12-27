private static void UI()
{
    if (RhinoApp.InvokeRequired)
        throw new InvalidOperationException("Hawa commands must run on Rhino's UI thread");
}
