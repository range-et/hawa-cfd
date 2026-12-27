private static JsonObject Request(string op, string session) => Transport(new() { ["op"] = op, ["session"] = session });
