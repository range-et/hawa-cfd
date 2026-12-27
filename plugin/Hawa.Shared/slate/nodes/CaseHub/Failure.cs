private static void Failure(CaseState c, string area, Exception error)
{
    c.Error = error.GetBaseException().Message;
    c.Fault = new(area, c.Error, true);
    Stop(c);
    c.State = "failed";
}
