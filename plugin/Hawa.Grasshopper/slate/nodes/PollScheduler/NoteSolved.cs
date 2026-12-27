internal static void NoteSolved(GH_Component component)
{
    if (draining)
        solved.Add(component);
}
