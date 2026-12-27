public static void ConfigureBinding(CaseState c, Guid owner, Guid lease, IReadOnlyDictionary<string, int> precision)
{
    Change(c, () =>
    {
        if (c.BindingOwner != owner || c.BindingLease != lease)
            throw new InvalidOperationException("Binding expired");
        if (precision.Any(p =>
            !Parameters.Any(k =>
            k.Key == p.Key
        ) || p.Value < 0 || p.Value > 12
        ))
            throw new ArgumentException("Invalid slider precision");
        c.BindingPrecision = precision.ToDictionary(p =>
            p.Key
        , p =>
            p.Value
        );
    });
}
