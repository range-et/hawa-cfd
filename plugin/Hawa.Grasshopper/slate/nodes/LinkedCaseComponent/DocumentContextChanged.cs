public override void DocumentContextChanged(GH_Document d, GH_DocumentContext context)
{
    if (context is GH_DocumentContext.Close or GH_DocumentContext.Unloaded) Detach();
    if (context == GH_DocumentContext.Unlock) pull = true;
    base.DocumentContextChanged(d, context);
}
