internal static JsonObject World(JsonObject frame)=>new(){["case"]=frame["case"]!.DeepClone()};
