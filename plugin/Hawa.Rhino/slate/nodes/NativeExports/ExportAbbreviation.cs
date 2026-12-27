private static string ExportAbbreviation(string value) => value.Length <= 16 ? value : value.Substring(0, 13) + "…";
