public override GH_LoadingInstruction PriorityLoad()
{
    global::Grasshopper.Instances.ComponentServer.AddCategoryIcon("Hawa", HawaIcons.Get("Hawa"));
    global::Grasshopper.Instances.ComponentServer.AddCategoryShortName("Hawa", "HW");
    global::Grasshopper.Instances.ComponentServer.AddCategorySymbolName("Hawa", 'H');
    return GH_LoadingInstruction.Proceed;
}
