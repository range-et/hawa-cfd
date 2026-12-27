protected static JsonObject ReadObject(IGH_DataAccess da, int index)
{
    IGH_Goo? goo = null;
    if (!da.GetData(index, ref goo)) throw new ArgumentException("Missing Hawa input");
    if (goo is HawaGoo hawa) return hawa.Data;
    if (goo is GH_ObjectWrapper wrapper && wrapper.Value is HawaGoo nested) return nested.Data;
    if (goo is GH_ObjectWrapper objectWrapper && objectWrapper.Value is string text) return JsonNode.Parse(text)!.AsObject();
    if (goo is GH_String s) return JsonNode.Parse(s.Value)!.AsObject();
    throw new ArgumentException("Connect a compatible Hawa object");
}
