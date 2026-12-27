protected override void Dispose(bool disposing)
{
    if (disposing)
        CaseHub.Changed -= OnChanged;
    base.Dispose(disposing);
}
