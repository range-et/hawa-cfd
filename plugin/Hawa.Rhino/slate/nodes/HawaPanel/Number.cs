private static NumericStepper Number(double min, double max, int decimals, double increment) => new()
{
    MinValue = min,
    MaxValue = max,
    DecimalPlaces = decimals,
    Increment = increment,
    Width = 115
};
