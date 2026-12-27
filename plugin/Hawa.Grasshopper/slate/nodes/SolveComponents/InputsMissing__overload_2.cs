protected override void InputsMissing(){
    base.InputsMissing();
    if(querying)return; // View resets its query ownership before submission.
    operation=null;completedReport=inputIdentity=null;previous=true;first=false;
}
