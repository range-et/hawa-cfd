internal static double Spacing(JsonObject solution) => solution["case"]!["spacing"]?.GetValue<double>() ?? 1;
