private void Edit(JsonObject patch)
{
    if (!refreshing && CaseHub.Find(document) != null)
        Safe(() =>
        {
            CaseHub.Edit(document, patch, displayedVersion);
        });
}
