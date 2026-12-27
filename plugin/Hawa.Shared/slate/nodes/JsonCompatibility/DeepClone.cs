internal static JsonNode DeepClone(this JsonNode node) => JsonNode.Parse(node.ToJsonString())!;
