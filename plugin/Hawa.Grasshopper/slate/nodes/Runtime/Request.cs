protected static JsonObject Request(string op, string session) => new() { ["op"] = op, ["session"] = session };
