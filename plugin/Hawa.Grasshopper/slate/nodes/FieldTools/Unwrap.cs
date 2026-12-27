private static HawaGoo? Unwrap(IGH_Goo input)=>input is HawaGoo value?value:(input as GH_ObjectWrapper)?.Value as HawaGoo;
