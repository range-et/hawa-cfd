private static JsonObject? Copy(JsonObject? value) => value?.DeepClone().AsObject();
