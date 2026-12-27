public static string BootstrapRecoveryHint(string? errorMessage)
{
    if (string.IsNullOrWhiteSpace(errorMessage))
        return "";
    string lower = errorMessage.ToLowerInvariant();
    if (lower.Contains("dependency") || lower.Contains("embedded python") || lower.Contains("torch") || lower.Contains("module"))
        return "Recovery: open Rhino ScriptEditor, verify Python 3.9 packages, then restart Rhino.";
    return "";
}
