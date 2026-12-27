private static void ClearResult(CaseState c)
{
    c.SliceData = c.ResultSpecData = null;
    c.Result = null;
    c.SliceSteps = -1;
    c.ResultVersion++;
}
