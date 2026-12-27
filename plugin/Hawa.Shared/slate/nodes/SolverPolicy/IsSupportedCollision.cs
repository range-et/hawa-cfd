public static bool IsSupportedCollision(string? value) =>
    value != null && SupportedCollisions.Contains(value.Trim().ToLowerInvariant());
