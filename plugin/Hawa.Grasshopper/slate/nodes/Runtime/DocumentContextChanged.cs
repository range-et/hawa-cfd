public override void DocumentContextChanged(GH_Document document, GH_DocumentContext context) {
    if(context==GH_DocumentContext.Close || context==GH_DocumentContext.Unloaded || context==GH_DocumentContext.Lock) {HawaPollScheduler.Cancel(this);InputsMissing();}
    // Switching documents cancels this document's jobs by design; say so instead of keeping the old status.
    if(context==GH_DocumentContext.Unloaded && !string.IsNullOrEmpty(Message)){Message=Hawa.Shared.LifecycleText.DocumentInactive;AddRuntimeMessage(GH_RuntimeMessageLevel.Remark,Hawa.Shared.LifecycleText.DocumentInactiveReason);}
    if(context==GH_DocumentContext.Loaded || context==GH_DocumentContext.Unlock)ExpireSolution(false); base.DocumentContextChanged(document,context); }
