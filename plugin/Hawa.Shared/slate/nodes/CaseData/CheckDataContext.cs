private static void CheckDataContext(JsonNode? actual, JsonObject expected)
{
    var value = actual!.AsObject();
    if (value.Count != 4 || value["case_id"]?.GetValue<string>() != expected["case_id"]!.GetValue<string>())
        throw new InvalidOperationException("Data operation case identity changed.");
    foreach (string key in new[] { "revision", "generation", "version" })
        if (value[key]?.GetValue<long>() != expected[key]!.GetValue<long>())
            throw new InvalidOperationException("Data operation settings changed: " + key);
}
