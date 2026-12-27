public override void RemovedFromDocument(GH_Document document){HawaPollScheduler.Cancel(this);base.RemovedFromDocument(document);}
