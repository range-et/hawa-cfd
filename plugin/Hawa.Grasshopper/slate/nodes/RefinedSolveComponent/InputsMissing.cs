protected override void InputsMissing(){
    var owned=job;var pending=submission;job=key=null;submission=null;
    // The process owns late submissions after document removal. Drain on the
    // UI timer so a quiet/closed GH document cannot strand the reply and
    // CaseHub's single-writer cleanup contract is preserved.
    if(pending!=null){
        var timer=new UITimer { Interval=.1 };
        EventHandler<EventArgs>? drain=null;
        drain=(_,_)=>{
            if(!pending.IsCompleted)return;
            timer.Stop();timer.Elapsed-=drain;timer.Dispose();submissionDrains.Remove(timer);
            if(pending.IsCompletedSuccessfully)CaseHub.ReleaseJob(pending.Result);
            else _=pending.Exception;
        };
        submissionDrains.Add(timer);timer.Elapsed+=drain;timer.Start();
    }
    CaseHub.ReleaseJob(owned);
}
