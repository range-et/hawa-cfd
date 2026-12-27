private static double Number(JsonNode? value)
{
    double result = value?.GetValue<double>() ?? throw new ArgumentException("Missing numerical result");
    if (!double.IsFinite(result)) throw new ArgumentException("Numerical values must be finite");
    return result;
}
