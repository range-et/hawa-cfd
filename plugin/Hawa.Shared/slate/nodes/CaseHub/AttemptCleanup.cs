private static bool AttemptCleanup(string key, JsonObject request)
{
    try
    {
        Transport(request);
        Cleanup.Remove(key);
        return true;
    }
    catch (Exception e)
    {
        // Move failed work to the back so a persistent fault cannot starve
        // another owner's cleanup when a retry batch is bounded.
        RhinoApp.WriteLine("Hawa cleanup pending: " + e.GetBaseException().Message);
        return false;
    }
}
