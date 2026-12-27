private void CheckIdentity(JsonNode identity, JsonNode candidate)
{
    if (identity["case_id"]?.GetValue<string>() != InstanceGuid.ToString() || identity["generation"]?.GetValue<int>() != generation ||
        new[] { "candidate_id", "case_hash", "geometry_hash" }.Any(k =>
            string.IsNullOrWhiteSpace(candidate[k]?.GetValue<string>()) || identity[k]?.ToJsonString() != candidate[k]?.ToJsonString()
        ))
        throw new InvalidOperationException("Stale or mixed stationary study result identity");
}
