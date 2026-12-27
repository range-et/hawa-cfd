protected JsonObject? View(JsonObject request,bool finishPending=false){
    string key=request.ToJsonString();var identityRequest=request.DeepClone().AsObject();identityRequest.Remove("revision");string identity=identityRequest.ToJsonString();
    // A live capture must finish before a newer revision replaces it.
    // Changed sessions or settings still cancel immediately.
    if((signature!=key&&!(finishPending&&result==null&&pendingIdentity==identity))||job==null){InputsMissing();signature=key;pendingIdentity=identity;var submitted=EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_submit",["kind"]="query",["request"]=request.DeepClone()});job=submitted["job"]!.GetValue<string>();}
    if(result!=null)return result;
    var status=EmbeddedRuntime.Call(new JsonObject{["op"]="evaluate_poll",["job"]=job});string state=status["state"]!.GetValue<string>();Message=state;
    if(state=="failed")throw new InvalidOperationException(status["error"]!.GetValue<string>());
    if(state=="completed"){result=status["result"]!.AsObject();if(key!=signature){string completed=job!;HawaPollScheduler.Request(this,()=>
        job==completed
    );}return result;}
    string expected=job;HawaPollScheduler.Request(this,()=>
        job==expected
    );return null;
}
