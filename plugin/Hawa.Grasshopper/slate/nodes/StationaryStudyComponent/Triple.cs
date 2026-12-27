private static double[] Triple(JsonNode? value)
{
    if (value is not JsonArray array || array.Count != 3) throw new ArgumentException("Expected three coordinates");
    return array.Select(Number).ToArray();
}
