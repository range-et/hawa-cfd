protected static JsonArray Numbers(IEnumerable<double> values) => new(values.Select(v =>
    JsonValue.Create(v)
).ToArray());
