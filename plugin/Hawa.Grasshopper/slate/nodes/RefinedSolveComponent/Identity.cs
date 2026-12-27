private string Identity()
{
    var parts=new List<string>{$"Refined Solve {InstanceGuid}"};
    for(int i=0;i<2;i++){
        var input=Params.Input[i];
        var sources=new List<string>();
        foreach(var source in input.Sources){
            var owner=source.Attributes?.GetTopLevel?.DocObject;
            sources.Add(owner==null ? source.NickName : $"{owner.NickName} ({owner.InstanceGuid})");
        }
        parts.Add(input.Name+": "+(sources.Count==0 ? "local input" : string.Join(", ",sources)));
    }
    return string.Join("; ",parts);
}
