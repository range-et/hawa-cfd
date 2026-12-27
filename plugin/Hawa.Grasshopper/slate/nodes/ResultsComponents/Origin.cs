internal static double[] Origin(JsonObject solution) => solution["case"]!["origin"]?.AsArray().Select(x =>
    x!.GetValue<double>()
).ToArray() ?? new double[3];
