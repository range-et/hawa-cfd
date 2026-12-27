private static JsonObject DataSummary(JsonObject result, string path)
{
    var metadata = new JsonObject();
    foreach (var key in new[] { "schema", "artifact_id", "case_hash", "iteration", "local_time", "time_origin", "absolute_time", "source_state", "source_session", "attribution" })
        metadata[key] = result["metadata"]![key]?.DeepClone();
    return new JsonObject { ["path"] = path, ["metadata"] = metadata };
}
