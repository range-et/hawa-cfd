public HawaGoo() { Value = "{}"; }
public HawaGoo(JsonObject value) { Value = value.ToJsonString(); }
public JsonObject Data => JsonNode.Parse(Value)!.AsObject();
public override bool IsValid => !string.IsNullOrEmpty(Value);
public override string TypeName => "Hawa " + (Data["kind"]?.GetValue<string>() ?? "Object");
public override string TypeDescription => "Hawa case data; numerical state stays in the embedded runtime";
