internal static void ReportSources(GH_Component owner,IGH_Param input){
    var sources=new List<(string Name,bool Empty)>();
    foreach(var source in input.Sources)sources.Add((source.Attributes?.GetTopLevel?.DocObject?.NickName??source.NickName,!source.VolatileData.AllData(true).Any()));
    var missing=Hawa.Shared.LifecycleText.Missing(sources);
    if(missing!=null)owner.AddRuntimeMessage(GH_RuntimeMessageLevel.Warning,missing);
    var frames=new List<string>();
    foreach(var item in input.VolatileData.AllData(true))if(Unwrap(item)?.Data["frame"] is JsonNode frame)frames.Add(frame.ToJsonString());
    var duplicates=Hawa.Shared.LifecycleText.Duplicates(frames);
    if(duplicates!=null)owner.AddRuntimeMessage(GH_RuntimeMessageLevel.Warning,duplicates);
}
