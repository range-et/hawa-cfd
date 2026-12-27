internal static Vector3d Velocity(JsonObject s, JsonNode v) => Axis(s, 0) * v[0]!.GetValue<double>() + Axis(s, 1) * v[1]!.GetValue<double>() + Axis(s, 2) * v[2]!.GetValue<double>();
